# P01 dependency review · 2026-12-18

Scope: direct declarations in the pinned archive. Retain [the original license boundaries](SOURCE_ANALYSIS.md), including Ps-NC-1.0, attribution, NOTICE and the Apache text. The stager preserves legal assets and all backend payloads. No commercial permission or redistribution clearance is inferred.

## JVM, Android and tools

| Declaration | Upstream license reference |
|---|---|
| AndroidX AppCompat 1.7.0 and Core 1.13.1 | [AndroidX Apache-2.0](https://github.com/androidx/androidx/blob/androidx-main/LICENSE.txt) |
| Lottie 6.4.1 | [Apache-2.0](https://github.com/airbnb/lottie-android/blob/master/LICENSE) |
| Java-WebSocket 1.5.7 | [MIT](https://github.com/TooTallNate/Java-WebSocket/blob/master/LICENSE) |
| Kotlin stdlib JDK 7/8 substitution 1.8.22 | [Apache-2.0](https://github.com/JetBrains/kotlin/blob/master/license/LICENSE.txt) |
| [Gradle](https://github.com/gradle/gradle/blob/master/LICENSE) 8.7, [Android Gradle Plugin](https://android.googlesource.com/platform/tools/base/+/refs/heads/mirror-goog-studio-main/NOTICE) 8.5.2 | Apache-2.0 projects, preserve component exceptions |
| [Chaquopy](https://github.com/chaquo/chaquopy) 16.0.0 | [MIT upstream](https://github.com/chaquo/chaquopy/blob/master/LICENSE.txt). Check release license and packaged native dependencies separately from [Python 3.12](https://docs.python.org/3.12/license.html) |
| [Android SDK 34](https://developer.android.com/studio/terms), [Temurin 17](https://adoptium.net/about/) | Build environment only. Do not bundle SDK or JDK. |
| [esbuild](https://github.com/evanw/esbuild/blob/main/LICENSE.md) ^0.25.0 | MIT. Frontend rebuild not invoked. |

## Python declarations

These are upstream project-level indicators. Only huggingface_hub is version-pinned by upstream. Check the actual selected wheel, license files and bundled libraries before distribution. Android wheels can lag PyPI.

| Package | Published license indicator |
|---|---|
| [requests](https://pypi.org/project/requests/) | Apache-2.0 |
| [cryptography](https://pypi.org/project/cryptography/) | Apache-2.0 OR BSD-3-Clause |
| [psutil](https://pypi.org/project/psutil/) | BSD-3-Clause |
| [Pillow](https://pypi.org/project/pillow/) | MIT-CMU, check codecs separately |
| [websocket-client](https://pypi.org/project/websocket-client/) | Apache-2.0 |
| [beautifulsoup4](https://pypi.org/project/beautifulsoup4/) | MIT |
| [chardet](https://pypi.org/project/chardet/) | Version-sensitive. Check legacy LGPL vs newer 0BSD before relying on either. |
| [pathspec](https://pypi.org/project/pathspec/) | MPL-2.0, check file-level obligations |
| [huggingface_hub 0.29.3](https://pypi.org/project/huggingface-hub/0.29.3/) | Apache-2.0. Does not grant model rights. |

## Observed resolution

[Baseline run 2](https://github.com/2-0m/Titan/actions/runs/50207180104) reported the following installation sets. The second ABI reuses common packages. This is an observation, not a lockfile.

~~~text
Pillow-11.0.0 beautifulsoup4-4.15.0 certifi-2026.11.20 cffi-1.17.1 chaquopy-freetype-2.9.1 chaquopy-libffi-3.3 chaquopy-libjpeg-1.5.3 chaquopy-libyaml-0.2.5 chardet-7.7.0 charset-normalizer-3.5.3 cryptography-42.0.8 filelock-4.6.2 fsspec-2026.9.0 huggingface-hub-0.29.3 idna-3.22 packaging-26.4 pathspec-1.1.1 psutil-7.1.3 pycparser-3.12 pyyaml-6.0.3 requests-2.34.2 soupsieve-4.1.5 tqdm-4.70.2 typing-extensions-4.16.0 urllib3-2.8.1 websocket-client-1.9.2
PyYAML-6.0.3 cffi-1.17.1 chaquopy-freetype-2.9.1 chaquopy-libffi-3.3 chaquopy-libjpeg-1.5.3 chaquopy-libyaml-0.2.5 cryptography-42.0.8 pillow-11.0.0 psutil-7.1.3
~~~

[JUnit 4.13.2](https://github.com/junit-team/junit4/blob/main/LICENSE-junit.txt) is EPL-1.0, test scope only. Its [Hamcrest Core](https://github.com/hamcrest/JavaHamcrest/blob/master/LICENSE) dependency uses BSD terms. Neither is an app runtime dependency.

## Wheel license metadata

[Run 3](https://github.com/2-0m/Titan/actions/runs/50207544621) reported the following from dist-info. This includes build tooling. Presence in a build directory does not imply inclusion in the APK.

| Distribution | Reported terms |
|---|---|
| attrs-23.1.0 | MIT |
| beautifulsoup4-4.15.0 | MIT License |
| certifi-2026.11.20 | MPL-2.0 |
| cffi-1.17.1 | MIT |
| chardet-7.7.0 | 0BSD |
| charset_normalizer-3.5.3 | MIT |
| cryptography-42.0.8 | Apache-2.0 OR BSD-3-Clause |
| filelock-4.6.2 | MIT |
| fsspec-2026.9.0 | BSD-3-Clause |
| huggingface_hub-0.29.3 | Apache |
| idna-3.22 | BSD-3-Clause |
| packaging-26.4 | Apache-2.0 OR BSD-2-Clause |
| pillow-11.0.0 | MIT-CMU |
| pip-20.1 | MIT |
| psutil-7.1.3 | BSD-3-Clause |
| pycparser-3.12 | BSD-3-Clause |
| pyyaml-6.0.3 | MIT |
| requests-2.34.2 | Apache-2.0 |
| soupsieve-4.1.5 | MIT |
| tqdm-4.70.2 | MPL-2.0 AND MIT |
| typing_extensions-4.16.0 | PSF-2.0 |
| urllib3-2.8.1 | MIT |
| websocket_client-1.9.2 | Apache-2.0 |
| wheel-0.37.0 | MIT |

The selected chardet wheel reports 0BSD. Preserve full notices, including MPL-covered packages. Native FreeType, libffi, JPEG and YAML bundles require separate notice verification. Do not infer their licenses from Python wrappers.

## Outstanding checks

Collect the resolved debug runtime graph, wheel METADATA and notices for both ABIs. Compare hashes before locking versions. Review Inter, Source Serif 4, JetBrains Mono, Lora, Noto Arabic families and DejaVu subsets in app/src/main/assets/www/fonts against their exact font licenses. The included README lists origins but does not prove notice completeness. Check icons, animations and optional voice/model assets separately. No dependency was silently removed or upgraded.
