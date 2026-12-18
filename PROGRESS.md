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

## Next action

P01 baseline complete. P02 not started. Before distribution review remaining warnings, asset rights, native notices and dependency locks. No emulator, device, actual offline startup or authorization tests ran. Do not expose the upstream server. No production services or release credentials used.
