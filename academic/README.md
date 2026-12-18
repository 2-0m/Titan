# CSTE Student · P03

Independent FastAPI service. Run from this directory on Python 3.12. No Titan, remote commands, model, student-file routes or production data. Real login requires a running server. No hosted endpoint is provided.

## تجربة محلية على Windows

1. فك ضغط حزمة الخادم في مجلد خاص خارج أي مجلد مزامنة. ثبّت Python 3.12 و[Android Platform Tools](https://developer.android.com/tools/releases/platform-tools).
2. افتح start.cmd. ينشئ بيئة Python محلية ويثبّت الحزم من PyPI، ويطبّق ترحيلات SQLite على local.db. في أول تشغيل فقط أدخل معرّفاً مثل operator وكلمة مرور جديدة من 12 إلى 128 حرفاً. لا توجد كلمة مرور جاهزة. استخدم بيانات تجريبية فقط.
3. اترك النافذة مفتوحة. من مجلد platform-tools، بعد توصيل هاتفك بحاسبتك الموثوقة وتفعيل تصحيح USB، نفّذ في PowerShell الأمرين أدناه. وافق على اتصال جهازك فقط.
4. افتح «حساب القسم» في التطبيق واكتب http://127.0.0.1:8000 ثم سجّل دخولك. عنوان الاختبار يعمل عبر تحويل USB فقط في هذا الإعداد. لا تستخدمه مع خادم عام. لا تدخل بياناتك في عنوان يرسله شخص مجهول.
5. من لوحة الإدارة أنشئ مرحلة ثم نوع دراسة ثم شعبة ثم كروب. أضف طالباً بمعرّف اصطناعي ضمن النطاق المطلوب. انسخ رمز الدعوة مرة واحدة وسلّمه بطريقة خاصة. يمكن للطالب تفعيل الحساب من شاشة الدعوة على نفس الخادم. لا تشارك حساب المالك.
6. لإنهاء التجربة سجّل الخروج، نفّذ أمر إزالة التحويل، أوقف الخادم بواسطة Ctrl+C وأوقف تصحيح USB. ملف local.db يبقى على الحاسبة ولا ترفعه إلى GitHub.

~~~powershell
.\adb.exe devices
.\adb.exe reverse tcp:8000 tcp:8000
~~~

~~~powershell
.\adb.exe reverse --remove tcp:8000
~~~

The launcher is loopback-only and ignores environment database overrides. On macOS/Linux, create a virtual environment, install requirements.txt and run python local.py. Local interactive [OpenAPI](http://127.0.0.1:8000/docs) and [schema](http://127.0.0.1:8000/openapi.json) become available after startup. Use the Authorization header in an HTTP client. Never put codes or tokens in query strings.

## API contract

All writes use JSON except the roster. Reject unknown fields. IDs are positive integers. Non-public requests carry `Authorization: Bearer <access>`. The account ID uses 3–48 lowercase ASCII letters, numbers, dots, hyphens or underscores with an alphanumeric first character. Names are at most 100 characters. Error responses use detail. 401 requires a valid session, 403 means denied, 409 means stale state or conflict, 413 means oversized, 415 means wrong media type, 422 means invalid input and 429 signals throttling.

| Method and route | Request and result |
|---|---|
| POST /login | login and password → opaque access, refresh, session and expires_in. No public signup. |
| POST /redeem | One-use code and password → account activation or password reset. Sign in afterwards. |
| POST /refresh | refresh → rotated pair. Reuse revokes that session. |
| POST /password | current and password → revoke all sessions and outstanding codes. |
| POST /logout | Empty JSON object → revoke current session. |
| GET /me | Effective permissions, roles, administrative status, scope membership and separate appointment flag. |
| GET /sessions | Current session ID and own unexpired sessions, no tokens. |
| POST /sessions/{sid}/revoke | Empty object. Owner of session or authorized superior only. |
| GET /admin | Optional q, unit and offset. Scoped counts, 50 students per page, visible units, sessions, academic catalog and last 100 accessible audit events. |
| POST /admin/structure | kind and name, optional id to rename. stage → shift → section → group use parent IDs. year → term uses parent year ID. subject requires parent unit ID and term. Stage limit four. |
| POST /admin/students | login, name and unit → pending account ID and invitation code. |
| POST /admin/roles | name and permissions array → custom role ID. Capabilities must come from the fixed server vocabulary below. |
| POST /admin/actions | user and action. activate, suspend, invite, reset, dismiss, revoke_all need no extra fields. transfer and appoint require scope. grant uses role and scope, revoke uses grant ID, replace combines both. Only Super Admin assignments omit scope. |
| POST /admin/import/preview | Raw application/octet-stream XLSX bytes → rows, duplicate count and preview token. |
| POST /admin/import/confirm | Identical bytes with X-Preview header → pending user IDs. Issue each invitation separately. |

Excel accepts a single three-column sheet headed login, name, unit. Use integer unit IDs, a maximum of 200 rows, 1 MiB compressed and 4 MB expanded. No formula cells, macros, external workbook links or additional columns. Login is the unique identifier. Shared names alone are not duplicates. A ten-minute preview is tied to its actor and file hash. Confirm rechecks every row and authorization inside one transaction. No workbook is retained. Use only the dedicated administrative roster, never a personal document.

## Permission policy

Owner is created once through local bootstrap. Only Owner can grant Super Admin. Only those two roles may delegate or replace roles. A grant has a single scope and inherits descendants. Student membership does not automatically grant scope management. Remove existing grants before transfer. Transfers end appointments and revoke sessions. Higher or equal privilege blocks administrative mutations. Representative appointments alone grant no permissions. The separately assigned Representative role has scoped read only. Content Editor manages subject metadata. Stage Admin has read, accounts, move, appoint, sessions, audit, units and import. Custom roles combine those capabilities and subjects. Sensitive custom operations require read. Non-global operators cannot manage another role holder's account. Issuing reset codes requires an administrator to verify the person's identity offline first. No automated email recovery or owner backdoor exists.

## Operating limits

Access lifetime 10 minutes, session maximum seven days, invites 24 hours, resets 15 minutes. Token digests only. Passwords use Argon2id with 64 MiB, three passes and two lanes. Twenty authentication calls per IP per minute, 180 other requests per IP per minute. DB coordination serializes policy changes with session changes. Measure shared-campus NAT and lock contention before rollout. Deletion/retention, backup restoration, MFA, emergency owner succession and production monitoring remain release decisions.

Set CSTE_ENV=production and inject a postgresql+psycopg URL through DATABASE_URL on a controlled host. Require TLS with verified database certificates, a trusted TLS terminator, restricted proxy headers, separate migration credentials and private database access. Production rejects HTTP and disables OpenAPI. Never expose local.py publicly. No production instance has been provisioned.

Tests require CSTE_ENV=test and a dedicated disposable database named p03_test. Do not point tests at a live database. The test fixture clears the dedicated database. See ../.github/workflows/academic.yml for exact SQLite and PostgreSQL runs.

References: [OWASP password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [account recovery](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html), [FastAPI](https://fastapi.tiangolo.com/), [Alembic](https://alembic.sqlalchemy.org/). See [ERD](ERD.md).
