#!/bin/bash
# Clone Tiled at the pinned commit, apply the patch series, build with Qbs for WebAssembly, assemble ./site.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
T=$ROOT/toolchain
UPSTREAM_COMMIT=$(cat "$ROOT/UPSTREAM_COMMIT")
SRC=$ROOT/work/tiled
B=$ROOT/work/build-qbs
S=$ROOT/work/qbs-settings
STAMP=$ROOT/work/.patches.sha256
NEW=$(cat "$ROOT"/patches/*.patch | sha256sum | awk '{print $1}')
if [ -d "$SRC" ] && [ "$(cat "$STAMP" 2>/dev/null)" != "$NEW" ]; then rm -rf "$SRC" "$B"; fi
if [ ! -d "$SRC" ]; then
  git clone -q https://github.com/mapeditor/tiled.git "$SRC"
  git -C "$SRC" checkout -q "$UPSTREAM_COMMIT"
  git -C "$SRC" -c user.name=build -c user.email=build@localhost am -q "$ROOT"/patches/*.patch
  mkdir -p "$ROOT/work"; echo "$NEW" > "$STAMP"
fi
source "$T/emsdk/emsdk_env.sh" >/dev/null 2>&1
Q=$T/qbs/bin/qbs
if [ ! -d "$S" ]; then
  $Q setup-toolchains --settings-dir "$S" --type emscripten "$(which emcc)" emcc
  $Q setup-qt --settings-dir "$S" "$T/qt/6.12.1/wasm_singlethread/bin/qmake" qtwasm
  $Q config --settings-dir "$S" profiles.qtwasm.baseProfile emcc
fi
$Q build -j "${JOBS:-3}" -p tiled --settings-dir "$S" -f "$SRC/tiled.qbs" -d "$B" profile:qtwasm config:release \
  modules.config.build.libraryType:static \
  products.distribute.condition:false products.tiledquick.condition:false products.tiledquickplugin.condition:false \
  products.libtiledquick.condition:false products.archive.condition:false products.installer.condition:false \
  project.dbus:false
OUT=$(dirname "$(find "$B/release" -name tiled.wasm | head -1)")
"$ROOT/scripts/make-site.sh" tiled "$OUT" "$ROOT/site" "${SITE_TITLE:-Tiled (unofficial browser build)}" "GPL-2.0-or-later" "${SITE_FOOTER:-}"
rm -rf "$ROOT/site/licenses"
cp -r "$ROOT/licenses" "$ROOT/site/licenses"
cp "$ROOT/LICENSE" "$ROOT/site/licenses/LICENSE-GPL-2.0.txt"
"$ROOT/scripts/fetch-sources.sh" >/dev/null
mkdir -p "$ROOT/site/source"
cp "$ROOT"/source-bundle/* "$ROOT/site/source/"
python3 "$ROOT/scripts/source-index.py" "$ROOT/site/source" Tiled
