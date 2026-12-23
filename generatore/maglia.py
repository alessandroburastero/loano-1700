"""Costruttore di geometria: triangoli per materiale, aperture murarie vere, tetti, merli."""
import math, os, json
import numpy as np

TMP = os.environ.get('RICO_TMP', os.path.join(os.path.dirname(__file__), 'cache'))
os.makedirs(TMP, exist_ok=True)
UP = (0.0, 1.0, 0.0)


class Terreno:
    def __init__(self):
        z = np.load(os.path.join(TMP, 'quota.npz'))
        self.h, self.x0, self.z0, self.r = z['h'], float(z['x0']), float(z['z0']), float(z['r'])

    def __call__(self, x, z):
        fx = np.clip((np.asarray(x, float) - self.x0) / self.r, 0, self.h.shape[1] - 1.001)
        fz = np.clip((np.asarray(z, float) - self.z0) / self.r, 0, self.h.shape[0] - 1.001)
        i, j = fx.astype(int), fz.astype(int)
        u, v = fx - i, fz - j
        H = self.h
        return (H[j, i] * (1-u) + H[j, i+1] * u) * (1-v) + (H[j+1, i] * (1-u) + H[j+1, i+1] * u) * v


_ATL = None
def atl(n):
    """riquadro dell'atlante: (materiale, u0, v0, u1, v1)"""
    global _ATL
    if _ATL is None: _ATL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'data', 'atlante.json')))
    return _ATL[n]


_PX = {}
RITAGLIA = {'racemi': 1, 'stelle': 1, 'tappeto0': 1, 'tappeto1': 1, 'velario': 2, 'fregio': 2, 'fregio2': 2, 'candelabra': 1, 'rorn0': 2, 'rorn1': 2, 'soffitto': 1}
def adatta(nome, lh, r):
    """per i motivi ornamentali restringe il ritaglio r alla proporzione della superficie (lh = larghezza/altezza); 2 = si ripete in lunghezza"""
    tipo = RITAGLIA.get(nome)
    if not tipo: return r, 1
    m, u0, v0, u1, v1 = atl(nome)
    if m not in _PX:
        import cv2; _PX[m] = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'tex', m+'_diff.jpg')).shape
    h, w = _PX[m][:2]; q = lh/(abs((u1-u0)*w*(r[2]-r[0]))/max(1e-9, abs((v1-v0)*h*(r[3]-r[1])))); a, b, c, d = r
    if .92 < q < 1.09: return r, 1
    if q < 1: k = (a+c)/2; e = (c-a)/2*q; return (k-e, b, k+e, d), 1
    if tipo == 1: k = (b+d)/2; e = (d-b)/2/q; return (a, k-e, c, k+e), 1
    if abs(c-a) < .98:           # prima allarga il ritaglio alla fascia intera, poi ripete
        s = 1 if c >= a else -1; l = min(1, abs(c-a)*q); q = abs(c-a)*q/l; k = min(max((a+c)/2, l/2), 1-l/2); a, c = k-s*l/2, k+s*l/2
    n = max(1, round(q)); f = q/n
    if f < 1: k = (a+c)/2; e = (c-a)/2*f; a, c = k-e, k+e
    return (a, b, c, d), n
class Maglia:
    """d[mat] = (posizioni piatte, colori per triangolo, ao forzato per triangolo, normali lisce opzionali)"""
    def __init__(self):
        self.d = {}
        self.coperture = []      # (poligono xz, quota) per il calcolo della visibilita' del cielo

    def _m(self, mat):
        return self.d.setdefault(mat, ([], [], [], [], []))

    def tri(self, mat, a, b, c, col=(1, 1, 1), ao=-1.0, n=None, uv=None):
        p, cc, aa, nn, uu = self._m(mat)
        p.append((a, b, c)); cc.append(col); aa.append(ao); nn.append(n); uu.append(uv)

    def quad(self, mat, a, b, c, d, col=(1, 1, 1), ao=-1.0, n=None, uv=None):
        if uv:
            self.tri(mat, a, b, c, col, ao, n and (n[0], n[1], n[2]), (uv[0], uv[1], uv[2])); self.tri(mat, a, c, d, col, ao, n and (n[0], n[2], n[3]), (uv[0], uv[2], uv[3]))
        elif n:
            self.tri(mat, a, b, c, col, ao, (n[0], n[1], n[2])); self.tri(mat, a, c, d, col, ao, (n[0], n[2], n[3]))
        else:
            self.tri(mat, a, b, c, col, ao); self.tri(mat, a, c, d, col, ao)

    def quadro(self, nome, a, b, c, d, n=None, col=(1, 1, 1), ao=-1.0, r=(0, 0, 1, 1)):
        """immagine dell'atlante su un quadrilatero: a basso-sinistra, b basso-destra, c alto-destra, d alto-sinistra (visti di fronte)"""
        L = math.dist; r, n_ = adatta(nome, (L(a, b)+L(c, d))/max(1e-6, L(a, d)+L(b, c)), r)
        if n_ > 1:       # fascia lunga: si ripete invece di stirarsi
            z = lambda p, q, k: tuple(p[i]+(q[i]-p[i])*k/n_ for i in range(3))
            for k in range(n_): self._quadro(nome, z(a, b, k), z(a, b, k+1), z(d, c, k+1), z(d, c, k), n, col, ao, r)
        else: self._quadro(nome, a, b, c, d, n, col, ao, r)
    def _quadro(self, nome, a, b, c, d, n, col, ao, r):
        m, u0, v0, u1, v1 = atl(nome); U = lambda s, t: (u0+(u1-u0)*(r[0]+(r[2]-r[0])*s), v0+(v1-v0)*(r[1]+(r[3]-r[1])*t))
        self.quad(m, a, b, c, d, col, ao, n, (U(0, 0), U(1, 0), U(1, 1), U(0, 1)))

    def superficie(self, mat, f, nu, nv, col=(1, 1, 1), ao=-1.0, uv=None, inv=False, atlante=None, r=(0, 0, 1, 1), chiusa=False):
        """superficie parametrica liscia f(u,v)->(x,y,z), u,v in 0..1; normale = du x dv"""
        P = np.array([[f(i/nu, j/nv) for i in range(nu+1)] for j in range(nv+1)], float)
        if chiusa: du = np.roll(P[:, :-1], -1, 1)-np.roll(P[:, :-1], 1, 1); du = np.concatenate([du, du[:, :1]], 1)
        else: du = np.gradient(P, axis=1)
        N = np.cross(du, np.gradient(P, axis=0)); L = np.linalg.norm(N, axis=-1, keepdims=True); N = N/np.maximum(L, 1e-12); N = -N if inv else N
        Z = L[..., 0] < 1e-9                       # vertici degeneri (poli): normale dei vicini
        if Z.any():
            for j, i in zip(*np.where(Z)):
                q = N[max(0, j-1):j+2].reshape(-1, 3).sum(0); g = np.linalg.norm(q); N[j, i] = q/g if g > 1e-9 else (0, 1, 0)
        if atlante: lu = lambda Q: np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); r, _ = adatta(atlante, lu(P[nv//2])/max(1e-6, lu(P[:, nu//2])), r)
        if atlante: mat, u0, v0, u1, v1 = atl(atlante); uv = lambda s, t: (u0+(u1-u0)*(r[0]+(r[2]-r[0])*s), v0+(v1-v0)*(r[1]+(r[3]-r[1])*t))
        P = [[tuple(q) for q in w] for w in P]; N = [[tuple(q) for q in w] for w in N]
        for j in range(nv):
            for i in range(nu):
                k = ((j, i), (j, i+1), (j+1, i+1), (j+1, i)); k = k[::-1] if inv else k
                self.quad(mat, *(P[a][b] for a, b in k), col, ao, tuple(N[a][b] for a, b in k), tuple(uv(b/nu, a/nv) for a, b in k) if uv else None)

    def fan(self, mat, pts, col=(1, 1, 1), ao=-1.0):
        for i in range(1, len(pts) - 1):
            self.tri(mat, pts[0], pts[i], pts[i+1], col, ao)

    def box(self, mat, F, a0, a1, y0, y1, b0, b1, col=(1, 1, 1), ao=-1.0, fondo=False):
        P = [F(a, y, b) for y in (y0, y1) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
        A, B, C_ = P[4], P[5], P[7]     # orientamento del riferimento (destro o sinistro)
        su = ((C_[2]-A[2])*(B[0]-A[0])-(C_[0]-A[0])*(B[2]-A[2]))*(1 if y1 > y0 else -1) < 0
        q = lambda a, b, c, d: self.quad(mat, *((a, b, c, d) if su else (d, c, b, a)), col, ao)
        for i in range(4): j = (i+1) % 4; q(P[i], P[j], P[j+4], P[i+4])
        q(P[4], P[5], P[6], P[7])
        if fondo: q(P[3], P[2], P[1], P[0])

    def tornito(self, mat, c, profilo, lati=16, col=(1, 1, 1), ao=-1.0, a0=0.0, a1=2*math.pi):
        """superficie di rotazione liscia; profilo = [(raggio, y)] dal basso"""
        cx, cz = c
        if lati >= 12: lati = max(lati, min(96, int(abs(a1-a0)*max(r for r, _ in profilo)/.22)))      # niente tondi sfaccettati
        an = [a0 + (a1-a0)*i/lati for i in range(lati+1)]
        cs = [(math.cos(a), math.sin(a)) for a in an]
        seg = []
        for (r0, y0), (r1, y1) in zip(profilo, profilo[1:]): L = math.hypot(y1-y0, r1-r0) or 1; seg.append(((y1-y0)/L, -(r1-r0)/L))
        def med(p, q):      # spigolo vivo oltre i 45 gradi, altrimenti normale media
            if p[0]*q[0]+p[1]*q[1] < .70: return None
            a, b = p[0]+q[0], p[1]+q[1]; L = math.hypot(a, b) or 1; return a/L, b/L
        for k_, ((r0, y0), (r1, y1)) in enumerate(zip(profilo, profilo[1:])):
            nr, ny = seg[k_]; nr0, ny0 = (k_ > 0 and med(seg[k_-1], seg[k_])) or seg[k_]; nr1, ny1 = (k_ < len(seg)-1 and med(seg[k_], seg[k_+1])) or seg[k_]
            for (c0, s0), (c1, s1) in zip(cs, cs[1:]):
                a = (cx+r0*c0, y0, cz+r0*s0); b = (cx+r0*c1, y0, cz+r0*s1)
                e = (cx+r1*c1, y1, cz+r1*s1); f = (cx+r1*c0, y1, cz+r1*s0)
                n0 = (nr*c0, ny, nr*s0); n1 = (nr*c1, ny, nr*s1)
                if r0 < 1e-6: self.tri(mat, a, f, e, col, ao, (n0, n0, n1))
                elif r1 < 1e-6: self.tri(mat, a, f, b, col, ao, (n0, n0, n1))
                else: self.quad(mat, b, a, f, e, col, ao, ((nr0*c1, ny0, nr0*s1), (nr0*c0, ny0, nr0*s0), (nr1*c0, ny1, nr1*s0), (nr1*c1, ny1, nr1*s1)))

    def salva(self, nome):
        out = {}
        for mat, (p, c, a, n, u) in self.d.items():
            P = np.asarray(p, np.float32)
            N = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]).astype(np.float32)
            L = np.linalg.norm(N, axis=1); ok = L > 1e-7
            N = N/np.maximum(L, 1e-9)[:, None]
            N = np.repeat(N[:, None], 3, 1)
            for i, nn in enumerate(n):
                if nn is not None: N[i] = nn
            C = np.asarray(c, np.float32)
            if any(q is not None for q in u): U = np.full((len(P), 3, 2), np.nan, np.float32); [U.__setitem__(i, q) for i, q in enumerate(u) if q is not None]; out[mat+'|U'] = U[ok]
            out[mat+'|P'] = P[ok]; out[mat+'|N'] = N[ok]; out[mat+'|C'] = C[ok]; out[mat+'|A'] = np.asarray(a, np.float32)[ok]
        np.savez(os.path.join(TMP, nome+'.npz'), **out)
        import pickle
        pickle.dump(self.coperture, open(os.path.join(TMP, nome+'.cop'), 'wb'))
        print(nome, {k: len(v[0]) for k, v in self.d.items()})


_nb = [0]
def drappo(m, f, w, h, col, na=26, nb=9):
    """bandiera piana, il vento lo mette il visualizzatore: f(a, b) = punto a distanza a dall'asta e quota b; uv in metri, 10 m di scarto per sfasare ogni bandiera"""
    _nb[0] += 1; k = 10*(_nb[0] % 40)
    for i in range(na):
        for j in range(nb):
            Q = [(w*x/na, h(w*x/na)[0]+(h(w*x/na)[1]-h(w*x/na)[0])*y/nb) for x, y in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))]
            m.quad('bandiera', *[f(*q) for q in Q], col(j/nb), .95, uv=[(a, b+k) for a, b in Q])


def telaio(o, u, v=None):
    """riferimento locale: F(a,y,b) = o + a*u + b*v + y (o = x,y,z)"""
    u = np.asarray(u, float); u = u/np.hypot(*u)
    v = np.array([-u[1], u[0]]) if v is None else np.asarray(v, float)/np.hypot(*v)
    ox, oy, oz = o
    ux, uz = float(u[0]), float(u[1]); vx, vz = float(v[0]), float(v[1])
    return lambda a, y, b: (ox+a*ux+b*vx, oy+y, oz+a*uz+b*vz)


def arco(s0, s1, ys, tipo, n=8):
    """punti dell'intradosso da sinistra a destra (s,y)"""
    w = s1-s0; m = (s0+s1)/2
    if tipo == 'tondo':
        return [(m-w/2*math.cos(math.pi*i/n), ys+w/2*math.sin(math.pi*i/n)) for i in range(n+1)]
    if tipo == 'acuto':
        k = n//2; R = w*0.92; cL = s0+R; cR = s1-R
        amax = math.acos((cL-m)/R)
        L = [(cL-R*math.cos(amax*i/k), ys+R*math.sin(amax*i/k)) for i in range(k+1)]
        return L + [(2*m-x, y) for x, y in reversed(L[:-1])]
    return [(s0, ys), (s1, ys)]


def alt_arco(w, tipo):
    if tipo == 'tondo': return w/2
    if tipo == 'acuto':
        R = w*0.92; return math.sqrt(max(R*R-(R-w/2)**2, 0))
    return 0.0


def muro(M, A, B, y0, file, sommita, mat, col, n, rng=None, prof=0.32, ao=-1.0, mat_int=None, col_fn=None):
    """Parete A->B (xz). file = [(ybasso, yalto, mat, col, [aperture])], dal basso, contigue.
    apertura = dict(s0,s1,y0,ys,tipo,fondo=mat|None,col_fondo,prof,mostra)
    sommita = [(s,y)...] profilo superiore (s crescente). n = normale esterna (xz)."""
    dx, dz = B[0]-A[0], B[1]-A[1]; L = math.hypot(dx, dz)
    if L < 0.05: return
    dx /= L; dz /= L
    def P(s, y, d=0.0): return (A[0]+dx*s-n[0]*d, y, A[1]+dz*s-n[1]*d)
    # verso dei triangoli: normale geometrica = n
    flip = (dx*n[1]-dz*n[0]) < 0   # cross(dir,up)·n = (-dz,0,dx)·n
    def Q(m, a, b, c, d, co, r=False):
        if flip != r: M.quad(m, d, c, b, a, co, ao)
        else: M.quad(m, a, b, c, d, co, ao)
    ytop = y0
    for (yb, yt, m, co, ap) in file:
        s = 0.0
        for o in sorted(ap, key=lambda o: o['s0']):
            s0, s1, yo, ys, tipo = o['s0'], o['s1'], max(o['y0'], yb), o['ys'], o.get('tipo', 'retto')
            pr = o.get('prof', prof)
            if s0 > s+1e-3: Q(m, P(s, yb), P(s0, yb), P(s0, yt), P(s, yt), co)
            if yo > yb+1e-3: Q(m, P(s0, yb), P(s1, yb), P(s1, yo), P(s0, yo), co)
            ar = arco(s0, s1, ys, tipo, max(o.get('n', 8), min(24, int((s1-s0)*7))))
            for (a0, b0), (a1, b1) in zip(ar, ar[1:]):
                Q(m, P(a0, b0), P(a1, b1), P(a1, yt), P(a0, yt), co)
            # spallette
            mo = o.get('mostra') or m; cm = o.get('col_mostra') or co
            giro = [(s0, yo)] + ar + [(s1, yo)]
            for (a0, b0), (a1, b1) in zip(giro, giro[1:]):
                Q(mo, P(a0, b0), P(a1, b1), P(a1, b1, pr), P(a0, b0, pr), cm, True)
            if o.get('soglia', True): Q(mo, P(s1, yo), P(s0, yo), P(s0, yo, pr), P(s1, yo, pr), cm, True)
            if o.get('fondo'):
                f = [P(a, b, pr) for a, b in giro]
                if not flip: f = f[::-1]
                if o.get('atl'):
                    mm, u0, v0, u1, v1 = atl(o['atl']); mm = 'vetf' if o.get('fuori') else mm; yt_ = max(b for a, b in giro); g = giro if flip else giro[::-1]; U = [(u0+(u1-u0)*(a-s0)/(s1-s0), v0+(v1-v0)*(b-yo)/(yt_-yo)) for a, b in g]
                    for k in range(1, len(f)-1): M.tri(mm, f[0], f[k], f[k+1], (1, 1, 1), o.get('ao_fondo', ao), None, (U[0], U[k], U[k+1]))
                elif o['fondo'] in ('tela', 'vetro'):       # uv 0..1 sulla luce della finestra: impannata (telaio e tela) o stanza (interno calcolato dal materiale; nel colore larghezza/4 e altezza/4)
                    Pf = np.array(f, float); hz = Pf[:, [0, 2]]; e = hz[np.argmax(np.linalg.norm(hz-hz[0], axis=1))]-hz[0]; e /= np.linalg.norm(e)+1e-9; nf = np.cross(Pf[1]-Pf[0], Pf[2]-Pf[0]); e = e if e[0]*nf[2]-e[1]*nf[0] > 0 else -e; a = hz@e; st = o['fondo'] == 'vetro'
                    U = np.c_[(a-a.min())/np.ptp(a), (Pf[:, 1]-Pf[:, 1].min())/np.ptp(Pf[:, 1])]; k_ = 2*(int(abs(Pf[0, 0]*31+Pf[0, 1]*17+Pf[0, 2]*13)) % 30)
                    for k in range(1, len(f)-1): M.tri('stanza' if st else 'impannata', f[0], f[k], f[k+1], (float(min(1, np.ptp(a)/4)), float(min(1, np.ptp(Pf[:, 1])/4)), 1.0 if o.get('ricco') else .4) if st else (.93, .90, .84), o.get('ao_fondo', ao), None, tuple((float(U[z][0])+k_, float(U[z][1])) for z in (0, k, k+1)))
                else: M.fan(o['fondo'], f, o.get('col_fondo', (1, 1, 1)), o.get('ao_fondo', ao))
            if o.get('davanzale'):
                F = telaio((A[0], 0, A[1]), (dx, dz), n)
                M.box(o['davanzale'], F, s0-0.12, s1+0.12, yo-0.13, yo, -0.05, 0.13, o.get('col_dav', (.8, .78, .74)), ao, True)
            if o.get('bifora'):
                F = telaio((A[0], 0, A[1]), (dx, dz), n); mm = (s0+s1)/2
                c = P(mm, 0, pr*0.45)
                M.tornito('marmo', (c[0], c[2]), [(.11, yo), (.11, yo+.12), (.065, yo+.16), (.06, ys-.25), (.12, ys-.05), (.12, ys)], 8, (.95, .93, .88), ao)
                # timpano traforato: due archetti
                w = s1-s0; q = w/4
                arA = arco(s0, mm, ys, 'tondo', 6); arB = arco(mm, s1, ys, 'tondo', 6)
                for (a0, b0), (a1, b1) in list(zip(arA, arA[1:]))+list(zip(arB, arB[1:])):
                    def ty(x):
                        for (p, r), (p2, r2) in zip(ar, ar[1:]):
                            if p <= x <= p2+1e-6: return r+(r2-r)*((x-p)/max(p2-p, 1e-6))
                        return ys
                    d = pr*0.45
                    Q('marmo', P(a0, b0, d), P(a1, b1, d), P(a1, max(ty(a1), b1), d), P(a0, max(ty(a0), b0), d), (.60, .57, .51))
            s = s1
        if s < L-1e-3: Q(m, P(s, yb), P(L, yb), P(L, yt), P(s, yt), co)
        ytop = yt
    if sommita:
        m, co = (file[-1][2], file[-1][3]) if file else (mat, col)
        for (a0, b0), (a1, b1) in zip(sommita, sommita[1:]):
            if max(b0, b1) > ytop+1e-3:
                Q(m, P(a0, ytop), P(a1, ytop), P(a1, max(b1, ytop)), P(a0, max(b0, ytop)), co)


def merli(M, F, L, y, b0, b1, mat, col, w=0.95, gap=0.85, h=1.25, ghib=False):
    n = max(1, int((L+gap)//(w+gap))); passo = (L-w)/max(n-1, 1) if n > 1 else 0
    for i in range(n):
        a = i*passo
        M.box(mat, F, a, a+w, y, y+h, b0, b1, col)
        if ghib:
            M.box(mat, F, a, a+w*.3, y+h, y+h+.45, b0, b1, col); M.box(mat, F, a+w*.7, a+w, y+h, y+h+.45, b0, b1, col)


def tetto_falde(M, poly, asse, gronda, pend, mat='tetto', col=(1, 1, 1), sporto=0.38, spess=0.13, tipo='capanna', ao=-1.0, chiusi=()):
    """tetto a capanna/falda su poligono convesso. ritorna h(x,z) dell'intradosso"""
    from shapely.geometry import Polygon, box as sbox
    from shapely.ops import split
    pg = Polygon(poly); c = np.array(pg.centroid.coords[0]); a = np.asarray(asse, float); a /= np.hypot(*a)
    q = np.array([-a[1], a[0]])
    pr = [float(np.dot(np.array(p)-c, q)) for p in poly]
    lo, hi = min(pr), max(pr); mid = (lo+hi)/2; half = (hi-lo)/2
    if tipo == 'capanna': h = lambda x, z: gronda + pend*(half-abs((x-c[0])*q[0]+(z-c[1])*q[1]-mid))
    else: h = lambda x, z: gronda + pend*((x-c[0])*q[0]+(z-c[1])*q[1]-lo)
    big = pg.buffer(sporto, join_style=2, mitre_limit=2.0)
    for A, B in chiusi:       # verso il vicino il tetto si ferma sul muro comune, senza sporgere
        d = np.subtract(B, A); d = d/np.hypot(*d); n = np.array([-d[1], d[0]]); n = n if np.dot(n, c-np.array(A)) > 0 else -n; A = np.array(A)
        r = big.intersection(Polygon([A-d*90, A+d*90, A+d*90+n*90, A-d*90+n*90])); big = r if r.geom_type == 'Polygon' and r.area > 1 else big
    # falda viva: il colmo cede al centro, le lastre ondeggiano, la gronda e' irregolare (muri e intradosso restano sul piano teorico)
    import zlib
    rs = np.random.default_rng(zlib.crc32(repr([round(float(v), 2) for v in poly[0]]).encode())); pa = [float(np.dot(np.array(p)-c, a)) for p in poly]; l0, l1 = min(pa), max(pa); lung = max(l1-l0, .1)
    ced = min(.26, lung*rs.uniform(.008, .022)); fa = rs.uniform(0, 6.28, 6)
    def giu(x, z):
        u = float((x-c[0])*a[0]+(z-c[1])*a[1]); v = float((x-c[0])*q[0]+(z-c[1])*q[1]-mid); t = min(1, max(0, (u-l0)/lung)); w = max(0, 1-abs(v)/max(half, .1)) if tipo == 'capanna' else max(0, 1-(v/max(half, .1))**2)
        return -ced*4*t*(1-t)*w + .022*(math.sin(u*1.3+v*.7+fa[0])+math.sin(v*1.9-u*.6+fa[1])+.6*math.sin(u*2.9+v*2.3+fa[2]))
    def sopra(x, z): return h(x, z)+spess+giu(x, z)
    def norm(x, z): e = .25; v = np.array([sopra(x-e, z)-sopra(x+e, z), 2*e, sopra(x, z-e)-sopra(x, z+e)]); return tuple(v/np.linalg.norm(v))
    parti = []; o = c+q*mid; R = 80
    if tipo == 'capanna':
        for s in (1, -1):
            hp = Polygon([o-a*R, o+a*R, o+a*R+q*s*R, o-a*R+q*s*R]); g = big.intersection(hp)
            parti += [k for k in getattr(g, 'geoms', [g]) if k.geom_type == 'Polygon' and k.area > .05]
    else: parti = [big]
    for g in parti:
        pts = list(g.exterior.coords)[:-1]
        if g.exterior.is_ccw: pts = pts[::-1]
        if ced < .075 and g.convex_hull.area < g.area*1.01: M.fan('legno', [(x, h(x, z), z) for x, z in pts][::-1], (.55, .5, .45), ao)
        else:       # falda che cede: l'assito dritto sbucherebbe fra le lastre, basta la fascia in vista sotto la gronda
            interno = pg.buffer(-.25, join_style=2)
            for k_ in [r for r in [g.difference(interno)] for r in (r.geoms if hasattr(r, 'geoms') else [r]) if r.geom_type == 'Polygon']:
                for t_ in __import__('shapely').constrained_delaunay_triangles(k_).geoms:
                    if k_.contains(t_.representative_point()): e = list(t_.exterior.coords)[:3]; e = e if t_.exterior.is_ccw else e[::-1]; M.tri('legno', *[(x, h(x, z)-.015, z) for x, z in e], (.55, .5, .45), ao)
        verso = 1 if tipo == 'capanna' and float(np.dot(np.array(g.centroid.coords[0])-o, q)) > 0 else -1; dq = q*verso; inc = math.sqrt(1+pend*pend); sf = (zlib.crc32(repr(round(float(c[0]), 1)).encode()) % 97)*.4
        def uvt(x, z): d = (x-c[0])*q[0]+(z-c[1])*q[1]-mid; return (float(x*dq[1]-z*dq[0]), float(-(d*verso)*inc+sf))       # corsi sempre paralleli alla gronda
        cen = np.array(g.centroid.coords[0]); orlo = []       # orlo a lastre: passo ~0,9 m, sporgenza e quota diseguali
        for i in range(len(pts)):
            p0, p1 = np.array(pts[i]), np.array(pts[(i+1) % len(pts)]); L_ = float(np.hypot(*(p1-p0))); colmo = tipo == 'capanna' and max(abs(float(np.dot(p0-o, q))), abs(float(np.dot(p1-o, q)))) < .02
            k = max(1, int(round(L_/(1.8 if colmo else .95)))); nn_ = np.array([p1[1]-p0[1], p0[0]-p1[0]])/max(L_, 1e-6); nn_ = nn_ if np.dot(nn_, (p0+p1)/2-cen) > 0 else -nn_
            for e in range(k):
                w = p0+(p1-p0)*(e/k); d = 0 if (e == 0 or colmo) else rs.uniform(-.055, .055); orlo.append((float(w[0]+nn_[0]*d), float(w[1]+nn_[1]*d), colmo))
        G = Polygon([p[:2] for p in orlo]); G = G if G.is_valid else g
        us = np.arange(l0-1, l1+1+2.4, 2.4); vs = np.arange(mid*0-half-1, half+1+1.9, 1.9)
        for u0 in us[:-1]:
            for v0 in vs[:-1]:
                cel = Polygon([o+a*u+q*v for u, v in ((u0, v0), (u0+2.4, v0), (u0+2.4, v0+1.9), (u0, v0+1.9))]); r = G.intersection(cel)
                for k_ in [t for k in (r.geoms if hasattr(r, 'geoms') else [r]) if k.geom_type == 'Polygon' and k.area >= .004 for t in ([k] if k.convex_hull.area < k.area*1.002 else __import__('shapely').constrained_delaunay_triangles(k).geoms)]:
                    e = list(k_.exterior.coords)[:-1]; e = e[::-1] if k_.exterior.is_ccw else e; V = [(x, sopra(x, z), z) for x, z in e]; W = [norm(x, z) for x, z in e]
                    for i in range(1, len(V)-1): M.tri(mat, V[0], V[i], V[i+1], col, ao, (W[0], W[i], W[i+1]), (uvt(*e[0]), uvt(*e[i]), uvt(*e[i+1])))
        for i in range(len(orlo)):
            (x0, z0, k0), (x1, z1, k1) = orlo[i], orlo[(i+1) % len(orlo)]
            if k0 and k1: continue
            M.quad(mat, (x1, h(x1, z1)-.01, z1), (x0, h(x0, z0)-.01, z0), (x0, sopra(x0, z0), z0), (x1, sopra(x1, z1), z1), tuple(k*.72 for k in col), ao)
    if tipo == 'capanna':      # tegole di colmo, una fila di pezzi leggermente disallineati
        r = big.intersection(__import__('shapely').geometry.LineString([o-a*R, o+a*R]))
        for r in [k for k in getattr(r, 'geoms', [r]) if k.geom_type == 'LineString' and k.length > .3]:
            A_, B_ = np.array(r.coords[0]), np.array(r.coords[-1]); L_ = float(np.hypot(*(B_-A_))); k = max(1, int(round(L_/1.15))); d = (B_-A_)/max(L_, 1e-6)
            for i in range(k):
                p, w = A_+d*L_*i/k, A_+d*L_*(i+1.04)/k; la, up = rs.uniform(.15, .19), rs.uniform(.045, .085); t = rs.uniform(.72, 1.05); cc = tuple(x*t for x in col)
                P_ = lambda b, s, y: (float(b[0]+q[0]*s), float(sopra(b[0], b[1])+y), float(b[1]+q[1]*s))
                for s in (1, -1):
                    X = [P_(p, 0, up), P_(w, 0, up), P_(w, s*la, -la*pend+.012), P_(p, s*la, -la*pend+.012)]; nv = np.cross(np.subtract(X[1], X[0]), np.subtract(X[2], X[0])); M.quad(mat, *(X if nv[1] > 0 else X[::-1]), cc, ao)
    M.coperture.append((poly, gronda+pend*half*.5))
    return h, (c, a, q, mid)


def cima_parete(A, B, h, g):
    """profilo superiore del muro A->B sotto un tetto a capanna (aggiunge il punto di colmo)"""
    c, a, q, mid = g
    L = math.hypot(B[0]-A[0], B[1]-A[1])
    da = (A[0]-c[0])*q[0]+(A[1]-c[1])*q[1]-mid; db = (B[0]-c[0])*q[0]+(B[1]-c[1])*q[1]-mid
    pr = [(0, h(*A)+.06)]
    if da*db < -1e-6:
        t = da/(da-db); p = (A[0]+(B[0]-A[0])*t, A[1]+(B[1]-A[1])*t); pr.append((L*t, h(*p)+.06))
    return pr+[(L, h(*B)+.06)]


# le torri quadrate sono in torri.py
