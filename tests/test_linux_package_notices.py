"""Verify system library provenance and exact archived notice inputs."""

import subprocess
from pathlib import Path

import pytest

from scripts import linux_package_notices


def test_collect_linux_notices(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Copy copyright and common license texts for the package owning both entries."""
    share = tmp_path / "share"
    package = share / "doc/libexample"
    package.mkdir(parents=True)
    license_text = "Copyright: Example\nSee /usr/share/common-licenses/LGPL-2.1.\n"
    (package / "copyright").write_text(license_text)
    common = share / "common-licenses"
    common.mkdir()
    (common / "LGPL-2.1").write_bytes(b"common license text")
    lookups = []

    def run(args: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        lookups.append(args)
        source = Path(args[-1])
        return subprocess.CompletedProcess(
            args, 1, f"libexample:arm64: /lib/{source.relative_to('/usr/lib')}\n"
        )

    def check_output(args: list[str], **_kwargs: object) -> str:
        assert args[-1] == "libexample:arm64"
        return "123"

    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr(subprocess, "check_output", check_output)
    output = tmp_path / "notices"
    linux_package_notices.collect_linux_notices(
        [
            ("libexample.so", "/usr/lib/libexample.so", "BINARY"),
            ("libexample.so.1", "/usr/lib/libexample.so.1", "BINARY"),
            ("wheel.so", "/tmp/venv/wheel.so", "EXTENSION"),
        ],
        output,
        share=share,
    )
    assert len(lookups) == 2
    assert "/usr/lib/libexample.so" in lookups[0]
    assert "/lib/libexample.so" in lookups[0]
    assert (output / "libexample:arm64/copyright").read_text() == license_text
    assert (output / "common-licenses/LGPL-2.1").read_bytes() == b"common license text"
    assert (output / "contents.tsv").read_text().splitlines() == [
        "bundle_path\tpackage\tversion",
        "libexample.so\tlibexample:arm64\t123",
        "libexample.so.1\tlibexample:arm64\t123",
    ]


@pytest.mark.parametrize(
    "returncode, error", [(1, RuntimeError), (2, subprocess.CalledProcessError)]
)
def test_package_owner_lookup_failure(
    monkeypatch: pytest.MonkeyPatch, returncode: int, error: type[Exception]
) -> None:
    """Stop when ownership is missing or the package database query fails."""
    monkeypatch.setattr(
        subprocess, "run", lambda args, **kwargs: subprocess.CompletedProcess(args, returncode, "")
    )
    with pytest.raises(error):
        linux_package_notices.package_owners(Path("/usr/lib/libunknown.so"))
