#!/bin/bash
# Build OuvertureSetup.exe on Linux: Python, Qt and the app in one installer that needs no administrator.
# Usage: build.sh SOURCE_ARCHIVE OUTPUT_DIR   (needs curl, python3 with pip and PyQt6, makensis)
# Python comes from nuget.org, PyQt6 from PyPI; the app is the archive that release.sh made.
set -euo pipefail
src=$(realpath "$1") out=$(realpath "$2") here=$(cd "$(dirname "$0")" && pwd)
ver=$(basename "$src" .tar.xz); ver=${ver#ouverture-}
py=3.13.17 qt=6.8
cache=${OUVERTURE_CACHE:-$HOME/.cache/ouverture-windows}
mkdir -p "$cache"
if [[ ! -f $cache/python-$py.nupkg ]]; then
	curl -fsSL -o "$cache/part" "https://api.nuget.org/v3-flatcontainer/python/$py/python.$py.nupkg"
	mv "$cache/part" "$cache/python-$py.nupkg"
fi
if ! ls "$cache"/PyQt6_Qt6-$qt.*.whl >/dev/null 2>&1; then
	python3 -m pip download -q --no-deps --only-binary :all: --platform win_amd64 --python-version 3.13 -d "$cache" "PyQt6==$qt.*" "PyQt6-Qt6==$qt.*" PyQt6-sip
fi
work=$(mktemp -d)
mkdir "$work/Ouverture"
python3 "$here/collect.py" "$cache/python-$py.nupkg" "$work/Ouverture/python" "$cache"/*.whl
tar xf "$src" -C "$work/Ouverture" ouverture README.md LICENSE
python3 "$here/icon.py" "$work/Ouverture/ouverture.ico"
cp "$here/ouverture.nsi" "$work/"
makensis -V2 -DVERSION="$ver" -DOUT="$out/OuvertureSetup.exe" "$work/ouverture.nsi"
ls -l "$out/OuvertureSetup.exe"
echo "working folder: $work"
