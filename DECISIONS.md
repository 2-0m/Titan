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

## P03 choices · 2026-12-18

- Accepted stack per owner request: separate Python FastAPI service, PostgreSQL production target, SQLite development, SQLAlchemy and Alembic. No commercial service or deployment.
- Implementation defaults for private testing: locally bootstrap one Owner. Administrator-issued one-time invitation binds to a pending account. Verify identity outside the application before privately handing over recovery codes. Public self-registration is absent. Recovery for the sole owner requires a separately reviewed operational procedure before launch.
- Owner outranks Super Admin, followed by Stage Admin, custom roles, Content Editor, Representative and Student. Only global administrators can assign, replace or withdraw grants below their rank. A representative appointment records a duty, not administrative authority. The Representative role is a distinct scoped read grant. Custom permission sets compose a closed vocabulary of API capabilities. No custom code or arbitrary command execution.
- No fixed section or group names. Unit hierarchy: up to four stages, configurable shifts such as morning/evening, sections and groups. Names are database content. Transfers invalidate sessions, end appointments and require explicit removal of administrative grants first.
- Opaque tokens with rotation, ten-minute access and seven-day maximum session. Argon2id verifier, no reversible password encryption. Android keeps tokens in memory, permits offline local exit and does not persist credentials. Guest data remains outside the portal.
- The separate preview package app.cste.student.preview.p03 protects the existing P02 installation from signing-key conflicts. Release ID, signing and upgrade migration remain undecided.

## Pending decisions

- Validate this policy matrix, recovery and owner succession, retention, revocation while offline, rate limits, enrollment sources and import handling with the department before a pilot.
- Institutional hosting, TLS, keys, backups, external AI consent, authoritative subjects, branding and permissions. No official endorsement.
