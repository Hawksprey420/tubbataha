# Project Tubbataha — Claude Code Instructions

> Read `AGENTS.md` at the repo root for full project context, architecture, patterns, and current status.

## Quick orientation

- **Monorepo:** `tandikan/` (Django backend :9000) + `mynah/` (Next.js frontend :3000)
- **Auth:** Clerk (shared). JWT verified in Django via JWKS. Frontend uses `@clerk/nextjs`.
- **DB:** SQLite now, Supabase Postgres cutover pending.
- **Env:** Single root `.env` (gitignored). Template: `.env.example`.

## Critical rules

1. **Serializers are inline in `views.py`** — not in separate `serializers.py` files. Follow this convention.
2. **`role` is a runtime attribute** on `request.user` — never persisted. No custom user model.
3. **Two-stage student PK resolution required** — `getCurrentStudentId()` returns `"2024-00001"` (business key), API filters need numeric PK. Always `GET /students/?search={id}` first.
4. **Single root `.env`** — never create per-app `.env` files. Django reads via `load_dotenv(BASE_DIR.parent / '.env')`. Mynah reads via `dotenv-cli`.
5. **Tool signature is sacred** — `execute(action: string, params: Record<string, unknown>): Promise<unknown>`. Never change `tool-router.ts`.
6. **Mock data `src/data/users.ts` is dead code** — scheduled for deletion. Don't reference it.

## Progress trackers

- `implementation_progress.md` — Plan v3 (Parts A-C), **COMPLETE**
- `phase2_progress.md` — Phase 2 hardening, **IN PROGRESS** (Phases 3-5 remain)
- Pending plan: see `AGENTS.md` § "Pending implementation plan"

## Test commands

```bash
cd tandikan && python manage.py test     # 66 tests
cd mynah && npm run build                # Type-check + SSR build
```
