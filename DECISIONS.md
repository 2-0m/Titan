# Architectural decision record

Status labels: accepted = confirmed product requirement; proposed = implementation suggestion awaiting validation; pending = unresolved. Explicit owner decisions take priority; record changes with rationale/date.

## Accepted product decisions (2026-12-18)
- D01 — Initial audience: Cybersecurity Technologies Engineering department at Al-Ayen Iraqi University only; extensible structure. Start with stages 1 and 2, support other stages by configuration.
- D02 — Adapt Titan Android and reuse compatible, safe AI capabilities rather than defaulting to a rewrite. Verify source and licenses first.
- D03 — No Supabase. Maintain a central store only for institutional/account/administrative/shared academic records.
- D04 — Private files, study metadata, notes, personal summaries, flashcards, reading progress and private AI history remain on each student's device. No automatic remote synchronization or admin access to private files.
- D05 — Admin-selected roles separate from elected/appointed representative status. Central management includes assigning/removing/promoting/demoting representatives, roles, accounts and academic membership with scoped server authorization and audit.
- D06 — Include academic schedules, exams, preparation, notices, and AI study support. UI inspired by functions of ممثلي and الصف but independently designed; Arabic RTL and English, light/dark.
- D07 — Central database does not store lecture file contents. Shared catalog is metadata/link only; students download directly from approved external sources. Personal imports remain local.
- D08 — Administrative commands are predefined authorized actions, not remote shell/device control. No secrets embedded in client. No arbitrary Titan tool exposure. External AI analysis requires informed opt-in for selected content.
- D09 — Separate development branch and review before merging. No real student data or credentials in public GitHub.

## Verified P02 implementation · 2026-12-18

- The temporary CSTE Student identity uses a separate Android application module in the upstream staged project. Java 17, Gradle 8.7, SDK 34 and AGP 8.5.2 are preserved. The original :app remains the reference for Titan engine integration. No remote student interface to that engine has been approved.
- Local guest access stores no credentials. All users of the same guest profile can see its checklist. Guest mode does not confer any academic membership or appointment.

## Proposed technical choices (not implemented)
- Independent Python API (FastAPI if compatible), PostgreSQL production, SQLite development, migrations via appropriate ORM; platform-appropriate local file storage with Room/SQLite on native Android.
- Web admin via protected API; optional hosting on cybertach.cv; FCM for notifications only if approved; no Firebase database requirement.
- Owner/Super Admin/Stage Admin/Group Admin/Content Editor/Reviewer/Student are proposed role labels; scope and least privilege are required, exact policy to validate before P03.

## Pending decisions
- Confirm final application ID and distribution scope before release. The provisional preview ID is app.cste.student.preview.
- Identity enrollment/invitation and data-retention policy; exact stage/section/shift configuration, verified courses and ministerial subjects.
- Production hosting, domain/DNS, transport, backups, AI provider budget/privacy, signing keys and release permissions.
- Final product name and any university branding permissions. Do not claim official affiliation or use restricted brand assets without permission.
