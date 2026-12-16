"""Collect upstream notices and SBOMs from distributions used in a frozen CLI."""

import json
import shutil
from collections.abc import Iterable
from importlib.metadata import Distribution
from pathlib import Path

NOTICE_PREFIXES = ("LICENSE", "LICENCE", "COPYING", "NOTICE", "COPYRIGHT")


def collect_notices(
    bundled_sources: Iterable[str],
    installed: Iterable[Distribution],
    destination: Path,
) -> None:
    """Copy notices and SBOMs for distributions represented in the bundle."""
    sources = {Path(source).resolve() for source in bundled_sources}
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)

    for distribution in installed:
        if distribution.name == "twinkly-wall":
            continue
        files = distribution.files or []
        if not any(Path(distribution.locate_file(file)).resolve() in sources for file in files):
            continue
        notice_dir = destination / f"{distribution.name}-{distribution.version}"
        for file in files:
            if file.is_absolute() or ".." in file.parts:
                continue
            in_wheel_metadata = any(
                parent.name in {"licenses", "sboms"} and parent.parent.name.endswith(".dist-info")
                for parent in file.parents
            )
            if in_wheel_metadata or file.name.upper().startswith(NOTICE_PREFIXES):
                target = notice_dir / file
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(distribution.locate_file(file), target)


def include_rust_source_notices(wheel_notices: Path, source_notices: Path) -> None:
    """Archive the source notices verified against the bundled wheel's Rust inventory."""
    (sbom_path,) = wheel_notices.glob("*.dist-info/sboms/pydantic-core.cyclonedx.json")
    sbom = json.loads(sbom_path.read_bytes())
    manifest = json.loads((source_notices / "manifest.json").read_bytes())
    expected = {(item["name"], item["version"], item["sha256"]) for item in manifest["components"]}
    actual = {
        (item["name"], item["version"], digest["content"])
        for item in sbom["components"]
        for digest in item["hashes"]
        if digest["alg"] == "SHA-256"
    }
    if expected != actual:
        raise ValueError("The reviewed Rust notices do not match the Pydantic Core wheel SBOM.")
    shutil.copytree(source_notices, wheel_notices / "rust-source-notices")
