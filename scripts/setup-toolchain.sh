#!/bin/bash
# Fetch everything the build needs into ./toolchain (no system changes):
#   Qt 6.12.1 for WebAssembly (single-thread, prebuilt) + host Qt via aqtinstall, emsdk 5.0.5 (the version Qt was built with),
#   Qbs 3.4.0 (Tiled builds with Qbs only).
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
T=$ROOT/toolchain
mkdir -p "$T"
[ -d "$T/venv" ] || python3 -m venv "$T/venv"
"$T/venv/bin/pip" -q install aqtinstall==3.3.0
"$T/venv/bin/aqt" install-qt linux desktop 6.12.1 linux_gcc_64 -O "$T/qt"
"$T/venv/bin/aqt" install-qt all_os wasm 6.12.1 wasm_singlethread -O "$T/qt"
# The all_os package ships without exec bits and with Windows host settings.
find "$T/qt/6.12.1/wasm_singlethread/bin" -type f ! -name "*.bat" -exec chmod +x {} +
# The qmake wrapper names the host qmake by the path given to -O; make it absolute either way.
sed -i -E "s|^[^ ]*qt/6.12.1/gcc_64/bin/qmake6|$T/qt/6.12.1/gcc_64/bin/qmake6|" "$T/qt/6.12.1/wasm_singlethread/bin/qmake" "$T/qt/6.12.1/wasm_singlethread/bin/qmake6"
sed -i 's/^HostSpec=win32-g++/HostSpec=linux-g++/' "$T/qt/6.12.1/wasm_singlethread/bin/target_qt.conf"
[ -d "$T/emsdk" ] || git clone -q https://github.com/emscripten-core/emsdk.git "$T/emsdk"
"$T/emsdk/emsdk" install 5.0.5
"$T/emsdk/emsdk" activate 5.0.5
curl -sfL -o "$T/qbs.tar.gz" https://download.qt.io/official_releases/qbs/3.4.0/qbs-linux-x86_64-3.4.0.tar.gz
echo "5ba19c29e7214e5c34559fc153092c9a1a74bc6d00556b4e9374590e2a5f1640  $T/qbs.tar.gz" | sha256sum -c -
[ -d "$T/qbs" ] || { tar xzf "$T/qbs.tar.gz" -C "$T" && mv "$T/qbs-linux-x86_64-3.4.0" "$T/qbs"; }
echo "toolchain ready in $T"
