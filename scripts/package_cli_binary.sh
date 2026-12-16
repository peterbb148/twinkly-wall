#!/usr/bin/env bash
# Package the platform executable built by the native build scripts.
set -euo pipefail
cd "$(dirname "$0")/.."

platform="${1:?Expected the release platform}"
version="${2:?Expected the package version}"
case "$platform" in
  darwin-arm64|ubuntu-arm64|raspberry-pi-arm64) ;;
  *) printf 'Unknown release platform: %s\n' "$platform" >&2; exit 2 ;;
esac

archive="twinkly-cli-$version-$platform.tar.gz"
stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT

mkdir -p "$stage/examples"
cp dist/twinkly-cli LICENSE build/twinkly-cli/PYTHON-LICENSE.txt "$stage/"
cp -R build/twinkly-cli/third-party-notices "$stage/"
if [[ -z "$(ls -A "$stage/third-party-notices")" ]]; then
  echo 'No third-party notices were collected for the CLI archive.' >&2
  exit 1
fi
cp config/cards.example.yaml config/settings.example.yaml "$stage/examples/"
if [[ "$platform" == darwin-arm64 ]]; then
  mkdir "$stage/checks"
  cp scripts/smoke_binary.py "$stage/checks/"
fi
# Keep macOS extended attributes out of the portable archive.
COPYFILE_DISABLE=1 tar -czf "dist/$archive" -C "$stage" .
tar -xOzf "dist/$archive" ./LICENSE | cmp LICENSE -
tar -xOzf "dist/$archive" ./PYTHON-LICENSE.txt | cmp build/twinkly-cli/PYTHON-LICENSE.txt -
mkdir "$stage/archive-check"
tar -xzf "dist/$archive" -C "$stage/archive-check" ./third-party-notices
diff -r "$stage/third-party-notices" "$stage/archive-check/third-party-notices"
(
  cd dist
  if [[ "$platform" == darwin-arm64 ]]; then
    shasum -a 256 "$archive" > "$archive.sha256"
  else
    sha256sum "$archive" > "$archive.sha256"
  fi
)
echo "Built dist/$archive and dist/$archive.sha256"
