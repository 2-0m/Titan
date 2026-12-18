# Student preview verification · 2026-12-18

## Isolation decision

The original application creates a service and binds a privileged bridge to a WebView. Removing selected buttons would leave the original startup path available. Instead the same staged Gradle project now contains an independently editable :student module alongside :app. The baseline app, backend bytes and engine remain preserved. No app runtime dependency exists between the two modules. There is no remote tool, model, upload client, secret, login provider or administrative command in :student. Only platform UI, local preferences, the system document picker and PDF renderer are used. The file picker requests local providers only. The student process holds no persistent URI grants. Guest tasks remain visible to other users of the same device.

## Review of prior lint findings

[Upstream P01 run](https://github.com/2-0m/Titan/actions/runs/50207986080) reviewed all 32 warnings by category:

| Count | Category | Disposition |
|---|---|---|
| 20 + 1 | IconLauncherShape, IconMissingDensityFolder | Original bitmap launcher icons remain in :app. Student uses an original vector. Review adaptive masks before release. |
| 2 | DefaultLocale | Student dates use explicit Arabic or English locale. Check machine-oriented string normalization separately before engine reuse. |
| 2 | GradleDependency | Keep baseline versions pinned for comparison. Student has no AndroidX runtime dependency. |
| 1 each | InlinedApi, ObsoleteSdkInt | Review upstream API guards before reusing platform code. Smoke coverage on API 34 does not certify older devices. |
| 1 each | SetJavaScriptEnabled, IntentReset | No WebView or incoming share handler in :student. Document selection uses an explicit PDF MIME filter. |
| 1 | DataExtractionRules | Backup disabled. Student also excludes shared preferences from cloud and device transfer. |
| 1 | UnusedResources | Upstream assets remain in :app only. |
| 1 | OldTargetApi | Preserve the requested SDK 34 baseline. Revisit target and behavior changes before release. |

These are dispositions for the preview. Original application findings were not silently suppressed.

## Rights and delivery

The [upstream license](../webui/LICENSE) sections 2–7 cover noncommercial adaptation, branding and attribution. The original [Titan](https://github.com/dark-ps/Titan) remains attributed to DarkPs / FanuonAI. Account credits identify the adaptation, original work and terms. Android SDK tools are build inputs only. No third-party fonts, original bundled animations, provider clients, original UI or model weights are redistributed in this preview. JUnit is test-only. This is a private noncommercial review, not a commercial clearance or a public release. Recheck any additional assets before distribution.

The temporary review certificate is public. Its private counterpart is never sent to the repository or runner. The workflow seals the APK for transport only after successful verification. The signed APK remains unmodified after decryption. No public release or unencrypted artifact is created.

## Verified build

[Android 14 run](https://github.com/2-0m/Titan/actions/runs/50276381181) passed on the student target with no lint errors and one OldTargetApi warning. The single-APK preview includes both languages. The tested package contained only the Gradle metadata, two DEX files, manifest, student vector resources, backup rules and compiled resource table. See [PROGRESS.md](../PROGRESS.md) for exact results and untested cases. The one-use public review certificate was removed after private transfer. Routine builds skip the conditional export steps without it.
