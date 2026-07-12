/**
 * Tool D: Google Classroom
 * Courses, coursework, announcements — via the user's Clerk-managed Google
 * OAuth connection (Clerk vends the access token; no independent OAuth flow).
 */

import { auth, clerkClient } from "@clerk/nextjs/server";

async function getGoogleAccessToken(): Promise<string> {
  const { userId } = await auth();
  if (!userId) throw new Error("Not signed in");
  const client = await clerkClient();
  const tokens = await client.users.getUserOauthAccessToken(userId, "google");
  const token = tokens.data[0]?.token;
  if (!token) throw new Error("No Google account connected — connect Google in account settings.");
  return token;
}

async function classroomFetch(path: string, token: string): Promise<any> {
  const res = await fetch(`https://classroom.googleapis.com/v1/${path}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) throw new Error(`Classroom API error ${res.status}: ${await res.text()}`);
  return res.json();
}

export async function execute(action: string, params: Record<string, unknown>): Promise<unknown> {
  const token = await getGoogleAccessToken();
  switch (action) {
    case "getCourses": {
      const data = await classroomFetch("courses?courseStates=ACTIVE", token);
      return { courses: data.courses ?? [] };
    }
    case "getCoursework": {
      const courseId = params.courseId as string;
      const data = await classroomFetch(`courses/${courseId}/courseWork`, token);
      return { coursework: data.courseWork ?? [] };
    }
    case "getAnnouncements": {
      const courseId = params.courseId as string;
      const data = await classroomFetch(`courses/${courseId}/announcements`, token);
      return { announcements: data.announcements ?? [] };
    }
    case "getSubmissions": {
      const { courseId, courseWorkId } = params as { courseId: string; courseWorkId: string };
      const data = await classroomFetch(`courses/${courseId}/courseWork/${courseWorkId}/studentSubmissions`, token);
      return { submissions: data.studentSubmissions ?? [] };
    }
    default:
      throw new Error(`Google Classroom action "${action}" not implemented.`);
  }
}
