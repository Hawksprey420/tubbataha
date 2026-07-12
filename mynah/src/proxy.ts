import { NextResponse } from "next/server";

import { clerkMiddleware, createRouteMatcher } from "@clerk/nextjs/server";

import type { Role } from "@/lib/rbac";
import { hasRouteAccess } from "@/lib/rbac";

const isPublicRoute = createRouteMatcher(["/sign-in(.*)", "/sign-up(.*)", "/unauthorized"]);

export default clerkMiddleware(async (auth, request) => {
  if (isPublicRoute(request)) {
    return;
  }

  const { sessionClaims } = await auth.protect();
  const role = sessionClaims?.role as Role | undefined;

  if (!hasRouteAccess(role, request.nextUrl.pathname)) {
    return NextResponse.redirect(new URL("/unauthorized", request.url));
  }
});

export const config = {
  matcher: [
    "/((?!_next|[^?]*\\.(?:html?|css|js(?!on)|jpe?g|webp|png|gif|svg|ttf|woff2?|ico|csv|docx?|xlsx?|zip|webmanifest)).*)",
    "/(api|trpc)(.*)",
  ],
};
