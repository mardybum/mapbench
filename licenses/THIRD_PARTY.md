# Licenses in the Tiled browser build

| Component | Where | License (option used) | Text |
|---|---|---|---|
| Tiled editor and plugins (json, csv) | src/tiled, src/tiledapp, src/plugins | GPL-2.0-or-later | ../LICENSE, COPYING-tiled.txt |
| libtiled | src/libtiled | BSD-2-Clause | LICENSE.BSD-libtiled.txt |
| KArchive (bundled in Tiled) | src/karchive | LGPL-2.0-only OR LGPL-3.0-only | karchive/ |
| qtsingleapplication (bundled in Tiled) | src/qtsingleapplication | BSD-3-Clause (Qt Solutions) | qtsingleapplication_LICENSE_header.txt |
| Qt 6.12.1: Core, Gui, Widgets, Concurrent, Network, OpenGL, OpenGLWidgets, Svg, Qml, wasm platform plugin, image format and icon plugins | statically linked | GPL-3.0-only (Qt also offers LGPL-3.0 and GPL-2.0) | qt/GPL-3.0-only.txt |
| Libraries bundled in Qt (FreeType, HarfBuzz, libpng, libjpeg-turbo, zlib, PCRE2, md4c) | statically linked | see files | qt/ |
| DejaVu fonts (Qt wasm platform plugin) | statically linked resource | Bitstream-Vera | qt-3rdparty/dejayvu--DEJAVU-LICENSE |
| Further third-party code inside Qt (88 entries) | statically linked | see list | THIRD_PARTY_QT.md, qt-3rdparty/ |
| zlib (Emscripten port, used by libtiled) | statically linked | Zlib | qt/zlib_LICENSE |
| Emscripten runtime and libc (musl), libc++ | generated JS and linked libs | MIT / UIUC; musl MIT; Apache-2.0 with LLVM exception | emscripten/ |

Because Tiled is GPL-2.0-or-later and Qt is used under GPL-3.0, the combined program is distributed under GPL-3.0.
Complete corresponding source is served next to the site under source/ (Qt 6.12.1 qtbase, qtsvg and qtdeclarative tarballs,
the patched Tiled tree, these build scripts; see source/SHA256SUMS), produced by scripts/fetch-sources.sh.
Not shipped: Qt's qtloader.js and wasm_shell.html; this build uses its own loader page.
