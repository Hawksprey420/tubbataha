# 🐠 Project Tubbataha

> **Land. Sea. Air. Intelligence.**
>
> An integrated academic information ecosystem combining a Student Information System (SIS), Agentic AI, Institutional Knowledge Retrieval, and Academic Workflow Intelligence.

---

## 📖 Overview

Project Tubbataha is a long-term research and development initiative exploring the future of higher education systems through the integration of:

- Student Information Systems (SIS)
- Agentic Artificial Intelligence
- Institutional Knowledge Retrieval
- Learning Management System (LMS) Interoperability
- Academic Workflow Automation
- Secure Identity and Access Management

The project aims to prototype a university-centric ecosystem where students, faculty, academic departments, and administrators interact through a unified platform.

Rather than replacing existing institutional workflows, Tubbataha seeks to modernize and augment them through intelligent services and explainable AI.

---

## 🎯 Vision

Imagine a university ecosystem where:

- Enrollment, records, and academic workflows are centralized.
- Institutional knowledge is searchable and explainable.
- AI assistants help students navigate academic requirements.
- Faculty members interact with academic systems through intelligent workflows.
- Multiple LMS platforms coexist under a unified academic platform.
- Google Workspace integrations function seamlessly with university processes.

Project Tubbataha explores that future.

---

# 🏗 System Architecture

```text
                    MYNAH
             (Agentic Assistant)
                        │
                        ▼
                 BINTANONG
      (Academic Intelligence Layer)
                        │
                        ▼
                  TANDIKAN
         (Student Information System)
                        │
                        ▼
                PostgreSQL Database
```

### External Integrations

```text
Google Workspace
Google Classroom
Canvas LMS
PayMongo
PayPal
MCP Servers
```

---

# 🧩 Core Components

## 🦅 Tandikan

### Student Information System (SIS)

Tandikan serves as the operational backbone of Project Tubbataha.

### Responsibilities

- Student Records Management
- Enrollment Processing
- Curriculum Management
- Subject Scheduling
- Assessment & Billing
- Payment Tracking
- Faculty Grade Encoding
- Academic Reporting

### Current Status

Originally developed as an Information Management final project using Django.

Future development focuses on:

- PostgreSQL migration
- API-first architecture
- RBAC implementation
- AI integration readiness

---

## 🦝 Bintanong

### Academic Intelligence Layer

Bintanong serves as the knowledge and reasoning component.

### Responsibilities

- Retrieval-Augmented Generation (RAG)
- Institutional Knowledge Retrieval
- Curriculum Retrieval
- Academic Policy Search
- Explainable Academic Assistance
- Neuro-Symbolic Reasoning Research

### Research Direction

Develop trustworthy, explainable, and institution-aware AI systems capable of supporting academic decision-making.

---

## 🐦 Mynah

### Agentic Orchestration Layer

Mynah serves as the user-facing intelligent assistant.

### Responsibilities

- Natural Language Interaction
- Tool Routing
- Workflow Coordination
- Retrieval Orchestration
- Future MCP Integration
- Agentic Task Execution

### Example Workflows

Student:

> "Can I enroll in this subject?"

Mynah:

1. Check curriculum
2. Verify prerequisites
3. Check deficiencies
4. Verify schedule conflicts
5. Return explanation

---

# ⚙️ Technology Stack

## Backend

| Technology | Purpose |
|------------|----------|
| Python | Core Backend Development |
| Django | SIS Backend |
| Django REST Framework | APIs |
| PostgreSQL | Relational Database |
| Supabase | Managed Database Platform |

---

## Frontend

| Technology | Purpose |
|------------|----------|
| Next.js | Frontend Framework |
| TypeScript | Type Safety |
| Tailwind CSS | Styling |
| shadcn/ui | UI Components |

---

## Authentication & Security

| Technology | Purpose |
|------------|----------|
| Clerk | Authentication |
| OAuth 2.0 | Authorization |
| Google SSO | Identity Provider |

---

## AI Infrastructure

| Technology | Purpose |
|------------|----------|
| Hermes | Agent Runtime |
| MCP | Tool Protocol |
| RAG | Knowledge Retrieval |
| Neuro-Symbolic Methods | Research Layer |

---

## Deployment

| Technology | Purpose |
|------------|----------|
| Vercel | Frontend Hosting |
| Supabase | Database Hosting |
| GitHub Actions | CI/CD |

---

## Payments

| Technology | Purpose |
|------------|----------|
| PayMongo QRPH Sandbox | Payment Testing |
| PayPal Sandbox | International Payment Testing |

---

# 🚀 Development Roadmap

## Phase 1 — Tandikan Modernization

### Objectives

- [ ] Migrate SQLite to PostgreSQL
- [ ] Refactor Data Model
- [ ] API-First Architecture
- [ ] Role-Based Access Control
- [ ] Audit Logging
- [ ] Integration Endpoints

### Deliverable

A stable, modern Student Information System.

---

## Phase 2 — Academic Workflow Modeling

### Objectives

- [ ] Analyze PRISMS Workflows
- [ ] Reverse Engineer Enrollment Procedures
- [ ] Reverse Engineer Fee Structures
- [ ] Reverse Engineer Registration Requirements
- [ ] Build Academic Rule Engine

### Deliverable

A complete workflow model independent of legacy implementation.

---

## Phase 3 — Bintanong Development

### Objectives

- [ ] Build Institutional Corpus
- [ ] Document Ingestion Pipeline
- [ ] Retrieval Pipeline
- [ ] Explainable Search
- [ ] Knowledge Graph Experiments

### Deliverable

A university-specific academic intelligence platform.

---

## Phase 4 — Mynah Integration

### Objectives

- [ ] Tandikan Integration
- [ ] Bintanong Integration
- [ ] Tool Routing
- [ ] Agent Workflows
- [ ] MCP Integration

### Deliverable

A functional academic assistant.

---

# 🔬 Research Questions

1. How can academic workflows be modeled independently from legacy systems?

2. How can retrieval systems provide explainable access to institutional knowledge?

3. How can agentic systems safely interact with academic information systems?

4. How can SIS, LMS, and AI systems coexist within a unified academic ecosystem?

---

# 📁 Repository Structure

```text
tubbataha/
│
├── tandikan/
│   ├── backend/
│   ├── api/
│   └── docs/
│
├── bintanong/
│   ├── retrieval/
│   ├── ingestion/
│   └── research/
│
├── mynah/
│   ├── agents/
│   ├── tools/
│   └── orchestration/
│
├── database/
│   ├── schema/
│   ├── migrations/
│   └── seeds/
│
├── infrastructure/
│   ├── supabase/
│   ├── vercel/
│   └── deployment/
│
├── docs/
│   ├── architecture/
│   ├── workflows/
│   ├── diagrams/
│   └── research/
│
└── README.md
```

---

# 🎓 Academic Domains

Project Tubbataha intersects multiple fields:

- Software Engineering
- Information Management
- Artificial Intelligence
- Educational Technology
- Systems Design
- Human-Computer Interaction
- Knowledge Retrieval
- Digital Transformation

---

# 🌊 Long-Term Vision

Tubbataha is not intended to be merely an enrollment system.

Its long-term objective is to explore how future universities can combine:

```text
Student Information Systems
            +
Learning Management Systems
            +
Institutional Knowledge
            +
Agentic AI
            +
Secure Identity
            =
Intelligent Academic Ecosystem
```

---

# 📌 Project Status

🚧 Active Research & Development

Current Focus:

- Tandikan modernization
- PRISMS workflow analysis
- Academic workflow modeling
- Bintanong architecture
- Agent orchestration research

---

# 📜 License

This project is currently developed for academic and research purposes.

License selection will be determined during future development phases.

---

## 🌅 Closing Statement

> From reef to cloud,
>
> From records to reasoning,
>
> From systems to intelligence.
>
> **Welcome to Project Tubbataha.**
