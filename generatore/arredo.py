"""Vita di strada: botteghe, merci, legnaie, vasi, panni stesi, attrezzi da pesca sulla spiaggia. Tutto ipotetico (I). Il passaggio resta libero."""
import json, math, os, random
import numpy as np
from shapely.geometry import Point
from shapely import prepare, contains_xy
from maglia import *
import luogo as L
from oggetti import Arredo
import citta as C
T = Terreno()
def main():
    M = Maglia(); s = Arredo(M, T, 1700); R = random.Random(9); V = L.VIE.buffer(.8); prepare(V); fr = json.load(open(os.path.join(TMP, 'fronti.json'))); posti = []; fili = 0; cop = []
    def spazio(p, n, m=9.):
        d = .3
        while d < m and contains_xy(V, p[0]+n[0]*d, p[1]+n[1]*d): d += .25
        return d
    for f in fr:
        A, B, n = np.array(f['A']), np.array(f['B']), np.array(f['n']); l = f['l']; d = (B-A)/l; F = telaio((A[0], 0, A[1]), d, n); occ = [(a-.25, b+.25) for a, b, _ in f['porte']]+[(a-.1, b+.1) for a, b in f['gr']]; liberi = []; x = .35
        for a, b in sorted(occ)+[(l-.35, l)]:
            if a-x > 1.0: liberi.append((x, a))
            x = max(x, b)
        for a, b in liberi:
            c = (a+b)/2; p = A+d*c; sp = spazio(p, n); w = b-a
            if sp < 2.6 or R.random() < .42 or any(math.dist(p, q) < 4.5 for q in posti): continue
            y = min(float(T(*(A+d*q+n*.4))) for q in (a, c, b)); t = R.random(); g = lambda u, e: tuple(A+d*u+n*e); posti.append(tuple(p))
            if t < .17 and w > 1.5: s.legnaia(F, c-.6, c+.6, .02, y, R.uniform(.7, 1.3))
            elif t < .37: [s.botte(g(c+e*.78-.35, .42), y) for e in range(2 if w > 1.7 else 1)]
            elif t < .52: s.cassa(F, c-.2, 0, y, .75, .5, .5); s.cassa(F, c-.1, 0, y+.5, .55, .4, .42) if R.random() < .5 else None; s.sacco(g(c+.55, .35), y) if w > 1.6 else None
            elif t < .66: [s.orcio(g(c-.35+.6*e, .36), y, R.uniform(.55, .85)) for e in range(2)]
            elif t < .80: M.box('marmo', F, c-.75, c+.75, y-.2, y+.44, .02, .42, (.60, .57, .52), -1, True); s.cesta(g(c+.35, .22), y+.44, .2) if R.random() < .6 else None
            elif t < .92: [s.cesta(g(c-.4+.6*e, .38), y) for e in range(2)]
            elif sp > 4.2 and w > 3.2: s.carretto(F, c-.4, .15, y)
        for a, b, ys in f['porte']:      # qualche bottega: tenda e banco dove la via e' larga
            p = A+d*(a+b)/2; sp = spazio(p, n); y = float(T(*(p+n*.5)))
            if b-a > 1.25 and sp > 4.0 and R.random() < .22 and ys-y < 2.7: s.tenda(F, a-.25, b+.25, y+3.05, min(1.25, sp*.3)) if f['y1'] > y+3.1 else None; q = b+.75; s.cassa(F, q, .05, y, .8, .45, .55) if q < l-.5 else None; s.cesta(tuple(A+d*q+n*.32), y+.45, .24) if q < l-.5 else None
        for a, b, y0, y1 in f['fin']:
            if R.random() < .085: s.vaso(F, (a+b)/2+R.uniform(-.2, .2), y0+.02, .10)
        for a, b, y0, y1 in sorted(f['fin'])[:1] if len(f['fin']) > 3 else []:      # panni da una casa all'altra, sopra i 5 metri
            p = A+d*((a+b)/2+1.3); sp = spazio(p, n); y = float(T(*p))+R.uniform(5.6, 7.6)
            if 2.2 < sp < 4.6 and y < f['top']-1 and R.random() < .20: s.panni((p[0]+n[0]*.05, y, p[1]+n[1]*.05), (p[0]+n[0]*(sp-.05), y+R.uniform(-.2, .2), p[1]+n[1]*(sp-.05))); fili += 1
            elif R.random() < .10 and len(f['fin']) > 4: q = sorted(f['fin']); s.panni(F(q[0][0], y0-.35, .32), F(min(q[0][0]+3.4, l-.2), y0-.35, .32), teso=True); fili += 1
    # spiaggia: reti ad asciugare, remi, cime, legname, balle presso le porte a mare
    def sulla(x, dist, r): z = float(L.riva(x))-dist; F0 = telaio((x, 0, z), (math.cos(r), math.sin(r))); y = float(T(x, z)); return lambda a, b, c: F0(a, b+y, c)
    for q in L.BARCHE:
        if q.get('secca'): posti.append((q['x'], q['z']))
    for x in (-104, -66, -30, 40, 82, 122): s.rete(sulla(x, 17.5, .08+R.uniform(-.15, .15)), R.randrange(2))
    for x in (-80, 14, 70): s.remi(sulla(x, 15, R.uniform(-.3, .3)), 0)
    for x in (-95, -47, 6, 33, 66, 104): s.corda(sulla(x, 14.5, 0), R.randrange(2))
    for x in (-58, 20, 115): s.ancora(sulla(x, 13.5, R.uniform(0, 3)), 0)
    for x in (-24, 96): s.travi(sulla(x, 19, .1), 0)
    for x in (-8, 52): s.balle(sulla(x, 20.5, .1), 1); s.catasta(sulla(x+4.2, 20, .1), 0)
    M.salva('arredo'); print('arredo', s.n, 'fili', fili)
if __name__ == '__main__': main()
