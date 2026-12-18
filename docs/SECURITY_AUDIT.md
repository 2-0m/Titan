# P01 static review · 2026-12-18

Scope and paths follow [the source inventory](SOURCE_ANALYSIS.md). No runtime, penetration or production assessment.

1. **Package integrity** — Python rejected 11 directory records in the embedded ZIP. File payloads match the source. This does not establish malicious intent or Android runtime behavior. Repack from reviewed files in isolation and verify before startup.
2. **Build side effects** — build.sh downloads SDK tools and Gradle. fetch-deps.sh removes model and Whisper directories. Repo main.py invokes core/проверка.py, which can run package installation/update subprocesses. Avoid bootstrap scripts. Review and lock inputs with verified hashes on a disposable builder without credentials.
3. **Client privilege** — MainActivity disables file/content access but registers TitanNative. Bridge.java exposes saveText, getShare and notifications. Keep untrusted pages outside the bridge and remove unused methods. Manifest disables backup and cleartext but requests microphone, camera and foreground data sync. Remove unused permissions and verify denial behavior.
4. **AI and identity** — MCP routes and agent attachments exceed study needs. Keep them disconnected. Require server-side scope checks, revocation and negative cross-group tests on a separate academic API. No private file access by administrators. Require explicit selection and consent before external inference. Verify offline reading generates no outbound requests.
5. **Release** — app/build.gradle signs release with debug credentials and disables release lint checks. Block distribution until corrected, lint passes and signing is separately authorized.
