#!/usr/bin/env bash
# Build, verify, and package the native macOS Apple Silicon CLI.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ "$(uname -s)" != Darwin || "$(uname -m)" != arm64 ]]; then
  echo 'Build requires native Apple Silicon macOS; cross-compilation is not supported.' >&2
  exit 1
fi

uv sync --locked --no-dev --group build
uv run --locked --no-sync pyinstaller --clean --noconfirm packaging/twinkly-cli.spec
test "$(lipo -archs dist/twinkly-cli)" = arm64
codesign --verify --strict dist/twinkly-cli
uv run --locked --no-sync python scripts/smoke_binary.py dist/twinkly-cli

version="$(uv run --locked --no-sync python -c 'from twinkly_wall import __version__; print(__version__)')"
bash scripts/package_cli_binary.sh darwin-arm64 "$version"
