"""Controlli geometrici dopo ogni generazione. Esce con errore se qualcosa e' sbagliato; disegna cache/pianta.png a colori (rosso = sovrapposizioni)."""
import colorsys, json, os, sys
import numpy as np, cv2
from shapely.geometry import Polygon
from shapely.strtree import STRtree
from maglia import TMP
import luogo as L, citta as C

def main():
    E = json.load(open(os.path.join(TMP, 'case.json'))); P = [Polygon(e['p']).buffer(0) for e in E]; t = STRtree(P); vie = C.via_piazze(); guai = []; ov = []
    for i, p in enumerate(P):
        for j in t.query(p):
            if j > i and p.intersection(P[j]).area > .3: ov.append(p.intersection(P[j])); guai.append(f'case {i} e {j} sovrapposte in {p.centroid.coords[0]}')
        if p.intersection(vie).area > 1: guai.append(f'casa {i} invade la via in {p.centroid.coords[0]}')
        if len(p.exterior.coords) < 5: guai.append(f'casa {i} triangolare')
        h = [float(C.T(*q)) for q in p.exterior.coords]
        if L.MARE and min(h) < .3: guai.append(f'casa {i} in acqua')
        if max(h)-min(h) > 6: print(f'da guardare: casa {i} ha {max(h)-min(h):.1f} m di dislivello sotto')
    z = np.load(os.path.join(TMP, 'citta.npz')); bad = [k for k in z.files if k[-2:] in ('|P', '|N') and not np.isfinite(z[k]).all()]; guai += [f'numeri non validi in {k}' for k in bad]
    x0, x1, z0, z1 = L.LIMITI; k = max(1, min(6, 1600/(x1-x0))); im = np.full((int((z1-z0)*k), int((x1-x0)*k), 3), 235, np.uint8); f = lambda g: np.round((np.array(g.exterior.coords)-[x0, z0])*k).astype(np.int32)
    for g in getattr(vie, 'geoms', [vie]):
        cv2.fillPoly(im, [f(g)], (185, 185, 185)); [cv2.fillPoly(im, [f(Polygon(b))], (235, 235, 235)) for b in g.interiors]
    for i, p in enumerate(P): c = colorsys.hsv_to_rgb(i*.618 % 1, .42, .92); cv2.fillPoly(im, [f(p)], [int(v*255) for v in c[::-1]]); cv2.polylines(im, [f(p)], True, (60, 60, 60), 3 if E[i]['grado'] == 'D' else 1, cv2.LINE_AA)
    for q in ov:
        for g in getattr(q, 'geoms', [q]):
            if g.geom_type == 'Polygon': cv2.fillPoly(im, [f(g)], (0, 0, 230))
    cv2.imwrite(os.path.join(TMP, 'pianta.png'), im); print('controlli:', len(P), 'edifici,', len(guai), 'problemi'); print('\n'.join(guai[:20])); sys.exit(bool(guai))
if __name__ == '__main__': main()
