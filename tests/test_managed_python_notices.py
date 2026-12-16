"""Verify matching native runtime notices and recorded upstream provenance."""

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from scripts.managed_python_notices import include_managed_python_notices


@pytest.mark.parametrize(
    ("platform", "identifier", "matched"),
    [
        ("linux", "sha256", True),
        ("linux", "unknown", False),
        ("darwin", "macho-uuid:abcd", True),
        ("darwin", "macho-uuid:unknown", False),
        ("darwin", "no ARM64 UUID", False),
    ],
)
def test_include_managed_python_notices(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, platform: str, identifier: str, matched: bool
) -> None:
    """Only copy the source notices for the exact libpython fingerprint."""
    archive_name = "libpython3.11.dylib" if platform == "darwin" else "libpython3.11.so.1.0"
    binary = tmp_path / archive_name
    binary.write_bytes(b"test runtime")
    fingerprint = f"sha256:{hashlib.sha256(binary.read_bytes()).hexdigest()}"
    source = tmp_path / "source"
    source.mkdir()
    notice = b"upstream notice\n"
    (source / "NOTICE.txt").write_bytes(notice)
    build = {"cpython_version": "3.11.16", "build": "20260814"}
    (source / "manifest.json").write_text(
        json.dumps(
            {
                "builds": {fingerprint: build, "macho-uuid:abcd": build}
                if identifier != "unknown"
                else {},
                "license_files": {},
            }
        )
    )
    description = (
        f"UUID: {identifier.removeprefix('macho-uuid:')} (arm64) {binary}\n"
        if identifier.startswith("macho-uuid:")
        else ""
    )
    monkeypatch.setattr(subprocess, "check_output", lambda *args, **kwargs: description)
    output = tmp_path / "archive"
    include_managed_python_notices(
        [(archive_name, str(binary), "BINARY")], source, output, platform
    )
    if matched:
        assert (output / "NOTICE.txt").read_bytes() == notice
        provenance = json.loads((output / "provenance.json").read_bytes())
        assert provenance["fingerprint"] == (identifier if platform == "darwin" else fingerprint)
        assert provenance["cpython_version"] == "3.11.16"
    else:
        assert not output.exists()


def test_no_matching_binary_does_not_add_managed_notices(tmp_path: Path) -> None:
    """Leave packages without a libpython entry alone."""
    output = tmp_path / "archive"
    include_managed_python_notices(
        [("libexample.so", "/tmp/libexample.so", "BINARY")], tmp_path, output, "linux"
    )
    assert not output.exists()


def test_upstream_notice_ranges_preserve_original_bytes() -> None:
    """Verify every bundled Astral license text matches the recorded SHA-256."""
    source = Path(__file__).resolve().parents[1] / "packaging/python-build-standalone-notices"
    manifest = json.loads((source / "manifest.json").read_bytes())
    texts = (source / "NOTICE.txt").read_bytes()
    assert len(manifest["license_files"]) == 19
    for item in manifest["license_files"].values():
        offset = item["offset"]
        raw = texts[offset : offset + item["bytes"]]
        assert hashlib.sha256(raw).hexdigest() == item["sha256"]
