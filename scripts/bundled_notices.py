"""Collect upstream notices and SBOMs from distributions used in a frozen CLI."""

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
