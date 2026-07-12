# Project Tubbataha — Workspace Rules (Gemini / Antigravity)

> Read `AGENTS.md` at the repo root for full project context, architecture, patterns, and current status.

## Rules

1. Always read `AGENTS.md` at the repo root before making any changes.
2. Follow established patterns documented in `AGENTS.md` § "Critical patterns".
3. Check `phase2_progress.md` for current implementation status before starting work.
4. Serializers are inline in `views.py` — never create separate `serializers.py`.
5. `role` is a runtime attribute on `request.user` — no custom user model, never persisted.
6. Single root `.env` — never create per-app env files.
7. Tool execute() signature is `(action: string, params: Record<string, unknown>) => Promise<unknown>` — never modify `tool-router.ts`.
8. Use two-stage student PK resolution: business key → numeric PK via `/students/?search=`.
9. Use `useTandikan<T>()` hook + `<ApiFallback />` for all data-fetching pages.
10. Run `python manage.py test` (backend) and `npm run build` (frontend) to verify changes.
