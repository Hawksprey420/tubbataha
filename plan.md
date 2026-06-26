# Project Tubbataha
## Integrated Academic Information System and Agentic Intelligence Platform
### Palawan State University | Master Context Document

---

## How to Use This Document

This is the single-file context drop for Project Tubbataha. Drop this file at the start of any AI session and it will have complete understanding of:
- What the project is and why it exists
- The architecture and all three subsystems
- The full PRISMS-derived domain model and implementation spec
- All external integrations
- The active development plan (Phases 1, 2, 4)
- Where Bintanong fits and how to wire it in when ready

> **Active scope:** Phases 1, 2, and 4 are under active development.
> Phase 3 (Bintanong) is an independent thesis project (SY 2026–2027) being developed in parallel and will be wired into the platform after completion.

---

## Vision

Project Tubbataha is a long-term research and development initiative at **Palawan State University (PalawanSU)** that explores the future of academic information systems. The project demonstrates how a modern Student Information System (SIS), Agentic AI, and Learning Management Systems (LMS) can be integrated into a unified platform serving students, faculty, academic departments, and university administrators.

Rather than replacing existing university processes, Project Tubbataha prototypes a **secure, explainable, and institution-centric ecosystem** capable of supporting enrollment, academic records, curriculum management, knowledge retrieval, and intelligent assistance.

---

## Core Subsystems

| Subsystem | Domain | Status |
|---|---|---|
| **Tandikan** | Student Information System (SIS) | Django prototype → active modernization |
| **Bintanong** | Neuro-Symbolic RAG Academic Intelligence | Independent thesis, SY 2026–2027 |
| **Mynah** | Agentic Orchestration Layer | Planned, Phase 4 |

---

## System Architecture

```
User (Student / Faculty / Admin)
           ↓
         Mynah
    (Next.js Frontend + Agentic Layer)
           ↓
    ┌──────────────┐       ┌─────────────────┐
    │   Tandikan   │       │   Bintanong      │
    │  Django API  │       │  (stub → Phase 3)│
    └──────┬───────┘       └─────────────────┘
           ↓
      PostgreSQL
      (via Supabase)
```

**External services:**
- Clerk · Google SSO · OAuth 2.0
- Google Workspace · Google Classroom · Canvas LMS
- PayMongo QRPH · PayPal Sandbox
- Future MCP Servers

---

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python · Django · Django REST Framework |
| Database | PostgreSQL via Supabase |
| Frontend | Next.js · TypeScript · Tailwind CSS · ShadCN/UI |
| Auth | Clerk · OAuth 2.0 · Google SSO |
| Payments | PayMongo QRPH Sandbox · PayPal Sandbox |
| LMS Integrations | Google Classroom API · Canvas LMS REST API |
| Workspace | Google Workspace (Drive, Calendar, Meet) |
| AI Infrastructure | Hermes · MCP · RAG · Future Neuro-Symbolic Components |
| Deployment | Vercel (frontend) · Supabase (DB + storage) · GitHub Actions (CI/CD) |

---

## Subsystem 1: Tandikan (SIS)

### Responsibilities
- Student records management
- Curriculum and prospectus management
- Subject offerings and scheduling
- Enrollment workflows
- Assessment and fee computation
- Payment tracking
- Faculty grade encoding
- Academic records and reporting

### Origin
Tandikan originated as an Information Management final project and currently exists as a Django/SQLite implementation. It is being upgraded to support API-driven architecture, PostgreSQL, and future AI integration.

---

## Subsystem 2: Bintanong (Neuro-Symbolic Academic Intelligence)

### Responsibilities
- Academic policy retrieval
- Curriculum retrieval
- Student handbook retrieval
- University document search
- Enrollment eligibility explanation
- Explainable decision support
- Neuro-symbolic reasoning (FOL + RAG)

### Design Principle
Bintanong is intentionally developed as an **independent system** to allow experimentation without affecting Tandikan's operational stability. It does not have write access to any university database.

### Integration Point (stub — activated post-Phase 3)
```
POST /api/v1/bintanong/query/   ← 503 until Bintanong is connected
```

---

## Subsystem 3: Mynah (Agentic Orchestration)

### Responsibilities
- User interaction (natural language + UI)
- Tool routing and retrieval coordination
- Workflow orchestration
- Future MCP integration
- Agentic task execution

### Design Principle
Mynah does **not** store institutional knowledge. It is a pure orchestrator that routes user intent to Tandikan (structured data), Bintanong (knowledge retrieval), and external services.

---

## Key Research Questions

1. How can a modern SIS be designed around institutional workflows rather than legacy software limitations?
2. How can neuro-symbolic retrieval improve student and faculty access to academic policies, curricula, and university knowledge?
3. How can agentic systems safely interact with academic information systems while preserving security, explainability, and institutional control?
4. How can Google Workspace, LMS platforms, and SIS platforms be integrated into a student-centric academic ecosystem?

---

## Current Challenges

### Data Challenges
- Limited access to structured PalawanSU institutional datasets
- No machine-readable academic knowledge base currently exists
- PRISMS data structures must be reverse-engineered from user manuals (no direct DB access)

### Technical Challenges
- Tandikan's existing Django implementation requires full data model refactoring
- SQLite → PostgreSQL migration with schema redesign
- API design must support both standard and agentic query patterns

### Domain Challenges
- PRISMS workflow interpretation gaps from documentation-only reverse engineering
- Fee computation varies per college, year level, and enrollment period
- Academic calendar rules require precise temporal logic

---

## Development Plan

### Active Phases

| Phase | Name | Status |
|---|---|---|
| Phase 1 | Tandikan Modernization | Active |
| Phase 2 | Enrollment Process Modeling | Active |
| Phase 3 | Bintanong Development | Independent thesis (parallel) |
| Phase 4 | Mynah Integration | Planned |

---

## Phase 1 — Tandikan Modernization

### Goal
Transform the existing Django/SQLite prototype into a production-grade, API-driven SIS that accurately models PalawanSU's institutional workflows as derived from PRISMS V2.0 reverse engineering.

---

### 1.1 Database Migration: SQLite → PostgreSQL

**Tasks:**
- Configure Supabase project with PostgreSQL instance
- Update `settings.py` to use `dj-database-url` with Supabase connection string
- Run `python manage.py migrate` against PostgreSQL
- Validate data integrity post-migration with automated test fixtures
- Set up `pgbouncer` connection pooling for production load
- Configure Supabase Row Level Security (RLS) policies aligned to RBAC roles

**Environment variables required:**
```
DATABASE_URL=postgresql://...supabase...
SUPABASE_URL=...
SUPABASE_ANON_KEY=...
SUPABASE_SERVICE_ROLE_KEY=...
```

---

### 1.2 Data Model Refactor (PRISMS-derived)

All models below are derived from PRISMS V2.0 reverse engineering. Build in layer order — each depends on the one above.

#### Layer 0 — Institution & Configuration

```python
# models/institution.py
AcademicInstitution       # campus info, logo, head of institution, classification
AcademicYearTerm          # academic year, term, expiration period of registration
EnrollmentPeriod          # start_date, end_date, late_enrollment_date
AddDropChangePeriod       # add_change_start, add_change_end, drop_start, drop_end
GradeEncodingPeriod       # encoding_start, encoding_end
ScholarshipProvider       # code, name, short_name, acronym, group
RegistrationConfig        # allow_balance_to_register, charge_reservation_fee,
                          # charge_late_enrollment_fee, charge_lab_fee_on_lab_units
```

#### Layer 1 — Academic Structure

```python
# models/academic.py
College                   # college_code, college_name, college_dean, campus
AcademicProgram           # program_code, program_name, short_name, term_type,
                          # no_of_years, max_residency, total_academic_subjects,
                          # total_academic_credit, normal_load_per_term,
                          # total_ge_units, total_major_units, total_elective_units,
                          # total_lecture_units, total_non_lecture_units,
                          # classification, thesis_option, board_exam, ladder,
                          # parent_program, date_recognized, date_revised
MajorDisciplineGroup      # group_code, group_description
MajorDiscipline           # major_code, major_discipline, major_group (FK)
```

#### Layer 2 — Curriculum

```python
# models/curriculum.py
Subject                   # subject_code, subject_title, subject_description,
                          # academic_units, credited_units,
                          # lecture_hours, lab_units, lab_hours,
                          # is_ge, is_major, is_elective,
                          # include_in_gwa, subject_area, subject_mode, subject_level,
                          # min_class_size, max_class_size
SubjectPrerequisite       # subject (FK), prerequisite (FK)
ProgramCurriculum         # curriculum_code, description, notes,
                          # academic_program (FK), major_discipline (FK)
CourseOutlineEntry        # curriculum (FK), subject (FK), year_level, term
```

#### Layer 3 — People

```python
# models/people.py
Employee                  # employee_id, first_name, last_name, role, signature_image
Faculty                   # employee (OneToOne), department, specialization
Student                   # student_id, first_name, last_name, middle_name,
                          # gender, date_of_birth, campus, academic_program (FK),
                          # major_discipline (FK), year_level, curriculum (FK),
                          # table_of_fees_template (FK), scholarship (FK),
                          # student_type (FRESHMEN|TRANSFEREE|CROSS_ENROLLEE|RETURNEE),
                          # status (ACTIVE|INACTIVE|GRADUATING|GRADUATED)
StudentProfile            # student (OneToOne), family_background,
                          # educational_background, medical_records, counseling_records
```

#### Layer 4 — Sections & Scheduling

```python
# models/sections.py
ClassSection              # section_code, subject (FK), academic_year_term (FK),
                          # section_type (BLOCK|FREE), faculty (FK), room,
                          # schedule_day, schedule_time_start, schedule_time_end,
                          # current_enrollment_count
Room                      # building, room_number, capacity
```

#### Layer 5 — Admission

```python
# models/admission.py
Applicant                 # application_no, first_name, last_name, campus,
                          # academic_program (FK), applicant_type,
                          # status (IN_PROCESS|ADMITTED|DENIED),
                          # personal_info, family_background, educational_background
CETResult                 # applicant (FK), raw_scores_json, percentile_equivalents_json,
                          # total_raw_score, general_average, gwa,
                          # math_grade, science_grade, english_grade, cat_score, rank
AdmissionRequirement      # applicant (FK), requirement_type, is_submitted
InterviewAssessment       # applicant (FK), skills_rating_json,
                          # overall_recommendation (PASSED|FAILED), remarks
```

#### Layer 6 — Enrollment

```python
# models/enrollment.py
EnrollmentRecord          # student (FK), academic_year_term (FK),
                          # enrollment_date, is_late, status (ENROLLED|DROPPED|CANCELLED)
StudentLoad               # enrollment (FK), section (FK),
                          # status (ACTIVE|DROPPED|CHANGED)
AddDropChangeLog          # student (FK), section_from (FK), section_to (FK),
                          # transaction_type (ADD|DROP|CHANGE), date, processed_by
CertificateOfRegistration # enrollment (FK), generated_at, generated_by
```

#### Layer 7 — Accounting & Payments

```python
# models/accounting.py
AccountGroup              # code, name
AccountClassification     # code, name
AccountCategory           # code, name
ChartOfAccount            # account_code, account_name, short_name,
                          # fund_group (FK), classification (FK),
                          # type (INCOME|EXPENSE), category (FK)
FeeTemplate               # template_code, description, academic_program (FK),
                          # year_level, academic_year_term (FK), is_foreign_student
FeeTemplateEntry          # template (FK), subject (FK), account (FK), amount
SubjectSpecialFee         # subject (FK), account (FK), academic_year_term (FK), amount
Assessment                # student (FK), academic_year_term (FK), total_amount, is_finalized
AssessmentLineItem        # assessment (FK), account (FK), amount, description
PromissoryNote            # student (FK), academic_year_term (FK), amount, due_date, is_fulfilled
DebitCreditMemo           # student (FK), account (FK), amount, memo_type (DEBIT|CREDIT), date, reason
StudentLedger             # student (FK), account (FK), debit, credit, balance, date
StudentClearance          # student (FK), academic_year_term (FK), is_cleared, cleared_by, cleared_at
ExaminationPermit         # student (FK), academic_year_term (FK), issued_at, is_valid
ScholarGrant              # student (FK), provider (FK), academic_year_term (FK), amount, status
```

#### Layer 8 — Grades

```python
# models/grades.py
GradeFormat               # academic_program_classification, format_type (1|2)
GradePoint                # grade_format (FK), grade_point, letter_grade, description,
                          # remarks, disqualifies_scholarship, hide_from_faculty,
                          # grade_min, grade_max
GradeSheet                # section (FK), faculty (FK), academic_year_term (FK),
                          # is_submitted, submitted_at
GradeEntry                # grade_sheet (FK), student (FK), grade_point (FK),
                          # encoded_at, encoded_by
GradeCorrection           # grade_entry (FK), old_grade (FK), new_grade (FK),
                          # corrected_by, corrected_at, reason, password_authenticated
```

#### Layer 9 — Cashier

```python
# models/cashier.py
CashierSession            # cashier (FK), opened_at, closed_at, opening_balance
Payment                   # student (FK), academic_year_term (FK), amount,
                          # payment_method (CASH|PAYMONGO|PAYPAL),
                          # reference_no, paid_at, received_by (FK)
OfficialReceipt           # payment (FK), or_number, issued_at
CashCountSheet            # session (FK), denomination_breakdown_json, total
```

#### Layer 10 — Audit

```python
# models/audit.py
AuditLog                  # user (FK), action, model_name, object_id,
                          # old_value_json, new_value_json, timestamp, ip_address

# Audited actions:
#   GRADE_CORRECTION
#   STUDENT_INFO_CORRECTION
#   PAYMENT_POSTED
#   ASSESSMENT_FINALIZED
#   ENROLLMENT_RECORD_MODIFIED
#   CLEARANCE_GRANTED
```

---

### 1.3 API Endpoints (Django REST Framework)

**Base URL:** `/api/v1/`

```
# Institution & Config
GET/PUT  /api/v1/setup/institution/
GET/POST /api/v1/setup/academic-year-terms/
GET/POST /api/v1/setup/enrollment-periods/
GET/POST /api/v1/setup/registration-config/

# Academic Structure
GET/POST /api/v1/colleges/
GET/POST /api/v1/academic-programs/
GET/POST /api/v1/major-disciplines/

# Curriculum
GET/POST /api/v1/subjects/
GET/POST /api/v1/curricula/
GET/POST /api/v1/curricula/{id}/course-outline/

# Admissions
GET/POST /api/v1/admissions/applicants/
POST     /api/v1/admissions/applicants/{id}/admit/
POST     /api/v1/admissions/applicants/{id}/deny/
GET/POST /api/v1/admissions/cet-results/
GET      /api/v1/admissions/rankings/

# Students
GET/POST /api/v1/students/
GET/PUT  /api/v1/students/{id}/
GET/PUT  /api/v1/students/{id}/profile/

# Sections & Scheduling
GET/POST /api/v1/sections/
GET/POST /api/v1/sections/{id}/schedule/
GET      /api/v1/sections/{id}/class-list/

# Enrollment
GET/POST /api/v1/enrollment/
POST     /api/v1/enrollment/enroll/
POST     /api/v1/enrollment/add-drop-change/
GET      /api/v1/enrollment/{id}/cor/

# Accounting
GET/POST /api/v1/accounting/chart-of-accounts/
GET/POST /api/v1/accounting/fee-templates/
GET/POST /api/v1/accounting/assessments/
GET      /api/v1/accounting/students/{id}/ledger/
GET/POST /api/v1/accounting/students/{id}/clearance/
GET      /api/v1/accounting/students/{id}/exam-permit/

# Cashier / Payments
POST     /api/v1/cashier/payments/
GET      /api/v1/cashier/payments/{id}/receipt/

# Grades
GET/POST /api/v1/grades/grade-sheets/
POST     /api/v1/grades/grade-sheets/{id}/encode/
POST     /api/v1/grades/grade-sheets/{id}/correct/

# AI context endpoints (structured JSON, no natural language)
GET      /api/v1/ai/enrollment-eligibility/{student_id}/
GET      /api/v1/ai/curriculum-status/{student_id}/
GET      /api/v1/ai/enrollment-period/active/
GET      /api/v1/ai/prerequisites/{subject_id}/
GET      /api/v1/ai/student-balance/{student_id}/

# Bintanong stub (503 until Phase 3 connected)
POST     /api/v1/bintanong/query/
```

---

### 1.4 Role-Based Access Control (RBAC)

Implemented via Clerk JWT claims mapped to Django permission classes.

| Role | Access Scope |
|---|---|
| `student` | Own enrollment, grades, ledger, COR, clearance |
| `faculty` | Own sections, grade encoding for own sections |
| `registrar` | All student records, curriculum, grade corrections |
| `cashier` | Payment processing, OR generation, cash count, clearance |
| `accounting_staff` | Assessments, ledger, fee templates, chart of accounts |
| `admin` | Full access except system configuration |
| `superadmin` | Full access including system config and user management |

---

### Phase 1 Deliverable
Stable, PostgreSQL-backed, API-driven SIS with full PRISMS-derived domain model, RBAC, audit logging, and AI-ready structured endpoints.

---

## Phase 2 — Enrollment Process Modeling

### Goal
Produce a complete, PRISMS-independent model of PalawanSU's enrollment workflow embedded into Tandikan's validation logic, fee computation engine, and academic calendar state machine.

---

### 2.1 Full PRISMS V2.0 Workflow Map

```
Setup Manager
  → Academic Institution
  → Academic Year & Term (+ all period dates)
  → Colleges, Academic Programs, Major Disciplines
  → Scholarship Providers · Faculty · Buildings & Rooms
  → Grading System · Registration Assessment Configuration
       ↓
Admissions
  → Applicant Profile → CET Entry → CAT Ranking
  → Requirement Verification → Interview Assessment
  → Admit Student → record moves to Registrar
       ↓
Registrar
  → Student Profile · Subject Master List · Program Curriculum
  → Add/Drop/Change (within period) · Grade Encoding (within period)
  → Grade Correction (password-auth + audit) · TOR
       ↓
College Module
  → Class Sections (Block / Free) · Schedules / Rooms / Faculty
       ↓
Accounting
  → Chart of Accounts · Table of Fees · Special Fees
  → Assessment/Billing · Promissory Notes · Debit/Credit Memo
  → Clearance Check · Student Ledger · Exam Permit · Scholars List
       ↓
Registration
  → Enrollment Setup → Enrollment Proper → COR
       ↓
Cashier
  → Payment → Official Receipt → Cash Count
       ↓
Faculty Center
  → Grade Encoding (within encoding period)
```

---

### 2.2 Enrollment Proper — Validation Rules (enforced in order)

```
1. ENROLLMENT PERIOD CHECK
   current_date >= enrollment_period.start_date
   current_date <= enrollment_period.end_date
   If current_date >= late_enrollment_date → is_late = True → auto-charge late fee

2. BALANCE CHECK (conditional on RegistrationConfig)
   IF NOT allow_balance_to_register:
     student_ledger.balance must == 0

3. CLEARANCE CHECK
   StudentClearance for previous term must be is_cleared = True
   (Skip if first enrollment)

4. PREREQUISITE CHECK (per subject)
   For each subject S in requested load:
     For each prerequisite P of S:
       Student must have passing GradeEntry for P

5. SCHEDULE CONFLICT CHECK
   For each section being added:
     No existing StudentLoad overlaps on (schedule_day, time_start, time_end)

6. CLASS SIZE CHECK
   section.current_enrollment_count < subject.max_class_size

7. UNIT LOAD CHECK
   sum(units) <= academic_program.normal_load_per_term
   (Unless overloading explicitly permitted)

8. RESERVATION FEE CHECK (conditional on RegistrationConfig)
   IF charge_reservation_fee:
     Payment for reservation fee must be recorded before COR is issued
```

---

### 2.3 Fee Computation Model

**Mode A — Per-Unit:**
```
tuition_fee  = sum(subject.academic_units x fee_template_entry.amount)
lab_fee      = sum(subject.lab_units x lab_fee_rate)  [if charge_lab_fee = True]
misc_fees    = sum(fee_template miscellaneous entries for program/year level)
reservation  = registration_config.reservation_fee_amount  [if applicable]
late_fee     = registration_config.late_enrollment_fee_amount  [if is_late]
special_fees = sum(subject_special_fee.amount per enrolled subject)
scholarship  = scholar_grant.amount  [if applicable]

total = tuition_fee + lab_fee + misc_fees + reservation + late_fee + special_fees - scholarship
```

**Mode B — Flat Rate:**
```
total = flat_rate_amount + misc_fees + reservation + late_fee - scholarship
```

---

### 2.4 Academic Calendar State Machine

```
INACTIVE           → No operations permitted for this AY/Term

ENROLLMENT_OPEN    → EnrollmentPeriod.start_date <= now <= end_date
                   → Enrollment Proper permitted
                   → Late flag if now >= late_enrollment_date

ADD_CHANGE_OPEN    → AddDropChangePeriod.add_change_start <= now <= add_change_end
                   → Add/Change of subjects permitted
                   → Revision fee assessed (per transaction or per subject)

DROP_OPEN          → AddDropChangePeriod.drop_start <= now <= drop_end
                   → Subject dropping permitted

GRADE_ENCODING_    → GradeEncodingPeriod.encoding_start <= now <= encoding_end
OPEN               → Faculty grade encoding permitted

CLOSED             → now > GradeEncodingPeriod.encoding_end
                   → Read-only; corrections need registrar override + audit log
```

---

### 2.5 Add/Drop/Change Rules

```
ADD:
  Must be in ADD_CHANGE_OPEN state
  Subject passes prerequisite check
  Section has available capacity (below max_class_size)
  No schedule conflict with existing load
  Revision fee assessed per config

CHANGE:
  Same rules as ADD for incoming section
  Outgoing section dropped simultaneously
  Net unit load stays within normal_load_per_term

DROP:
  Must be in DROP_OPEN state
  Subject removed from active load
  Assessment recalculated (per-unit mode)
  Revision fee assessed per config
```

---

### 2.6 CAT Ranking Formula

```
CAT = (Average_Exam x N%) + (GWA x N%)

Where:
  Average_Exam = general average from CET raw scores and percentile equivalents
  GWA          = General Weighted Average from secondary school records
  N%           = configurable percentage weights per institution policy

Applicants ranked per Academic Program per AY/Term.
Quota limits per program enforced.
```

---

### Phase 2 Deliverable
Complete PRISMS-independent enrollment workflow spec embedded into Tandikan's validation engine. All 8 rules, both fee modes, the full state machine, and Add/Drop/Change logic implemented and covered by automated tests.

---

## Phase 4 — Mynah Integration + External Integrations

### Goal
Wire Tandikan's API into a functional agentic interface (Mynah) and activate all external platform integrations. Bintanong slot is reserved — clean 503 fallback until Phase 3 is ready.

---

### 4.1 Mynah Architecture

```
User input (natural language or UI action)
           ↓
     Intent Classifier (rule-based + LLM via Hermes)
           ↓
       Tool Router
   ┌───────────────────────────────────────┐
   │ Tool A: Tandikan API                  │ structured SIS data
   │ Tool B: Bintanong [STUB — Phase 3]    │ 503 until connected
   │ Tool C: Google Workspace API          │ calendar, drive, meet
   │ Tool D: Google Classroom API          │ courses, coursework, announcements
   │ Tool E: Canvas LMS API                │ courses, assignments, grades
   │ Tool F: PayMongo / PayPal API         │ payment initiation + verification
   └───────────────────────────────────────┘
           ↓
     Response Composer (JSON → human-readable)
           ↓
        User
```

---

### 4.2 Tool Definitions

#### Tool A — Tandikan API

```typescript
getTandikanEnrollmentPeriod()
  GET /api/v1/ai/enrollment-period/active/
  Returns: start_date, end_date, late_enrollment_date, current_state

getTandikanStudentLoad(studentId)
  GET /api/v1/students/{id}/current-load/
  Returns: enrolled sections, units, schedule

getTandikanEnrollmentEligibility(studentId)
  GET /api/v1/ai/enrollment-eligibility/{student_id}/
  Returns: is_eligible, blocking_reasons[], warnings[]

getTandikanCurriculumStatus(studentId)
  GET /api/v1/ai/curriculum-status/{student_id}/
  Returns: completed[], remaining[], total_units_completed

getTandikanAssessment(studentId, ayTermId)
  GET /api/v1/accounting/assessments/?student={id}&term={term}
  Returns: total_amount, line_items[], balance

getTandikanCOR(enrollmentId)
  GET /api/v1/enrollment/{id}/cor/
  Returns: COR document URL or structured data
```

#### Tool B — Bintanong (STUB)

```typescript
queryBintanong(query, context?)
  POST /api/v1/bintanong/query/
  Status: 503 SERVICE_UNAVAILABLE
  Fallback: "Academic policy questions will be available once Bintanong is online."
```

#### Tool C — Google Workspace

```typescript
getGoogleCalendarEvents(userId, dateRange)
  Google Calendar API v3: events.list | Scopes: calendar.readonly

getGoogleDriveFiles(userId, query)
  Google Drive API v3: files.list | Scopes: drive.readonly

createGoogleMeet(title, attendees, startTime)
  Google Calendar API v3: events.insert with conferenceData | Scopes: calendar.events
```

#### Tool D — Google Classroom

```typescript
getClassroomCourses(userId)
  Classroom API: courses.list | Scopes: classroom.courses.readonly

getClassroomAnnouncements(courseId)
  Classroom API: courses.announcements.list

getClassroomCourseWork(courseId)
  Classroom API: courses.courseWork.list

getClassroomSubmissions(courseId, courseWorkId)
  Classroom API: courses.courseWork.studentSubmissions.list
```

#### Tool E — Canvas LMS

```typescript
getCanvasCourses(userId)
  Canvas API: GET /api/v1/courses | Auth: Canvas OAuth 2.0

getCanvasAssignments(courseId)
  Canvas API: GET /api/v1/courses/{id}/assignments

getCanvasGrades(courseId, studentId)
  Canvas API: GET /api/v1/courses/{id}/enrollments

getCanvasAnnouncements(courseId)
  Canvas API: GET /api/v1/courses/{id}/discussion_topics?only_announcements=true
```

#### Tool F — Payments

```typescript
initiatePayMongoPayment(assessmentId, amount)
  PayMongo: POST /v1/payment_intents | Method: QRPH
  Returns: qr_code_url, payment_intent_id

initiatePayPalPayment(assessmentId, amount)
  PayPal Orders v2: POST /v2/checkout/orders | Env: SANDBOX
  Returns: approval_url, order_id

verifyPayMongoPayment(paymentIntentId)
  PayMongo: GET /v1/payment_intents/{id}
  On success → POST /api/v1/cashier/payments/

verifyPayPalPayment(orderId)
  PayPal Orders v2: POST /v2/checkout/orders/{id}/capture
  On success → POST /api/v1/cashier/payments/
```

---

### 4.3 Mynah Workflow Examples

| Student Query | Tool(s) | Response |
|---|---|---|
| "When is enrollment?" | `getTandikanEnrollmentPeriod()` | Dates, late cutoff, current state |
| "Can I enroll?" | `getTandikanEnrollmentEligibility()` | Eligible / Not + blocking reasons |
| "What subjects am I enrolled in?" | `getTandikanStudentLoad()` | Section list, schedule, units |
| "What's my balance?" | `getTandikanAssessment()` | Total, breakdown, outstanding |
| "Pay my tuition" | `initiatePayMongoPayment()` | QRPH QR or PayPal approval link |
| "What are my Classroom assignments?" | `getClassroomCourseWork()` | Assignment list + due dates |
| "What's on Canvas?" | `getCanvasAssignments()` | Assignments per course |
| "Schedule a Meet" | `createGoogleMeet()` | Meet link + calendar event |
| "What's my curriculum progress?" | `getTandikanCurriculumStatus()` | Completed vs. remaining |
| "What are the enrollment policies?" | `queryBintanong()` [STUB] | Fallback message |

---

### 4.4 Authentication

```typescript
// Clerk + Google SSO (Next.js middleware)
import { authMiddleware } from "@clerk/nextjs";
export default authMiddleware({ publicRoutes: ["/", "/sign-in", "/sign-up"] });

// Clerk JWT metadata: { role: "student" | "faculty" | "registrar" | ... }
// Django: ClerkJWTAuthentication validates token → maps to Django permission class
```

**OAuth 2.0 scopes:**

| Service | Required Scopes |
|---|---|
| Google Workspace | `calendar.readonly`, `calendar.events`, `drive.readonly` |
| Google Classroom | `classroom.courses.readonly`, `classroom.coursework.me.readonly`, `classroom.announcements.readonly` |
| Canvas LMS | `url:GET|/api/v1/courses`, `url:GET|/api/v1/courses/:id/assignments` |
| PayMongo | API key (server-side only, never exposed to frontend) |
| PayPal | `client_id` + `secret` (sandbox) |

---

### 4.5 Frontend Pages (Next.js)

```
/dashboard      → Enrollment status, schedule, balance summary
/enroll         → Enrollment proper: subject selection + real-time validation
/curriculum     → Curriculum progress tracker
/grades         → Grade viewer per term
/payments       → Assessment breakdown + PayMongo QR / PayPal button
/classroom      → Google Classroom feed (announcements, coursework)
/canvas         → Canvas LMS feed (courses, assignments)
/chat           → Mynah conversational interface
/admin/*        → Admin panel (Tandikan data management)
```

---

### 4.6 MCP Slot (Future Extension)

```typescript
// tools/mcp-registry.ts
// Slot exists. Populated in future phases.
const MCP_SERVERS: MCPServerConfig[] = [];
```

---

### Phase 4 Deliverable
Functional university assistant interface connecting students, faculty, and admins to Tandikan, Google Workspace, Google Classroom, Canvas LMS, and payment services — with Bintanong's slot cleanly held open.

---

## External Integrations Summary

| Integration | Phase | Purpose | Auth |
|---|---|---|---|
| Supabase / PostgreSQL | 1 | Primary database | Service role key |
| Clerk | 4 | Auth + user management | JWT |
| Google SSO | 4 | Student/faculty login | OAuth 2.0 |
| Google Workspace | 4 | Calendar, Drive, Meet | OAuth 2.0 per user |
| Google Classroom | 4 | LMS — Google-side | OAuth 2.0 per user |
| Canvas LMS | 4 | LMS — Canvas-side | OAuth 2.0 per user |
| PayMongo QRPH | 4 | PH payment (GCash/Maya QR) | API key (server-side) |
| PayPal Sandbox | 4 | International payment testing | Client ID + Secret |
| GitHub Actions | 1+ | CI/CD pipeline | GitHub token |
| Vercel | 4 | Frontend deployment | Vercel token |
| Bintanong API | Phase 3 stub → later | Academic intelligence | Internal API key |
| Future MCP Servers | Post-Phase 4 | Agentic tool extensions | MCP protocol |

---

## Success Criteria

### Phase 1
- All PRISMS-derived domain models in PostgreSQL with correct relations and constraints
- Full REST API coverage via DRF serializers and viewsets
- RBAC enforced on all endpoints via Clerk JWT + Django permission classes
- Audit log captures all sensitive mutations
- All `/api/v1/ai/*` endpoints return well-structured JSON

### Phase 2
- All 8 enrollment validation rules enforced in correct order
- Both fee computation modes (per-unit, flat-rate) implemented correctly
- Academic calendar state machine gates all time-windowed operations
- Add/Drop/Change rules implemented and covered by tests
- CAT ranking formula matches PRISMS

### Phase 4
- Mynah resolves all 10 example workflows end-to-end
- All 6 tools registered and functional in the tool router
- PayMongo QR and PayPal Sandbox payments complete and record in Tandikan
- Google Classroom and Canvas feeds display correctly
- Bintanong stub returns clean 503 fallback
- MCP slot registry exists and is documented

---

## Bintanong Wire-In Checklist (When Phase 3 is Ready)

1. Replace `POST /api/v1/bintanong/query/` stub with actual Bintanong service URL
2. Update `tools/bintanong.ts` — remove 503 stub, activate real HTTP client
3. Add Bintanong to Mynah's tool router with intent classification for policy/curriculum queries
4. Test: student asks policy question → Mynah routes to Bintanong → FOL-validated, source-cited response
5. Remove fallback message from chat UI
