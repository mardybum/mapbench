"""Write source/index.html for the GPL source offer.
Usage: source-index.py <site-source-dir> <app-name> <bundle-dir> <repo-url> <release-tag>
The tarballs are release assets: <repo-url>/releases/download/<release-tag>/<file>."""
import html, os, sys
d, app, bundle, repo, tag = sys.argv[1:6]
rows = []
for n in sorted(os.listdir(bundle)):
    if not n.endswith(".tar.xz"):
        continue
    url = f"{repo}/releases/download/{tag}/{n}"
    rows.append(f'<li><a href="{html.escape(url)}">{html.escape(n)}</a> ({os.path.getsize(os.path.join(bundle, n)) // 1024} KiB)</li>')
open(os.path.join(d, "index.html"), "w").write(f"""<!doctype html><meta charset="utf-8"><title>Source code</title>
<body style="font:15px system-ui;max-width:46em;margin:2em auto;line-height:1.5">
<h1>Source code for this browser build</h1>
<p>The complete corresponding source of the program running on this site: the patched {app} tree, the build scripts,
build information (Qt kit configure options, toolchain versions) and the Qt 6.12.1 modules linked into it.
Files are hosted as release <a href="{html.escape(repo)}/releases/tag/{html.escape(tag)}">{html.escape(tag)}</a>
of <a href="{html.escape(repo)}">{html.escape(repo)}</a>; checksums: <a href="SHA256SUMS">SHA256SUMS</a>.
License texts and third-party notices: <a href="../licenses/THIRD_PARTY.md">THIRD_PARTY.md</a>.</p>
<ul>{"".join(rows)}</ul>
<p>Build steps: see the README in the repository or in browser-build-scripts.tar.xz. scripts/build.sh clones upstream from
GitHub by default; to build only from these files run it with FROM_TARBALL=/path/to/the-patched-tarball.tar.xz.</p>
</body>""")
