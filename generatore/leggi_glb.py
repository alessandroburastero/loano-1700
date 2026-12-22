"""Ricava da Loano.glb (modello originale, che non viene modificato) le impronte delle case, la quota di gronda e i colori: dati/case-loano.json.
Serve finche' non ci sono loano.py e isolati-loano.json, i sorgenti dell'autore. Le impronte derivano da dati (c) OpenStreetMap contributors, ODbL.
Le case che nel modello si compenetrano vengono ritagliate; gli avanzi troppo piccoli o a cuneo si uniscono al vicino."""
import json, struct, math, os, collections
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union, polygonize
QUI = os.path.dirname(os.path.abspath(__file__)); GLB = os.path.join(QUI, '..', 'Loano.glb')
MURI = set('ead3aa ddd7bc e6b28b dfb887 e5a078 edbb69 ce7758 f8cd85 eabc91 efd9ac d88d68 e0b988'.split()); COPPI = set('96513e b95334 ce6846 d1754b ac4d36'.split())

def nodi():
    b = open(GLB, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20+n]); B = b[20+n+8:]
    def rd(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC3': 3}[a['type']]; t = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[a['componentType']]
        return np.frombuffer(B, t, a['count']*c, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, c)
    for nd in g['nodes']:
        t = np.array(nd.get('translation', (0, 0, 0)), float); r = nd.get('rotation', (0, 0, 0, 1)); th = 2*math.atan2(r[1], r[3]); s = np.array(nd.get('scale', (1, 1, 1)), float); c, k = math.cos(th), math.sin(th); parti = {}
        for p in g['meshes'][nd['mesh']]['primitives']:
            P = rd(p['attributes']['POSITION']).astype(float)*s; P = np.c_[P[:, 0]*c+P[:, 2]*k, P[:, 1], -P[:, 0]*k+P[:, 2]*c]+t; parti[g['materials'][p['material']]['name']] = P[rd(p['indices']).ravel().astype(int)].reshape(-1, 3, 3)
        yield nd['name'], parti

def base(T):
    """contorno a terra: i lati bassi dei muri, ricuciti in un poligono"""
    lo = T[..., 1].min(); E = set()
    for t in T:
        q = [tuple(np.round(v[[0, 2]], 2)) for v in t if v[1] < lo+.05]
        if len(set(q)) == 2: E.add(tuple(sorted(set(q))))
    pz = list(polygonize([LineString(e) for e in E])); return max(pz, key=lambda p: p.area) if pz else None

def main():
    C = []; persi = 0
    for nome, pa in nodi():
        if not nome.startswith('Casa del borgo'): continue
        m = next(k for k in pa if k in MURI); pg = base(pa[m])
        if pg is None: persi += 1; continue
        y = pa[m][..., 1].ravel(); te = [k for k in pa if k in COPPI or k in ('465569', '887262', '778191')]; tet = pa[te[0]] if te else None
        gr = float(tet[..., 1].min()) if tet is not None else float(y.max()); C.append(dict(nome=nome, pg=pg, gronda=gr, colmo=float(tet[..., 1].max()) if tet is not None else gr, muro=m, tetto='coppi' if te and te[0] in COPPI else 'tetto'))
    print('case', len(C), 'senza contorno', persi); a0 = sum(c['pg'].area for c in C)
    fissi = [(n, Polygon(pg)) for n, pg in MONUMENTI()]; ris = unary_union([p for _, p in fissi]).buffer(.05)
    # ritaglio: la casa piu' grande resta intera, le altre cedono la parte comune
    C.sort(key=lambda c: -c['pg'].area); prese = ris; T = []
    for c in C:
        p = c['pg'].buffer(0).difference(prese.buffer(.004)); p = max(getattr(p, 'geoms', [p]), key=lambda q: q.area) if not p.is_empty else p
        if p.is_empty: continue
        p = p.buffer(-.3, join_style=2).buffer(.3, join_style=2); p = max(getattr(p, 'geoms', [p]), key=lambda q: q.area)
        if p.is_empty: continue
        p = p.simplify(.22); c['pg'] = p; T.append(c); prese = prese.union(p)
    buona = lambda p: p.area > 22 and len(p.exterior.coords) > 4 and p.area/p.minimum_rotated_rectangle.area > .5 and min(p.minimum_rotated_rectangle.exterior.coords[0:1] and [math.dist(a, b) for a, b in zip(p.minimum_rotated_rectangle.exterior.coords, p.minimum_rotated_rectangle.exterior.coords[1:])]) > 2.6
    sane = [c for c in T if buona(c['pg'])]; unite = tolte = 0
    for c in T:
        if buona(c['pg']): continue
        v = max(sane, key=lambda s: s['pg'].buffer(.3).intersection(c['pg']).area); u = unary_union([v['pg'].buffer(.12, join_style=2), c['pg'].buffer(.12, join_style=2)]).buffer(-.12, join_style=2)
        altre = unary_union([s['pg'] for s in sane if s is not v]+[ris])
        if u.geom_type == 'Polygon' and u.intersection(altre).area > .01: u = u.difference(altre); u = max(getattr(u, 'geoms', [u]), key=lambda q: q.area)
        if u.geom_type == 'Polygon' and u.area/u.minimum_rotated_rectangle.area > .5: v['pg'] = Polygon(u.exterior).simplify(.15); unite += 1
        else: tolte += 1
    fin = []; pr = ris
    for c in sane:       # ultima rifilatura dopo le unioni
        p = c['pg'].difference(pr.buffer(.002)); p = max(getattr(p, 'geoms', [p]), key=lambda q: q.area); pr = pr.union(p); p = Polygon(p.exterior).simplify(.05); fin.append(dict(nome=c['nome'], p=[[round(x, 3), round(z, 3)] for x, z in list(p.exterior.coords)[:-1]], gronda=round(c['gronda'], 2), colmo=round(c['colmo'], 2), muro=c['muro'], tetto=c['tetto']))
    json.dump([dict(nome=n, p=[[round(float(a), 3), round(float(b), 3)] for a, b in p]) for n, p in MONUMENTI()], open(os.path.join(QUI, 'dati', 'monumenti-loano.json'), 'w'), ensure_ascii=False, indent=0)
    fin.sort(key=lambda c: c['nome']); json.dump(fin, open(os.path.join(QUI, 'dati', 'case-loano.json'), 'w'), ensure_ascii=False, indent=0)
    P = [Polygon(c['p']) for c in fin]; print('restano', len(fin), 'unite', unite, 'tolte', tolte, 'area %.0f -> %.0f'%(a0, sum(p.area for p in P)), 'lati', collections.Counter(len(c['p']) for c in fin), 'concave', sum(p.area/p.convex_hull.area < .93 for p in P)); g = sorted(c['gronda'] for c in fin); print('gronda', g[0], g[len(g)//2], g[-1], 'coppi', sum(c['tetto'] == 'coppi' for c in fin))

def MONUMENTI():
    """ingombri dei monumenti nel modello originale"""
    for nome, pa in nodi():
        if nome.startswith(('Casa del', 'Oliveti', 'Costa', 'Barca', 'Cinta', 'Giardino', 'Ponte')): continue
        P = np.concatenate([pa[k] for k in pa if k in MURI or k == 'b95334' and 'Richeri' in nome]).reshape(-1, 3); from shapely.geometry import MultiPoint; yield nome, list(MultiPoint(P[:, [0, 2]]).convex_hull.exterior.coords)[:-1]
if __name__ == '__main__': main()
