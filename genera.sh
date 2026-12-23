#!/bin/bash
# rigenera la scena e il visore. PY = python con requirements.txt (predefinito .venv), NM = node_modules
set -euo pipefail; cd "$(dirname "$0")"; Q="$PWD"; PY="${PY:-$Q/.venv/bin/python}"; NM="${NM:-$Q/node_modules}"; export NM RICO_TMP="${RICO_TMP:-$Q/generatore/cache}"; mkdir -p "$RICO_TMP"
mkdir "$RICO_TMP/in_corso" 2>/dev/null || { echo "generazione gia' in corso (se non e' vero: rmdir $RICO_TMP/in_corso)"; exit 1; }; trap 'rmdir "$RICO_TMP/in_corso"' EXIT
cd generatore; for f in leggi_glb terreno citta controlli monumenti mura navi verde arredo impacchetta; do [ -f $f.py ] && "$PY" $f.py; done; rm -f "$RICO_TMP/lod.json"
node lod.mjs "$NM" "$RICO_TMP/scena.glb" ../web/data/scena.glb "$RICO_TMP/lod.json" 2>&1 | grep -v "Skipping TEXCOORD"; [ -f "$RICO_TMP/lod.json" ] || echo '{}' > "$RICO_TMP/lod.json"; cp "$RICO_TMP/lod.json" ../web/data/lod.json; ../costruisci.sh
node percorsi.mjs "$NM" "$RICO_TMP/percorsi.json"; "$PY" controlla_camere.py
