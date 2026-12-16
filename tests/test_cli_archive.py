"""Verify what the native archive packager stages for each release target."""

import hashlib
import shutil
import subprocess
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
NOTICE_PATH = "third-party-notices/dependency-1/licenses/NOTICE"
NOTICE_BYTES = b"example upstream notice\n"
PYTHON_LICENSE_BYTES = b"example Python license\n"


@pytest.fixture
def package_tree(tmp_path: Path) -> Path:
    """Prepare a stand-in build tree with the real release input files."""
    for name in (
        "LICENSE",
        "config/cards.example.yaml",
        "config/settings.example.yaml",
        "scripts/package_cli_binary.sh",
        "scripts/smoke_binary.py",
    ):
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    binary = tmp_path / "dist/twinkly-cli"
    binary.parent.mkdir()
    binary.write_bytes(b"test executable")
    binary.chmod(0o755)
    notice = tmp_path / "build/twinkly-cli" / NOTICE_PATH
    notice.parent.mkdir(parents=True)
    notice.write_bytes(NOTICE_BYTES)
    (tmp_path / "build/twinkly-cli/PYTHON-LICENSE.txt").write_bytes(PYTHON_LICENSE_BYTES)
    return tmp_path


@pytest.mark.parametrize("platform", ["darwin-arm64", "ubuntu-arm64", "raspberry-pi-arm64"])
def test_archive_contains_project_license_and_notices(package_tree: Path, platform: str) -> None:
    """Check the license, notice files, executable and checksum for each target."""
    subprocess.run(
        ["bash", "scripts/package_cli_binary.sh", platform, "0.2.3"],
        cwd=package_tree,
        check=True,
        capture_output=True,
        text=True,
    )
    archive = package_tree / f"dist/twinkly-cli-0.2.3-{platform}.tar.gz"
    sidecar = archive.with_suffix(".gz.sha256")
    assert sidecar.read_text().split() == [
        hashlib.sha256(archive.read_bytes()).hexdigest(),
        archive.name,
    ]
    with tarfile.open(archive, "r:gz") as payload:
        license_file = payload.extractfile("./LICENSE")
        assert license_file is not None
        assert license_file.read() == (ROOT / "LICENSE").read_bytes()
        python_license = payload.extractfile("./PYTHON-LICENSE.txt")
        assert python_license is not None
        assert python_license.read() == PYTHON_LICENSE_BYTES
        notice_file = payload.extractfile(f"./{NOTICE_PATH}")
        assert notice_file is not None
        assert notice_file.read() == NOTICE_BYTES
        assert not any(Path(name).name.startswith("._") for name in payload.getnames())
        assert payload.getmember("./twinkly-cli").mode & 0o111
        assert payload.getmember("./examples/cards.example.yaml").isfile()
        assert payload.getmember("./examples/settings.example.yaml").isfile()
        assert ("./checks/smoke_binary.py" in payload.getnames()) == (platform == "darwin-arm64")
