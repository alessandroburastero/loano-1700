"""Barche da pesca e da piccolo trasporto: leudo/barca latina e gozzo. Forme ipotetiche, per analogia; dagli esempi della skill."""
import math, random
from maglia import *

LG = (.62, .48, .36); LS = (.40, .30, .23); VE = (.93, .88, .76)

def scafo(m, L, B, D, bordo, poppa=.62, prua=.0, alza=(1.2, .9), n=22, col=LG, cint=True, cinte=None):
    """x lungo la nave (prua +), y=0 galleggiamento"""
    def sez(t):
        x = -L/2+L*t
        b = B/2*(1-abs(2*t-.92)**3.2*(1 if t > .46 else (1-poppa))) if t < .985 else .04
        b = max(b*(1-(max(0, t-.6)/.4)**2.2*.96), .03) if t > .6 else b
        sh = bordo+alza[0]*max(0, (.45-t)/.45)**2+alza[1]*max(0, (t-.5)/.5)**2
        k = -D*(1-max(0, (t-.72)/.28)**2.4*1.15)*(1-.5*max(0, (.1-t)/.1)**2)
        return x, b, sh, k
    from scipy.interpolate import PchipInterpolator as PC
    ku = np.linspace(0, 1, 6); fw, fh = PC(ku, (0, .34, .66, .88, .98, .93)), PC(ku, (1, .96, .72, .38, .12, 0)); NU = 14; W_ = [float(fw(u)) for u in np.linspace(0, 1, 201)]; H_ = [(1-u)**1.35 for u in np.linspace(0, 1, 201)]
    def pt(t, u, s):       # u: 0 chiglia -> 1 bordo
        x, b, sh, k = sez(t); u = min(max(u, 0), 1); f = 1-u; y = k+(sh-k)*(1-f)**1.35; return (x, y, s*b*float(np.interp(u, np.linspace(0, 1, 201), W_)))
    def largo(x, y):       # mezza larghezza del fasciame a quota y
        t = min(max(x/L+.5, 0), 1); _, b, sh, k = sez(t); v = min(max((y-k)/(sh-k), 0), 1); return b*float(np.interp(v**(1/1.35), np.linspace(0, 1, 201), W_))
    n = int(n*1.7); us = np.linspace(0, 1, NU+1); G = [0.0]
    for j in range(NU): G.append(G[-1]+math.dist(pt(.45, us[j], 1), pt(.45, us[j+1], 1)))      # sviluppo dello scafo: i corsi di tavole seguono la fiancata
    def nor(t, u, s):
        a = np.subtract(pt(min(t+.01, 1), u, s), pt(max(t-.01, 0), u, s)); b = np.subtract(pt(t, u+.03, s), pt(t, u-.03, s)); v = np.cross(a, b)*-s; l = np.linalg.norm(v); v = v/l if l > 1e-9 else np.array([0, -1., 0]); return tuple(v if v[2]*s > -1e-6 else -v)
    gr = {(i, j, s): (pt(i/n, us[j], s), nor(i/n, us[j], s)) for i in range(n+1) for j in range(NU+1) for s in (-1, 1)}
    for i in range(n):
        t0, t1 = i/n, (i+1)/n
        for s in (-1, 1):
            for j in range(NU):
                q = [gr[i, j, s], gr[i+1, j, s], gr[i+1, j+1, s], gr[i, j+1, s]]; U = [(G[j], L*t0+s*50), (G[j], L*t1+s*50), (G[j+1], L*t1+s*50), (G[j+1], L*t0+s*50)]
                if s < 0: q, U = q[::-1], U[::-1]
                m.quad('scafo', *[p[0] for p in q], tuple(c*(.8 if j > NU*.8 else 1) for c in col), n=tuple(p[1] for p in q), uv=U)
            if cint:       # cinte in rilievo, aderenti al fasciame
                for h, al, sp in cinte or ((-.05, .15, .11), (.42, .16, .09)):
                    e = []
                    for t in (t0, t1): x, b, sh, k = sez(t); y = sh-h; z0, z1 = largo(x, y), largo(x, y-al); e.append([(x, y, s*(z0-.05)), (x, y, s*(z0+sp)), (x, y-al, s*(z1+sp)), (x, y-al, s*(z1-.05))])
                    for a in range(3): q = [e[0][a], e[1][a], e[1][a+1], e[0][a+1]]; u_ = [(a*.2+h*3, L*t0), (a*.2+h*3, L*t1), (a*.2+.2+h*3, L*t1), (a*.2+.2+h*3, L*t0)]; m.quad('scafo', *(q if s < 0 else q[::-1]), LS, uv=u_ if s < 0 else u_[::-1])
        d = .55; a, b, c, e = pt(t0, 1, -1), pt(t1, 1, -1), pt(t1, 1, 1), pt(t0, 1, 1)
        m.quad('scafo', *[(p[0], p[1]-d, p[2]*.97) for p in (e, c, b, a)], (.78, .66, .52), uv=[(p[2], p[0]) for p in (e, c, b, a)])
        for s in (-1, 1): p, q = (a, b) if s < 0 else (e, c); m.quad('scafo', p, q, (q[0], q[1]-d, q[2]*.97), (p[0], p[1]-d, p[2]*.97), LG, uv=[(0, p[0]), (0, q[0]), (d, q[0]), (d, p[0])])
    tr = [pt(0, u, 1) for u in us]+[pt(0, u, -1) for u in us[::-1]]; m.fan('scafo', tr, LS)
    largo.bordo = lambda x: sez(min(max(x/L+.5, 0), 1))[2]; return largo

def disco(m, x, y, z, s, r, col=(.30, .24, .18)):
    """bigotta: disco di legno con la faccia rivolta fuori bordo"""
    K = 9; e = [(x+r*math.cos(6.2832*i/K), y+r*math.sin(6.2832*i/K)) for i in range(K)]; m.fan('scafo', [(a, b, z+s*.05) for a, b in (e if s > 0 else e[::-1])], col)
    for i in range(K): a, b = e[i], e[(i+1) % K]; m.quad('scafo', (a[0], a[1], z-s*.05), (b[0], b[1], z-s*.05), (b[0], b[1], z+s*.05), (a[0], a[1], z+s*.05), col)

def sartie(m, xs, base, xm, h, k=1.0, landra=None, gris=True):
    """sartie tese dall'albero alle murate: parasartie, bigotte, corridori, landre di ferro e griselle. base(x) -> (y, z) del bordo"""
    for s in (-1, 1):
        B_ = [(x, *base(x)) for x in xs]; pu = .34*k; top = []
        for (x0, y0, z0), (x1, y1, z1) in zip(B_, B_[1:]):
            for q in ([(x0, y0, s*(z0-.1)), (x1, y1, s*(z1-.1)), (x1, y1, s*(z1+pu+.07)), (x0, y0, s*(z0+pu+.07))], [(x0, y0-.09*k, s*(z0+pu+.07)), (x1, y1-.09*k, s*(z1+pu+.07)), (x1, y1, s*(z1+pu+.07)), (x0, y0, s*(z0+pu+.07))]): m.quad('scafo', *(q[::-1] if s > 0 else q), LS, uv=[(0, x0), (0, x1), (.2, x1), (.2, x0)][::-1 if s > 0 else 1])
        for x, y, z in B_:
            zb = s*(z+pu); disco(m, x, y+.14*k, zb, s, .10*k); disco(m, x, y+.66*k, zb-s*.03, s, .10*k)
            for e in (-.05, 0, .05): cima(m, (x+e*k, y+.18*k, zb+s*.02), (x+e*k, y+.62*k, zb), .009*k)
            if landra: cima(m, (x, y, zb), (x+.05, y-landra, s*(base(x, y-landra)[1]+.03)), .022*k)
            a = (x, y+.72*k, zb-s*.03); cima(m, a, (xm, h, s*.12), .026*k); top.append(a)
        if gris:
            a, b = np.array(top[0]), np.array(top[-1]); T_ = np.array([xm, h, s*.12]); y = max(a[1], b[1])+.4
            while y < h-.9: p, q = (v+(T_-v)*(y-v[1])/(h-v[1]) for v in (a, b)); cima(m, tuple(p), tuple(q), .010*k); y += .42

def palo(m, a, b, r0, r1, col=(.6, .48, .36), mat='scafo', n=7):
    a, b = np.array(a, float), np.array(b, float); d = b-a; d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u)
    for i in range(n):
        t0, t1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n; e0, e1 = u*math.cos(t0)+v*math.sin(t0), u*math.cos(t1)+v*math.sin(t1)
        m.quad(mat, tuple(a+e1*r0), tuple(a+e0*r0), tuple(b+e0*r1), tuple(b+e1*r1), col, -1, tuple(map(tuple, (e1, e0, e0, e1))))

def cima(m, a, b, r=.022): palo(m, a, b, r, r, (.25, .21, .17), 'ferro', 3)

def latina(m, x, h, La, inc=.62, chiusa=True, z=.25, scotta=None, mura=None):
    # vela latina: il car (estremo basso dell'antenna) murato a prua, la penna alta verso poppa, la bugna tesa dalla scotta vicino al bordo
    if not chiusa: La *= 1.2
    q = .42 if chiusa else .47; c = np.array([x, h, z]); d = np.array([-math.cos(inc), math.sin(inc), 0]); a, b = c-d*La*q, c+d*La*(1-q); palo(m, a, b, .11, .05)
    if chiusa:
        N = 26
        for i in range(N):
            p, q = a+(b-a)*(i/N), a+(b-a)*((i+1)/N); f = lambda k: .10+.10*abs(math.sin(k*math.pi/3.3))+.05*math.sin(k*2.1)
            for j in range(7):
                t0, t1 = 2*math.pi*j/7, 2*math.pi*(j+1)/7; g = lambda P, r, t: (P[0], P[1]-.2+r*math.sin(t), P[2]+r*math.cos(t)); m.quad('vela', g(p, f(i), t0), g(q, f(i+1), t0), g(q, f(i+1), t1), g(p, f(i), t1), VE)
    else:
        N = 14; LV, HV = La, La*.62; s = np.array([a[0]-La*.70, a[1]-.25, z+1.3])
        P = lambda i, j: (lambda k, l: tuple((a+(b-a)*k)*(1-l)+s*l+np.array([0, 0, 1.9*math.sin(math.pi*l)*math.sin(math.pi*min(1, k*1.05))*1.0])))(i/N, j/N)
        for i in range(N):
            for j in range(N): m.quad('vela', P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1), VE, uv=[(a*LV/N, b*HV/N) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))])
        if scotta: cima(m, tuple(s), scotta)
        if mura: cima(m, tuple(a), mura)

def quadra(m, x, y, w, h, gonfia=0.0, chiusa=True):
    palo(m, (x, y, -w/2), (x, y, w/2), .13, .13)
    if chiusa:
        N = 24
        for i in range(N):
            z0, z1 = -w/2*.94+w*.94*i/N, -w/2*.94+w*.94*(i+1)/N; f = lambda k: .16+.10*abs(math.sin(k*math.pi/4))
            for j in range(7): t0, t1 = 2*math.pi*j/7, 2*math.pi*(j+1)/7; g = lambda z, r, t: (x+r*math.cos(t), y+.12+r*math.sin(t), z); m.quad('vela', g(z0, f(i), t0), g(z1, f(i+1), t0), g(z1, f(i+1), t1), g(z0, f(i), t1), VE)
    else:
        N = 14; LV, HV = w, h; P = lambda i, j: (x+.2+gonfia*math.sin(math.pi*(j/N)**.8)*(.35+.65*math.sin(math.pi*i/N)), y-h*j/N, -w/2*.95*(1+.06*j/N)+w*.95*(1+.06*j/N)*i/N)
        for i in range(N):
            for j in range(N): m.quad('vela', P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1), VE, uv=[(a*LV/N, b*HV/N) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))])

def attrezzi(m, F, L, B, y, R, reti=False):
    """roba di bordo: botti, casse, cime, reti; per analogia, come tutto il naviglio"""
    for k in range(R.randint(3, 6)):
        x, z = R.uniform(-L*.18, L*.26), R.uniform(-B*.22, B*.22); t = R.random()
        if t < .45: m.tornito('scafo', (x, z), [(.22, y), (.31, y+.38), (.22, y+.78), (0, y+.78)], 9, (.62, .46, .33))
        elif t < .75: m.box('scafo', F, x-.4, x+.4, y, y+.5, z-.3, z+.3, (.75, .60, .45))
        else: m.tornito('ferro', (x, z), [(.42, y), (.45, y+.10), (.40, y+.2), (.16, y+.2), (.14, y+.05)], 10, (.62, .52, .36))
    if reti:
        for k in range(3): x = R.uniform(-L*.25, 0); m.tornito('vela', (x, R.uniform(-.3, .3)), [(.55, y), (.48, y+.18), (.2, y+.34), (0, y+.38)], 9, R.choice([(.42, .30, .20), (.50, .40, .26), (.30, .33, .26)]))

def timone(m, x, y0, y1, l=.9): F = telaio((x, 0, 0), (-1, 0)); m.box('scafo', F, 0, l, y0, (y0+y1)*.5, -.09, .09, LS, fondo=True); m.box('scafo', F, 0, l*.6, (y0+y1)*.5, y1, -.09, .09, LS)

def ancora(m, x, y, s, k=1.0):
    palo(m, (x, y, s), (x-.2*k, y-1.9*k, s*1.02), .07*k, .06*k, (.16, .14, .13), 'ferro', 5); palo(m, (x-.45*k, y-.1*k, s), (x+.45*k, y-.1*k, s), .07*k, .07*k, LS, 'scafo', 5)
    for e in (-1, 1): palo(m, (x-.2*k, y-1.9*k, s*1.02), (x-.2*k+e*.75*k, y-1.35*k, s*1.02), .07*k, .03*k, (.16, .14, .13), 'ferro', 5)

def leudo(aperta, nome, col=(.56, .42, .30), seme=1, reti=False):
    m = Maglia(); lg = scafo(m, 12.5, 3.7, 1.0, 1.0, .5, alza=(.5, .7), n=18, col=col); FF = telaio((0, 0, 0), (1, 0)); timone(m, -6.2, -.5, 1.5, .6); attrezzi(m, FF, 12.5, 3.2, .48, random.Random(seme), reti); palo(m, (1.0, 0, 0), (1.9, 8.6, 0), .16, .08); latina(m, 1.8, 8.0, 14, .72, not aperta, scotta=(-5.7, 1.35, .7), mura=(6.0, 1.45, 0)); palo(m, (5.8, 1.6, 0), (8.6, 2.4, 0), .1, .05)
    sartie(m, (-.6, 0, .6), lambda x, y=None: (lg.bordo(x)-.05, lg(x, lg.bordo(x)-.05)-.12) if y is None else (y, lg(x, y)), 1.88, 8.3, .55, .4, False)
    cima(m, (1.9, 8.4, 0), (8.4, 2.3, 0)); m.salva(nome)

def gozzo(nome='n_gozzo', col=(.60, .47, .34), reti=False, vela=False):
    m = Maglia(); scafo(m, 6.0, 1.9, .45, .55, .1, alza=(.25, .35), n=14, col=col, cint=vela); F = telaio((0, 0, 0), (1, 0))
    for x in (-1.5, 0, 1.4): m.box('scafo', F, x-.14, x+.14, .34, .40, -.8, .8, LG, fondo=True)
    for s in (-1, 1): palo(m, (-1.8, .5, s*.35), (1.9, .55, s*.45), .035, .03, (.75, .62, .48))
    if reti: attrezzi(m, F, 6.0, 1.2, .08, random.Random(9), True)
    if vela: palo(m, (.6, 0, 0), (.9, 4.2, 0), .07, .04); latina(m, .9, 3.9, 6, .74, z=.1, scotta=(-2.6, .75, .3), mura=(2.8, .75, 0))
    m.salva(nome)

if __name__ == '__main__': leudo(False, 'n_leudo'); leudo(True, 'n_leudo_vele'); leudo(False, 'n_leudo_b', (.34, .27, .21), 2); gozzo(); gozzo('n_gozzo_b', (.40, .32, .25), True); gozzo('n_gozzo_c', (.62, .34, .22), False, True)
