"""Le camere di viste, schede e tour non devono attraversare muri, stare dentro un volume o sotto terra. Legge percorsi.json (percorsi.mjs)."""
import glob, json, os, sys
import numpy as np
from maglia import TMP, Terreno
SPAZIO = .5      # metri liberi attorno alla camera

def colpi(o, d, t):
    """quali triangoli t taglia il segmento o -> o+d"""
    e1, e2 = t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]; h = np.cross(d, e2); a = (e1*h).sum(1); f = 1/np.where(abs(a) < 1e-9, 1e9, a); s = o-t[:, 0]; u = f*(s*h).sum(1); q = np.cross(s, e1); v = f*(q@d); w = f*(e2*q).sum(1)
    return (u >= 0) & (v >= 0) & (u+v <= 1) & (w >= 0) & (w <= 1) & (abs(a) > 1e-9)

def main():
    T = []
    for f in glob.glob(os.path.join(TMP, '*.npz')):
        if os.path.basename(f).startswith('n_'): continue      # le barche sono modellate nell'origine: si mettono al loro posto qui sotto
        z = np.load(f); T += [z[k].astype('f4') for k in z.files if k.endswith('|P') and len(z[k])]
    import luogo as L; sq = Terreno()
    for b in getattr(L, 'BARCHE', []):
        z = np.load(os.path.join(TMP, b['tipo']+'.npz')); c, s = np.cos(b['r']), np.sin(b['r']); y = float(sq(b['x'], b['z']))+.42 if b.get('secca') else 0
        for k in z.files:
            if k.endswith('|P'): P = z[k].astype('f4'); T.append(np.stack([P[..., 0]*c+P[..., 2]*s+b['x'], P[..., 1]+y, -P[..., 0]*s+P[..., 2]*c+b['z']], -1).astype('f4'))
    T = np.concatenate(T); lo, hi = T.min(1), T.max(1); suolo = Terreno(); dirs = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)], float); dirs /= np.linalg.norm(dirs, axis=1)[:, None]; guai = 0
    for c in json.load(open(os.path.join(TMP, 'percorsi.json'))):
        p = np.array(c['p'], float); m = ((hi > p.min(0)-1).all(1)) & ((lo < p.max(0)+1).all(1)); t = T[m]; e = []
        if (p[:, 1] < np.maximum(suolo(p[:, 0], p[:, 2]), 0)+.3).any(): e.append('sotto terra o sott\'acqua')
        if any(colpi(a, b-a, t).any() for a, b in zip(p, p[1:])): e.append('attraversa un muro')
        if any(colpi(a, d*SPAZIO, t).any() for a in p[::4] for d in dirs): e.append(f'a meno di {SPAZIO} m da una superficie')
        # un muro nella prima meta' dello sguardo (al massimo 12 m): il soggetto non si vede
        a = p[0]; d = np.array(c['a'], float)-a; k = ((hi > np.minimum(a, a+d)-.1).all(1)) & ((lo < np.maximum(a, a+d)+.1).all(1)); n = np.linalg.norm(d); v = colpi(a, d/n*min(n*.5, 12), T[k])
        if v.any(): e.append('soggetto coperto da vicino')
        if e: guai += 1; print('camera', c['id']+':', '; '.join(e))
    print('controllo camere:', 'tutto libero' if not guai else f'{guai} da correggere'); sys.exit(bool(guai))
if __name__ == '__main__': main()
