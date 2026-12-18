# Development progress

## 2026-12-18 — P00: context foundation
- Created persistent context and engineering rules only: AGENTS.md, PROJECT.md, ARCHITECTURE.md, FEATURES.md, ROADMAP.md, DECISIONS.md and this file.
- Verified main branch repository directory listing; Android directory contains Titan-apk-source.zip (16,212,356 bytes). Verified separate root LICENSE and webui/LICENSE exist; Android archive license/buildability still unverified.
- No Android source extraction, application implementation, APK build, database deployment, AI provider setup, or production service has been performed in this phase.
- Build/test status: not run; documentation-only change. No claim of implementation readiness.

## 2026-12-18 — P01 in progress

Added [source and license map](docs/SOURCE_ANALYSIS.md), [security audit](docs/SECURITY_AUDIT.md), [build guide](docs/BUILD_GUIDE.md) and docs/inspect_titan.py. Updated ROADMAP.md and this log. Java/Chaquopy source confirmed. No app or upstream archive changes.

- Get-Command python,java,gradle,adb found only Python on PATH. python --version returned 3.14.3.
- python -I inspect_titan.py Titan-apk-source.zip exited 1 on 11 overlapping embedded directory records. All 1,183 files matched.
- python -I inspect_titan.py trial.zip exited 0 after a local file-only repack. No upstream scripts executed.
- Build, lint, device, offline and authorization tests skipped pending isolated toolchain and package review. No student API tested.

## 2026-12-18 — P01 isolated baseline

- Added [.github/workflows/p01.yml](.github/workflows/p01.yml), [docs/stage_titan.py](docs/stage_titan.py), [docs/BaselineTest.java](docs/BaselineTest.java) and [docs/DEPENDENCIES.md](docs/DEPENDENCIES.md). Updated the [build guide](docs/BUILD_GUIDE.md), architecture, roadmap and this log. Original archive retained unchanged.
- Local checks in work: `python -I stage_titan.py Titan-apk-source.zip baseline1`, repeated with baseline2 and Python 3.12.14 in baseline312, verified 1,183 files and the same asset hash. `python -I stage_titan.py trial.zip reject` refused the altered input as expected. Final fixed312 comparison verified only the backend ZIP, MainActivity and base style changed among existing files. The new values-v29 style matches the original byte for byte.
- Local fallback diagnostic with isolated Gradle home, JBR 21 and Gradle 8.10.2: `gradle --offline --no-daemon --continue --console=plain :app:assembleDebug :app:testDebugUnitTest :app:lintDebug` exited 1 before configuration completed because AGP 8.5.2 was unavailable offline. This was not the reference environment.
- [Run 1](https://github.com/2-0m/Titan/actions/runs/50206995674) failed to find sdkmanager. Fixed via ANDROID_HOME. [Run 2](https://github.com/2-0m/Titan/actions/runs/50207180104) built Debug successfully on Ubuntu 24.04, Java 17, Gradle 8.7, Android SDK 34, Python 3.12 and Chaquopy 16.0.0. Upstream test task reported NO-SOURCE. Lint reported 4 errors and 32 warnings with abortOnError false.
- [Run 3](https://github.com/2-0m/Titan/actions/runs/50207544621) identified NewApi on forceDarkAllowed and three WrongConstant diagnostics. The staging overlay qualifies the style and substitutes equivalent constants. The workflow checks the lint text for errors independently of upstream abortOnError.
- CI command: `gradle --no-daemon --continue --console=plain -PbuildPython="$(command -v python)" :app:assembleDebug :app:testDebugUnitTest :app:lintDebug`.
- [Run 4](https://github.com/2-0m/Titan/actions/runs/50207986080/job/154845141367) at 715305c: BUILD SUCCESSFUL in 1m 31s. Java 17.0.21.1 and Python 3.12.16. Debug assembled, 3 JVM packaging tests passed, 0 skipped, 0 failed. Lint: 0 errors, 32 warnings including WebView JavaScript, backup rules, locale, SDK and icon findings.
- Debug APK on the temporary runner: `/home/runner/work/_temp/titan/app/build/outputs/apk/debug/app-debug.apk`. SHA-256 `b001d99b603dfcc7539444a3a60def7c48f6da44d968ab8039079e6efd06abae`. No binary uploaded or retained after runner teardown. Rebuild using the guide for a local copy.

## 2026-12-18 — P02 student preview

- Added the editable [student module](student/README.md), its resources, build staging, tests and [CI workflow](.github/workflows/student.yml). Updated ROADMAP, FEATURES, DECISIONS and ARCHITECTURE. See [P02 review](docs/P02_REVIEW.md) for the prior 32 lint warnings and private review scope.
- Arabic RTL onboarding, English, dark/light controls, guest-only access, five bottom tabs and seven screens. Guest checklist and local PDF viewing work without an account. No fake login, class data, messaging or AI. The original Titan app remains preserved separately.
- Commands: `python -I student/prepare.py "$RUNNER_TEMP/titan"`, then `gradle --no-daemon --continue --console=plain :student:assembleDebug :student:testDebugUnitTest :student:lintDebug`. Verify with `apksigner verify "$APK"`, `aapt dump permissions "$APK"` and inspect ZIP entries. Test with `adb install "$APK"`, `adb shell am start -W -n app.cste.student.preview/app.cste.student.StudentActivity` and `python student/smoke.py` on a clean API 34 emulator with Wi-Fi and mobile data disabled.
- [First run](https://github.com/2-0m/Titan/actions/runs/50273300352): build passed, emulator could not find its AVD. Pinned the AVD directory. [Second run](https://github.com/2-0m/Titan/actions/runs/50274402093): installed and cold-started successfully, accessibility capture via /dev/tty failed. Switched to an explicit XML dump on the emulator.
- [Third run](https://github.com/2-0m/Titan/actions/runs/50275083678): the emulator reordered characters in the synthetic task. [Fourth run](https://github.com/2-0m/Titan/actions/runs/50275722730): numeric test input succeeded. Corrected the test route from Assistant through Home to Notices.
- [Verified preview run](https://github.com/2-0m/Titan/actions/runs/50276381181/job/155071288838), commit 26cd726e17c4864767ed5860b0110c9bf09447cd: Gradle successful in 44 s, 4 JVM tests passed, zero skipped or failed. Lint 0 errors, 1 OldTargetApi warning for SDK 34. The P01 32-warning count belongs to a separate target. Signature verified, no requested permissions, native libraries or packaged assets. Android 14 emulator install succeeded, cold startup 3818 ms. Offline checks passed for Arabic guest entry, task creation and completion, Library entry point, calendar, Assistant, Notices, Account, English, dark mode, retained completion and guest exit.
- Runner output: `$RUNNER_TEMP/titan/student/build/outputs/apk/debug/student-debug.apk`. Private review copy: `CSTE-Student-0.2-debug.apk`, 39,676 bytes, SHA-256 `be297a288c46ab5953a5e1c72cf3c7558734e8f29aba9b6751d158b529b6d2fe`. The decrypted download passed ZIP validation and matched the tested APK. No plaintext APK on GitHub. Temporary recipient certificate removed after transfer.
- Not tested: physical devices, API 24, actual PDF rendering with a selected document, screen reader, large text and rotation. No account/authorization or AI execution test applies to this isolated client.

## Next action

P02 navigation baseline complete. Before P03 resolve enrollment and permission scope policy. Keep the original engine isolated. Test PDF handling with synthetic valid and malformed documents before expanding the library.
