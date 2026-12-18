# Architecture — verified baselines and future design

## Existing repository evidence
As of 2026-12-18 the main branch lists App-Android-Here/Titan-apk-source.zip (16,212,356 bytes), Python launcher/main.py, model.py, api/, core/, services/, interpreter/, ps/, and webui/. P01 verified a Java/WebView and Chaquopy debug build on the development branch. See [build evidence](PROGRESS.md) and [license boundaries](docs/SOURCE_ANALYSIS.md). Release and device behavior remain unverified. README.md documents a Python agent/web interface with local persistence, model providers, external tools and feedback. This is not proof of a secure multi-tenant production API. Read LICENSE and webui/LICENSE before code reuse.

## Historical P02 preview boundary

The [editable student module](student/README.md) joins the same staged Gradle project. Its isolated APK does not depend on :app. No WebView, background service, network permission, privileged bridge or external model call is available to the guest. The PDF renderer uses temporary local read access. Guest checklist data resides in private preferences, excluded from backup. Before enabling accounts, separate guest data from each authenticated identity. Cached schedules, server APIs, scoped roles and restricted inference remain planned.

## Implemented P03 boundary · 2026-12-18

The editable :student module continues to exclude :app and the Titan service, WebView and tools. The only requested Android permission is INTERNET. The non-exported Portal activity performs authenticated requests on a serial worker and keeps opaque credentials in memory. Shared preferences remember the origin but no tokens or password. A separate loopback-only Debug exception permits a local USB reverse tunnel on port 8000. The production policy requires HTTPS, validates platform trust and rejects redirects. The guest reader and checklist have no upload or synchronization code. Only administrators with roster capabilities can explicitly select an administrative spreadsheet for preview. Do not reuse this path for materials.

[FastAPI](academic/main.py) is a separate process with no Titan imports. SQLAlchemy Core uses the [revisioned schema](academic/schema_v1.py) through Alembic. SQLite uses BEGIN IMMEDIATE. PostgreSQL uses an advisory transaction lock for the policy check and write, including refresh rotation. This deliberately favors correctness over high concurrency. Benchmark and subdivide locks before institution-wide rollout. Shared rate counters reside in the same database. Production startup requires PostgreSQL and refuses HTTP. Use a trusted TLS proxy, a restricted forwarded-header policy and verified database TLS. The [API](academic/README.md) and [ERD](academic/ERD.md) cover capabilities, data flow and table relationships.

The API re-evaluates scoped grants on each request. Users reference one current academic unit. Scope ancestry is computed from stored parent IDs. Appointments have independent effective and end timestamps. A promotion or demotion replaces one grant transactionally. Privileged account changes, transfers, password changes and detected token reuse revoke applicable sessions. Server audit rows contain IDs, action and time, without student file contents or credentials. Account management, role assignment, invite redemption and audit are implemented. Common schedules, course content, notification delivery and AI remain separate later work.

## Target design
Android client -> HTTPS academic API -> central relational DB
                                    -> restricted AI adapter -> approved model provider (optional)
Optional web admin UI -> same API
Android client -> local scoped storage + local metadata DB (private library)
Android client -> approved external material source (optional download)

### Local data
Use app-specific private storage and a compatible metadata database (Room/SQLite if native Android; choose actual equivalents after source audit). Keep original imported files, personal notes, summaries, flashcards, reading history and private AI history per authenticated user on device. Use stable IDs, safe filenames, file size/type checks, checksums where practical, and an explicit export/import or backup option. Avoid OS auto-backups of private content unless user deliberately opts in and the mechanism is safe. Wipe/correctly isolate account-specific app state on logout/account switching according to a documented retention policy. Keep file access outside administrative APIs. Warn that uninstall may remove app-private data; exports can be retained only if user requests them.

Shared documents: authorized editors publish metadata, subject, audience and a vetted external HTTPS source URL, not file contents; students actively download to their own devices. Validate redirects/content type/size and prevent unsafe URLs and executable content. Do not use public links for private records. Private imports never upload automatically. No central file storage or cloud synchronization of private study materials.

### Central data and API
No Supabase. P03 uses the independent FastAPI and SQLAlchemy stack above. PostgreSQL is the production target, with no production deployment. Use migrations and transactional writes.
Entities: users, student_profiles, roles, permissions, role_assignments (scoped), representative_appointments (scope and lifecycle), academic_years/terms/stages/sections/groups, enrollments, subjects, schedules, exams, announcements, assignments, material_links, notifications, allowed administrative actions, audit_events, app_settings and app_versions. Minimize student PII; restrict privileged listing, avoid live student data in development.
Authenticate with server-managed sessions or short-lived tokens + revocable refresh rotation as appropriate; secure password hashing, rate limits, TLS, credential storage via platform secure storage, revocation and server-side authorization for every endpoint. Roles and appointments must not be accepted from untrusted clients. Separate ownership, scope, effective permissions, role history, and audit record. Manage account suspension and reassignment transactionally. Privileged actions require explicit actor permission, scope, validation and audit; only typed commands, never shell/code on devices.

### Offline and sync
Cache only authorized common schedules/notices/catalog metadata locally; expose freshness and sync errors. Offline private reading should not depend on network health; access to cached sensitive content and revoked accounts needs a clear policy. On reconnect revalidate identity/scope; invalidate unauthorized cached server data. Use pagination, versions/idempotency and conflict-safe writes as needed. Never assume permission changes are enforceable on an offline device immediately.
Notifications may use FCM solely for notifications if approved; avoid private details in notification payloads. No Firebase database required.

### AI isolation
Inspect Titan's engine/providers and licensing first; expose task-specific educational interfaces, not general autonomous execution. Do not expose shell, code execution, MCP administration, arbitrary filesystem access, external upload or secret inspection to students. Default to local document processing when practical. External AI requests must be optional and require clear informed consent for the selected content; no silent upload, public file hosts, or third-party feedback. Minimize sent text, authenticate/rate-limit backend requests, keep service credentials server-side, cite document page if supported, flag uncertainty and avoid claiming unverified answers.
### Production readiness
Use isolated testing, secure API, environment-managed secrets, monitoring without private content, migrations, encrypted durable database storage/backups and restore drills. Never expose Titan's original HTTP server or agent permissions directly to students. Review dependency vulnerabilities and license attribution before distribution.

References:
- https://developer.android.com/training/data-storage/app-specific
- https://developer.android.com/topic/architecture/data-layer/offline-first
- https://www.postgresql.org/docs/
- https://owasp.org/www-project-api-security/
