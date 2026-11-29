# Licenses in the Tiled browser build

| Component | Where | License (option used) | Text |
|---|---|---|---|
| Tiled editor and plugins (json, csv) | src/tiled, src/tiledapp, src/plugins | GPL-2.0-or-later | LICENSE-GPL-2.0.txt, COPYING-tiled.txt |
| Code from Qt Creator in Tiled (utils.cpp showInGraphicalShell, treeviewcombobox.*) | src/tiled | GPL-3.0 | LICENSE-GPL-3.0.txt |
| Qt-derived code in tiledproxystyle.cpp | src/tiled | LGPL-2.1 | tiled-bundled/LGPL-2.1.txt |
| Icons: GNOME and GIMP themes (GPL), Elementary (GPL-3.0), Yusuke Kamiyamane Fugue (CC-BY-3.0), Inkscape (CC-BY-SA-3.0), GNOME symbolic (CC0-1.0), dice icon after Steaphan Greene | src/tiled/images, resources | see AUTHORS | tiled-bundled/AUTHORS-tiled.txt (attribution), tiled-bundled/CC-BY-3.0.txt, CC-BY-SA-3.0.txt, CC0-1.0.txt |
| libtiled | src/libtiled | BSD-2-Clause (copyright holders in each file header) | LICENSE.BSD-libtiled.txt |
| KArchive (bundled in Tiled source, not linked into this build) | src/karchive | LGPL-2.0-or-later / LGPL-2.0-only OR LGPL-3.0-only (per file) | karchive/ |
| qtsingleapplication (bundled in Tiled) | src/qtsingleapplication | BSD-3-Clause (Qt Solutions) | qtsingleapplication_LICENSE_header.txt |
| Qt 6.12.1: Core, Gui, Widgets, Concurrent, Network, OpenGL, OpenGLWidgets, Svg, Qml, wasm platform plugin, image format and icon plugins | statically linked | GPL-3.0-only (Qt also offers LGPL-3.0 and GPL-2.0) | qt/GPL-3.0-only.txt |
| Libraries bundled in Qt (FreeType, HarfBuzz, libpng, libjpeg-turbo, zlib, PCRE2, md4c) | statically linked | see files | qt/ |
| DejaVu fonts (Qt wasm platform plugin) | statically linked resource | Bitstream-Vera | qt-3rdparty/dejayvu--DEJAVU-LICENSE |
| Further third-party code inside Qt (88 entries) | statically linked | see list | THIRD_PARTY_QT.md, qt-3rdparty/ |
| zlib (Emscripten port, used by libtiled) | statically linked | Zlib | qt/zlib_LICENSE |
| Emscripten runtime (JS glue, dlmalloc), libc (musl), libc++, libc++abi, compiler-rt | generated JS and linked libs | Emscripten MIT / UIUC; musl MIT; dlmalloc public domain; LLVM libraries Apache-2.0 WITH LLVM-exception | emscripten/ |

Tiled is GPL-2.0-or-later and contains GPL-3.0 code and icons; with Qt used under GPL-3.0 the combined program is distributed under GPL-3.0 (LICENSE-GPL-3.0.txt).
Complete corresponding source is served next to the site under source/ (Qt 6.12.1 qtbase, qtsvg and qtdeclarative tarballs,
the patched Tiled tree, these build scripts; see source/SHA256SUMS), produced by scripts/fetch-sources.sh.
Not shipped: Qt's qtloader.js and wasm_shell.html; this build uses its own loader page.
