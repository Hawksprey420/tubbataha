# Project Tubbataha — Implementation Plan (Revised)

Transform the existing Django/SQLite prototype into a production-grade, API-driven SIS ecosystem with PRISMS-derived domain models, enrollment workflow engine, and the Mynah agentic orchestration layer.

## User Review Required

> [!IMPORTANT]
> This is a **massive** project spanning 3 phases. The plan below is scoped for an initial end-to-end skeleton that can be iteratively enhanced. We will build everything locally — no Supabase/Clerk/payment integration until you provide API keys.

> [!WARNING]
> **The existing prototype** in `src/tandikan/Tandikan-PythonAnywhere/` uses a monolithic Django views + templates architecture with SQLite. The modernization creates a **new Django project** alongside it (preserving the old code as reference). The old `tandikan_website` app's models are significantly simpler than PRISMS — the new models are a **complete rewrite**, not a migration.

> [!CAUTION]
> **External integrations** (Clerk, Google SSO, PayMongo, PayPal, Canvas, Google Classroom, Hermes LLM) require API keys/credentials. Phase 4 will include **stub/mock implementations** with clear TODO markers for wiring in real credentials. If you have any keys ready, share them so I can wire them in immediately.

## Open Questions

> [!IMPORTANT]
> **Q1: Project structure.** The plan creates a new `tandikan/` Django project and `mynah/` Next.js project at the repo root level (not inside `src/`). The old code under `src/tandikan/Tandikan-PythonAnywhere/` is preserved untouched as reference. Is this acceptable, or should they go inside `src/`?

> [!IMPORTANT]
> **Q2: Database for development.** The plan uses **SQLite for local development** (with `dj-database-url` configured so switching to PostgreSQL/Supabase is a one-line env var change). Should I set up PostgreSQL locally instead?

> [!IMPORTANT]
> **Q3: Hermes / LLM provider.** The plan.md specifies Hermes as the LLM runtime for Mynah's Intent Classifier. Do you have a Hermes endpoint or API key? If not, the Intent Classifier will use **rule-based matching** as an initial implementation, with a clear integration point for LLM-based classification when Hermes is available.

> [!IMPORTANT]
> **Q4: Phase prioritization.** Given the scale, I recommend building in this order: Phase 1 → Phase 2 → Phase 4. Should I execute all three in sequence, or do you want to review after each phase?

---

## Architecture Overview

```mermaid
graph TD
    User["User (Student / Faculty / Admin)"]
    Mynah["Mynah<br/>(Agentic Orchestration Layer)"]
    IC["Intent Classifier"]
    TR["Tool Router"]
    RC["Response Composer"]
    
    TA["Tool A: Tandikan API"]
    TB["Tool B: Bintanong (503 Stub)"]
    TC["Tool C: Google Workspace"]
    TD["Tool D: Google Classroom"]
    TE["Tool E: Canvas LMS"]
    TF["Tool F: PayMongo / PayPal"]
    
    Tandikan["Tandikan<br/>(Django REST API)"]
    DB["PostgreSQL<br/>(SQLite for dev)"]
    
    UI["Mynah Frontend<br/>(Next.js Pages)"]
    
    User --> UI
    UI --> Mynah
    Mynah --> IC --> TR
    TR --> TA & TB & TC & TD & TE & TF
    TR --> RC --> UI
    TA --> Tandikan --> DB
```

**Key architectural principle:** Mynah is a **pure orchestrator**. It does NOT store institutional knowledge. It routes user intent to Tandikan (structured SIS data), Bintanong (knowledge retrieval, stubbed), and external services (Google, Canvas, payments).

---

## Proposed Changes

---

### Phase 1 — Tandikan Modernization (Django Backend)

Complete rewrite of the Django backend with PRISMS-derived domain models, DRF API, RBAC, and audit logging.

#### [NEW] `tandikan/` — New Django Project Root

```
tandikan/
├── manage.py
├── requirements.txt
├── .env.example
├── config/                      # Django project config
│   ├── __init__.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py             # Shared settings (DRF, installed apps, middleware)
│   │   ├── development.py      # SQLite, DEBUG=True
│   │   └── production.py       # PostgreSQL via dj-database-url, Supabase
│   ├── urls.py                 # Root URL conf → /api/v1/
│   └── wsgi.py
├── apps/
│   ├── institution/            # Layer 0 — Institution & Configuration
│   │   ├── models.py           # AcademicInstitution, AcademicYearTerm, EnrollmentPeriod,
│   │   │                       # AddDropChangePeriod, GradeEncodingPeriod,
│   │   │                       # ScholarshipProvider, RegistrationConfig
│   │   ├── admin.py
│   │   ├── serializers.py
│   │   ├── views.py            # ViewSets for setup endpoints
│   │   └── urls.py
│   │
│   ├── academic/               # Layer 1 — Academic Structure
│   │   ├── models.py           # College, AcademicProgram, MajorDisciplineGroup,
│   │   │                       # MajorDiscipline
│   │   ├── admin.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── curriculum/             # Layer 2 — Curriculum
│   │   ├── models.py           # Subject, SubjectPrerequisite, ProgramCurriculum,
│   │   │                       # CourseOutlineEntry
│   │   ├── admin.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── people/                 # Layer 3 — People
│   │   ├── models.py           # Employee, Faculty, Student, StudentProfile
│   │   ├── admin.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── sections/               # Layer 4 — Sections & Scheduling
│   │   ├── models.py           # ClassSection, Room
│   │   ├── admin.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── admission/              # Layer 5 — Admission
│   │   ├── models.py           # Applicant, CETResult, AdmissionRequirement,
│   │   │                       # InterviewAssessment
│   │   ├── admin.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── enrollment/             # Layer 6 — Enrollment + Phase 2 Engine
│   │   ├── models.py           # EnrollmentRecord, StudentLoad,
│   │   │                       # AddDropChangeLog, CertificateOfRegistration
│   │   ├── admin.py
│   │   ├── serializers.py
│   │   ├── views.py            # Enrollment ViewSet + enroll/add-drop-change actions
│   │   ├── urls.py
│   │   └── services/           # Phase 2 business logic
│   │       ├── __init__.py
│   │       ├── enrollment_engine.py  # 8-rule ordered validation
│   │       ├── fee_computation.py    # Per-unit + flat-rate modes
│   │       ├── calendar_state.py     # Academic calendar state machine
│   │       └── add_drop_change.py    # Add/Drop/Change transaction logic
│   │
│   ├── accounting/             # Layer 7 — Accounting & Payments
│   │   ├── models.py           # AccountGroup, AccountClassification, AccountCategory,
│   │   │                       # ChartOfAccount, FeeTemplate, FeeTemplateEntry,
│   │   │                       # SubjectSpecialFee, Assessment, AssessmentLineItem,
│   │   │                       # PromissoryNote, DebitCreditMemo, StudentLedger,
│   │   │                       # StudentClearance, ExaminationPermit, ScholarGrant
│   │   ├── admin.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── grades/                 # Layer 8 — Grades
│   │   ├── models.py           # GradeFormat, GradePoint, GradeSheet,
│   │   │                       # GradeEntry, GradeCorrection
│   │   ├── admin.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── cashier/                # Layer 9 — Cashier
│   │   ├── models.py           # CashierSession, Payment, OfficialReceipt,
│   │   │                       # CashCountSheet
│   │   ├── admin.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── audit/                  # Layer 10 — Audit
│   │   ├── models.py           # AuditLog
│   │   ├── admin.py
│   │   ├── middleware.py       # Auto-capture IP + user on mutations
│   │   └── signals.py          # Post-save/delete audit signals
│   │
│   ├── ai/                     # AI Context Endpoints (structured JSON)
│   │   ├── views.py            # 5 read-only endpoints for Mynah
│   │   └── urls.py
│   │
│   ├── bintanong_stub/         # Bintanong 503 Stub
│   │   ├── views.py            # Returns 503 SERVICE_UNAVAILABLE
│   │   └── urls.py
│   │
│   └── core/                   # Shared utilities
│       ├── __init__.py
│       ├── permissions.py      # RBAC: 7 permission classes
│       ├── authentication.py   # ClerkJWTAuthentication stub (dev: session auth)
│       └── pagination.py       # StandardResultsSetPagination
```

**Models**: All 11 layers from plan.md (Layers 0–10), totaling ~45 models with exact field specs from the PRISMS reverse-engineering.

**API Endpoints** (Section 1.3 of plan.md):

| Group | Endpoints |
|---|---|
| Institution & Config | `GET/PUT /setup/institution/`, `GET/POST /setup/academic-year-terms/`, etc. |
| Academic Structure | `GET/POST /colleges/`, `GET/POST /academic-programs/`, `GET/POST /major-disciplines/` |
| Curriculum | `GET/POST /subjects/`, `GET/POST /curricula/`, `GET/POST /curricula/{id}/course-outline/` |
| Admissions | `GET/POST /admissions/applicants/`, `POST .../admit/`, `POST .../deny/`, etc. |
| Students | `GET/POST /students/`, `GET/PUT /students/{id}/`, `GET/PUT /students/{id}/profile/` |
| Sections | `GET/POST /sections/`, schedule + class-list sub-resources |
| Enrollment | `GET/POST /enrollment/`, `POST /enrollment/enroll/`, `POST /enrollment/add-drop-change/` |
| Accounting | Chart of accounts, fee templates, assessments, ledger, clearance, exam permit |
| Cashier | `POST /cashier/payments/`, receipt retrieval |
| Grades | Grade sheets, encoding, corrections |
| AI Context | 5 structured JSON endpoints under `/ai/` |
| Bintanong Stub | `POST /bintanong/query/` → 503 |

**RBAC** (Section 1.4 of plan.md):

| Role | Scope |
|---|---|
| `student` | Own enrollment, grades, ledger, COR, clearance |
| `faculty` | Own sections, grade encoding for own sections |
| `registrar` | All student records, curriculum, grade corrections |
| `cashier` | Payment processing, OR generation, cash count, clearance |
| `accounting_staff` | Assessments, ledger, fee templates, chart of accounts |
| `admin` | Full access except system configuration |
| `superadmin` | Full access including system config |

---

### Phase 2 — Enrollment Workflow Engine

All business logic is embedded inside `tandikan/apps/enrollment/services/` and `tandikan/apps/admission/services/`.

#### [NEW] `tandikan/apps/enrollment/services/enrollment_engine.py`

The **8-rule validation engine** executed in strict order (Section 2.2):

| # | Rule | Source |
|---|---|---|
| 1 | Enrollment period check | `EnrollmentPeriod.start_date/end_date/late_enrollment_date` |
| 2 | Balance check | `RegistrationConfig.allow_balance_to_register` → `StudentLedger.balance` |
| 3 | Clearance check | `StudentClearance.is_cleared` for previous term |
| 4 | Prerequisite check | `SubjectPrerequisite` → `GradeEntry` with passing grade |
| 5 | Schedule conflict check | `ClassSection.schedule_day/time_start/time_end` overlap detection |
| 6 | Class size check | `ClassSection.current_enrollment_count` < `Subject.max_class_size` |
| 7 | Unit load check | `sum(units)` ≤ `AcademicProgram.normal_load_per_term` |
| 8 | Reservation fee check | `RegistrationConfig.charge_reservation_fee` → `Payment` exists |

#### [NEW] `tandikan/apps/enrollment/services/fee_computation.py`

Two fee computation modes (Section 2.3):

- **Mode A (Per-Unit)**: `tuition + lab + misc + reservation + late + special - scholarship`
- **Mode B (Flat Rate)**: `flat_rate + misc + reservation + late - scholarship`

#### [NEW] `tandikan/apps/enrollment/services/calendar_state.py`

Academic calendar state machine (Section 2.4):

```
INACTIVE → ENROLLMENT_OPEN → ADD_CHANGE_OPEN → DROP_OPEN → GRADE_ENCODING_OPEN → CLOSED
```

Each state gates which operations are permitted. The state is computed from the current date against period dates in `EnrollmentPeriod`, `AddDropChangePeriod`, and `GradeEncodingPeriod`.

#### [NEW] `tandikan/apps/enrollment/services/add_drop_change.py`

Add/Drop/Change rules (Section 2.5) with revision fee assessment per transaction.

#### [NEW] `tandikan/apps/admission/services/cat_ranking.py`

CAT ranking formula (Section 2.6): `CAT = (Average_Exam × N%) + (GWA × N%)`

#### [NEW] `tandikan/apps/enrollment/tests/`

Full test coverage for all 8 rules, both fee modes, state machine transitions, and add/drop/change scenarios.

---

### Phase 4 — Mynah (Agentic Orchestration Layer)

> [!IMPORTANT]
> **Mynah is NOT just a frontend.** It is the agentic orchestration layer that sits between the user and all backend services. It has three server-side components (Intent Classifier, Tool Router, Response Composer) implemented as Next.js API routes, plus the frontend UI pages.

#### [NEW] `mynah/` — Next.js Project

```
mynah/
├── package.json
├── next.config.ts
├── tailwind.config.ts
├── tsconfig.json
├── .env.example
│
├── src/
│   ├── app/
│   │   ├── layout.tsx                # Root layout, Clerk provider stub, nav
│   │   ├── page.tsx                  # Landing → redirect to dashboard
│   │   │
│   │   ├── api/                      # ── ORCHESTRATION LAYER (Server-Side) ──
│   │   │   ├── orchestrate/
│   │   │   │   └── route.ts          # Main orchestration endpoint
│   │   │   │                         # Receives user intent → classifies →
│   │   │   │                         # routes to tool → composes response
│   │   │   ├── tools/
│   │   │   │   ├── tandikan/
│   │   │   │   │   └── route.ts      # Tool A: Proxy to Tandikan Django API
│   │   │   │   ├── bintanong/
│   │   │   │   │   └── route.ts      # Tool B: 503 stub
│   │   │   │   ├── google-workspace/
│   │   │   │   │   └── route.ts      # Tool C: Google Calendar/Drive/Meet stub
│   │   │   │   ├── google-classroom/
│   │   │   │   │   └── route.ts      # Tool D: Classroom API stub
│   │   │   │   ├── canvas/
│   │   │   │   │   └── route.ts      # Tool E: Canvas LMS stub
│   │   │   │   └── payments/
│   │   │   │       └── route.ts      # Tool F: PayMongo/PayPal stub
│   │   │   └── auth/
│   │   │       └── route.ts          # Clerk auth callback stub
│   │   │
│   │   ├── dashboard/page.tsx        # ── FRONTEND PAGES ──
│   │   ├── enroll/page.tsx           # Enrollment proper + real-time validation
│   │   ├── curriculum/page.tsx       # Curriculum progress tracker
│   │   ├── grades/page.tsx           # Grade viewer per term
│   │   ├── payments/page.tsx         # Assessment + PayMongo QR / PayPal
│   │   ├── classroom/page.tsx        # Google Classroom feed
│   │   ├── canvas/page.tsx           # Canvas LMS feed
│   │   ├── chat/page.tsx             # Mynah conversational interface
│   │   └── admin/                    # Admin panel pages
│   │       └── page.tsx
│   │
│   ├── lib/
│   │   ├── orchestrator/             # ── CORE ORCHESTRATION LOGIC ──
│   │   │   ├── intent-classifier.ts  # Rule-based + LLM (Hermes) intent classification
│   │   │   │                         # Maps user queries to tool invocations
│   │   │   │                         # e.g. "Can I enroll?" → getTandikanEnrollmentEligibility
│   │   │   ├── tool-router.ts        # Dispatches classified intent to correct tool
│   │   │   │                         # Manages tool registry, handles errors/fallbacks
│   │   │   ├── response-composer.ts  # Transforms raw JSON tool responses into
│   │   │   │                         # human-readable, context-aware responses
│   │   │   └── types.ts              # Intent, ToolResult, ComposedResponse types
│   │   │
│   │   ├── tools/                    # ── TOOL DEFINITIONS ──
│   │   │   ├── registry.ts           # Central tool registry (all 6 tools)
│   │   │   ├── tandikan.ts           # Tool A: Tandikan API client
│   │   │   │                         #   getTandikanEnrollmentPeriod()
│   │   │   │                         #   getTandikanStudentLoad(studentId)
│   │   │   │                         #   getTandikanEnrollmentEligibility(studentId)
│   │   │   │                         #   getTandikanCurriculumStatus(studentId)
│   │   │   │                         #   getTandikanAssessment(studentId, ayTermId)
│   │   │   │                         #   getTandikanCOR(enrollmentId)
│   │   │   ├── bintanong.ts          # Tool B: 503 stub + fallback message
│   │   │   ├── google-workspace.ts   # Tool C: Calendar, Drive, Meet stubs
│   │   │   ├── google-classroom.ts   # Tool D: Courses, coursework stubs
│   │   │   ├── canvas.ts             # Tool E: Courses, assignments stubs
│   │   │   ├── payments.ts           # Tool F: PayMongo QRPH + PayPal stubs
│   │   │   └── mcp-registry.ts       # MCP slot (empty, documented)
│   │   │
│   │   ├── api.ts                    # Low-level HTTP client for Tandikan
│   │   └── auth.ts                   # Clerk auth helpers (stub for dev)
│   │
│   ├── components/
│   │   ├── ui/                       # shadcn/ui components
│   │   ├── layout/                   # AppShell, Sidebar, Header, Nav
│   │   └── features/                 # ChatInterface, EnrollmentForm, etc.
│   │
│   └── types/                        # Global TypeScript types
│       ├── tandikan.ts               # API response types matching DRF serializers
│       └── orchestrator.ts           # Orchestrator types
```

**Orchestration flow** (matching Section 4.1 of plan.md):

```
1. User types "Can I enroll?" in /chat
2. POST /api/orchestrate { message: "Can I enroll?", userId: "..." }
3. IntentClassifier.classify(message)
   → { tool: "tandikan", action: "enrollment-eligibility", params: { studentId } }
4. ToolRouter.dispatch(classifiedIntent)
   → calls getTandikanEnrollmentEligibility(studentId)
   → GET http://localhost:8000/api/v1/ai/enrollment-eligibility/{studentId}/
   → { is_eligible: true, blocking_reasons: [], warnings: ["Late enrollment fee applies"] }
5. ResponseComposer.compose(toolResult)
   → "You are eligible to enroll! Note: Late enrollment fee will apply since..."
6. Response returned to /chat UI
```

**All 10 example workflows** from Section 4.3 are mapped to tool invocations:

| Query | Intent → Tool | Action |
|---|---|---|
| "When is enrollment?" | `tandikan` | `getTandikanEnrollmentPeriod()` |
| "Can I enroll?" | `tandikan` | `getTandikanEnrollmentEligibility()` |
| "What subjects am I enrolled in?" | `tandikan` | `getTandikanStudentLoad()` |
| "What's my balance?" | `tandikan` | `getTandikanAssessment()` |
| "Pay my tuition" | `payments` | `initiatePayMongoPayment()` |
| "What are my Classroom assignments?" | `google-classroom` | `getClassroomCourseWork()` |
| "What's on Canvas?" | `canvas` | `getCanvasAssignments()` |
| "Schedule a Meet" | `google-workspace` | `createGoogleMeet()` |
| "What's my curriculum progress?" | `tandikan` | `getTandikanCurriculumStatus()` |
| "What are the enrollment policies?" | `bintanong` | `queryBintanong()` → 503 fallback |

**Authentication** (Section 4.4):
- Clerk middleware stub with mock session auth for development
- JWT metadata mapping: `{ role: "student" | "faculty" | "registrar" | ... }`
- OAuth 2.0 scope stubs for Google Workspace, Google Classroom, Canvas

**Frontend Design**:
- Premium dark-mode UI with glassmorphism effects
- shadcn/ui component library
- Smooth micro-animations and transitions
- Responsive layout with sidebar navigation

---

## Verification Plan

### Automated Tests

```bash
# Phase 1 — Django model + API tests
cd tandikan
python manage.py test

# Phase 2 — Enrollment engine + fee computation tests
python manage.py test apps.enrollment.tests

# Phase 4 — Frontend build verification
cd mynah
npm run build
```

### Manual Verification

1. **Django Admin**: All ~45 models visible and manageable at `/admin/`
2. **DRF Browsable API**: Navigate all endpoints at `http://localhost:8000/api/v1/`
3. **Mynah Frontend**: All 9 pages render at `http://localhost:3000/`
4. **Orchestration E2E**: Type "Can I enroll?" in `/chat` → Mynah classifies intent → calls Tandikan → returns human-readable response
5. **Bintanong Stub**: "What are enrollment policies?" → clean 503 fallback message
6. **Enrollment Engine**: Create student → attempt enrollment → all 8 rules validated in order
