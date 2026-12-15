#!/usr/bin/env bash
# Package a Linux executable after the platform entry point has checked the host.
set -euo pipefail

platform="${1:?Expected the release platform}"
shift
uv sync --locked --no-dev --group build "$@"
uv run --locked --no-sync pyinstaller --clean --noconfirm packaging/twinkly-cli.spec

version="$(PYTHONPATH=src uv run --locked --no-sync python -c 'from twinkly_wall import __version__; print(__version__)')"
bash scripts/package_cli_binary.sh "$platform" "$version"
