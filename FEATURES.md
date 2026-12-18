# Features and acceptance criteria

The table defines the target. P02 provides an offline guest preview with bilingual navigation, device calendar, local checklist and temporary PDF reading. Guest mode does not authenticate a student. P03 adds real account admission and an independent Android administration portal for authorized accounts. See [the API](academic/README.md) for the scope policy and [the ERD](academic/ERD.md) for the data model. No published schedule, server assignments, notifications, personal library database or AI results are simulated. See [PROGRESS.md](PROGRESS.md) for evidence.

| Area | MVP behavior |
|---|---|
| Accounts | Sign in with managed or approved account; academic scope is loaded from server; no self-assignment of privileges. |
| Home | Personalized schedule, upcoming exams, class preparation and latest notices; empty/loading/offline states. |
| Academic structure | Manage year/term, stages, study shift, sections, subgroups and subjects without hardcoded group lists. |
| Schedules | View weekly lessons and exams scoped to student; authorized editors modify, with audit and cache updates. |
| Preparation | Daily/weekly class topics, tasks and assignments by scope; local student completion. |
| Notices | Publish targeted notices (department/stage/section/group or study shift); show date and source, respect access. |
| Library | Import/read PDF and supported formats locally, organize by subject, search metadata, offline reading, user-controlled removal/export. |
| Shared materials | Editors publish approved external links and metadata; student chooses direct download to device; server does not hold personal files. |
| Administration | Search/import authorized student records (validate spreadsheet, preview duplicates/errors), manage accounts, membership, roles; no access to student private files. |
| Representatives | Record appointment, scope, dates/status; authorized assign/promote/demote/remove actions; appointment alone grants no broad admin access. |
| Audit | Record actor, target, scope, action, timestamp and redacted relevant change; no secrets or private library contents. |

## Planned post-core features
- CSTE AI: explain/translate/summarize selected lecture text, generate practice MCQs, flashcards, mind maps and plans; local private history; source/page references when supported.
- Ministerial exam hub: verified subjects and question archives, practice quizzes with review; no invented official results or past papers.
- Student community: scoped discussion, reporting/moderation and privacy rules; server data model and retention to be designed before implementation.
- Educational labs: controlled Linux/Assembly/programming and CTF challenges in isolated authorized environments; no unrestricted device/server access.
- Notifications: opt-in, scoped, secure notifications; OS permission and offline cases.
- Optional web admin interface using secure API.

## Cross-cutting definition of done
Real functional navigation, no fake success dialogs, verified API authorization and negative tests, safe local storage and account separation, RTL/LTR accessibility, responsive light/dark UI, handling of errors and missing network, documented tests/limitations, privacy-preserving telemetry or none. Never expose student records in public fixtures or screenshots.
