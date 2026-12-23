#!/bin/bash
# impacchetta solo il visore: basta questo quando cambiano web/src o luogo.js
set -euo pipefail; cd "$(dirname "$0")"; NM="${NM:-$PWD/node_modules}"; cd web
NODE_PATH="$NM" "$NM/.bin/esbuild" src/main.js --bundle --format=esm --minify --outfile=app.js --log-level=warning
# versione nell'indirizzo: evita che il browser mescoli file vecchi e nuovi
V=$(cat app.js data/* tex/* | shasum | cut -c1-10); sed -E "s/app\.js(\?v=[a-z0-9]*)?\"/app.js?v=$V\"/" scena.html > scena.tmp && mv scena.tmp scena.html; echo "visore $V"
