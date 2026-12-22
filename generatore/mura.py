"""Cinta cinquecentesca: tracciato e altezze del modello originale (interpretativi). Muro a scarpa, cordone, parapetto con feritoie, torrioni tondi."""
import math, random
import numpy as np
from maglia import *
import luogo as L
T = Terreno(); W = (1.0, .94, .83); PI = (.98, .95, .90)
def cortina(M, A, B, R):
    A, B = np.array(A, float), np.array(B, float); l = float(np.hypot(*(B-A))); d = (B-A)/l; n = np.array([d[1], -d[0]]); k = max(1, round(l/6)); c = np.array(L.DENTRO.centroid.coords[0]); n = n if np.dot(n, (A+B)/2-c) > 0 else -n
    for i in range(k):
        a, b = A+d*l*i/k, A+d*l*(i+1)/k; y0 = min(float(T(*(q+n*e))) for q in (a, b) for e in (-1, 1.2))-.7; ya, yb = (float(T(*q)) for q in (a, b)); P = lambda q, e, y: (q[0]+n[0]*e, y, q[1]+n[1]*e); Q = lambda m, *v, col=W: M.quad(m, *(v if np.dot((d[1], -d[0]), n) > 0 else v[::-1]), col)
        prof = [(1.25, -1), (.62, 3.5), (.80, 3.58), (.86, 3.70), (.80, 3.82), (.60, 3.9), (.60, 5.1), (.68, 5.12), (.68, 5.26), (-.02, 5.34)]; interno = [(-.02, 5.34), (-.02, 4.0), (-.95, 3.98), (-.95, -1)]
        for (e0, h0), (e1, h1) in list(zip(prof, prof[1:]))+list(zip(interno, interno[1:])):
            f = lambda y, h: y0 if h < 0 else y+h; m = 'pietra' if 3.5 <= h0 < 3.9 or h0 >= 5.1 and e0 > 0 else 'selciato' if h0 == 4.0 else 'muratura'; Q(m, P(b, e0, f(yb, h0)), P(a, e0, f(ya, h0)), P(a, e1, f(ya, h1)), P(b, e1, f(yb, h1)), col=PI if m == 'pietra' else W)
        F = telaio((a[0], 0, a[1]), d, n); M.box('buio', F, l/k/2-.07, l/k/2+.07, ya+4.25, ya+4.85, .5, .612, (1, 1, 1))
    for q in (A, B): F = telaio((q[0], 0, q[1]), d, n); y = float(T(*q)); M.box('muratura', F, -.18, .18, y-.7, y+5.2, -.93, .64, W)
def torrione(M, c, r=4.6):
    y = float(T(*c)); lo = min(float(T(c[0]+r*math.cos(a), c[1]+r*math.sin(a))) for a in np.arange(0, 6.3, .5))-.8
    M.tornito('muratura', c, [(r+.75, lo), (r+.02, y+4.0)], 40, W); M.tornito('pietra', c, [(r, y+3.98), (r+.18, y+4.05), (r+.22, y+4.17), (r+.18, y+4.3), (r, y+4.36)], 40, PI); M.tornito('muratura', c, [(r, y+4.34), (r, y+7.4)], 40, W); M.tornito('pietra', c, [(r, y+7.38), (r+.16, y+7.42), (r+.16, y+7.6), (r-.85, y+7.66)], 40, PI); M.tornito('muratura', c, [(r-.8, y+7.66), (r-.8, y+6.3), (0, y+6.32)], 40, W)
    for k in range(9): a = 6.2832*k/9+.3; F = telaio((c[0]+(r-.02)*math.cos(a), 0, c[1]+(r-.02)*math.sin(a)), (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))); M.box('buio', F, -.09, .09, y+6.55, y+7.15, -.1, .03, (1, 1, 1))
    M.coperture.append(([(c[0]+r*math.cos(a), c[1]+r*math.sin(a)) for a in np.arange(0, 6.28, .4)], y+7.4))
def main():
    M = Maglia(); R = random.Random(1500)
    for A, B in L.CINTA: cortina(M, A, B, R)
    for c in L.TORRI: torrione(M, c)
    M.salva('mura')
if __name__ == '__main__': main()
