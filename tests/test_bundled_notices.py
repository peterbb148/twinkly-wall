"""Verify that native archive notices follow the actual bundle inputs."""

from importlib.metadata import distributions
from pathlib import Path

from scripts.bundled_notices import collect_notices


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
