/**
 * Tool A: Tandikan API Client
 * Calls the Tandikan Django REST API for SIS data.
 */

import { getCurrentStudentIdServer, getTandikanAuthHeader } from '@/lib/auth-server';

const API_URL = process.env.NEXT_PUBLIC_TANDIKAN_API_URL || 'http://localhost:8000/api/v1';

async function fetchTandikan(path: string): Promise<unknown> {
  const url = `${API_URL}${path}`;
  const authHeader = await getTandikanAuthHeader();
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...authHeader },
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Tandikan API error (${res.status}): ${text}`);
  }
  return res.json();
}

async function resolveStudentId(params: Record<string, unknown>): Promise<string> {
  return (params.studentId as string) || (await getCurrentStudentIdServer());
}

export async function execute(
  action: string,
  params: Record<string, unknown>,
): Promise<unknown> {
  switch (action) {
    case 'getEnrollmentPeriod':
      return fetchTandikan('/ai/enrollment-period/active/');

    case 'getEnrollmentEligibility': {
      const studentId = await resolveStudentId(params);
      return fetchTandikan(`/ai/enrollment-eligibility/${studentId}/`);
    }

    case 'getStudentLoad': {
      const studentId = await resolveStudentId(params);
      // Get enrollment records for current term
      const enrollments = await fetchTandikan(`/enrollment/?student__student_id=${studentId}&status=ENROLLED`);
      return enrollments;
    }

    case 'getCurriculumStatus': {
      const studentId = await resolveStudentId(params);
      return fetchTandikan(`/ai/curriculum-status/${studentId}/`);
    }

    case 'getStudentBalance': {
      const studentId = await resolveStudentId(params);
      return fetchTandikan(`/ai/student-balance/${studentId}/`);
    }

    case 'getCOR': {
      const enrollmentId = params.enrollmentId;
      return fetchTandikan(`/enrollment/${enrollmentId}/cor/`);
    }

    default:
      throw new Error(`Unknown Tandikan action: ${action}`);
  }
}
