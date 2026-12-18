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

## Isolated retry

No APK built. Java, Gradle and adb were absent from PATH. The embedded package fails preflight. Do not run bootstrap scripts. In a disposable environment stage reviewed sources, rebuild the nested ZIP from sorted backend/ files without directory records, then recheck a temporary outer copy. Require exit 0 and record new hashes. Preserve original notices. Verify toolchain and dependency checksums, prepare an offline cache and run from the staged Gradle root with Python 3.12 on PATH:

~~~sh
gradle --offline --no-daemon :app:assembleDebug :app:testDebugUnitTest :app:lintDebug
~~~

Record failures and actual test counts, then smoke-test launch and offline behavior on a disposable emulator with synthetic data. No release signing.

A local trial using Python zipfile with ZIP_DEFLATED and sorted regular backend/ paths passed the inventory (exit 0, 1,183 files, zero differences). Trial nested SHA-256 7275250f3e027d778681768ba3b28faab1f2ef49253fe81f9398fbb5a0f72826 includes run-specific timestamps. The trial was neither executed nor committed.
