/**
 * PRISMS 10-role RBAC vocabulary (prisms_plan.md Module 01) and route-gating
 * config, shared by proxy.ts middleware, sidebar-items.ts, and the auth hooks
 * in @/lib/auth and @/lib/auth-server.
 */

export type Role =
  | "student"
  | "faculty"
  | "department_chair"
  | "registrar"
  | "cashier"
  | "accounting"
  | "college_admin"
  | "campus_admin"
  | "university_admin"
  | "system_admin";

export const ADMIN_ROLES: Role[] = ["college_admin", "campus_admin", "university_admin", "system_admin"];

/**
 * Route prefixes mapped to the roles allowed to access them. Missing prefixes
 * default to "any" (any authenticated role). Checked via startsWith, so more
 * specific prefixes should be listed if a subpath needs a narrower rule.
 */
export const ROUTE_ROLES: Record<string, Role[] | "any"> = {
  "/dashboard/admin": ADMIN_ROLES,
};

export function hasRouteAccess(role: Role | undefined, pathname: string): boolean {
  const match = Object.keys(ROUTE_ROLES)
    .filter((prefix) => pathname.startsWith(prefix))
    .sort((a, b) => b.length - a.length)[0];

  if (!match) return true;

  const allowed = ROUTE_ROLES[match];
  if (allowed === "any") return true;
  if (!role) return false;
  return allowed.includes(role);
}
