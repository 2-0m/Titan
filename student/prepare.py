"""Select the student app in a disposable P01 build; never edit the archive."""
import shutil
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / 'docs'))
from stage_titan import stage

build = Path(sys.argv[1]).resolve()
stage(root.parent / 'App-Android-Here/Titan-apk-source.zip', build)
settings = build / 'settings.gradle'
with settings.open('a', encoding='utf8') as out:
    out.write("\ninclude ':student'\nproject(':student').projectDir = new File(settingsDir, 'student')\n")
# Stage editable sources into the same Gradle project as the original :app.
shutil.copytree(root / "src", build / "student/src")
shutil.copyfile(root / "build.gradle", build / "student/build.gradle")
