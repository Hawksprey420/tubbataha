/**
 * Server-side Clerk identity helpers — for Route Handlers / Server Components
 * only (uses next/headers request context via @clerk/nextjs/server). For
 * client components, use the hooks in @/lib/auth instead.
 */

import { auth, currentUser } from "@clerk/nextjs/server";

import type { CurrentUser } from "@/lib/auth";

const DEMO_STUDENT_ID = process.env.NEXT_PUBLIC_DEMO_STUDENT_ID ?? "2024-00001";

/**
 * Resolves the signed-in user's identity for server-side tool calls. Falls
 * back to the demo student until a signed-up user has `studentId`/`role` set
 * in their Clerk publicMetadata (a manual linking step, done via the Clerk
 * dashboard or a backend admin action — not yet automated).
 */
export async function getCurrentUserServer(): Promise<CurrentUser> {
  const user = await currentUser();
  if (!user) {
    return { studentId: DEMO_STUDENT_ID, name: "Demo Student", email: "", avatar: "", role: "student" };
  }

  const role = (user.publicMetadata?.role as CurrentUser["role"]) ?? "student";
  const studentId = (user.publicMetadata?.studentId as string) ?? DEMO_STUDENT_ID;
  const name = user.fullName ?? user.username ?? "Student";
  const email = user.primaryEmailAddress?.emailAddress ?? "";
  const avatar = user.imageUrl ?? "";

  return { studentId, name, email, avatar, role };
}

export async function getCurrentStudentIdServer(): Promise<string> {
  return (await getCurrentUserServer()).studentId;
}

/** Bearer token to forward to the Tandikan Django API, or null if signed out. */
export async function getTandikanAuthHeader(): Promise<Record<string, string>> {
  const { getToken } = await auth();
  const token = await getToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}
