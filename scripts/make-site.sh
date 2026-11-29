#!/bin/bash
# Assemble a servable site dir: make-site.sh <app> <builddir> <outdir> <title> <license> [footer-html]
# Uses web/index.html.in (own loader). Qt's qtloader.js / wasm_shell.html are not shipped (GPL-3.0-only).
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
APP=$1 B=$2 OUT=$3 TITLE=$4 LIC=$5 FOOTER=${6:-}
mkdir -p "$OUT"
cp "$B/$APP.js" "$B/$APP.wasm" "$OUT/"
python3 - "$ROOT/web/index.html.in" "$OUT" "$APP" "$TITLE" "$LIC" "$FOOTER" <<'PY'
import sys, re, os
tpl, out, app, title, lic, footer = sys.argv[1:]
entry = re.match(r'var (\w+)=', open(os.path.join(out, app + '.js')).read(200)).group(1)
s = open(tpl).read()
for k, v in (('@ENTRY@', entry), ('@APP@', app), ('@TITLE@', title), ('@LICENSE@', lic), ('@FOOTER@', footer)):
    s = s.replace(k, v)
open(os.path.join(out, 'index.html'), 'w').write(s)
PY
echo "site: $OUT"
