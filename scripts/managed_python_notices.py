"""Preserve upstream notices when the actual libpython matches a verified build."""

import hashlib
import json
import re
import shutil
import subprocess
from collections.abc import Iterable
from pathlib import Path

LIBPYTHON = re.compile(r"libpython[0-9]+\.[0-9]+(?:\.dylib|\.so(?:\.[0-9]+)*)")


def include_managed_python_notices(
    bundled_binaries: Iterable[tuple[str, str, str]],
    source: Path,
    destination: Path,
    platform: str,
) -> None:
    """Copy the upstream notice set and provenance for an identified runtime."""
    library = next(
        (
            Path(filename)
            for name, filename, kind in bundled_binaries
            if kind == "BINARY" and LIBPYTHON.fullmatch(Path(name).name)
        ),
        None,
    )
    if library is None:
        return
    if platform == "darwin":
        description = subprocess.check_output(["dwarfdump", "--uuid", str(library)], text=True)
        uuid = re.search(r"^UUID: (\S+) \(arm64\)", description, flags=re.MULTILINE)
        if uuid is None:
            return
        fingerprint = f"macho-uuid:{uuid[1].lower()}"
    else:
        with library.open("rb") as binary:
            fingerprint = f"sha256:{hashlib.file_digest(binary, 'sha256').hexdigest()}"
    manifest = json.loads((source / "manifest.json").read_bytes())
    build = manifest["builds"].get(fingerprint)
    if build is None:
        return
    destination.mkdir()
    shutil.copyfile(source / "NOTICE.txt", destination / "NOTICE.txt")
    provenance = {
        "fingerprint": fingerprint,
        **build,
        "license_files": manifest["license_files"],
    }
    (destination / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
