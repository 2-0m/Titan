# CSTE Student · P03

Editable source lives in student/src. Use the existing Titan Gradle project alongside its untouched :app module. The student launcher has a separate preview application ID. The original application starts a Python service, registers a JavaScript bridge and exposes file sharing. Keeping those components out of the student process avoids privileged startup and avoids packaging the original proprietary assets. The Android Gradle plugin, Java level, SDK levels and upstream source staging remain shared.

## Local debug build

Use a clean destination outside the checkout and the [P01 prerequisites](../docs/BUILD_GUIDE.md). From the repository root on Linux with Python 3.12, JDK 17, Gradle 8.7 and Android platform/build-tools 34 installed:

~~~sh
stage="$(mktemp -d)/titan"
python -I student/prepare.py "$stage"
cd "$stage"
gradle --no-daemon --continue :student:assembleDebug :student:testDebugUnitTest :student:lintDebug
adb install student/build/outputs/apk/debug/student-debug.apk
adb shell am start -W -n app.cste.student.preview.p03/app.cste.student.StudentActivity
~~~

Edit the tracked student sources, then stage into a new temporary directory for each build. Do not edit the ZIP. An existing preview signed by a different temporary debug key cannot be upgraded in place. Uninstallation removes local tasks. Do not remove a user's installation without consent.

## Source map

- StudentActivity owns language, theme, guest entry, navigation and screen state. The five tabs expose Home, Schedule, Tasks, Library and Account. Home also opens Notices and Assistant.
- Study contains navigation, week and input logic. Tasks stores a bounded checklist in local guest preferences. Exiting guest mode keeps this shared checklist. The authenticated portal does not read or upload the guest checklist.
- Reader opens one user-selected local PDF with temporary read access. It renders one bounded bitmap at a time without copying files to storage. Rotation closes the reader. There is no sync, catalog, persistent library or PDF analysis yet.
- Schedule uses the device calendar and Saturday week start. No class times, notices, model requests or simulated AI answers are provided.
- The workflow permits INTERNET only, rejects native libraries and assets and checks the debug signature. The smoke test uses a disposable emulator and synthetic input. Never run it against a personal device.

## Department account

Open the department account from login or the guest Account tab. Use only a verified server origin. See [local setup and API](../academic/README.md). HTTPS is mandatory except for the explicit Debug loopback address over USB. No default credential or remote server is shipped. Tokens live only in the non-exported Portal activity. Exiting the active profile requests server logout. Local exit and process death do not revoke a server session. Use My sessions from another login to revoke it.

The authenticated portal is separate from guest screens. The roster importer requires administrative access, an explicit XLSX choice, upload consent, preview and confirmation. The PDF reader has no reference to the API client. The preview ID suffix p03 avoids replacing the prior debug installation or its private data. No session or task migration occurs.

## Noncommercial private review

CSTE Student is a modified preview developed in [Titan by DarkPs / FanuonAI](https://github.com/dark-ps/Titan). The original application remains under [Ps-NC-1.0](../webui/LICENSE). See the [license boundaries](../docs/SOURCE_ANALYSIS.md). Changes include an independent Android UI, local reader, guest checklist and isolated build target. No endorsement is claimed. The preview uses platform APIs and original resources. JUnit is test-only. Do not publish an APK or represent this build as approved for general or commercial distribution.
