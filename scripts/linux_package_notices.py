"""Collect copyright files for OS packages represented in a Linux CLI bundle."""

import re
import shutil
import subprocess
from collections.abc import Iterable
from pathlib import Path

SYSTEM_LIBRARY_ROOTS = (Path("/usr/lib"), Path("/lib"))
COMMON_LICENSE = re.compile(r"/usr/share/common-licenses/([A-Za-z0-9][A-Za-z0-9.-]*)")


def package_owners(source: Path) -> set[str]:
    """Look up a library across both spellings of a merged /usr path."""
    paths = {source, source.resolve()}
    for path in tuple(paths):
        for root, alias in zip(SYSTEM_LIBRARY_ROOTS, reversed(SYSTEM_LIBRARY_ROOTS)):
            if path.is_relative_to(root):
                paths.add(alias / path.relative_to(root))
    result = subprocess.run(
        ["dpkg-query", "--search", "--", *sorted(str(path) for path in paths)],
        capture_output=True,
        text=True,
    )
    if result.returncode not in (0, 1):
        result.check_returncode()
    owners = set()
    for line in result.stdout.splitlines():
        packages, _, installed_file = line.partition(": ")
        if installed_file and Path(installed_file) in paths:
            owners.update(packages.split(", "))
    if not owners:
        raise RuntimeError(f"No installed package owns the bundled system file {source}")
    return owners


def collect_linux_notices(
    bundled_binaries: Iterable[tuple[str, str, str]],
    destination: Path,
    *,
    share: Path = Path("/usr/share"),
) -> None:
    """Copy package copyright files and list their compiled bundle inputs."""
    destination.mkdir()
    packages = {}
    manifest = ["bundle_path\tpackage\tversion"]
    for name, filename, _ in sorted(bundled_binaries):
        source = Path(filename)
        if not any(source.is_relative_to(root) for root in SYSTEM_LIBRARY_ROOTS):
            continue
        for package in sorted(package_owners(source)):
            if package not in packages:
                packages[package] = subprocess.check_output(
                    ["dpkg-query", "--show", "--showformat=${Version}", "--", package],
                    text=True,
                )
                copyright_file = share / "doc" / package.split(":")[0] / "copyright"
                target = destination / package / "copyright"
                target.parent.mkdir()
                shutil.copyfile(copyright_file, target)
                licenses = {name.rstrip(".") for name in COMMON_LICENSE.findall(target.read_text())}
                for license_name in sorted(licenses):
                    common_destination = destination / "common-licenses"
                    common_destination.mkdir(exist_ok=True)
                    shutil.copyfile(
                        share / "common-licenses" / license_name, common_destination / license_name
                    )
            manifest.append(f"{name}\t{package}\t{packages[package]}")
    (destination / "contents.tsv").write_text("\n".join(manifest) + "\n")
