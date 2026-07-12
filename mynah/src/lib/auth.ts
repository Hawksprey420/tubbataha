"use client";

/**
 * Clerk-backed identity for client components. Real Clerk sign-in is wired
 * (see src/proxy.ts, src/app/layout.tsx's ClerkProvider); a signed-in user
 * without `studentId`/`role` set in their Clerk publicMetadata falls back to
 * the demo student, since linking a Clerk account to a Tandikan student
 * record is a manual step not yet automated anywhere in the app.
 *
 * For server-side code (Route Handlers, tool files invoked from
 * /api/orchestrate), use @/lib/auth-server instead — hooks can't run there.
 */

import { useUser } from "@clerk/nextjs";

import type { Role } from "@/lib/rbac";

const DEMO_STUDENT_ID = process.env.NEXT_PUBLIC_DEMO_STUDENT_ID ?? "2024-00001";

export interface CurrentUser {
  studentId: string;
  name: string;
  email: string;
  avatar: string;
  role: Role;
}

export interface CurrentUserState {
  user: CurrentUser | null;
  /** false while Clerk is still resolving the session on first load. */
  isLoaded: boolean;
}

export function useCurrentUser(): CurrentUserState {
  const { isLoaded, isSignedIn, user } = useUser();

  if (!isLoaded) {
    return { user: null, isLoaded: false };
  }
  if (!isSignedIn) {
    return { user: null, isLoaded: true };
  }

  const role = (user.publicMetadata?.role as CurrentUser["role"]) ?? "student";
  const studentId = (user.publicMetadata?.studentId as string) ?? DEMO_STUDENT_ID;
  const name = user.fullName ?? user.username ?? "Student";
  const email = user.primaryEmailAddress?.emailAddress ?? "";
  const avatar = user.imageUrl ?? "";

  return { user: { studentId, name, email, avatar, role }, isLoaded: true };
}

/** Convenience wrapper for the common case of just needing the student ID. */
export function useCurrentStudentId(): { studentId: string | null; isLoaded: boolean } {
  const { user, isLoaded } = useCurrentUser();
  return { studentId: user?.studentId ?? null, isLoaded };
}

export const isAuthConfigured = true;
