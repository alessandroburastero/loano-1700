"""Monumenti del borgo: volumi, posizioni e aperture del modello originale (Loano.glb), ricostruiti con muri, vani, cornici e tetti veri.
Le aperture si leggono dal GLB, cosi' il disegno dell'autore resta quello. Ogni monumento ha un nome che ritorna in schede e controlli."""
import json, math, os, random
import numpy as np
from shapely.geometry import Polygon, LineString
from maglia import *
import luogo as L
from leggi_glb import nodi
T = Terreno(); G = {n: p for n, p in nodi() if not n.startswith(('Casa del', 'Oliveti', 'Costa'))}
CH = (1.10, 1.02, .86); PI = (.80, .755, .67); LE = (.60, .47, .36); SC = (.42, .33, .26); FE = (.16, .15, .14)
trova = lambda s: next(v for k, v in G.items() if k.startswith(s))
def ccw(p): p = [tuple(map(float, q)) for q in p]; return p if Polygon(p).exterior.is_ccw else p[::-1]
def lati(p):
    for i in range(len(p)):
        A, B = np.array(p[i]), np.array(p[(i+1) % len(p)]); d = B-A; l = float(np.hypot(*d)); n = np.array([d[1], -d[0]])/l; yield A, B, l, n, telaio((A[0], 0, A[1]), d/l, n)
def spinta(p, d):
    """poligono allargato di d con gli stessi vertici, sugli spigoli"""
    N = [q[3] for q in lati(p)]; out = []
    for i, v in enumerate(p): a, b = N[i-1], N[i]; m = a+b; m = m/np.dot(m, m)*2; out.append(tuple(np.array(v)+m*d))
    return out
def anello(M, p, prof, mat, col, ao=-1.0):
    """cornice tutt'intorno: prof = [(sporgenza, quota)] dal basso"""
    P = [spinta(p, d) for d, _ in prof]
    for k in range(len(prof)-1):
        for i in range(len(p)): j = (i+1) % len(p); y0, y1 = prof[k][1], prof[k+1][1]; a, b, c, d = P[k][i], P[k][j], P[k+1][j], P[k+1][i]; M.quad(mat, (b[0], y0, b[1]), (a[0], y0, a[1]), (d[0], y1, d[1]), (c[0], y1, c[1]), col, ao)
def cornicione(M, p, y, h=.55, s=.45, mat='intonacom', col=CH): anello(M, p, [(0, y), (.07, y+h*.05), (.07, y+h*.28), (s*.45, y+h*.42), (s*.5, y+h*.6), (s, y+h*.72), (s, y+h*.96), (s*.96, y+h)], mat, col)
def fascia(M, p, y, h=.3, s=.10, mat='intonacom', col=CH): anello(M, p, [(0, y), (s, y+.03), (s, y+h-.03), (0, y+h)], mat, col)

def vani(pa, segno=None):
    """rettangoli di vetro del modello originale: centro in pianta, mezza larghezza, quote"""
    V = []; T_ = pa.get('243839'); 
    if T_ is None: return V
    for a, b in zip(T_[::2], T_[1::2]):
        q = np.concatenate([a, b]); lo, hi = q.min(0), q.max(0); w = math.hypot(hi[0]-lo[0], hi[2]-lo[2])
        if w > .5 and hi[1]-lo[1] > .4: V.append(((lo[0]+hi[0])/2, (lo[2]+hi[2])/2, w/2, lo[1], hi[1]))
    return V

def cornice(M, F, o, col=CH, mat='concio', sp=.16, d=.06, dav=True, cimasa=False):
    s0, s1, y0, y1 = o['s0'], o['s1'], o['y0'], o['ys']; tondo = o.get('tipo') == 'tondo'
    for a in (s0-sp, s1): M.box(mat, F, a, a+sp, y0, y1, -.04, d, col)
    if tondo:
        a = arco(s0, s1, y1, 'tondo', 12); b = arco(s0-sp, s1+sp, y1, 'tondo', 12)
        for i in range(12): Q = [(a[i], d), (a[i+1], d), (b[i+1], d), (b[i], d)]; M.quad(mat, *[F(q[0], q[1], e) for q, e in Q][::-1], col); M.quad(mat, *[F(q[0], q[1], e) for q, e in ((b[i], d), (b[i+1], d), (b[i+1], -.04), (b[i], -.04))][::-1], col)
    else: M.box(mat, F, s0-sp, s1+sp, y1, y1+sp, -.04, d, col, -1, True)
    if cimasa: M.box(mat, F, s0-sp-.12, s1+sp+.12, y1+sp+.10, y1+sp+.24, -.04, d+.16, col, -1, True)
    if dav: M.box(mat, F, s0-sp-.06, s1+sp+.06, y0-.16, y0, -.04, d+.10, col, -1, True)

def portale(M, F, c, lar, yg, h, col=PI, ta='retto', mat='concio', cim=.55, legno=LE):
    """battenti specchiati, stipiti e cimasa; il vano va aperto nel muro"""
    s0, s1 = c-lar/2, c+lar/2; M.box('concio', F, s0-.3, s1+.3, yg-.6, yg+.10, -.5, .35, PI); y1 = yg+h
    for a in (s0-.34, s1): M.box(mat, F, a, a+.34, yg-.4, y1, -.1, .14, col); M.box(mat, F, a-.05, a+.39, yg-.4, yg+.42, -.1, .20, col)
    if ta == 'retto':
        M.box(mat, F, s0-.34, s1+.34, y1, y1+.36, -.1, .14, col, -1, True); M.box(mat, F, s0-.42, s1+.42, y1+.36, y1+.36+cim*.35, -.1, .18, col, -1, True); M.box(mat, F, s0-.58, s1+.58, y1+.36+cim*.35, y1+.36+cim*.7, -.1, .40, col, -1, True)
    for e in (0, 1):
        a0 = s0+lar/2*e+.03; a1 = a0+lar/2-.06; n = max(3, int(h/1.0))
        for k in range(n): y0_, y1_ = yg+.18+(h-.24)*k/n, yg+.18+(h-.24)*(k+1)/n; M.box('porta', F, a0+.10, a1-.10, y0_+.09, y1_-.09, -.36, -.30, tuple(v*.92 for v in legno), -1, True); M.box('porta', F, a0+.2, a1-.2, y0_+.19, y1_-.19, -.30, -.27, legno, -1, True)
        for k in range(2): [M.tornito('ferro', (F(a0+.12+(a1-a0-.24)*k, 0, -.31)[0], F(a0+.12+(a1-a0-.24)*k, 0, -.31)[2]), [(0, y), (.035, y+.02), (.035, y+.05), (0, y+.07)], 6, FE) for y in np.arange(yg+.4, y1-.2, .55)]

def facciate(M, p, yb, top, V, mat, col, extra={}, prof=.38, vetro='vetro', cor=True, tipo=None, ricco=True, cimasa=lambda o: False, solo=None):
    """muri con le aperture lette dal modello. extra[i] = aperture aggiunte al lato i. ritorna i telai dei lati"""
    out = []
    for i, (A, B, l, n, F) in enumerate(lati(p)):
        if solo is not None and i not in solo: out.append((F, l, [])); continue
        ap = list(extra.get(i, [])); d = (B-A)/l
        for (x, z, w, y0, y1) in V:
            s = float(np.dot((x-A[0], z-A[1]), d)); e = float(np.dot((x-A[0], z-A[1]), n))
            if -.2 < e < .75 and w < s < l-w:
                o = dict(s0=s-w, s1=s+w, y0=y0+DY[0], ys=y1+DY[0], tipo='retto', prof=prof, fondo=vetro, ricco=ricco, vista=1)
                if tipo and tipo(o): o.update(tipo='tondo', ys=o['ys']-w)
                ap.append(o)
        alt = lambda o: o['ys']+alt_arco(o['s1']-o['s0'], o['tipo']); righe = []
        for o in sorted(ap, key=lambda o: o['y0']):      # righe di aperture che si toccano in altezza
            r = next((r for r in righe if o['y0'] < r[1]-.02 and all(o['s1'] <= q['s0'] or o['s0'] >= q['s1'] for q in r[2])), None)
            if r: r[0] = min(r[0], o['y0']); r[1] = max(r[1], alt(o)); r[2].append(o)
            else: righe.append([o['y0'], alt(o), [o]])
        righe.sort(key=lambda r: r[0]); f = []; y = yb
        for k, r in enumerate(righe): y2 = top if k == len(righe)-1 else max((r[1]+righe[k+1][0])/2, r[1]+.01); f.append((y, y2, mat, col, r[2])); y = y2
        muro(M, tuple(A), tuple(B), yb, f or [(yb, top, mat, col, [])], [(0, top), (l, top)], mat, col, n, prof=prof)
        for o in ap:
            if cor and o.get('vista'): cornice(M, F, o, cimasa=cimasa(o))
        out.append((F, l, ap))
    return out
DY = [0.0]      # quota del terreno sotto il monumento in lavorazione

def falda(M, mat, pts, col=(1, 1, 1), passo=1.6, onda=.022, spess=.12):
    """falda piana qualsiasi (3-4 vertici, i primi due sulla gronda): celle ondulate, corsi paralleli alla gronda, bordo con spessore"""
    from shapely import constrained_delaunay_triangles as tri
    P = [np.array(q, float) for q in pts]; u = P[1]-P[0]; u /= np.linalg.norm(u); n = np.cross(u, P[-1]-P[0]); n /= np.linalg.norm(n)
    if n[1] < 0: n = -n
    v = np.cross(n, u); v = v if v[1] > 0 else -v; q2 = [(float(np.dot(q-P[0], u)), float(np.dot(q-P[0], v))) for q in P]; g = Polygon(q2).buffer(0); x0, y0, x1, y1 = g.bounds; su = np.cross(u, v)[1] > 0
    fa = (abs(P[0][0]*3.1)+abs(P[0][2]*7.7)) % 6.28; dn = lambda a, b: onda*(math.sin(a*1.4+b*.8+fa)+math.sin(b*2.1-a*.5+fa*2)); f = lambda a, b: tuple(P[0]+u*a+v*b+n*(dn(a, b)+spess))
    for a in np.arange(x0, x1, passo):
        for b in np.arange(y0, y1, passo):
            c = g.intersection(Polygon([(a, b), (a+passo, b), (a+passo, b+passo), (a, b+passo)]))
            for k in getattr(c, 'geoms', [c]):
                if k.geom_type != 'Polygon' or k.area < .003: continue
                e = list(k.exterior.coords)[:-1]; e = e if k.exterior.is_ccw == su else e[::-1]
                for i in range(1, len(e)-1): t = (e[0], e[i], e[i+1]); M.tri(mat, *[f(*w) for w in t], col, -1, None, tuple((w[0]+fa*9, w[1]) for w in t))
    a, b = q2[0], q2[1]; k = max(1, int(abs(b[0]-a[0])/.9))
    for i in range(k): s0, s1 = a[0]+(b[0]-a[0])*i/k, a[0]+(b[0]-a[0])*(i+1)/k; Q = [f(s0, 0), f(s1, 0), tuple(np.array(f(s1, 0))-n*spess*1.2), tuple(np.array(f(s0, 0))-n*spess*1.2)]; M.quad(mat, *Q, tuple(c*.7 for c in col))
def colmo(M, mat, a, b, col=(1, 1, 1), r=.13, alza=.10):
    """tegole di colmo o displuvio: pezzi sovrapposti"""
    a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b-a); d = (b-a)/l; k = max(1, int(l/.55)); s = np.cross(d, (0, 1, 0)); s /= np.linalg.norm(s)+1e-9; up = np.cross(s, d); up = up if up[1] > 0 else -up
    for i in range(k):
        p, q = a+d*l*i/k, a+d*l*(i+1.12)/k; r0, r1 = r*1.08, r*.92; an = [math.pi*j/5 for j in range(6)]; c = lambda o, R, t, h: tuple(o+s*R*math.cos(t)+up*(R*math.sin(t)*.8+h))
        for t0, t1 in zip(an, an[1:]): M.quad(mat, c(p, r0, t0, alza+.02), c(q, r1, t0, alza), c(q, r1, t1, alza), c(p, r0, t1, alza+.02), tuple(v*.92 for v in col))
def tetto_pad(M, p, y, alt, mat, sporto=.5, rid=None, col=(1, 1, 1)):
    """padiglione su rettangolo (colmo lungo) o piramide su poligono; rid = arretramento dei capi del colmo"""
    q = spinta(p, sporto); P = [(a, y, b) for a, b in q]; c = np.mean(q, 0)
    if len(p) == 4 and rid != 0:
        l = [math.dist(q[i], q[(i+1) % 4]) for i in range(4)]; k = 0 if l[0] >= l[1] else 1; A, B, C_, D = (P[(i+k) % 4] for i in range(4)); L_, W = math.dist(A, B), math.dist(B, C_); r = rid or W/2; m0, m1 = (np.array(A)+D)/2, (np.array(B)+C_)/2; d = (m1-m0)/L_; e0, e1 = m0+d*r, m1-d*r; e0[1] = e1[1] = y+alt
        for f in ((A, B, e1, e0), (C_, D, e0, e1), (B, C_, e1), (D, A, e0)): falda(M, mat, f, col)
        colmo(M, mat, e0, e1, col)
        for a, b in ((A, e0), (D, e0), (B, e1), (C_, e1)): colmo(M, mat, a, b, col)
        M.coperture.append((q, y+alt*.55))
    else:
        t = (c[0], y+alt, c[1])
        for i in range(len(P)): falda(M, mat, (P[i], P[(i+1) % len(P)], t), col); colmo(M, mat, P[i], t, col, .10)
        M.coperture.append((q, y+alt*.45))
    pi = spinta(p, sporto-.02); M.fan('legno', [(a, y-.02, b) for a, b in pi], (.6, .5, .4))
RETT = {'Palazzo': ((53, -31), -24.6, 17.5, 14), 'Casa Richeri': ((4.5, 113.5), -2.3, 6.35, 5)}      # corpi rettangolari: gli sporti del modello non devono spezzare la facciata
def scatola(nome):
    if nome in RETT: o, th, a, b = RETT[nome]; return [loc(th, x, z, o) for x, z in ((-a, -b), (a, -b), (a, b), (-a, b))]
    return next(m['p'] for m in L.MON if m['nome'].startswith(nome))
def suolo(p): h = [float(T(*q)) for q in p]; DY[0] = float(np.mean(h)); return min(h)-.7
def lato_verso(p, v):
    return max(range(len(p)), key=lambda i: float(np.dot(list(lati(p))[i][3], v)))
def loc(th, x, z, o): c, s = math.cos(math.radians(th)), math.sin(math.radians(th)); return (x*c+z*s+o[0], -x*s+z*c+o[1])

def palazzo(M):
    pa = trova('Palazzo Doria'); p = ccw(scatola('Palazzo')); yb = suolo(p); y = DY[0]; c0 = (53, -31); fr = np.subtract(loc(-24.6, 0, 1, c0), c0); f = lato_verso(p, fr); col = (1.18, .84, .46)
    V = [v for v in vani(pa) if v[3] < 19]; F, l = list((q[4], q[2]) for q in lati(p))[f]; porta = dict(s0=l/2-1.45, s1=l/2+1.45, y0=yb, ys=y+4.7, tipo='retto', prof=.42, fondo='porta', col_fondo=SC)
    V = [v for v in V if not (abs(np.dot((v[0]-lati_c(p, f)[0], v[1]-lati_c(p, f)[1]), lati_d(p, f))) < 1.6 and v[3] < 6 and np.dot((v[0]-c0[0], v[1]-c0[1]), fr) > 12)]
    out = facciate(M, p, yb, y+19, V, 'intonacom', col, {f: [porta]}, cimasa=lambda o: 1.9 < o['ys']-o['y0'] and o['y0'] > y+9)
    anello(M, p, [(.16, yb), (.16, y+1.1), (.05, y+1.25), (0, y+1.26)], 'concio', PI); fascia(M, p, y+8.95, .42, .14); fascia(M, p, y+9.9, .16, .08); cornicione(M, p, y+18.35, .75, .62)
    for i, (F_, l_, _) in enumerate(out):      # bugnato d'angolo e lesene del modello
        for a in (0, l_):
            for k in range(29): w = .85 if k % 2 else .55; s0, s1 = (0, w) if a == 0 else (l_-w, l_); M.box('concio', F_, s0-.06*(a == 0), s1+.06*(a > 0), y+1.28+.585*k, y+1.28+.585*k+.545, -.02, .06, PI, -1, True)
    F = out[f][0]
    for a in (l/2-5.4, l/2+5.4): M.box('intonacom', F, a-.35, a+.35, y+1.2, y+18.35, -.02, .13, CH)
    portale(M, F, l/2, 2.9, y, 4.7, cim=.8)
    for k in range(5): M.box('concio', F, l/2-2.4+.12*k, l/2+2.4-.12*k, yb, y+.02-.0+.10*k-.42, .2, 2.0-.36*k, PI)
    # balcone in pietra su mensole
    yb_ = y+9.98; a0, a1 = l/2-5.0, l/2+5.0; M.box('concio', F, a0, a1, yb_-.22, yb_, -.05, 1.35, PI, -1, True); M.box('concio', F, a0-.06, a1+.06, yb_-.08, yb_, -.05, 1.43, PI, -1, True)
    for k in range(6): a = a0+.5+(a1-a0-1.0)*k/5; M.box('concio', F, a-.17, a+.17, yb_-.62, yb_-.22, -.05, 1.05, PI, -1, True); M.box('concio', F, a-.17, a+.17, yb_-1.05, yb_-.62, -.05, .55, PI, -1, True)
    for k in range(36):
        a = a0+.2+(a1-a0-.4)*k/35; q = F(a, 0, 1.24); M.tornito('marmo', (q[0], q[2]), [(.055, yb_), (.055, yb_+.06), (.035, yb_+.12), (.085, yb_+.32), (.035, yb_+.62), (.055, yb_+.70), (.055, yb_+.78)], 8, (.9, .87, .8))
    for a in (a0, a1): 
        for k in range(5): q = F(a+(.12 if a == a0 else -.12), 0, .18+.22*k); M.tornito('marmo', (q[0], q[2]), [(.055, yb_), (.035, yb_+.12), (.085, yb_+.32), (.035, yb_+.62), (.055, yb_+.78)], 8, (.9, .87, .8))
        M.box('concio', F, a-(.0 if a == a0 else .24), a+(.24 if a == a0 else 0), yb_+.78, yb_+.92, -.05, 1.36, PI, -1, True)
    M.box('concio', F, a0, a1, yb_+.78, yb_+.92, 1.12, 1.36, PI, -1, True)
    tetto_pad(M, p, y+19.08, 5, 'coppi', .75, col=(.92, .84, .78))
    for sx in (-2.7, 2.7):      # i due abbaini del modello originale
        q = ccw([loc(-24.6, sx+a, 12.7+b, c0) for a, b in ((-1.2, -2), (1.2, -2), (1.2, 2), (-1.2, 2))]); facciate(M, q, y+19, y+21.9, [v for v in vani(pa) if v[3] > 19], 'intonacom', col, cor=False, prof=.2); tetto_pad(M, q, y+21.92, 1.0, 'tetto', .32)
    for a, b in ((-11, -5), (10, 6), (3, -9)): x, z = loc(-24.6, a, b, c0); import citta as C; C.comignolo(M, x, z, y+19.4, y+24.2-abs(b)*.1, col, random.Random(a), True)
def lati_c(p, i): A, B = np.array(p[i]), np.array(p[(i+1) % len(p)]); return (A+B)/2
def lati_d(p, i): A, B = np.array(p[i]), np.array(p[(i+1) % len(p)]); return (B-A)/np.hypot(*(B-A))

def torre(M):
    pa = trova('Torre penta'); p = ccw(scatola('Torre')); yb = suolo(p)-.5; y = DY[0]; col = (1.12, .90, .60)
    out = facciate(M, p, yb, y+23, vani(pa), 'intonacom', col, prof=.55, cimasa=lambda o: True)
    anello(M, p, [(.75, yb), (.42, y+2.4), (.12, y+3.3), (.26, y+3.36), (.26, y+3.56), (0, y+3.62)], 'concio', PI); fascia(M, p, y+11.0, .5, .20, 'concio', PI); cornicione(M, p, y+22.2, .8, .55, 'concio', PI)
    for F_, l_, _ in out:
        for a in (0, l_):
            for k in range(31): w = .95 if k % 2 else .6; s0, s1 = (-.05, w) if a == 0 else (l_-w, l_+.05); M.box('concio', F_, s0, s1, y+3.62+.6*k, y+3.62+.6*k+.56, -.02, .055, PI, -1, True)
        n = max(2, int(l_/2.6)); w = l_/n      # parapetto con troniere
        for k in range(n): M.box('intonacom', F_, w*k+.45, w*(k+1)-.45, y+23, y+24.15, -.75, .30, col); M.box('concio', F_, w*k+.40, w*(k+1)-.40, y+24.15, y+24.27, -.80, .36, PI, -1, True)
        M.box('intonacom', F_, 0, l_, y+22.9, y+23.45, -.70, .28, col)
    M.fan('concio', [(a, y+23.02, b) for a, b in p][::-1], PI); M.coperture.append((p, y+23.2))
def galleria(M):
    p = ccw(scatola('Galleria')); suolo(p); y = DY[0]; c = np.mean(p, 0); col = (1.18, .84, .46); V = vani(trova('Galleria')); th = -20.6; o = (31, -53)
    facciate(M, p, y+7.0, y+12, V, 'intonacom', col, cimasa=lambda o: False); fascia(M, p, y+7.0, .32, .10, 'concio', PI); cornicione(M, p, y+11.5, .5, .4); tetto_pad(M, p, y+12.02, 1.6, 'tetto', .42)
    xs = [-11.1]+[-8.7+2.9*k for k in range(7)]+[11.1]
    for s in (-1, 1):      # portico: pilastri del modello, uniti da archi ribassati
        A, B = loc(th, -11.5, s*1.95, o), loc(th, 11.5, s*1.95, o); d = np.subtract(B, A)/23; n = np.subtract(loc(th, 0, s, o), o); ap = []
        for a, b in zip(xs, xs[1:]): a0, a1 = a+11.5+.42, b+11.5-.42; ap.append(dict(s0=a0, s1=a1, y0=y-.7, ys=y+6.55-(a1-a0)/2, tipo='tondo', prof=.8, mostra='concio', soglia=False))
        for est in (0, .8): N = n if est == 0 else -n; Q = [tuple(np.array(v)-n*est) for v in (A, B)]; muro(M, *Q, y-.7, [(y-.7, y+7, 'concio', PI, [dict(q, prof=.8 if est == 0 else .01) for q in ap])], [(0, y+7), (23, y+7)], 'concio', PI, N)
        F = telaio((A[0], 0, A[1]), d, n)
        for x in xs: M.box('concio', F, x+11.5-.46, x+11.5+.46, y+5.0, y+5.18, -.86, .06, PI, -1, True); M.box('concio', F, x+11.5-.48, x+11.5+.48, y-.7, y+.35, -.88, .08, PI)
    M.fan('legno', [(a, y+6.98, b) for a, b in p], LE)

def duomo(M):
    pa = trova('San Giovanni'); p = ccw(scatola('San Gio')); yb = suolo(p); y = DY[0]; o = (-8, 3); fr = np.subtract(loc(83.1, 0, 1, o), o); f = lato_verso(p, fr); col = (1.14, .98, .72); ex = {}
    ls = list(lati(p))
    for i, (A, B, l, n, F) in enumerate(ls):
        if i == f: ex[i] = [dict(s0=l/2-1.65, s1=l/2+1.65, y0=yb, ys=y+4.6, tipo='retto', prof=.45, fondo='porta', col_fondo=SC)]
        else: ex[i] = [dict(s0=l/2-.72, s1=l/2+.72, y0=y+5.6, ys=y+7.95, tipo='tondo', prof=.75, fondo='intonacom', col_fondo=(.9, .85, .74), n=14)]      # nicchie
    retro = lato_verso(p, (-1, 0)); ex[retro] = []      # qui si innesta il presbiterio
    V = [v for v in vani(pa) if v[2] > 1]; facciate(M, p, yb, y+20, V, 'intonacom', col, ex, prof=.5, vetro='vetrata')
    anello(M, p, [(.42, yb), (.42, y+.42), (.30, y+.5), (.12, y+.55), (.12, y+1.5), (.34, y+1.62), (.34, y+1.98), (.06, y+2.1), (0, y+2.11)], 'concio', PI); fascia(M, p, y+10.0, .45, .18); fascia(M, p, y+9.55, .14, .09); fascia(M, p, y+14.6, .3, .12); anello(M, p, [(0, y+17.6), (.14, y+17.65), (.14, y+18.0), (.22, y+18.05), (.22, y+18.9), (.42, y+19.05), (.55, y+19.3), (.85, y+19.45), (.85, y+19.8), (.8, y+20)], 'intonacom', CH)
    for i, (A, B, l, n, F) in enumerate(ls):
        for a0, a1 in ((0, .85), (l-.85, l)):      # lesene binate sugli spigoli, con base e capitello
            M.box('intonacom', F, a0, a1, y+2.1, y+9.5, -.02, .20, CH); M.box('intonacom', F, a0, a1, y+10.5, y+17.6, -.02, .17, CH)
            for yy, h, d in ((2.1, .28, .30), (8.95, .16, .28), (9.2, .3, .34), (10.5, .24, .26), (16.95, .18, .24), (17.25, .33, .32)): M.box('concio', F, a0-.02, a1+.02, y+yy, y+yy+h, -.02, d, PI, -1, True)
        if i != f and i != retro: o_ = ex[i][0]; cornice(M, F, o_, PI, sp=.22, d=.12); M.box('concio', F, l/2-1.25, l/2+1.25, y+9.0, y+9.18, -.02, .34, PI, -1, True)
    F, l = ls[f][4], ls[f][2]; portale(M, F, l/2, 3.3, y, 4.6, cim=.9)
    y0 = y+4.6+.36+.63      # timpano spezzato sopra il portale
    for e in (-1, 1):
        q = [F(l/2+e*2.3, y0, .42), F(l/2+e*.7, y0+.85, .42), F(l/2+e*.7, y0+1.12, .42), F(l/2+e*2.45, y0+.18, .42)]; r = [F(l/2+e*a, b, -.05) for a, b in ((2.3, y0), (.7, y0+.85), (.7, y0+1.12), (2.45, y0+.18))]; M.quad('concio', *(q if e < 0 else q[::-1]), PI)
        for k in range(4): j = (k+1) % 4; M.quad('concio', q[k], q[j], r[j], r[k], PI)
    M.box('concio', F, l/2-3.0, l/2+3.0, yb, y+.12, .3, 1.7, PI); M.box('concio', F, l/2-2.6, l/2+2.6, yb, y+.26, .3, 1.25, PI)
    # cuspide d'ardesia (altezza e pendenza ipotetiche), palla e croce
    tetto_pad(M, p, y+20.02, 15, 'tetto', .95, 0); F = telaio((o[0], 0, o[1]), (0, 1)); M.tornito('ferro', o, [(.30, y+34.6), (.22, y+35.1), (.08, y+35.3), (.30, y+35.5), (.38, y+35.8), (.30, y+36.1), (.05, y+36.3), (.045, y+38.3), (0, y+38.32)], 14, (.75, .55, .22)); M.box('ferro', F, -.62, .62, y+37.45, y+37.55, -.045, .045, (.75, .55, .22), -1, True)
def presbiterio(M):
    p = ccw(scatola('Presbiterio')); yb = suolo(p); y = DY[0]; col = (1.0, .93, .78); ex = {}
    for i, (A, B, l, n, F) in enumerate(lati(p)):
        if n[0] < .5: ex[i] = [dict(s0=a-.6, s1=a+.6, y0=y+5.6, ys=y+7.4, tipo='tondo', prof=.45, fondo='vetrata', vista=1) for a in ([l/2] if l < 14 else [l*.26, l*.6])]
    facciate(M, p, yb, y+11, [], 'intonacom', col, ex); anello(M, p, [(.14, yb), (.14, y+.8), (0, y+.9)], 'concio', PI); cornicione(M, p, y+10.4, .6, .42); tetto_pad(M, p, y+11.02, 3, 'tetto', .5)
def oratorio(M):
    pa = trova('Oratorio'); p = ccw(scatola('Oratorio')); yb = suolo(p); y = DY[0]; o = (32, 36); th = -166.7; fr = np.subtract(loc(th, 0, 1, o), o); f = lato_verso(p, fr); col = (1.12, .66, .40); ls = list(lati(p)); l = ls[f][2]; ex = {f: [dict(s0=l/2-1.1, s1=l/2+1.1, y0=yb, ys=y+3.4, tipo='retto', prof=.4, fondo='porta', col_fondo=SC)]}
    for i, (A, B, l_, n, F) in enumerate(ls):
        if l_ > 15: ex[i] = [dict(s0=l_*k-.55, s1=l_*k+.55, y0=y+7.2, ys=y+8.7, tipo='tondo', prof=.4, fondo='vetrata', vista=1) for k in (.2, .5, .8)]
    q = spinta(p, .0); d = lati_d(p, f); facciate(M, p, yb, y+12, vani(pa), 'intonacom', col, ex, vetro='vetrata'); h, g = tetto_falde(M, p, fr, y+12, .52, mat='coppi', col=(.95, .86, .8), sporto=.35)
    for i, (A, B, l_, n, F) in enumerate(ls):
        if l_ < 15:      # frontoni
            c = cima_parete(tuple(A), tuple(B), h, g); muro(M, tuple(A), tuple(B), y+12, [], c, 'intonacom', col, n)
    muro_f = ls[f][4]; F = muro_f; portale(M, F, l/2, 2.2, y, 3.4, cim=.6)
    for a in (0, l-.75): M.box('intonacom', F, a, a+.75, y+.9, y+11.4, -.02, .16, CH); M.box('concio', F, a-.03, a+.78, y+.0, y+.9, -.02, .24, PI); M.box('intonacom', F, a-.05, a+.80, y+10.9, y+11.4, -.02, .28, CH, -1, True)
    fascia(M, p, y+11.45, .5, .22); anello(M, p, [(.10, yb), (.10, y+.8), (0, y+.86)], 'concio', PI)
def campanile(M):
    pa = trova('Campanile'); p = ccw(scatola('Campanile')); yb = suolo(p); y = DY[0]; col = (.98, .86, .66); ex = {}
    # parte bassa superstite in muratura a vista (P), cella e cuspide ipotetiche (I)
    muroP = facciate(M, p, yb, y+12, [], 'muratura', (1.02, .95, .84), {i: [dict(s0=q[2]/2-.16, s1=q[2]/2+.16, y0=y+a, ys=y+a+1.0, tipo='retto', prof=.7, fondo='buio') for a in (4.2, 8.4)] for i, q in enumerate(lati(p))}, cor=False)
    for i, (A, B, l, n, F) in enumerate(lati(p)): ex[i] = [dict(s0=l/2-.95, s1=l/2+.95, y0=y+19.0, ys=y+21.6, tipo='tondo', prof=.6, mostra='concio', vista=1, n=12)]
    facciate(M, p, y+12, y+25, [], 'intonacom', col, ex)
    for yy in (12.0, 18.0): fascia(M, p, y+yy, .45, .24, 'concio', PI)
    cornicione(M, p, y+24.5, .65, .45, 'concio', PI)
    for i, (A, B, l, n, F) in enumerate(lati(p)):      # interno della cella, trave e campana
        muro(M, tuple(A-n*.6), tuple(B-n*.6), y+18.9, [(y+18.9, y+24.9, 'intonacom', col, [dict(ex[i][0], prof=.01, soglia=False)])], [(0, y+24.9), (l, y+24.9)], 'intonacom', col, -n)
        for a in (0, l):
            for k in range(22): w = .8 if k % 2 else .5; s0, s1 = (-.05, w) if a == 0 else (l-w, l+.05); M.box('concio', F, s0, s1, y+.5*k+.6, y+.5*k+1.06, -.02, .05, PI, -1, True)
    c = tuple(np.mean(p, 0)); M.fan('concio', [(a, y+18.95, b) for a, b in p][::-1], PI); F = telaio((c[0], 0, c[1]), lati_d(p, 0)); M.box('legno', F, -2.2, 2.2, y+22.4, y+22.65, -.13, .13, LE, -1, True); M.tornito('ferro', c, [(.62, y+21.0), (.55, y+21.1), (.42, y+21.45), (.34, y+21.9), (.28, y+22.15), (.10, y+22.3), (.06, y+22.45)], 18, (.42, .34, .20))
    tetto_pad(M, p, y+25.12, 7, 'tetto', .42, 0); M.tornito('ferro', c, [(.06, y+32), (.16, y+32.2), (.05, y+32.4), (.035, y+33.5), (0, y+33.52)], 8, FE); M.box('ferro', F, -.32, .32, y+33.05, y+33.12, -.03, .03, FE, -1, True)

def richeri(M):
    pa = trova('Casa Richeri'); p = ccw(scatola('Casa Richeri')); yb = suolo(p); y = DY[0]; o = (4.5, 113.5); th = -2.3; col = (1.12, .90, .58); f = lato_verso(p, np.subtract(loc(th, 0, 1, o), o)); V = vani(pa); W = 12.7; MA = (1.1, .92, .82)
    out = facciate(M, p, y+5.4, y+13.3, V, 'intonacom', col); import citta as C; R = random.Random(1310)
    for F, l, ap in out:
        for q in ap: C.scuro(M, F, q, R, 'scuro', C.LEGNI[1])
    ls = list(lati(p)); A, B, l, n, F = ls[f]; pr = 3.4      # portico profondo 3,4 m (nel modello originale 1 m): ipotesi
    arc = [dict(s0=l/2-5.65, s1=l/2-.35, y0=yb, ys=y+2.2, tipo='tondo', prof=.75, mostra='mattone', col_mostra=MA, soglia=False, n=22), dict(s0=l/2+.35, s1=l/2+5.65, y0=yb, ys=y+2.2, tipo='tondo', prof=.75, mostra='mattone', col_mostra=MA, soglia=False, n=22)]
    muro(M, tuple(A), tuple(B), yb, [(yb, y+5.4, 'mattone', MA, arc)], [(0, y+5.4), (l, y+5.4)], 'mattone', MA, n); muro(M, tuple(A-n*.75), tuple(B-n*.75), yb, [(yb, y+5.1, 'mattone', MA, [dict(q, prof=.01) for q in arc])], [(0, y+5.1), (l, y+5.1)], 'mattone', MA, -n)
    for q in arc:      # ghiera in rilievo
        a = arco(q['s0'], q['s1'], q['ys'], 'tondo', 26); b = arco(q['s0']-.32, q['s1']+.32, q['ys'], 'tondo', 26)
        for i in range(26): M.quad('mattone', *[F(*v, .05) for v in (b[i], b[i+1], a[i+1], a[i])], (1.12, .85, .72)); M.quad('mattone', F(*b[i], -.02), F(*b[i+1], -.02), F(*b[i+1], .05), F(*b[i], .05), MA)
    for a in (l/2-5.98, l/2, l/2+5.98): M.box('concio', F, a-.42, a+.42, yb, y+.45, -.80, .06, PI); M.box('concio', F, a-.40, a+.40, y+2.05, y+2.22, -.80, .05, PI, -1, True)
    fascia(M, p, y+5.32, .22, .09, 'concio', PI); cornicione(M, p, y+12.8, .5, .4)
    # fondo del portico: due botteghe e un portone
    A2, B2 = A-n*pr, B-n*pr; F2 = telaio((A2[0], 0, A2[1]), lati_d(p, f), n); ap = [dict(s0=l/2+a-w/2, s1=l/2+a+w/2, y0=yb, ys=y+h, tipo=t, prof=.35, fondo='porta', col_fondo=C.LEGNI[k], mostra='concio') for k, (a, w, h, t) in enumerate(((-3.9, 1.8, 2.0, 'tondo'), (-.9, 1.1, 2.3, 'retto'), (2.6, 2.0, 1.9, 'tondo')))]; muro(M, tuple(A2), tuple(B2), yb, [(yb, y+5.1, 'intonacom', col, ap)], [(0, y+5.1), (l, y+5.1)], 'intonacom', col, n)
    for i, (A_, B_, l_, n_, F_) in enumerate(ls):
        if i == f: continue
        muro(M, tuple(A_), tuple(B_), yb, [(yb, y+5.4, 'intonacom', col, [])], [(0, y+5.4), (l_, y+5.4)], 'intonacom', col, n_)
        if abs(np.dot(n_, n)) < .3: Q = (A, A-n*pr) if np.dot(n_, lati_d(p, f)) < 0 else (B-n*pr, B); muro(M, tuple(Q[0]-n_*.35), tuple(Q[1]-n_*.35), yb, [(yb, y+5.1, 'intonacom', col, [])], [(0, y+5.1), (pr, y+5.1)], 'intonacom', col, -n_)
    M.fan('legno', [(a, y+5.08, b) for a, b in p], LE)
    for k in range(11): a = .6+(l-1.2)*k/10; M.box('legno', F, a-.09, a+.09, y+4.84, y+5.08, -pr, -.7, LE, -1, True)
    M.quad('selciato', *[F(a, y+.06, b) for a, b in ((0, 0), (l, 0), (l, -pr), (0, -pr))], PI)
    tetto_pad(M, p, y+13.32, 1.9, 'tetto', .5); x, z = loc(th, -3.3, -1, o); C.comignolo(M, x, z, y+14, y+16, col, R, True)

def passorino(M):
    o = (-119, 121); th = 86.6; p = ccw([loc(th, a, b, o) for a, b in ((-3.05, -2), (3.05, -2), (3.05, 2), (-3.05, 2))]); yb = suolo(p); y = DY[0]; col = (1.02, .88, .66); W = (1.02, .95, .84); ls = list(lati(p))
    for i, (A, B, l, n, F) in enumerate(ls):
        if l > 5:
            o_ = dict(s0=l/2-1.7, s1=l/2+1.7, y0=yb, ys=y+3.2, tipo='tondo', prof=4.0 if i < 2 else .01, mostra='muratura', col_mostra=W, soglia=False, n=16); muro(M, tuple(A), tuple(B), yb, [(yb, y+5.9, 'concio', PI, [o_]), (y+5.9, y+8, 'intonacom', col, [])], [(0, y+8), (l, y+8)], 'intonacom', col, n)
            a = arco(l/2-1.7, l/2+1.7, y+3.2, 'tondo', 13); b = arco(l/2-2.15, l/2+2.15, y+3.2, 'tondo', 13); [M.quad('concio', *[F(*v, .08) for v in (b[k], b[k+1], a[k+1], a[k])], tuple(v*(1.08 if k % 2 else .92) for v in PI)) for k in range(13)]; [M.quad('concio', F(*b[k], -.02), F(*b[k+1], -.02), F(*b[k+1], .08), F(*b[k], .08), PI) for k in range(13)]
            M.box('concio', F, l/2-.24, l/2+.24, y+4.7, y+5.5, -.02, .2, PI, -1, True)
            for s in (-1, 1): a0, a1 = sorted((l/2+s*1.7, l/2+s*2.15)); M.box('concio', F, a0, a1, yb, y+3.2, -.02, .08, PI); M.box('concio', F, a0-.03, a1+.03, y+3.1, y+3.28, -.02, .14, PI, -1, True)
            for s in (-1, 1): M.box('buio', F, l/2+s*.95-.12, l/2+s*.95+.12, y+6.5, y+7.3, -.02, .012, (1, 1, 1), -1, True)
        else: muro(M, tuple(A), tuple(B), yb, [(yb, y+5.9, 'concio', PI, []), (y+5.9, y+8, 'intonacom', col, [])], [(0, y+8), (l, y+8)], 'intonacom', col, n)
    fascia(M, p, y+5.8, .28, .14, 'concio', PI); cornicione(M, p, y+7.55, .45, .36, 'concio', PI); tetto_pad(M, p, y+8.02, 1.4, 'coppi', .5)
    A, B, l, n, F = next(q for q in ls if q[3][0] < -.8)      # battenti aperti, contro i fianchi del passaggio
    for s in (-1, 1):
        a = l/2+s*1.58; M.box('porta', F, a-.05, a+.05, y+.08, y+3.3, -2.6, -.9, LE, -1, True)
        for yy in (.6, 1.6, 2.7): M.box('ferro', F, a-s*.05-.012, a-s*.05+.012, y+yy, y+yy+.08, -2.5, -.95, FE, -1, True)
def ponte(M):
    """tre arcate (ipotetiche) sul Nimbalto; schiena d'asino leggera, parapetti e rostri"""
    o = np.array((191., -2.)); d = np.array((math.cos(math.radians(4.3)), math.sin(math.radians(4.3)))); n = np.array((-d[1], d[0])); Lp = 44; y0, y1 = (float(T(*(o+d*s*21.5))) for s in (-1, 1)); q = lambda s: y0+(y1-y0)*s/Lp+.12+1.75*math.sin(math.pi*min(1, max(0, (s-6)/(Lp-12)))); W = (1.0, .94, .84); LA = 2.6; yf = -1.6
    xs = [9.7, 18.5, 27.3]; ap = [dict(s0=a, s1=a+6.6, y0=yf, ys=1.05, tipo='tondo', prof=2*LA, mostra='muratura', col_mostra=W, soglia=False, n=22) for a in xs]
    for s in (-1, 1):
        A, B = o-d*22+n*s*LA, o+d*22+n*s*LA; F = telaio((A[0], 0, A[1]), d, n*s); ss = np.linspace(0, Lp, 45)
        muro(M, tuple(A), tuple(B), yf, [(yf, 4.42, 'muratura', W, [dict(a, prof=2*LA if s > 0 else .01) for a in ap])], [(float(v), q(v)) for v in ss], 'muratura', W, n*s)
        for a_ in ap:
            a = arco(a_['s0'], a_['s1'], a_['ys'], 'tondo', 23); b = arco(a_['s0']-.42, a_['s1']+.42, a_['ys'], 'tondo', 23); g = (lambda v: v) if s > 0 else (lambda v: v[::-1])
            for k in range(23): M.quad('concio', *g([F(*v, .06) for v in (b[k], b[k+1], a[k+1], a[k])]), tuple(v*(1.06 if k % 2 else .92) for v in PI)); M.quad('concio', *g([F(*b[k], -.02), F(*b[k+1], -.02), F(*b[k+1], .06), F(*b[k], .06)]), PI)
        for a, b in zip(ss, ss[1:]):      # parapetto
            for m, h0, h1, b0, b1, c in (('muratura', -.05, .85, -.42, 0, W), ('concio', .85, .98, -.48, .06, PI)):
                P = [F(v, q(v)+h, e) for v in (a, b) for h in (h0, h1) for e in (b0, b1)]; g = (lambda *v: v) if s > 0 else (lambda *v: v[::-1])
                M.quad(m, *g(P[5], P[1], P[3], P[7]), c); M.quad(m, *g(P[7], P[3], P[2], P[6]), c); M.quad(m, *g(P[0], P[4], P[6], P[2]), c)
        for v in (17.4, 26.2):      # rostri
            t = [F(v-.75, 0, 0), F(v, 0, 1.25), F(v+.75, 0, 0)]
            for a, b in zip(t, t[1:]): Q = [(a[0], yf, a[2]), (b[0], yf, b[2]), (b[0], 2.6, b[2]), (a[0], 2.6, a[2])]; M.quad('concio', *(Q if s > 0 else Q[::-1]), PI)
            M.tri('concio', *[(a[0], y_, a[2]) for a, y_ in ((t[0], 2.6), (t[1], 2.6), (F(v, 0, 0), 3.4))], PI); M.tri('concio', *[(a[0], y_, a[2]) for a, y_ in ((t[1], 2.6), (t[2], 2.6), (F(v, 0, 0), 3.4))], PI)
    ss = np.linspace(-.6, Lp+.6, 60)
    for a, b in zip(ss, ss[1:]): P = lambda s, e: (o[0]+d[0]*(s-22)+n[0]*e, q(s)+.03-(.25 if s < 0 or s > Lp else 0), o[1]+d[1]*(s-22)+n[1]*e); M.quad('selciato', P(a, LA), P(b, LA), P(b, -LA), P(a, -LA), (1, .97, .92))
def main():
    M = Maglia()
    for f in (palazzo, torre, galleria, duomo, presbiterio, oratorio, campanile, richeri, passorino, ponte): f(M)
    M.salva('monumenti')
if __name__ == '__main__': main()
