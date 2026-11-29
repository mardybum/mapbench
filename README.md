# Mapbench: unofficial browser build of Tiled

This repository builds the [Tiled](https://github.com/mapeditor/tiled) map editor for the browser with Qt for WebAssembly.
It is not affiliated with or endorsed by the Tiled project.

- Live: https://mapbench.vercel.app
- Report problems with this build here: https://github.com/mardybum/mapbench/issues (not to the Tiled project)

- Upstream: https://github.com/mapeditor/tiled at commit `f87a88d04efa75750901978ae4ed6dfda5da1b10` (`UPSTREAM_COMMIT`)
- Changes against upstream: `patches/` (apply with `git am`)
- License: Tiled is GPL-2.0-or-later (libtiled BSD-2-Clause) and contains GPL-3.0 parts; with Qt under GPL-3.0 the built program is distributed under GPL-3.0. Notices: `licenses/THIRD_PARTY.md`. The scripts and tests in this repository are GPL-3.0-or-later.

## What works
- New map, new tileset from an image picked from your disk (tested: embedded in the map), painting tiles
- Save as TMX or JSON (`.tmj`): you choose name and format inside the tab, the file is then handed to the browser (every save, including Save All and external tilesets, produces a download)
- JSON and CSV format plugins are built in

## What does not work in the browser build
- Running processes: custom commands, the scripting `Process` type, "show in file manager"
- Python and Lua plugins and the other format plugins are not built
- Opening existing maps from disk goes through the in-tab file dialog only (no browser upload yet)
- A saved map refers to its tileset image by a path relative to where it was saved inside the tab (e.g. `uploads/<image>` when saved in the home folder); keep the image at that relative place next to the map
- Safari is untested so far. Chromium passes the automated test reliably; in headless Firefox the tileset image upload is intermittently lost (3 of 8 runs), cause not found yet. If it happens, click Browse again.
- The browser build does not contact mapeditor.org: news feed, update check and donation reminder are off; the version shows as `-browser`

## Build
Linux x86_64 with git, curl, xz and Python 3 including venv (Debian/Ubuntu: `apt install git curl xz-utils python3-venv`).

    scripts/setup-toolchain.sh   # Qt 6.12.1 wasm (prebuilt, aqtinstall), emsdk 5.0.5, Qbs 3.4.0 into ./toolchain
    scripts/build.sh             # clone upstream, apply patches, Qbs build, write ./site incl. ./site/source and ./site/licenses
    FROM_TARBALL=tiled-f87a88d0-browser-patched.tar.xz scripts/build.sh   # same, from the release asset instead of GitHub

Source tarballs (Qt 6.12.1 qtbase, qtsvg, qtdeclarative, the patched Tiled tree, these scripts, build info) are attached
to the GitHub release of this repository; the site links them from `source/`.

## How the port works (short)
- Qbs with an Emscripten profile and the prebuilt single-thread Qt kit. Libraries and plugins are built static (`config.build.libraryType:static`); plugins are imported with `Q_IMPORT_PLUGIN`, editor resources with `Q_INIT_RESOURCE`.
- Asyncify for nested event loops (`QDialog::exec()`).
- `QProcess` does not exist in Qt for WebAssembly; code paths that need it are compiled out (`TILED_NO_PROCESS`).
- Save As uses Qt's own dialog: the browser's native save picker does not report the chosen file type.

## Test
    python3 -m venv .testenv && .testenv/bin/pip install playwright && .testenv/bin/playwright install chromium
    .testenv/bin/python tests/test_minimum.py site             # Chromium
    .testenv/bin/python tests/test_minimum.py site --firefox   # Firefox (playwright install firefox)
    .testenv/bin/python tests/test_minimum.py https://mapbench.vercel.app   # against the live site
