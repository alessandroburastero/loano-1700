"""Oggetti di strada e di spiaggia: ipotetici, per analogia con altri borghi liguri. Dagli esempi della skill, senza insegne ed edicole."""
import math, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from maglia import *

LEGNI = [(.62,.50,.40),(.50,.40,.32),(.72,.60,.48),(.44,.36,.30),(.80,.68,.54)]
TELE = [(.93,.90,.82),(.88,.84,.74),(.96,.94,.90),(.72,.30,.22),(.32,.40,.52),(.80,.66,.38),(.55,.60,.44),(.86,.80,.70)]
F_ = (.16,.15,.14)
class Arredo:
    def __init__(s, MM, T, seme=77): s.m = s.MM = MM; s.T = T; s.R = random.Random(seme); s.n = {}; s.L = []; s.nomi = []
    def conta(s, k): s.n[k] = s.n.get(k, 0)+1
    # ---- oggetti da terra: c = (x, z), y = quota del suolo
    def botte(s, c, y, h=.95, r=.34, col=None, piena=True):
        col = col or s.R.choice(LEGNI); s.m.tornito('legno', c, [(r*.80, y), (r*.94, y+h*.22), (r, y+h*.5), (r*.94, y+h*.78), (r*.80, y+h), (r*.72, y+h), (r*.72, y+h*.93), (0, y+h*.93)], 10, col)
        for q in (.10, .27, .73, .90): w = r*(1-.8*(q-.5)**2)+.012; s.m.tornito('ferro', c, [(w-.02, y+h*q-.022), (w, y+h*q-.02), (w, y+h*q+.02), (w-.02, y+h*q+.022)], 10, F_)
        s.conta('botti')
    def cassa(s, F, a, b, y, w, h, p, col=None):
        col = col or s.R.choice(LEGNI); s.m.box('legno', F, a-w/2, a+w/2, y, y+h, b, b+p, col)
        for e in (-1, 1): s.m.box('legno', F, a+e*(w/2-.05)-.035, a+e*(w/2-.05)+.035, y, y+h+.012, b+p, b+p+.018, tuple(x*.8 for x in col))
        for q in (.06, h-.08): s.m.box('legno', F, a-w/2, a+w/2, y+q-.03, y+q+.03, b+p, b+p+.014, tuple(x*.86 for x in col))
        s.conta('casse')
    def sacco(s, c, y, r=.24, h=.62):
        k = s.R.uniform(.8, 1.05); s.m.tornito('tela', c, [(r*.85, y), (r*1.08, y+h*.16), (r*1.02, y+h*.5), (r*.80, y+h*.78), (r*.30, y+h*.90), (r*.42, y+h), (0, y+h*.96)], 9, (k, k*.95, k*.85)); s.conta('sacchi')
    def cesta(s, c, y, r=.27):
        s.m.tornito('legno', c, [(r*.72, y), (r*.92, y+.16), (r, y+.27), (r*1.05, y+.29), (r*.95, y+.30), (r*.88, y+.22), (0, y+.22)], 10, (.98, .80, .52)); col = s.R.choice([(.48,.20,.11),(.55,.42,.14),(.24,.30,.12),(.42,.28,.16)])
        for k in range(9):
            t = 2.4*k; q = r*.75*math.sqrt(k/9); p = (c[0]+q*math.cos(t), c[1]+q*math.sin(t)); s.m.tornito('stoffa', p, [(.0, y+.20), (.065, y+.25), (.055, y+.31), (0, y+.33)], 5, col)
        s.conta('ceste')
    def orcio(s, c, y, h=.75):
        r = h*.32; s.m.tornito('marmo', c, [(r*.5, y), (r*.9, y+h*.3), (r, y+h*.55), (r*.7, y+h*.82), (r*.42, y+h*.9), (r*.55, y+h), (r*.40, y+h), (r*.32, y+h*.9), (0, y+h*.88)], 12, s.R.choice([(.80, .46, .30), (.70, .42, .28), (.62, .50, .34), (.46, .40, .30)])); s.conta('orci')
    def legnaia(s, F, a0, a1, b, y, h):
        """catasta contro il muro: teste dei ceppi in vista"""
        d = .13; col = .55
        for j in range(max(2, int(h/(d*.86)))):
            for i in range(int((a1-a0)/d)):
                a = a0+d*(i+.5+(j % 2)*.5); r = d*.5*s.R.uniform(.82, 1.0); yy = y+d*.5+j*d*.86; b1 = b+.55+s.R.uniform(-.05, .05); k = s.R.uniform(.7, 1.1); P = [(a+r*math.cos(t), yy+r*math.sin(t)) for t in (math.pi/3*q for q in range(6))]
                s.m.fan('legno', [F(p[0], p[1], b1) for p in P], (1.05*k, .85*k, .60*k)); [s.m.quad('legno', F(p[0], p[1], b), F(p[0], p[1], b1), F(q[0], q[1], b1), F(q[0], q[1], b), (.5*k, .42*k, .34*k)) for p, q in zip(P[1:4], P[2:5])]
        for a in (a0-.05, a1+.10): s.m.box('legno', F, a-.05, a+.05, y-.2, y+h+.25, b+.12, b+.22, (.5, .42, .34))
        s.conta('legnaie')
    def carretto(s, F, a, b, y):
        col = s.R.choice(LEGNI); B = s.m.box; B('legno', F, a-.85, a+.85, y+.62, y+.68, b+.12, b+.92, col); [B('legno', F, a-.85, a+.85, y+.68, y+.98, q, q+.035, col) for q in (b+.12, b+.885)]; [B('legno', F, a+.82, a+2.0, y+.60, y+.66, q, q+.05, col) for q in (b+.2, b+.79)]; B('legno', F, a+1.6, a+1.66, y, y+.62, b+.22, b+.27, col)
        for q in (b+.03, b+1.01):
            for k in range(14):
                t0, t1 = 2*math.pi*k/14, 2*math.pi*(k+1)/14; P = lambda t, r, d: F(a+r*math.cos(t), y+.48+r*math.sin(t), q+d)
                for d, o in ((-.03, 1), (.03, 0)): X = [P(t0, .40, d), P(t1, .40, d), P(t1, .48, d), P(t0, .48, d)]; s.m.quad('legno', *(X[::-1] if o else X), (.5, .4, .32)); s.m.quad('legno', *(X if o else X[::-1]), (.5, .4, .32))
                s.m.quad('ferro', P(t0, .48, -.03), P(t0, .48, .03), P(t1, .48, .03), P(t1, .48, -.03), F_); s.m.quad('ferro', P(t1, .48, -.03), P(t1, .48, .03), P(t0, .48, .03), P(t0, .48, -.03), F_)
            for k in range(8):
                t = math.pi*k/8; e = .02
                X = [F(a+.42*math.cos(t)-e*math.sin(t), y+.48+.42*math.sin(t)+e*math.cos(t), q), F(a+.42*math.cos(t)+e*math.sin(t), y+.48+.42*math.sin(t)-e*math.cos(t), q), F(a-.42*math.cos(t)+e*math.sin(t), y+.48-.42*math.sin(t)-e*math.cos(t), q), F(a-.42*math.cos(t)-e*math.sin(t), y+.48-.42*math.sin(t)+e*math.cos(t), q)]; s.m.quad('legno', *X, (.55, .44, .35)); s.m.quad('legno', *X[::-1], (.55, .44, .35))
        for k in range(s.R.randint(1, 3)): q = F(a-.5+.5*k, 0, b+.5); s.sacco((q[0], q[2]), y+.68, .22, .5)
        s.conta('carretti')
    # ---- appesi alle pareti: F(s, y, d)
    def porta(s, F, o, y):
        s0, s1, ys = o['s0'], o['s1'], o['ys']; m = s.m; c = (s0+s1)/2; d = -.30; w = s1-s0; col = tuple(x*.55 for x in s.R.choice(LEGNI))
        m.box('pietra', F, s0-.12, s1+.12, y-.6, y+.13, -.34, .30, (.9, .88, .84))
        for q in (.55, max(1.0, (ys-y)*.92)): m.box('legno', F, s0+.06, s1-.06, y+q, y+q+.055, d, d+.03, (.20, .17, .15))
        n = max(3, int(w/.22)); [m.box('legno', F, s0+w*k/n-.012, s0+w*k/n+.012, y+.13, ys, d, d+.022, col) for k in range(1, n)]
        a = F(s0+w*.78, 0, d+.05); m.tornito('ferro', (a[0], a[2]), [(0, y+1.12), (.045, y+1.15), (.045, y+1.21), (0, y+1.24)], 6, F_)
    def imposte(s, F, o, solo=None):
        w = (o['s1']-o['s0'])/2; col = s.R.choice([(.62,.50,.40),(.50,.40,.32),(.72,.60,.48),(.55,.52,.46)]); y0, y1 = o['y0'], o['ys']
        for e, q in ((-1, o['s0']), (1, o['s1'])):
            if s.R.random() < .22: continue
            a0, a1 = sorted((q+e*.03, q+e*(w+.03))); s.m.box('legno', F, a0, a1, y0, y1, .015, .055, col, -1, True); [s.m.box('legno', F, a0+.03, a1-.03, yy, yy+.07, .055, .08, tuple(x*.8 for x in col)) for yy in (y0+.14, y1-.22)]
        s.conta('imposte')
    def vaso(s, F, a, y, d=.12):
        p = F(a, 0, d); s.m.tornito('marmo', (p[0], p[2]), [(.07, y), (.11, y+.19), (.12, y+.20), (.10, y+.20), (0, y+.18)], 8, (.78, .45, .30))
        for k in range(7):
            t = 2*math.pi*k/7+s.R.random(); r = s.R.uniform(.10, .20); h = s.R.uniform(.14, .34); q = lambda u, v: F(a+math.cos(t)*u-math.sin(t)*v, y+.18+h*(u/r if u > 0 else 0), d+(math.sin(t)*u+math.cos(t)*v)*.7); g = s.R.uniform(.7, 1.1); X = [q(0, -.015), q(r, -.05), q(r*1.1, .04), q(0, .015)]; s.m.quad('stoffa', *X, (.20*g, .34*g, .12*g)); s.m.quad('stoffa', *X[::-1], (.20*g, .34*g, .12*g))
        s.conta('vasi')
    def tenda(s, F, s0, s1, y, spor=1.25):
        c0 = s.R.choice([(.74, .68, .55), (.66, .60, .49), (.78, .74, .64), (.62, .52, .40)]); c1 = tuple(v*.96 for v in c0); K = max(3, int((s1-s0)/.32)); f = lambda u, v: F(s0+(s1-s0)*u, y-.62*v-.10*math.sin(math.pi*v)-.03*math.sin(u*9+1)*v, .04+spor*v)
        for i in range(K):
            c = c0 if i % 2 else c1
            for j in range(4): X = [f(i/K, j/4), f((i+1)/K, j/4), f((i+1)/K, (j+1)/4), f(i/K, (j+1)/4)]; s.m.quad('stoffa', *X, c); s.m.quad('stoffa', *X[::-1], tuple(x*.6 for x in c))
            a, b = f(i/K, 1), f((i+1)/K, 1); m_ = f((i+.5)/K, 1); g = (m_[0], m_[1]-.17, m_[2]); s.m.tri('stoffa', a, b, g, c); s.m.tri('stoffa', b, a, g, c)
        for q in (s0+.05, s1-.05): s.asta(F(q, y-1.15, .02), F(q, y-.60, spor), .022, 'legno', (.5, .4, .32))
        s.conta('tende')
    def asta(s, a, b, r=.015, mat='ferro', col=F_):
        a, b = np.array(a, float), np.array(b, float); d = b-a; d /= np.linalg.norm(d)+1e-9; u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); P = [u*r, v*r, -u*r, -v*r]
        for p, q in zip(P, P[1:]+P[:1]): s.m.quad(mat, tuple(a+q), tuple(a+p), tuple(b+p), tuple(b+q), col); s.m.quad(mat, tuple(b+q), tuple(b+p), tuple(a+p), tuple(a+q), col) if r > .03 and 0 else None
    def bottega(s, F, o, y, spazio):
        s0, s1 = o['s0'], o['s1']; m = s.m; col = s.R.choice(LEGNI); prof = min(.75, max(.35, spazio-1.9)); a0, a1 = s0-.05, s0+(s1-s0)*.62; w = s1-s0; P = o['prof']
        for h in (.75, 1.25, 1.75):      # scaffali in fondo, con la merce
            if y+h+.3 > o['ys']+.2: break
            m.box('legno', F, s0+.05, s1-.05, y+h, y+h+.04, -P+.02, -P+.34, tuple(x*.7 for x in col), .4, True)
            for i in range(int((w-.2)/.26)):
                a = s0+.2+.26*i; t = s.R.random(); p = F(a, 0, -P+.18); k = s.R.uniform(.5, .8)
                if t < .35: m.tornito('marmo', (p[0], p[2]), [(.05, y+h+.04), (.09, y+h+.14), (.05, y+h+.24), (.06, y+h+.27), (0, y+h+.26)], 8, (.95*k, .56*k, .36*k), .4)
                elif t < .7: c = s.R.choice(TELE); m.box('stoffa', F, a-.10, a+.10, y+h+.04, y+h+s.R.uniform(.12, .24), -P+.05, -P+.30, tuple(x*k for x in c), .4)
        for e, q in ((0, s0), (1, s1)):      # battenti aperti contro le spalle
            b0, b1 = (q+.01, q+.055) if e == 0 else (q-.055, q-.01); m.box('legno', F, b0, b1, y+.05, o['ys'], -.10-w*.48, -.10, col, .6, True); [m.box('ferro', F, *((b1, b1+.012) if e == 0 else (b0-.012, b0)), y+z, y+z+.05, -.08-w*.44, -.12, F_, .6) for z in (.4, o['ys']-y-.4)]
        if spazio < 2.5: s.conta('botteghe'); return
        m.box('pietra' if s.R.random() < .5 else 'legno', F, a0+.08, a1-.08, y-.4, y+.72, .02, prof-.10, (.86, .82, .76)); m.box('legno', F, a0, a1, y+.72, y+.79, -.10, prof, col, -1, True); k = s.R.random(); n = int((a1-a0)/.36)
        for i in range(n):
            a = a0+(a1-a0)*(i+.5)/n; p = F(a, 0, prof*.5); c = (p[0], p[2])
            if k < .4: s.cesta(c, y+.79, .16)
            elif k < .7: q = s.R.choice(TELE); [m.box('stoffa', F, a-.15, a+.15, y+.79+.055*j, y+.84+.055*j, prof*.2, prof*.85, s.R.choice(TELE)) for j in range(s.R.randint(2, 5))]
            else: s.orcio(c, y+.79, s.R.uniform(.22, .38))
        if s.R.random() < .75: s.tenda(F, s0-.25, s1+.25, min(o['ys']+.75, y+3.3), min(1.3, max(.8, spazio*.4)))
        s.conta('botteghe')
    def ballatoio(s, F, a0, a1, y, spor=.85):
        m = s.m; col = s.R.choice(LEGNI); m.box('legno', F, a0, a1, y-.07, y, 0, spor, col, -1, True); n = max(2, int((a1-a0)/1.3)); k = max(4, int((a1-a0)/.22))
        for i in range(n+1): a = a0+.08+(a1-a0-.16)*i/n; m.box('legno', F, a-.06, a+.06, y-.20, y-.07, 0, spor-.05, tuple(x*.8 for x in col), -1, True); s.asta(F(a, y-.75, 0), F(a, y-.15, spor*.8), .035, 'legno', col); m.box('legno', F, a-.04, a+.04, y, y+1.02, spor-.09, spor-.01, col)
        for i in range(k): a = a0+(a1-a0)*(i+.5)/k; m.box('legno', F, a-.015, a+.015, y, y+.94, spor-.06, spor-.03, col)
        m.box('legno', F, a0, a1, y+.94, y+1.0, spor-.10, spor, col, -1, True); s.conta('ballatoi')
        if s.R.random() < .7: s.panni(F(a0+.1, y+.99, spor+.02), F(a1-.1, y+.99, spor+.02), teso=True)
    def panni(s, a, b, teso=False):
        """corda con panni: a, b estremi nel mondo"""
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); d = (b-a)/L; h = np.array([d[0], 0, d[2]]); h /= np.linalg.norm(h)+1e-9; nn = np.array([-h[2], 0, h[0]]); f = lambda t: a+(b-a)*t-np.array([0, (.0 if teso else .035*L)*4*t*(1-t), 0]); K = 6
        for i in range(K): s.asta(f(i/K), f((i+1)/K), .006, 'ferro', (.55, .5, .42))
        t = .5/L
        while t < 1-.75/L:
            w = s.R.uniform(.45, 1.15); w = min(w, (1-t)*L-.35); hh = s.R.uniform(.5, 1.25)*(.7 if w < .6 else 1); col = s.R.choice(TELE[:3]*3+TELE); ph = s.R.uniform(0, 6)
            if w < .35: break
            s.telo = getattr(s, 'telo', 0)+1; k = 10*(s.telo % 40); orlo = tuple(x*.86 for x in col); g = lambda u, v: tuple(f(t+w*u/L)-np.array([0, hh*v+.035*math.sin(math.pi*u)*(1-v), 0])); q = lambda u, v: (w*u, hh*v+k)       # piano: pieghe e vento li fa il visualizzatore
            for i in range(9):
                for j in range(6): Z = [(i/9, j/6), ((i+1)/9, j/6), ((i+1)/9, (j+1)/6), (i/9, (j+1)/6)]; s.m.quad('telo', *[g(*z) for z in Z], orlo if j == 5 and w > .6 else col, uv=[q(*z) for z in Z])
            t += (w+s.R.uniform(.05, .35))/L
        s.conta('stese')
    def giro(s, F, mt, prof, c, col, n=12):
        '''solido di rotazione con asse orizzontale lungo a: prof = [(raggio, a)], c = (y, b)'''
        for (r0, a0), (r1, a1) in zip(prof, prof[1:]):
            for i in range(n): t0, t1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n; P = lambda r, a, t: F(a, c[0]+r*math.sin(t), c[1]+r*math.cos(t)); X = [P(r0, a0, t0), P(r0, a0, t1), P(r1, a1, t1), P(r1, a1, t0)]; tm = (t0+t1)/2; O = np.array(F(0, 0, 0)); nn = np.subtract(F(-(r1-r0), math.sin(tm)*abs(a1-a0), math.cos(tm)*abs(a1-a0)), O); s._lato(mt, X, nn, col)
    def catasta(s, F, k):
        '''botti coricate a piramide'''
        for j, m in enumerate((3, 2, 1)[:3-k]):
            for i in range(m): b = .5+(i+j*.5)*.72; y = .34+j*.60; col = s.R.choice(LEGNI); s.giro(F, 'legno', [(0, -.44), (.26, -.44), (.27, -.48), (.33, -.2), (.345, 0), (.33, .2), (.27, .48), (.26, .44), (0, .44)], (y, b), col); [s.giro(F, 'legno', [(.33-.05*abs(q)*2, q-.025), (.352-.05*abs(q)*2, q-.02), (.352-.05*abs(q)*2, q+.02), (.33-.05*abs(q)*2, q+.025)], (y, b), (.2, .18, .16)) for q in (-.3, .3)]
        for e in (-.3, .3): s.m.box('legno', F, e-.05, e+.05, 0, .05, 0, 2.4, (.45, .38, .32))
    def balle(s, F, k):
        '''balle di lana e panni legate'''
        for j in range(2+(k > 0)):
            for i in range(3-j): a = (i-(2-j)/2)*.82; c = s.R.choice([(.72, .64, .50), (.62, .55, .44), (.78, .72, .60)]); y = j*.5; b = .1+.06*j; w = .37; s.m.box('tela', F, a-w, a+w, y+.03, y+.47, b, b+.95, c); s.m.box('tela', F, a-w+.05, a+w-.05, y, y+.50, b+.05, b+.90, c, -1, True); [s.m.box('legno', F, a+q-.012, a+q+.012, y-.004, y+.505, b-.006, b+.956, (.35, .28, .2)) for q in (-.17, .17)]
    def rete(s, F, k):
        '''reti stese ad asciugare fra i pali'''
        n = 3+k; col = [(.40, .28, .20), (.30, .30, .26)][k]
        for i in range(n+1): s.asta(F(i*2.2-n*1.1, -.3, 0), F(i*2.2-n*1.1, 1.95, 0), .045, 'legno', (.55, .46, .38))
        for i in range(n):
            f = lambda u, v: F((i+u)*2.2-n*1.1, 1.85-.45*math.sin(math.pi*u)-v*(1.15+.15*math.sin(u*5+i)), .10*math.sin(u*8+i*2)*v+.25*v*v)
            for p in range(9):       # maglie: strisce sottili incrociate
                for q in range(5):
                    for A, B in ((f(p/9, q/5), f((p+1)/9, (q+1)/5)), (f((p+1)/9, q/5), f(p/9, (q+1)/5))): s.asta(A, B, .008, 'stoffa', col)
            for p in range(8): A, B = f(p/8, 0), f((p+1)/8, 0); s.asta(A, B, .018, 'stoffa', col)
    def remi(s, F, k):
        for e in (-1.6, 1.6): [s.asta(F(e, 0, q*.45+.4), F(e, .95, -q*.2+.4), .04, 'legno', (.45, .37, .3)) for q in (-1, 1)]; s.m.box('legno', F, e-.05, e+.05, .72, .80, 0, .85, (.45, .37, .3), -1, True)
        for i in range(6+k*2): b = .08+i*.10; e = s.R.uniform(-.4, .4); s.asta(F(-2.9+e, .84, b), F(2.4+e, .84, b), .035, 'legno', (.72, .60, .46)); s.m.box('legno', F, 2.4+e, 3.2+e, .82, .86, b-.07, b+.07, (.72, .60, .46), -1, True)
    def corda(s, F, k):
        for j in range(4+k*2):
            R0 = .36-.012*(j % 2); y = .05+j*.075; N = 14
            for i in range(N):
                for q in range(5): t0, t1 = 2*math.pi*i/N, 2*math.pi*(i+1)/N; p0, p1 = 2*math.pi*q/5, 2*math.pi*(q+1)/5; P = lambda t, p: F((R0+.045*math.cos(p))*math.cos(t), y+.045*math.sin(p), (R0+.045*math.cos(p))*math.sin(t)); pm, tm = (p0+p1)/2, (t0+t1)/2; s._lato('tela', [P(t0, p0), P(t1, p0), P(t1, p1), P(t0, p1)], np.subtract(F(math.cos(pm)*math.cos(tm), math.sin(pm), math.cos(pm)*math.sin(tm)), F(0, 0, 0)), (.62, .50, .34))
    def ancora(s, F, k):
        c = (.20, .17, .15); s.asta(F(-1.1, .1, .3), F(.9, .55, .3), .05, 'legno', c); [s.asta(F(.9, .55, .3), F(.55, .12+.0*e, .3+e*.62), .05, 'legno', c) for e in (-1, 1)]; [s.asta(F(.55, .12, .3+e*.62), F(.30, .30, .3+e*.62), .06, 'legno', c) for e in (-1, 1)]; s.asta(F(-.9, .14, -.5), F(-.9, .14, 1.1), .07, 'legno', (.5, .4, .32))
    def travi(s, F, k):
        for j in range(3):
            for i in range(4-j): b = .18+(i+j*.5)*.34; e = s.R.uniform(-.25, .25); q = s.R.uniform(.8, 1.05); s.giro(F, 'legno', [(0, -2.2+e), (.16, -2.2+e), (.15, 2.2+e), (0, 2.2+e)], (.16+j*.29, b), (.62*q, .50*q, .38*q), 9)
    def _lato(s, mt, X, n, c): s.m.quad(mt, *(X if np.dot(np.cross(np.subtract(X[1], X[0]), np.subtract(X[2], X[0])), n) > 0 else X[::-1]), c)
