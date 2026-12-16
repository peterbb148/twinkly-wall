# PyInstaller bundles the Python runtime, embedded bitmap fonts, and dependency data.
# User settings and images remain external; never embed local config/settings.yaml.
import sys
from importlib.metadata import distributions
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
)
collect_notices = run_path(str(root / "scripts" / "bundled_notices.py"))["collect_notices"]
collect_notices(
    (source for entries in (a.scripts, a.pure, a.binaries, a.datas) for _, source, _ in entries),
    distributions(),
    Path(workpath) / "third-party-notices",
)
copyfile(
    Path(get_path("stdlib")) / "LICENSE.txt",
    Path(workpath) / "PYTHON-LICENSE.txt",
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
