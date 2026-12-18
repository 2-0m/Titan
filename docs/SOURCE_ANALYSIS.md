# P01 source inventory · 2026-12-18

Reviewed [Titan at 77e91c4](https://github.com/2-0m/Titan/tree/77e91c429afb63e45f2d46be0e648a4272cee7d0). Paths below refer to App-Android-Here/Titan-apk-source.zip unless prefixed with repo.

This is an editable Android project. settings.gradle includes :app, with 13 Java files, manifest, resources, Gradle definitions, C++ glue, Python backend and web UI sources. These are source indicators, not proof of upstream provenance or a successful build.

- MainActivity registers Bridge as TitanNative. Backend.java reads assets/backend.zip. Editing backend/ alone leaves the bundled copy unchanged because build.sh only repacks a missing or empty asset.
- backend/webui/server.py exposes MCP status routes. backend/webui/engine.py offers start_run(chat_id, text, attachments, regen). Repo main.py calls the dependency checker and imports the Web UI. Repo model.py holds model configuration. No academic authorization guarantees were established.
- Keep the original ZIP immutable. Subject to licensing, evaluate the existing Java lifecycle and offline resource loading separately from agent startup. Do not carry agent tools, provider configuration or the bundled server into student navigation. No framework change approved.

## License boundaries

| Material | Evidence and reuse gate |
|---|---|
| Repo root | [LICENSE](../LICENSE) is headed Apache 2.0 but abbreviated. Retain its exact terms, credit and change notices. Clarify scope before redistribution. |
| Android application, build files, APK additions and Web UI | Archive NOTICE assigns Ps-NC-1.0, DarkPs / FanuonAI. Archive LICENSE matches app/src/main/assets/legal/LICENSE, webui/LICENSE and backend/webui/LICENSE byte for byte. See also [repo Web UI terms](../webui/LICENSE). Preserve attribution, terms and modification notices. Obtain separate written permission for commercial use. Confirm the planned deployment qualifies before reuse. |
| Embedded agent excluding backend/webui | NOTICE assigns Apache 2.0 via LICENSES/Apache-2.0.txt. Preserve notices and identify modifications. |
| Dependencies, models, fonts and artwork | Separate rights per NOTICE. Inventory exact resolved versions and asset origins before inclusion. Distribution clearance remains pending. |

See [build evidence](BUILD_GUIDE.md) and [security review](SECURITY_AUDIT.md).
