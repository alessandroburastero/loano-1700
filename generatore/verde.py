"""Alberi, boschi e giardino. Ulivi e cipressi intorno al borgo e siepi del giardino stanno dove li mise l'autore del modello originale; orti, frutteti e boschi in lontananza sono ipotetici.
alberi.bin: x, y, z, scala, rotazione, tipo (0 fruttifero, 1 olivo, 2 pino, 3 cipresso, 4 latifoglia). boschi.bin: x, y, z, larghezza, altezza, tipo, tinta"""
import math, os, random
import numpy as np
from shapely import contains_xy, distance, points
from maglia import *
import luogo as L
from leggi_glb import nodi
from impacchetta import OUT
T = Terreno()
def pezzi(t):
    """triangoli raggruppati per vertici in comune"""
    k = np.round(t.reshape(-1, 3), 2); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.reshape(-1, 3); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    n = inv.max()+1; g = coo_matrix((np.ones(len(inv)*2), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), (n, n)); _, e = cc(g, False); e = e[inv[:, 0]]; return [t[e == i].reshape(-1, 3) for i in np.unique(e)]
def main():
    G = {n: p for n, p in nodi()}; R = random.Random(44); A = []; fermi = L.FERMI.buffer(2.0)
    ok = lambda x, z: not contains_xy(fermi, x, z) and abs(x-float(L.torrente(z))) > 11.5 and float(L.riva(x))-z > 27 and all(distance(points(x, z), v) > w/2+1.6 for v, w in SENT)
    from shapely.geometry import LineString; SENT = [(LineString(l), w) for l, w in L.SENTIERI]; mura = L.DENTRO.exterior; P = {}
    for col, t in next(v for k, v in G.items() if k.startswith('Oliveti')).items():
        for q in pezzi(t):
            c, lo, hi = q.mean(0), q.min(0), q.max(0); k = min(P, key=lambda k: (k[0]-c[0])**2+(k[1]-c[2])**2, default=None)
            if col == '704333': continue
            if k is None or math.dist(k, (c[0], c[2])) > 2.2: k = (float(c[0]), float(c[2])); P[k] = [0, col]
            P[k][0] = max(P[k][0], float(hi[1])); P[k][1] = col if hi[1]-lo[1] > 5 or P[k][1] != '365644' else P[k][1]
    for (x, z), (h, col) in P.items():
        if not ok(x, z) or distance(points(x, z), mura) < 3: continue
        tipo = 3 if h > 8.5 else 1; A.append((x, z, (h/10.6 if tipo == 3 else R.uniform(.85, 1.25)), tipo))
    print('dal modello originale', len(A))
    def libero(x, z, d): return ok(x, z) and distance(points(x, z), mura) > 5 and all((x-a[0])**2+(z-a[1])**2 > d*d for a in A)
    for _ in range(26):      # oliveti a filari larghi, frutteti a filari stretti
        x0, z0 = R.uniform(-290, 400), R.uniform(-225, 130); th = R.choice([.35, .35+math.pi/2]); tipo = 1 if R.random() < .62 else 0; d = 7.2 if tipo else 5.4
        for i in range(R.randint(5, 9)):
            for j in range(R.randint(4, 7)):
                a, b = i*d+R.gauss(0, .5), j*d+R.gauss(0, .5); x, z = x0+a*math.cos(th)-b*math.sin(th), z0+a*math.sin(th)+b*math.cos(th)
                if -296 < x < 416 and -226 < z and not contains_xy(L.DENTRO.buffer(6), x, z) and R.random() > .12 and libero(x, z, 3.8): A.append((x, z, R.uniform(.75, 1.2), tipo))
    for z in np.arange(-226, 140, 6.5):      # latifoglie lungo il torrente
        for s in (-1, 1):
            x = float(L.torrente(z))+s*R.uniform(13.5, 17); 
            if R.random() < .55 and libero(x, float(z), 4) and not contains_xy(L.DENTRO.buffer(4), x, z): A.append((x, float(z), R.uniform(.6, 1.0), 4))
    # orti chiusi dentro le mura e giardino del Principe: agrumi nei riquadri, cipressi ai capi
    for a in (-33, -11, 11, 33):
        for i in (-6.5, 0, 6.5):
            for b in (-5.6, 5.6): x, z = L.nel_giardino(a+i, b); A.append((x, z, R.uniform(.55, .7), 0))
    for b in (-8, 8):
        for a in (-46, 46): x, z = L.nel_giardino(a, b); A.append((x, z, .85, 3))
    for x, z in ((-52, -32+12), (-60, 5), (-46, 24), (-96, 0), (-88, 22), (64, 14), (72, 22), (-12, -44), (2, -48)):
        if ok(x, z): A.append((x, z, R.uniform(.7, 1.0), R.choice([0, 0, 1])))
    A = [a for a in A if ok(a[0], a[1]) or contains_xy(L.GIARDINO, a[0], a[1])]; np.array([(x, float(T(x, z))-.05, z, s, R.uniform(0, 6.28), t) for x, z, s, t in A], np.float32).tofile(os.path.join(OUT, 'alberi.bin'))
    # lontano: oliveti radi in piana e sulle fasce, bosco piu' fitto in alto
    g = np.random.default_rng(1700); n = 260000; r = 260+np.sqrt(g.random(n))*5200; a = g.random(n)*2*np.pi; x, z = 40+r*np.cos(a), -20+r*np.sin(a); fuori = (x < -302) | (x > 422) | (z < -232); y = L.quota(x, z); q = L.riva(x)-z; e = 14.; pend = np.hypot(L.quota(x+e, z)-y, L.quota(x, z+e)-y)/e
    rum = np.sin(x*.0061+1.3*np.sin(z*.0043))*np.sin(z*.0072+np.sin(x*.0051))+.5*np.sin(x*.021+z*.017); alto = np.clip((y-60)/160, 0, 1); den = np.where(rum > .15-.9*alto, .50+.5*alto, .46+.45*alto)*np.clip(1.35-r/5200, .35, 1)
    ok2 = fuori & (y > 3.2) & (q > 40) & (np.abs(x-L.torrente(z)) > 13) & (g.random(n) < den*.70); x, y, z, alto, pend = (v[ok2] for v in (x, y, z, alto, pend)); m = len(x); u = g.random(m); tipo = np.where(u < .62-.55*alto, 1, np.where(u < .80-.35*alto, 0, np.where(u < .86-.05*alto, 3, np.where(u < .93, 2, 4)))); tipo[(alto > .35) & (g.random(m) < .7)] = 4
    k = g.uniform(.75, 1.25, m); la = np.choose(tipo, [5.2, 5.6, 9.5, 2.4, 13.])*k; al = np.choose(tipo, [5., 5.3, 12, 10., 9.])*k; np.c_[x, y-.3, z, la, al, tipo, g.random(m)].astype(np.float32).tofile(os.path.join(OUT, 'boschi.bin')); print('alberi vicini', len(A), 'lontani', m)
    # siepi basse intorno ai riquadri, vasca al centro
    M = Maglia()
    def siepe(p, q, h=.75, w=.32):
        p, q = np.array(p), np.array(q); l = float(np.hypot(*(q-p))); d = (q-p)/l; nn = np.array([d[1], -d[0]]); k = max(1, int(l/1.1))
        for i in range(k): a = p+d*l*i/k; y = float(T(*(a+d*l/k/2))); F = telaio((a[0], 0, a[1]), d, nn); hh = h+R.uniform(-.05, .05); M.box('siepe', F, -.03, l/k+.03, y-.3, y+hh, -w-R.uniform(0, .04), w+R.uniform(0, .04), (1, 1, 1), -1, True)
    for a in (-33, -11, 11, 33):
        for s in (-1, 1):
            Q = [(a-9.2, s*1.9), (a+9.2, s*1.9), (a+9.2, s*8.6), (a-9.2, s*8.6)]
            if abs(a) == 11: e = -np.sign(a); Q = [(a-9.2+(3.8 if e < 0 else 0), s*1.9), (a+9.2-(3.8 if e > 0 else 0), s*1.9), Q[2], Q[3]]
            W = [L.nel_giardino(*v) for v in Q]; [siepe(W[i], W[(i+1) % 4]) for i in range(4)]
    c = L.nel_giardino(0, 0); y = float(T(*c)); PI = (.80, .755, .67); M.tornito('marmo', c, [(2.5, y-.4), (2.5, y+.1), (2.3, y+.14), (2.3, y+.52), (2.42, y+.56), (2.42, y+.66), (2.08, y+.66), (2.08, y+.40)], 28, PI); M.tornito('vetro', c, [(2.1, y+.46), (0, y+.47)], 28, (.6, .8, .7)); M.tornito('marmo', c, [(.30, y+.3), (.22, y+.6), (.14, y+1.1), (.20, y+1.3), (.80, y+1.45), (.86, y+1.55), (.7, y+1.52), (0, y+1.44)], 18, PI)
    M.salva('giardino')
if __name__ == '__main__': main()
