"""Reproduce the first-card walkthrough from its published examples."""

import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def test_first_card_tutorial(tmp_path: Path) -> None:
    """Verify the documented registration, tests, and both CLI previews."""
    guide = (ROOT / "docs/FIRST_CARD.md").read_text()
    card, registration, focused_test, catalog_assertion = re.findall(
        r"```python\n(.*?)```", guide, re.S
    )
    (playlist,) = re.findall(r"```yaml\n(.*?)```", guide, re.S)
    terminal, gif = re.findall(r"```bash\n(.*?)```", guide, re.S)

    source = tmp_path / "src"
    shutil.copytree(
        ROOT / "src/twinkly_wall",
        source / "twinkly_wall",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    cards = source / "twinkly_wall/cards"
    (cards / "tutorial_dot.py").write_text(card)
    registry = cards / "__init__.py"
    code = registry.read_text()
    anchor = "from .twinklysay import TwinklysayCard"
    if registration.rstrip() not in code.splitlines():
        assert anchor in code
        code = code.replace(anchor, registration + anchor, 1)
    export = '    "TutorialDotCard",'
    if export not in code.splitlines():
        assert "__all__ = [" in code
        code = code.replace("__all__ = [", f"__all__ = [\n{export}", 1)
    registry.write_text(code)

    (tmp_path / "tutorial-cards.yaml").write_text(playlist)
    (tmp_path / "test_tutorial_dot.py").write_text(focused_test)
    cli_tests = (ROOT / "tests/test_cli.py").read_text()
    old_assertion = (
        '    assert adaptive.output.splitlines() == ["Registered cards:", '
        '" - orientation_test [adaptive]"]'
    )
    catalog_assertion = catalog_assertion.rstrip()
    if old_assertion in cli_tests:
        cli_tests = cli_tests.replace(old_assertion, catalog_assertion, 1)
    assert catalog_assertion in cli_tests
    (tmp_path / "test_cli.py").write_text(cli_tests)

    env = {
        "HOME": str(tmp_path),
        "PATH": os.defpath,
        "PYTHONPATH": str(source),
        "PYTHONIOENCODING": "utf-8",
        "TERM": "dumb",
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
    }

    def run(*argv: str) -> str:
        """Run an isolated command and expose its output if it fails."""
        result = subprocess.run(
            argv, cwd=tmp_path, env=env, capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 0, result.stdout + result.stderr
        return result.stdout

    results = run(
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "test_tutorial_dot.py",
        "test_cli.py::test_card_layout_filter_preserves_playlist_ids",
    )
    assert "3 passed" in results

    cli = str(Path(sys.executable).with_name("twinkly-cli"))
    for block in (terminal, gif):
        for command in block.replace("\\\n", "").splitlines():
            args = shlex.split(command)
            assert args[:4] == ["uv", "run", "--locked", "twinkly-cli"]
            if "--gif" in args:
                output = args.index("--gif") + 1
                args[output] = Path(args[output]).name
            assert run(cli, *args[4:]).strip()

    for name, dimensions in (("landscape", (400, 80)), ("portrait", (80, 400))):
        with Image.open(tmp_path / f"tutorial-dot-{name}.gif") as image:
            assert image.format == "GIF"
            assert image.size == dimensions
            assert image.n_frames == 3
