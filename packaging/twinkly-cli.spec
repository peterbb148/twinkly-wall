# PyInstaller bundles the Python runtime, embedded bitmap fonts, and dependency data.
# User settings and images remain external; never embed local config/settings.yaml.
import sys
from importlib.metadata import distribution, distributions
from pathlib import Path
from runpy import run_path
from shutil import copyfile
from sysconfig import get_path

root = Path(SPECPATH).parent
a = Analysis(
    [str(root / "packaging" / "entrypoint.py")],
    pathex=[str(root / "src")],
    datas=[],
    hiddenimports=[],
    # The CLI does not use Python's interactive line editor.
    excludes=["readline"],
)
if any(
    Path(name).name.startswith(("readline.", "libreadline.", "libreadline-"))
    for name, _, _ in a.binaries
):
    raise SystemExit("The native CLI bundle unexpectedly contains Readline.")
notice_functions = run_path(str(root / "scripts" / "bundled_notices.py"))
collect_notices = notice_functions["collect_notices"]
notice_directory = Path(workpath) / "third-party-notices"
collect_notices(
    (source for entries in (a.scripts, a.pure, a.binaries, a.datas) for _, source, _ in entries),
    distributions(),
    notice_directory,
)
pydantic_core = distribution("pydantic-core")
notice_functions["include_rust_source_notices"](
    notice_directory / f"{pydantic_core.name}-{pydantic_core.version}",
    root / "packaging" / f"pydantic-core-{pydantic_core.version}",
)
if sys.platform == "linux":
    collect_linux_notices = run_path(str(root / "scripts" / "linux_package_notices.py"))[
        "collect_linux_notices"
    ]
    collect_linux_notices(a.binaries, notice_directory / "linux-packages")
copyfile(
    Path(get_path("stdlib")) / "LICENSE.txt",
    Path(workpath) / "PYTHON-LICENSE.txt",
)
include_managed_notices = run_path(str(root / "scripts" / "managed_python_notices.py"))[
    "include_managed_python_notices"
]
include_managed_notices(
    a.binaries,
    root / "packaging" / "python-build-standalone-notices",
    notice_directory / "python-build-standalone",
    sys.platform,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    name="twinkly-cli",
    console=True,
    target_arch="arm64" if sys.platform == "darwin" else None,
    codesign_identity=None,
    strip=False,
    upx=False,
)
