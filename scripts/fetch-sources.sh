#!/bin/bash
# Collect the complete corresponding source for the built site (GPLv2 section 3) into ./source-bundle:
# Qt 6.12.1 qtbase + qtsvg + qtdeclarative source tarballs (checksums verified against download.qt.io), the patched
# Tiled tree, and this build repository. build.sh copies the bundle to site/source/.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$ROOT/source-bundle
mkdir -p "$OUT"
QT=https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules
for m in qtbase qtsvg qtdeclarative; do
  f=$m-everywhere-src-6.12.1.tar.xz
  [ -f "$OUT/$f" ] || curl -sfL -o "$OUT/$f" "$QT/$f"
  want=$(curl -sfL "$QT/$f.sha256" | awk '{print $1}')
  have=$(sha256sum "$OUT/$f" | awk '{print $1}')
  [ "$want" = "$have" ] || { echo "checksum mismatch for $f" >&2; exit 1; }
done
SRC=$ROOT/work/tiled
COMMIT=$(cat "$ROOT/UPSTREAM_COMMIT")
git -C "$SRC" archive --format=tar --prefix=tiled-$COMMIT-browser-patched/ HEAD | xz -9 > "$OUT/tiled-${COMMIT:0:8}-browser-patched.tar.xz"
git -C "$ROOT" archive --format=tar --prefix=browser-build/ HEAD | xz -9 > "$OUT/browser-build-scripts.tar.xz"
# Build information: configure options of the prebuilt Qt kit, toolchain versions.
KIT=$ROOT/toolchain/qt/6.12.1/wasm_singlethread
BI=$OUT/build-info
mkdir -p "$BI"
cp "$KIT"/config_*.opt "$KIT"/config_*.summary "$BI/"
{
  echo "Qt 6.12.1 for WebAssembly, prebuilt kit wasm_singlethread (installed with aqtinstall); configure options in config_*.opt"
  echo "Emscripten: $(source "$ROOT/toolchain/emsdk/emsdk_env.sh" >/dev/null 2>&1; emcc --version | head -1)"
  grep -m1 "^VERSION" "$ROOT/toolchain/emsdk/upstream/emscripten/tools/ports/zlib.py" | sed 's/^/Emscripten zlib port (used with -sUSE_ZLIB, if any): /'
} > "$BI/VERSIONS.txt"
tar -C "$OUT" -cJf "$OUT/build-info.tar.xz" build-info && rm -rf "$BI"
(cd "$OUT" && sha256sum *.tar.xz > SHA256SUMS)
echo "source bundle: $OUT"; ls -la "$OUT"
