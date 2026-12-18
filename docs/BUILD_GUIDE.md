# P01 baseline · 2026-12-18

From repository root with Python 3.14.3, run the read-only inventory without importing project modules.

~~~sh
python -I docs/inspect_titan.py App-Android-Here/Titan-apk-source.zip
~~~

Expected for audited input: exit 1. Outer SHA-256 30e830d8c3779811682cfa9dfe3b92ff63a111a629c3214787807ea694ef555a, 16,212,356 bytes, 1,555 entries, 30,567,943 bytes expanded. Outer reads passed including CRC, path, link and size checks. Review build.sh and fetch-deps.sh manually.

Embedded SHA-256 fde944d3341f4f74b4d55c7ae4faee728ff5ddcd925448655e164d139e624be8, 1,194 entries, 14,650,854 bytes expanded. Eleven overlapping directory entries including Logos/ and MCP/ rejected. All 1,183 regular files matched backend/ exactly. The checker is an inventory aid, not an extraction sandbox.

## Build inputs

- Android Gradle plugin 8.5.2, Gradle 8.7 referenced in build.sh, no wrapper. Java 17, compile/target SDK 34, min 24, arm64-v8a and x86_64.
- Chaquopy 16.0.0, Python 3.12 via buildPython (default python3). Pip requests, cryptography, psutil, Pillow, websocket-client, beautifulsoup4, chardet, pathspec and huggingface_hub==0.29.3. Most versions float.
- AppCompat 1.7.0, AndroidX Core 1.13.1, Lottie 6.4.1, Java-WebSocket 1.5.7. Frontend build.mjs uses esbuild ^0.25.0. Optional CMake 3.22.1 paths depend on absent Whisper sources or libnode binaries.

## Reproduce the isolated build

See [the workflow](../.github/workflows/p01.yml) and [license inventory](DEPENDENCIES.md). Use a fresh Ubuntu 24.04 runner with Temurin 17, Gradle 8.7, Python 3.12 and an Android SDK with accepted terms. The initial build needs network access for Google Maven, Gradle plugins, Maven Central and Python dependencies. Do not run upstream bootstrap scripts.

~~~bash
set -eu
"$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" 'platforms;android-34' 'build-tools;34.0.0'
repo="$PWD"
stage="$(mktemp -d)/titan"
python -I docs/stage_titan.py App-Android-Here/Titan-apk-source.zip "$stage"
cd "$stage"
install -D "$repo/docs/BaselineTest.java" app/src/test/java/com/dark/ps/BaselineTest.java
echo "dependencies { testImplementation 'junit:junit:4.13.2' }" >> app/build.gradle
gradle --no-daemon --continue --console=plain -PbuildPython="$(command -v python)" :app:assembleDebug :app:testDebugUnitTest :app:lintDebug
sha256sum app/build/outputs/apk/debug/app-debug.apk
~~~

The [stager](stage_titan.py) rejects a changed input or existing destination. Only the known pinned source may have its directory-record errors tolerated. It verifies all payloads, sorts regular paths, fixes timestamps and Unix modes, uses ZIP_STORED and verifies the rebuilt bytes. Two Python 3.14.3 stages and one 3.12.14 stage yielded the same 14,837,424-byte backend.zip with SHA-256 a09f390facd8aa0c330d1972b9f05a912c9c80ce53c2a38e0f0ed264622a4ea4. This guarantee covers the backend asset only. Floating dependencies and temporary debug signing keys affect APK reproducibility.

The runner reports its APK path and hash without uploading application binaries. Paths under RUNNER_TEMP expire with the job. Keep the staged directory when reproducing locally. Never distribute the debug build as a release.

## Staged changes

To reproduce the original source baseline, use [run 2 inputs](https://github.com/2-0m/Titan/tree/c26774cc8bcdb33ca722c05419b926ce6a251c2a) without the test overlay. The current stager additionally copies the original base style to values-v29, omits forceDarkAllowed on API 24–28 and leaves values-v31 intact. MainActivity uses UiModeManager constants for YES, NO and AUTO with unchanged values 2, 1 and 0. No lint suppression was added. The workflow installs [three JVM tests](BaselineTest.java) in the disposable app test source set with JUnit only on the test classpath. The tests cover backend bytes and entry points, legal file identity and local startup assets. No emulator is involved.
