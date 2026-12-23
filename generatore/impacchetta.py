"""Unisce le parti: cielo visibile (AO nel canale alfa del colore), UV in metri, terreno -> GLB + dati per il visore."""
import os, json, math, struct, pickle, sys
import numpy as np, cv2
from maglia import *
import luogo as L
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'data'); T = Terreno()

def campo_tetti(nomi):
    """quota superiore di terreno+edifici, 1 m"""
    H = T.h.copy(); x0, z0 = T.x0, T.z0
    for n in nomi:
        for poly, y in pickle.load(open(os.path.join(TMP, n+'.cop'), 'rb')):
            q = np.round((np.array([[p[0], p[-1]] for p in poly])-[x0, z0])*16).astype(np.int32)
            a = np.maximum(q.min(0)//16-1, 0); b = q.max(0)//16+3; sub = H[a[1]:b[1], a[0]:b[0]]
            if sub.size == 0: continue
            mk = np.zeros(sub.shape, np.uint8); cv2.fillPoly(mk, [q-a*16], 1, shift=4); sub[(mk > 0) & (sub < y)] = y
    return H

def cielo(P, N, H, dirs=12):
    """frazione di cielo visibile pesata col coseno"""
    g0 = T(P[:, 0], P[:, 2]); y = np.maximum(P[:, 1], g0+.8); p = P+N*.6; libero = np.zeros(len(P), bool); q = p.copy()
    for d in (.9, 1.5, 2.2, 3.0):      # si esce dall'impronta del proprio edificio
        t = P+N*d; i = np.clip(np.round(t[:, 0]-T.x0).astype(int), 0, H.shape[1]-1); j = np.clip(np.round(t[:, 2]-T.z0).astype(int), 0, H.shape[0]-1); ok = (H[j, i] <= y+.6) & ~libero; q[ok] = t[ok]; libero |= ok
    p = np.where(libero[:, None], q, P+N*1.2); som = np.zeros(len(P), np.float32); w = np.zeros(len(P), np.float32)
    for k in range(dirs):
        t = 2*math.pi*k/dirs; dx, dz = math.cos(t), math.sin(t); hor = np.zeros(len(P), np.float32)
        for d in (1.5, 3, 5, 8, 13, 21, 34):
            i = np.clip(np.round(p[:, 0]+dx*d-T.x0).astype(int), 0, H.shape[1]-1); j = np.clip(np.round(p[:, 2]+dz*d-T.z0).astype(int), 0, H.shape[0]-1)
            hor = np.maximum(hor, (H[j, i]-y)/d)
        s = hor/np.sqrt(1+hor*hor); ww = np.clip(.5*(N[:, 0]*dx+N[:, 2]*dz)+.25+.45*np.clip(N[:, 1], 0, 1), .0, 1); som += ww*(1-s)**1.2; w += ww
    return np.clip(som/np.maximum(w, 1e-4), 0, 1)

def uvmap(P, Nf):
    up = np.abs(Nf[:, 1]) > .97
    t = np.stack([Nf[:, 2], np.zeros(len(Nf)), -Nf[:, 0]], 1); l = np.linalg.norm(t, axis=1); t = np.where((up | (l < 1e-5))[:, None], [1., 0, 0], t/np.maximum(l, 1e-6)[:, None])
    b = np.cross(Nf, t); return np.stack([np.einsum('ijk,ik->ij', P, t), np.einsum('ijk,ik->ij', P, b)], -1)

class GLB:
    def __init__(s): s.bin = bytearray(); s.j = dict(asset=dict(version='2.0', generator='ricostruzione-storica-3d'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], buffers=[]); s.mat = {}
    def acc(s, a, tgt, typ, ct, norm=False, mm=False):
        while len(s.bin) % 4: s.bin.append(0)
        o = len(s.bin); b = a.tobytes(); s.bin += b; s.j['bufferViews'].append(dict(buffer=0, byteOffset=o, byteLength=len(b), target=tgt)); d = dict(bufferView=len(s.j['bufferViews'])-1, componentType=ct, count=len(a), type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        s.j['accessors'].append(d); return len(s.j['accessors'])-1
    def mesh(s, nome, mat, P, N, C, UV=None, idx=None):
        if mat not in s.mat: s.mat[mat] = len(s.mat); s.j['materials'].append(dict(name=mat, doubleSided=True))
        P = P.astype(np.float32); N = N.astype(np.float32); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:, None]; C = np.clip(C*255+.5, 0, 255).astype(np.uint8)
        if idx is None:
            k = [np.round(P*500).astype(np.int32), np.round(N*100).astype(np.int32), C.astype(np.int32)]+([np.round(UV*(200 if np.abs(UV).max() > 1.01 else 16384)).astype(np.int32)] if UV is not None else [])
            key = np.ascontiguousarray(np.concatenate(k, 1)); v = key.view(np.dtype((np.void, key.dtype.itemsize*key.shape[1]))).ravel(); _, first, inv = np.unique(v, return_index=True, return_inverse=True)
            idx = inv.ravel().astype(np.uint32); P, N, C = P[first], N[first], C[first]; UV = UV[first] if UV is not None else None
        at = dict(POSITION=s.acc(P, 34962, 'VEC3', 5126, mm=True), NORMAL=s.acc(N, 34962, 'VEC3', 5126), COLOR_0=s.acc(C, 34962, 'VEC4', 5121, True))
        if UV is not None: at['TEXCOORD_0'] = s.acc(UV.astype(np.float32), 34962, 'VEC2', 5126)
        s.j['meshes'].append(dict(name=nome, primitives=[dict(attributes=at, indices=s.acc(idx.astype(np.uint32), 34963, 'SCALAR', 5125), material=s.mat[mat])])); s.j['nodes'].append(dict(name=nome, mesh=len(s.j['meshes'])-1)); s.j['scenes'][0]['nodes'].append(len(s.j['nodes'])-1); return len(P), len(idx)//3
    def salva(s, f):
        while len(s.bin) % 4: s.bin.append(0)
        s.j['buffers'] = [dict(byteLength=len(s.bin))]; js = json.dumps(s.j, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4)
        open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(js)+len(s.bin))+struct.pack('<II', len(js), 0x4E4F534A)+js+struct.pack('<II', len(s.bin), 0x004E4942)+bytes(s.bin))

def parti(g, nomi, H, blocco=80):
    """una mesh per materiale e per blocco di 80 m: quelli fuori vista non si disegnano"""
    tot = 0
    for n in nomi:
        z = np.load(os.path.join(TMP, n+'.npz'))
        for mt in sorted({k.split('|')[0] for k in z.files}):
            P, N, C, A = (z[f'{mt}|{k}'] for k in 'PNCA'); k = len(P); Nf = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); Nf /= np.maximum(np.linalg.norm(Nf, axis=1), 1e-9)[:, None]
            if mt in ('tetto', 'coppi'): g_ = N[:, :, 1] < -.2; N = np.where(g_[..., None], -N, N)
            UV = uvmap(P, Nf).reshape(-1, 2)
            if mt == 'legno': w_ = UV.reshape(-1, 3, 2); e_ = w_.max(1)-w_.min(1); UV = np.where((e_[:, 0] > 1.25*e_[:, 1])[:, None, None], w_[..., ::-1], w_).reshape(-1, 2)      # le tavole corrono lungo il pezzo
            if f'{mt}|U' in z.files: U = z[f'{mt}|U'].reshape(-1, 2); UV = np.where(np.isfinite(U), U, UV)
            Pv, Nv = P.reshape(-1, 3), N.reshape(-1, 3); ao = .42+.58*cielo(Pv, Nv, H); f = np.repeat(A, 3); ao = np.where(f >= 0, f, ao); col = np.c_[np.repeat(C, 3, 0)/1.25, ao]
            q = np.floor(P.mean(1)[:, [0, 2]]/blocco).astype(int); ch = q[:, 0]*1000+q[:, 1]
            for b in np.unique(ch): m = np.repeat(ch == b, 3); tot += g.mesh(f'{n}_{b}|{mt}', mt, Pv[m], Nv[m], col[m], UV[m])[1]
    return tot

def griglia(x0, x1, z0, z1, r, fh, buco=None, gonna=2.0):
    xs, zs = np.arange(x0, x1+r/2, r), np.arange(z0, z1+r/2, r); X, Z = np.meshgrid(xs, zs); h = fh(X, Z); W, Hh = len(xs), len(zs)
    e = r*.5; N = np.stack([-(fh(X+e, Z)-fh(X-e, Z))/(2*e), np.ones_like(X), -(fh(X, Z+e)-fh(X, Z-e))/(2*e)], -1).reshape(-1, 3); P = np.stack([X, h, Z], -1).reshape(-1, 3)
    i = np.arange(W*Hh).reshape(Hh, W); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()
    if buco is not None:
        cx, cz = (X[:-1, :-1]+r/2).ravel(), (Z[:-1, :-1]+r/2).ravel(); m = r/2-1e-3; k = ~((cx > buco[0]+m) & (cx < buco[1]-m) & (cz > buco[2]+m) & (cz < buco[3]-m));   # si tolgono solo le celle tutte dentro: i bordi si sovrappongono, mai fessure
        a, b, c, d = a[k], b[k], c[k], d[k]
    idx = np.stack([a, d, c, a, c, b], 1).ravel(); bordo = np.concatenate([i[0, :], i[1:, -1], i[-1, ::-1][1:], i[::-1, 0][1:]]); n0 = len(P); S = P[bordo].copy(); S[:, 1] -= gonna; P = np.r_[P, S]; N = np.r_[N, N[bordo]]
    q = np.arange(len(bordo)-1); idx = np.r_[idx, np.stack([bordo[q], bordo[q+1], n0+q+1, bordo[q], n0+q+1, n0+q], 1).ravel()]
    if buco is not None:      # grembiule anche attorno al buco: dove la maglia larga passa sopra quella fine non si vede piu' il cielo
        K = np.pad(k.reshape(Hh-1, W-1), 1, constant_values=True); v = i; E = [np.stack([v[j, u], v[j, u+1]], 1) for j, u in [np.where(K[:-1, 1:-1] != K[1:, 1:-1])]]+[np.stack([v[j, u], v[j+1, u]], 1) for j, u in [np.where(K[1:-1, :-1] != K[1:-1, 1:])]]; E = np.concatenate(E)
        if len(E): V = np.unique(E); n1 = len(P); S = P[V].copy(); S[:, 1] -= max(3.0, r*.6); P = np.r_[P, S]; N = np.r_[N, N[V]]; t = n1+np.searchsorted(V, E); idx = np.r_[idx, np.c_[E[:, 0], E[:, 1], t[:, 1], E[:, 0], t[:, 1], t[:, 0]].ravel()]
    return P, N, idx

def suoli():
    """R lastricato, G verde, B terra battuta: la mappa che il materiale del terreno mescola"""
    x0, x1, z0, z1 = L.LIMITI; N = 2048; k = np.array([(N-1)/(x1-x0), (N-1)/(z1-z0)]); px = lambda p: np.round((np.array(p, float)-[x0, z0])*k*16).astype(np.int32); a = np.zeros((N, N), np.uint8); b = a.copy()
    def riempi(im, g, v=255):
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon' and q.area > .2: cv2.fillPoly(im, [px(q.exterior.coords)]+[px(r.coords) for r in q.interiors], v, cv2.LINE_AA, 4)
    riempi(b, L.DENTRO.buffer(3)); riempi(b, L.GIARDINO, 0)
    from shapely.geometry import LineString
    t_ = np.full((N, N), 255, np.uint8); zz = np.arange(L.LIMITI[2], 190, 4.); riempi(t_, LineString(list(zip(L.torrente(zz), zz))).buffer(10.2), 0)      # G: 0 nel greto
    for l, w in L.SENTIERI: riempi(b, LineString(l).buffer(w/2))
    riempi(b, L.VIALETTI)
    riempi(a, L.VIE.buffer(.9)); cv2.imwrite(os.path.join(OUT, 'suoli.png'), np.dstack([cv2.GaussianBlur(b, (0, 0), 2.2), cv2.GaussianBlur(t_, (0, 0), 3), a]))

PARTI = [n for n in ('citta', 'monumenti', 'mura', 'giardino', 'arredo') if os.path.exists(os.path.join(TMP, n+'.npz'))]
def main():
    os.makedirs(OUT, exist_ok=True); H = campo_tetti(PARTI); g = GLB(); tri = parti(g, PARTI, H); x0, x1, z0, z1 = L.LIMITI
    def col(P, N, ao=True): n = N/np.linalg.norm(N, axis=1)[:, None]; return np.c_[np.full((len(P), 3), .8), (.32+.68*cielo(P, n, H)) if ao else np.ones(len(P))]
    p = griglia(x0, x1, z0, z1, L.PASSO, lambda X, Z: T(X, Z)); g.mesh('terra0', 'terra', p[0], p[1], col(p[0], p[1]), None, p[2])
    fuori = lambda X, Z: L.quota(X, Z)-.35*((X >= x0-1) & (X <= x1+1) & (Z >= z0-1) & (Z <= z1+1)); M_ = (-1500, 1620, -1430, 1500); assert all((b-a) % 15 == 0 for a, b in ((M_[0], x0), (x1, M_[1]), (M_[2], z0), (z1, M_[3])))
    p = griglia(*M_, 15., fuori, (x0, x1, z0, z1), 6); g.mesh('terra1', 'terra', p[0], p[1], col(p[0], p[1], False), None, p[2])
    p = griglia(M_[0]-9000, M_[1]+9000, M_[2]-9040, M_[3]+3000, 60., fuori, M_, 25); g.mesh('terra2', 'terra', p[0], p[1], col(p[0], p[1], False), None, p[2])
    # cielo aperto a 1,7 m da terra ogni 2 m: nei vicoli il visore apre il diaframma come fa l'occhio
    X, Z = np.meshgrid(np.arange(T.h.shape[1]//2)*2+x0, np.arange(T.h.shape[0]//2)*2+z0); q = np.c_[X.ravel(), T(X.ravel(), Z.ravel())+1.7, Z.ravel()]; a_ = cielo(q, np.tile([0., 1., 0.], (len(q), 1)), H).reshape(X.shape); cv2.GaussianBlur((a_*255).astype(np.uint8), (0, 0), 1.2).tofile(os.path.join(OUT, 'aperto.bin'))
    # barche: una mesh per materiale, il visore le posa e le fa dondolare
    for f in sorted(q for q in os.listdir(TMP) if q.startswith('n_') and q.endswith('.npz')):
        z = np.load(os.path.join(TMP, f))
        for mt in sorted({k.split('|')[0] for k in z.files}):
            P, N, C, A = (z[f'{mt}|{k}'] for k in 'PNCA'); Nf = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); Nf /= np.maximum(np.linalg.norm(Nf, axis=1), 1e-9)[:, None]; UV = uvmap(P, Nf).reshape(-1, 2)
            if f'{mt}|U' in z.files: U = z[f'{mt}|U'].reshape(-1, 2); UV = np.where(np.isfinite(U), U, UV)
            f_ = np.repeat(A, 3); g.mesh(f'{f[:-4]}|{mt}', mt, P.reshape(-1, 3), N.reshape(-1, 3), np.c_[np.repeat(C, 3, 0)/1.25, np.where(f_ >= 0, f_, .9)], UV)
    g.salva(os.path.join(TMP, 'scena.glb'))
    suoli(); Hq, Wq = T.h.shape; np.clip(T.h*100, -32000, 32000).astype(np.int16).tofile(os.path.join(OUT, 'quota.bin'))      # quota in centimetri: umidita' al piede dei muri, camminata, fondale
    fu = json.load(open(os.path.join(TMP, 'fumi.json'))); np.array(fu, np.float32).tofile(os.path.join(OUT, 'fumi.bin'))
    json.dump(dict(barche=L.BARCHE, nome=L.NOME, mare=L.MARE, quota=dict(x0=T.x0, z0=T.z0, r=T.r, w=Wq, h=Hq), limiti=L.LIMITI), open(os.path.join(OUT, 'scena.json'), 'w')); print('triangoli citta', tri, 'MB', round(os.path.getsize(os.path.join(TMP, 'scena.glb'))/1e6, 1))
if __name__ == '__main__': main()
