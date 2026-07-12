# Project Tubbataha — Agent Handoff Document

> **Read this first.** This file is the single entry point for any AI coding agent working on this repo.
> Last updated: 2026-07-12T23:46+08:00 by Gemini (Antigravity IDE, Claude Opus 4.6 Thinking)

---

## What is this project?

**Project Tubbataha** is an integrated Student Information System (SIS) + Agentic AI platform for Palawan State University. Two apps in one monorepo:

| App | Stack | Port | Directory |
|---|---|---|---|
| **Tandikan** | Django 5 + DRF | `:9000` | `tandikan/` |
| **Mynah** | Next.js 16 + App Router + shadcn/ui | `:3000` | `mynah/` |

**Auth:** Clerk (shared between both apps — JWT from Clerk verified in Django via JWKS).
**Database:** SQLite (dev) → Supabase Postgres (pending cutover).
**Env:** Single root `.env` (gitignored). Both apps read from it.

---

## Key documentation files (read order)

| File | Purpose |
|---|---|
| `plan.md` | Master context document — architecture, all 54 models, API endpoints, RBAC, Phase 1-4 specs |
| `prisms_plan.md` | PRISMS V2.0 module spec — the 10-role vocabulary, 16 modules |
| `implementation_progress.md` | Plan v3 tracker — **COMPLETE**. Parts A (backend 66 tests), B (24-route frontend), C (payment gateways). Details every decision made. |
| `phase2_progress.md` | Phase 2 hardening tracker — **IN PROGRESS**. Phases 1-2 ✅, Phase 3 (Clerk frontend) partially done, Phases 4-5 pending. |
| `implementation_plan.md` | Plan v3 spec (the plan that `implementation_progress.md` tracks) |

### Pending implementation plan (not yet executed)

The next block of work is planned in detail at:
```
C:\Users\Hawksprey\.gemini\antigravity-ide\brain\1c31f12d-96da-4b9b-9a02-29423d5ec2fa\implementation_plan.md
```

This plan covers **4 streams** awaiting user approval:
1. **RBAC 10-role PRISMS migration** — `permissions.py` rewrite, `Employee.ROLE_CHOICES` expansion, frontend type update, route/nav gating, `proxy.ts` middleware
2. **Auth fixes** — wire `signOut()` to nav-user.tsx, replace `AccountSwitcher` with `<UserButton />`, replace mock `data/users.ts` with real Clerk identity
3. **Google Classroom via Clerk OAuth** — `google-classroom-api.ts` using `clerkClient().users.getUserOauthAccessToken()`, tool implementation, live classroom page
4. **Supabase Postgres cutover** — DDL from `sqlmigrate`, RLS policies (4-tier), `DATABASE_URL` pooler, `migrate --fake`, test suite

**Status: AWAITING USER APPROVAL.** Do not execute until the user approves.

---

## Architecture at a glance

```
User (Browser)
    ↓
  Mynah (Next.js :3000)
    ├── ClerkProvider (auth)
    ├── Dashboard pages (9 live-data pages)
    ├── /api/orchestrate (agentic chat endpoint)
    │     ├── Intent Classifier → Tool Router → Response Composer
    │     └── Tools: tandikan, bintanong(stub), google-workspace(stub),
    │               google-classroom(stub→pending), canvas(stub), payments(live)
    └── /api/payments/{paymongo,paypal,status}
           ↓
       Tandikan (Django :9000)
         ├── ClerkJWTAuthentication (JWKS verification)
         ├── 11 apps, ~54 models, full DRF API at /api/v1/
         ├── 5 AI context endpoints (/api/v1/ai/*)
         └── 66 tests (enrollment engine, fees, calendar, CAT ranking)
              ↓
          SQLite (→ Supabase Postgres pending)
```

---

## Critical patterns (MUST follow)

### 1. Two-stage student PK resolution
API endpoints filter by numeric Django PK (`student=123`), but `getCurrentStudentId()` returns the business key string (`"2024-00001"`). Always resolve first:
```typescript
const { data: students } = useTandikan<Paginated<Student>>(`/students/?search=${studentId}`);
const studentPk = students?.results[0]?.id;
// Then use studentPk in subsequent queries
```

### 2. useTandikan + ApiFallback
All data-fetching pages use `useTandikan<T>(endpoint)` → `{data, error, loading, refetch}` with `<ApiFallback error={error} />`. Follow this pattern for new pages.

### 3. Tool execute() signature
```typescript
export async function execute(
  action: string,
  params: Record<string, unknown>,
): Promise<unknown>
```
Tool router dispatches via `TOOL_HANDLERS` record in `tool-router.ts`. Never change the router — only change individual tool files.

### 4. Inline serializers
DRF serializers are defined inside `views.py` files (not separate `serializers.py`). Follow this convention.

### 5. Role is a runtime attribute
`request.user.role` is set by `ClerkJWTAuthentication` at request time — never persisted to `auth_user`. The stock `auth.User` model has no `role` column. `HasRole.has_permission` reads it via `getattr(request.user, 'role', None)`.

### 6. Single root .env
Both apps read from `<repo_root>/.env`. Django: `load_dotenv(BASE_DIR.parent / '.env')`. Mynah: `dotenv -e ../.env -- next ...` via `dotenv-cli`.

### 7. Payment config detection
Check env vars for placeholder strings before calling gateways:
```typescript
// lib/payments/config.ts
export function isPaymongoConfigured(): boolean {
  const key = process.env.PAYMONGO_SECRET_KEY ?? "";
  return key.length > 0 && !key.startsWith("your-") && !key.includes("placeholder");
}
```

---

## Current RBAC state (as of 2026-07-12)

**Backend (`permissions.py`):** 7-role set — `student`, `faculty`, `registrar`, `cashier`, `accounting_staff`, `admin`, `superadmin`.

**Frontend (`auth.ts`):** Same 7-role union type.

**Pending migration to 10-role PRISMS set:**
`student`, `faculty`, `department_chair`, `registrar`, `accounting`, `cashier`, `college_admin`, `campus_admin`, `university_admin`, `system_admin`

See the pending implementation plan for full details.

---

## File map (key files only)

### Backend (tandikan/)
```
config/settings/{base,development,production}.py  — Django settings
apps/core/authentication.py    — ClerkJWTAuthentication (JWKS verify, _link_student)
apps/core/permissions.py       — HasRole + 7 permission classes + composites
apps/core/pagination.py        — StandardResultsSetPagination
apps/{institution,academic,curriculum,people,sections,admission,
      enrollment,accounting,grades,cashier,audit}/
    models.py   — Domain models
    views.py    — ViewSets + inline serializers
    urls.py     — Router registration
apps/enrollment/services/      — Enrollment engine, fee computation, calendar state, add/drop
apps/ai/views.py               — 5 AI context endpoints
config/urls.py                 — Root URL conf → /api/v1/
```

### Frontend (mynah/)
```
src/proxy.ts                           — Clerk middleware (auth.protect)
src/lib/auth.ts                        — useCurrentUser() client hook (7-role type)
src/lib/auth-server.ts                 — getCurrentUserServer() server helper
src/lib/api.ts                         — Typed Tandikan API client
src/lib/rbac.ts                        — (PENDING — does not exist yet)
src/lib/orchestrator/                  — Intent classifier, tool router, response composer, types
src/lib/tools/{tandikan,bintanong,google-workspace,google-classroom,canvas,payments}.ts
src/lib/payments/{config,paymongo,paypal,record}.ts
src/data/users.ts                      — MOCK DATA (to be deleted — replaced by Clerk identity)
src/navigation/sidebar/sidebar-items.ts — Nav config (no role filtering yet)
src/app/(main)/dashboard/              — All dashboard pages
src/app/(main)/dashboard/_components/sidebar/
    app-sidebar.tsx         — Sidebar shell (imports mock rootUser)
    nav-user.tsx            — Footer user dropdown (dead logout button)
    account-switcher.tsx    — Header avatar dropdown (mock multi-account)
src/app/(main)/unauthorized/page.tsx   — Pre-built 403 page (unreferenced)
src/app/api/orchestrate/route.ts       — Chat orchestration endpoint
src/app/api/payments/                  — PayMongo + PayPal + status routes
```

---

## Known gaps / things that are broken

1. **No logout.** `nav-user.tsx` and `account-switcher.tsx` both have a `<LogOut />` menu item with **no onClick handler**.
2. **Mock identity.** `app-sidebar.tsx` imports `rootUser` from `data/users.ts` (hardcoded "Maria Santos") instead of real Clerk user.
3. **No role-based nav filtering.** All sidebar items show to every user regardless of role.
4. **No route protection by role.** `proxy.ts` only checks "is signed in", never checks role.
5. **Google Classroom is a stub.** `lib/tools/google-classroom.ts` returns `{status: 'stub'}`.
6. **Database is SQLite.** `DATABASE_URL` is blank in `.env`. Supabase project exists but has no tables.
7. **`/unauthorized` page exists but is never linked to** from any gating logic.
8. **Dead nav items.** "Authentication" sub-nav links to `/sign-in`/`/sign-up` in new tabs — wrong UX when already signed in.

---

## How to run locally

```bash
# Terminal 1 — Backend
cd tandikan
python manage.py runserver 0.0.0.0:9000

# Terminal 2 — Frontend
cd mynah
npm run dev

# Tests
cd tandikan && python manage.py test        # 66 tests
cd mynah && npm run build                    # Type-check + build
```

---

## Session history (for context recovery)

| Date | Agent | What was done |
|---|---|---|
| 2026-07-11 | Claude (via Cursor) | Plan v3: Parts A-C complete. Backend gap-fill (66 tests), Mynah frontend rebuild (24 routes), payment gateways (PayMongo QRPH + PayPal sandbox). See `implementation_progress.md`. |
| 2026-07-12 AM | Windsurf (Cascade) | Phase 2 hardening: env consolidation (root `.env`), backend Clerk JWKS verification, identified Clerk auth gaps. See `phase2_progress.md` Phases 1-2. |
| 2026-07-12 PM | Windsurf (Cascade) | Phase 3 partial: Clerk frontend wiring (`ClerkProvider`, sign-in/sign-up, `proxy.ts` middleware, Bearer token injection). Attempted but blocked on Google Classroom + logout. |
| 2026-07-12 late PM | Gemini (Antigravity, Claude Opus 4.6) | **This session.** Deep research on all 4 remaining work streams. Produced comprehensive implementation plan for RBAC 10-role migration, auth fixes, Google Classroom via Clerk OAuth, Supabase cutover. Plan awaiting user approval. |
