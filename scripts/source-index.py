"""Write source/index.html listing the source bundle. Usage: source-index.py <dir> <app-name>"""
import html, os, sys
d, app = sys.argv[1], sys.argv[2]
items = "".join(f'<li><a href="{html.escape(n)}">{html.escape(n)}</a> ({os.path.getsize(os.path.join(d, n)) // 1024} KiB)</li>'
                for n in sorted(os.listdir(d)) if n != "index.html")
open(os.path.join(d, "index.html"), "w").write(f"""<!doctype html><meta charset="utf-8"><title>Source code</title>
<body style="font:15px system-ui;max-width:46em;margin:2em auto;line-height:1.5">
<h1>Source code for this browser build</h1>
<p>This page serves the complete corresponding source of the program running on this site: the patched {app} tree,
the build scripts, and the Qt 6.12.1 modules that are linked into it. License texts and third-party notices:
<a href="../licenses/THIRD_PARTY.md">THIRD_PARTY.md</a>.</p>
<ul>{items}</ul>
<p>Build steps: unpack browser-build-scripts.tar.xz and follow its README. scripts/build.sh clones upstream from GitHub by default; to build only from the files on this page run it with FROM_TARBALL=/path/to/the-patched-tarball.tar.xz. Qt configure options and toolchain versions: build-info.tar.xz.</p>
</body>""")
