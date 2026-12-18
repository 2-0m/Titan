"""Read-only Titan ZIP inventory. Never extract or execute members."""
import hashlib
import io
from pathlib import Path, PureWindowsPath
import stat
import sys
from zipfile import BadZipFile, ZipFile


def inspect_zip(data):
    if len(data) > 64 * 1024**2:
        raise ValueError("input too large")
    print("bytes", len(data), "sha256", hashlib.sha256(data).hexdigest())
    with ZipFile(io.BytesIO(data)) as archive:
        members = archive.infolist()
        total = sum(i.file_size for i in members)
        print("entries", len(members), "expanded", total)
        if len(members) > 10000 or total > 128 * 1024**2:
            raise ValueError("archive budget exceeded")
        seen = set()
        for i in members:
            name = i.orig_filename
            path = PureWindowsPath(name)
            parts = name.removesuffix("/").split("/")
            if (path.anchor or path in seen or "\\" in name or ":" in name
                    or "\x00" in name or i.flag_bits & 1
                    or any(not p or p.endswith((" ", ".")) for p in parts)
                    or stat.S_IFMT(i.external_attr >> 16) not in
                    (0, stat.S_IFREG, stat.S_IFDIR)):
                raise ValueError(f"unsafe member {name!r}")
            seen.add(path)
            if i.file_size > 32 * 1024**2:
                raise ValueError("oversized member")
            if not i.is_dir() and (i.external_attr >> 16 & 0o111 or
                                   path.suffix.lower() in {".sh", ".bat", ".exe", ".ps1", ".jar"}):
                print("review", ascii(name))
        files = {}
        errors = []
        for i in members:
            try:
                content = archive.read(i)
            except BadZipFile as exc:
                errors.append(str(exc))
                continue
            if not i.is_dir():
                files[i.filename] = content
        if errors:
            print("invalid entries", len(errors), ascii(errors[:2]))
        return files, errors


if __name__ == "__main__":
    with Path(sys.argv[1]).open("rb") as stream:
        source, errors = inspect_zip(stream.read(64 * 1024**2 + 1))
    if errors:
        sys.exit("Invalid outer ZIP")
    packed, errors = inspect_zip(source["app/src/main/assets/backend.zip"])
    tree = {k[8:]: v for k, v in source.items() if k.startswith("backend/")}
    print("source only", len(tree.keys() - packed.keys()))
    print("packed only", len(packed.keys() - tree.keys()))
    print("different", sum(tree[k] != packed[k] for k in tree.keys() & packed.keys()))
    if errors or tree != packed:
        sys.exit("Review backend differences before building")
