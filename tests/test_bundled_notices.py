"""Verify that native archive notices follow the actual bundle inputs."""

import hashlib
import json
from importlib.metadata import distributions
from pathlib import Path

import pytest

from scripts.bundled_notices import collect_notices, include_rust_source_notices


def test_collect_notices_copies_only_bundled_distributions(tmp_path: Path) -> None:
    """Preserve notice paths and remove files from previous builds."""
    site = tmp_path / "site"
    for package in ("included", "excluded", "twinkly-wall"):
        info = site / f"{package}-1.dist-info"
        info.mkdir(parents=True)
        (info / "METADATA").write_text(f"Name: {package}\nVersion: 1\n")
        module = f"{package}.py"
        notice = f"{info.name}/licenses/terms/exception.md"
        vendor = f"{package}/_vendor/NOTICE"
        readme = f"{package}/README.md"
        sbom = f"{info.name}/sboms/components.cdx.json"
        for relative in (module, notice, vendor, readme, sbom):
            source = site / relative
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_text(relative)
        records = (module, notice, vendor, readme, sbom, "../LICENSE")
        (info / "RECORD").write_text("".join(f"{relative},,\n" for relative in records))

    destination = tmp_path / "notices"
    destination.mkdir()
    (destination / "stale").touch()
    collect_notices(
        [str(site / "included.py"), str(site / "twinkly-wall.py")],
        distributions(path=[str(site)]),
        destination,
    )

    expected = {
        "included-1.dist-info/licenses/terms/exception.md",
        "included-1.dist-info/sboms/components.cdx.json",
        "included/_vendor/NOTICE",
    }
    notice_dir = destination / "included-1"
    copied = {str(file.relative_to(notice_dir)) for file in notice_dir.rglob("*") if file.is_file()}
    assert copied == expected
    for relative in expected:
        assert (notice_dir / relative).read_bytes() == (site / relative).read_bytes()
    assert {file.name for file in destination.iterdir()} == {"included-1"}


def test_collect_notices_creates_directory_without_previous_build(tmp_path: Path) -> None:
    """Create the output directory on a clean build with no matching sources."""
    destination = tmp_path / "notices"
    collect_notices([], [], destination)
    assert destination.is_dir()
    assert not list(destination.iterdir())


def test_rust_notices_match_the_wheel_inventory(tmp_path: Path) -> None:
    """Copy the matching source records and reject an unreviewed crate version."""
    wheel_dir = tmp_path / "wheel"
    sbom = wheel_dir / "pydantic_core-1.dist-info/sboms/pydantic-core.cyclonedx.json"
    sbom.parent.mkdir(parents=True)
    sbom.write_text(
        json.dumps(
            {
                "components": [
                    {
                        "name": "example",
                        "version": "2",
                        "hashes": [{"alg": "SHA-256", "content": "expected"}],
                    }
                ]
            }
        )
    )
    sources = tmp_path / "sources"
    sources.mkdir()
    manifest = sources / "manifest.json"
    component = {"name": "example", "version": "2", "sha256": "expected"}
    manifest.write_text(json.dumps({"components": [component]}))
    (sources / "NOTICE.txt").write_bytes(b"Original source notice.")
    include_rust_source_notices(wheel_dir, sources)
    assert (wheel_dir / "rust-source-notices/NOTICE.txt").read_bytes() == b"Original source notice."
    assert (wheel_dir / "rust-source-notices/manifest.json").read_bytes() == manifest.read_bytes()

    component["version"] = "3"
    manifest.write_text(json.dumps({"components": [component]}))
    with pytest.raises(ValueError, match="do not match the Pydantic Core wheel SBOM"):
        include_rust_source_notices(wheel_dir, sources)


def test_published_rust_notice_ranges_preserve_original_bytes() -> None:
    """Verify every recorded license file maps to an intact source text."""
    root = Path(__file__).resolve().parents[1]
    snapshot = root / "packaging/pydantic-core-2.50.5"
    manifest = json.loads((snapshot / "manifest.json").read_bytes())
    original_texts = (snapshot / "NOTICE.txt").read_bytes()
    referenced = {digest for item in manifest["components"] for digest in item["notices"].values()}
    assert len(manifest["components"]) == 101
    assert referenced == set(manifest["notice_text_ranges"])
    for digest, location in manifest["notice_text_ranges"].items():
        offset = location["offset"]
        raw = original_texts[offset : offset + location["bytes"]]
        assert hashlib.sha256(raw).hexdigest() == digest
