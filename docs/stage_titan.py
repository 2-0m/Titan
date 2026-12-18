"""Stage the audited Titan project in a fresh directory. Run with python -I."""
import hashlib
import io
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inspect_titan import inspect_zip

ORIGINAL = "30e830d8c3779811682cfa9dfe3b92ff63a111a629c3214787807ea694ef555a"
ASSET = "app/src/main/assets/backend.zip"


def pack(tree):
    stream = io.BytesIO()
    with ZipFile(stream, "w") as archive:
        for name, data in sorted(tree.items()):
            entry = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)
    return stream.getvalue()


def stage(src, dest):
    with src.open("rb") as f:
        data = f.read(16212357)
    if hashlib.sha256(data).hexdigest() != ORIGINAL:
        raise ValueError("Unreviewed source archive")
    files, errors = inspect_zip(data)
    if errors:
        raise ValueError("Invalid source")
    tree = {k[8:]: v for k, v in files.items() if k.startswith("backend/")}
    original, errors = inspect_zip(files[ASSET])
    if original != tree or len(tree) != 1183:
        raise ValueError("Original payload mismatch")
    # Only the hash-pinned archive's known directory anomalies are tolerated.
    if any(not e.startswith("Overlapped entries:") or "/'" not in e for e in errors):
        raise ValueError("Unexpected backend ZIP error")
    files[ASSET] = pack(tree)
    rebuilt, errors = inspect_zip(files[ASSET])
    if errors or rebuilt != tree or pack(rebuilt) != files[ASSET]:
        raise ValueError("Repack verification failed")
    # CSTE Student P01: preserve API 29+ style and the exact night-mode values.
    styles = "app/src/main/res/values/styles.xml"
    item = b'        <item name="android:forceDarkAllowed">false</item>\n'
    activity = "app/src/main/java/com/dark/ps/MainActivity.java"
    old = b'"dark".equals(t) ? 2 : "light".equals(t) ? 1 : 0);'
    new = (b'"dark".equals(t) ? android.app.UiModeManager.MODE_NIGHT_YES :\n'
           b'                "light".equals(t) ? android.app.UiModeManager.MODE_NIGHT_NO :\n'
           b'                android.app.UiModeManager.MODE_NIGHT_AUTO);')
    if files[styles].count(item) != 1 or files[activity].count(old) != 1:
        raise ValueError("Unexpected theme inputs")
    files["app/src/main/res/values-v29/styles.xml"] = files[styles]
    files[styles] = files[styles].replace(item, b"")
    files[activity] = files[activity].replace(old, new)
    dest.mkdir(mode=0o700, exist_ok=False)
    for name, content in files.items():
        path = dest / name
        if not path.resolve().is_relative_to(dest.resolve()):
            raise ValueError("Path escaped stage")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(content)
    print("Verified", len(tree), "backend files")


if __name__ == "__main__":
    stage(Path(sys.argv[1]), Path(sys.argv[2]))
