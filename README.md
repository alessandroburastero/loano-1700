# Loano 1700

Il visore nuovo è la cartella `web/`. La versione originale (`index.html` nella radice, `Loano.glb`, `loano-web.js`) è conservata.

```bash
python3.13 -m venv .venv && .venv/bin/pip install -r requirements.txt && npm install
./genera.sh                                # scena, visore e controlli
python3 -m http.server 8000 -d web         # http://localhost:8000/scena.html
```

`./costruisci.sh` rifà solo il visore. Dati del luogo: `generatore/luogo.py` (geometria) e `web/src/luogo.js` (viste, schede, fonti, tour). `generatore/leggi_glb.py` ricava piante, altezze e aperture da `Loano.glb`. `node strumenti/foto.mjs strumenti/inquadrature.json cartella` scatta le inquadrature di confronto.

Luoghi, fonti e incertezze: [loano-1700-luoghi-e-fonti.md](loano-1700-luoghi-e-fonti.md). Fonti e crediti del nuovo visore: [FONTI.md](FONTI.md).
