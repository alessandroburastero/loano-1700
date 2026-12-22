"""Case del borgo: impronte e altezze del modello originale, con muri, porte, finestre e tetti veri. Scrive cache/citta.npz, cache/case.json e i comignoli accesi."""
import json, math, os, random, sys, zlib
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.strtree import STRtree
from maglia import *
import luogo as L

T = Terreno()
def via_piazze(): return L.VIE
def orario(p): return p if Polygon(p).exterior.is_ccw else p[::-1]
LEGNI = [(.62, .50, .40), (.50, .40, .32), (.72, .60, .48), (.44, .36, .30)]
VERDI = [(.20, .30, .23), (.26, .34, .27), (.30, .27, .20), (.34, .30, .24)]      # persiane: verdi stinti e bruni
FUMI = []; FRONTI = []      # fronti: per l'arredo, muro, porte e finestre

def scuro(M, F, o, R, tipo, col):
    """ante aperte contro il muro, qualcuna socchiusa o mancante"""
    w = (o['s1']-o['s0'])/2; y0, y1 = o['y0']+.02, o['ys']-.02
    for e, q in ((-1, o['s0']), (1, o['s1'])):
        t = R.random()
        if t < .10: continue
        a = 0 if t < .72 else R.uniform(.25, 1.25)      # rotazione sui cardini: 0 = tutta aperta
        c, s = math.cos(a), math.sin(a); G = lambda u, y, d: F(q+e*(.02+u*c), y, .03+u*s+d); mat = 'persiana' if tipo == 'persiana' else 'porta'
        M.box(mat, G, 0, w, y0, y1, 0, .045, col, -1, True)
        if tipo != 'persiana':
            for yy in (y0+.16, y1-.26): M.box('porta', G, .04, w-.04, yy, yy+.09, .045, .072, tuple(v*.8 for v in col))

def cornicetta(M, F, o, col, sp=.13, d=.035, mat='concio'):
    s0, s1, y0, ys = o['s0'], o['s1'], o['y0'], o['ys']; M.box(mat, F, s0-sp, s1+sp, ys, ys+sp*1.2, -.02, d+.02, col, -1, True)
    for a in (s0-sp, s1): M.box(mat, F, a, a+sp, y0, ys, -.02, d, col)

def comignolo(M, x, z, y0, y1, col, R, acceso):
    F = telaio((x, 0, z), (math.cos(.4+x), math.sin(.4+x))); a, b = R.uniform(.26, .36), R.uniform(.26, .46)
    M.box('intonaco', F, -a, a, y0, y1, -b, b, col); M.box('pietra', F, -a-.07, a+.07, y1, y1+.07, -b-.07, b+.07, (.8, .78, .74), -1, True)
    for s in (-1, 1): M.box('mattone', F, s*(a-.05)-.05, s*(a-.05)+.05, y1+.07, y1+.36, -b, b, (.9, .8, .72))
    M.box('coppi', F, -a-.10, a+.10, y1+.36, y1+.43, -b-.10, b+.10, (.9, .8, .75), -1, True); M.box('coppi', F, -a*.55, a*.55, y1+.43, y1+.52, -b-.06, b+.06, (.85, .75, .7))
    if acceso: FUMI.append((x, y1+.5, z))

def casa(M, e, tutte, albero, libero, R):
    p = orario([tuple(map(float, q)) for q in e['p']]); pg = Polygon(p); c = np.array(pg.centroid.coords[0]); q = [float(T(*v)) for v in p]
    yb, ymax = min(q)-.6, max(q); gronda = ymax+e['gronda']; col = e['col']; k = R.uniform(.90, 1.06); col = tuple(v*k for v in col); t = R.random()
    mat = 'muratura' if t < .06 else 'intonaco2' if t < .20 else 'intonaco'; col = (1.0, .95, .86) if mat == 'muratura' else col
    mr = pg.minimum_rotated_rectangle; m = list(mr.exterior.coords); asse = max((np.subtract(m[i+1], m[i]) for i in range(2)), key=lambda v: np.hypot(*v))
    if R.random() < .25 and mr.area < 95: asse = np.array([-asse[1], asse[0]])
    n_ = len(p); vicini = [tutte[i] for i in albero.query(pg.buffer(.6)) if tutte[i] is not e]; muri = [t['pg'] for t in vicini]
    chiusi = []; lati = []; piani = max(2, round((e['gronda']-3.3)/3.05)+1); hp = (e['gronda']-3.45)/max(1, piani-1)      # piani uguali fino alla gronda
    for i in range(n_):
        A, B = p[i], p[(i+1) % n_]; d = np.subtract(B, A); l = float(np.hypot(*d))
        if l < .05: continue
        n = np.array([d[1], -d[0]])/l; mez = (np.array(A)+B)/2; s = LineString([np.array(A)+n*.3, np.array(B)+n*.3]); comune = sum(s.intersection(t).length for t in muri) > l*.5
        if comune and pg.convex_hull.area < pg.area*1.02: chiusi.append((A, B))
        lati.append((A, B, n, l, comune))
    tcol = R.choice([(1.0, .92, .86), (.92, .84, .78), (1.06, .96, .88), (.86, .80, .76)]) if e['copre'] == 'coppi' else (1, 1, 1)
    h, g = tetto_falde(M, p, asse, gronda, R.uniform(.34, .42), mat=e['copre'], col=tcol, tipo='capanna', chiusi=chiusi, sporto=R.uniform(.32, .5))
    chiaro = tuple(min(1.12, v*.35+.72) for v in col); stile = R.random(); ante = 'persiana' if stile < .34 else 'scuro' if stile < .80 else None; acol = R.choice(VERDI) if ante == 'persiana' else R.choice(LEGNI); cornici = R.random() < .30; fascia = R.random() < .42 and mat != 'muratura'; ricco = R.random() < .22
    lib = lambda x, z: not any(t.contains(Point(x, z)) for t in muri); via = lambda x, z: libero.distance(Point(x, z)) < .25
    for A, B, n, l, comune in lati:
        cima = cima_parete(A, B, h, g); top = min(s[1] for s in cima); dirz = np.subtract(B, A)/l; F = telaio((A[0], 0, A[1]), dirz, n); P = lambda s, d: (A[0]+dirz[0]*s+n[0]*d, A[1]+dirz[1]*s+n[1]*d)
        if comune or l < 1.5: muro(M, A, B, yb, [(yb, top, mat, col, [])], cima, mat, col, n); continue
        y1 = min(ymax+3.3, top-.1); ap = []; nf = max(1, round(l/R.uniform(2.7, 3.4))); w = min(R.uniform(.86, 1.02), l/nf-.62); xs = [l*(j+.5)/nf for j in range(nf)]; fatte = []; finestre = []
        strada = [via(*P(x, 1.0)) and lib(*P(x, .5)) for x in xs]; salta = R.randrange(2)
        for j, x in enumerate(xs):      # piano terra: portone, bottega o finestrella con la grata
            if not strada[j]: continue
            yg = float(T(*P(x, .6))); t = R.random(); porta = (j+salta) % 2 == 0 or nf == 1
            if porta:
                lar = min(R.choice([1.05, 1.15, 1.3, 1.9]), l/nf-.35); ta = 'tondo' if lar > 1.2 and R.random() < .7 else 'retto'; ys = min(yg+R.uniform(2.05, 2.3), y1-.35-alt_arco(lar, ta))
                if lar < .8: continue
                o = dict(s0=x-lar/2, s1=x+lar/2, y0=yb, ys=ys, tipo=ta, prof=.30, fondo='porta', col_fondo=R.choice(LEGNI), mostra='concio', col_mostra=(.60, .585, .55), yg=yg); ap.append(o); fatte.append(o)
            elif t < .55: o = dict(s0=x-.32, s1=x+.32, y0=yg+1.45, ys=yg+2.15, tipo='retto', prof=.28, fondo='buio' if t < .2 else 'vetro', grata=True); ap.append(o); finestre.append(o)
        f = [(yb, y1, mat, col, ap)]; y = y1
        for z_ in range(12):
            if y >= top-.15: break
            y2 = min(y+hp, top); a = []; ult = z_ >= piani-2; hf = min(1.0 if ult and hp < 2.9 else R.choice([1.45, 1.55, 1.65]), y2-y-1.15)
            if y2-y > 2.1 and w > .5 and hf > .6:
                for x in xs:
                    if not lib(*P(x, .5)) or R.random() < .09: continue
                    o = dict(s0=x-w/2, s1=x+w/2, y0=y+.82, ys=y+.82+hf, tipo='retto', prof=.24, fondo='tela' if R.random() < .16 else 'vetro', ricco=ricco, davanzale='concio', ante=R.random() < .88); a.append(o); finestre.append(o)
            f.append((y, y2, mat, col, a)); y = y2
        muro(M, A, B, yb, f, cima, mat, col, n)
        for o in finestre:
            if o.get('grata'):
                for k in range(3): s = o['s0']+.16+.16*k; M.box('ferro', F, s-.011, s+.011, o['y0'], o['ys'], -.09, -.068, (.16, .15, .14))
                for k in range(2): yy = o['y0']+.22+.24*k; M.box('ferro', F, o['s0'], o['s1'], yy-.011, yy+.011, -.085, -.063, (.16, .15, .14))
                continue
            if cornici: cornicetta(M, F, o, (.74, .71, .65) if ricco else (.52, .52, .51))
            if ante and o['ante'] and l/nf > 2*w+.05: scuro(M, F, o, R, ante, acol)
        if any(strada): FRONTI.append(dict(A=tuple(A), B=tuple(B), n=tuple(map(float, n)), l=l, porte=[(o['s0'], o['s1'], o['ys']) for o in fatte], gr=[(o['s0'], o['s1']) for o in finestre if o.get('grata')], fin=[(o['s0'], o['s1'], o['y0'], o['ys']) for o in finestre if not o.get('grata')], y1=y1, top=float(top)))
        for o in fatte:      # battente a doghe, soglia, cornice di pietra
            s0, s1, yg, cc = o['s0'], o['s1'], o['yg'], tuple(v*.7 for v in o['col_fondo']); la = s1-s0; M.box('concio', F, s0-.10, s1+.10, yg-.5, yg+.12, -.30, .22, (.55, .54, .52)); y2 = o['ys']
            for k in range(1, max(3, int(la/.2))): s = s0+la*k/max(3, int(la/.2)); M.box('buio', F, s-.007, s+.007, yg+.12, y2, -.30, -.286, (1, 1, 1))
            for z_ in (.55, 1.75): M.box('porta', F, s0+.05, s1-.05, yg+z_, yg+z_+.11, -.30, -.262, cc)
            if o['tipo'] == 'retto': M.box('concio', F, s0-.17, s1+.17, y2, y2+.20, -.05, .05, (.60, .585, .55), -1, True); [M.box('concio', F, a, a+.17, yg-.3, y2, -.05, .045, (.60, .585, .55)) for a in (s0-.17, s1)]
        if fascia and l > 2.5: M.box('intonaco', F, 0, l, y1-.10, y1+.12, -.02, .045, chiaro, -1, True); M.box('intonaco', F, 0, l, top-.36, top-.12, -.02, .07, chiaro, -1, True)
    for _ in range(1 if R.random() < .72 else 2):      # comignoli vicino al colmo
        for _t in range(8):
            a, q_ = g[1], g[2]; u, v = R.uniform(-3.5, 3.5), g[3]+R.choice([-1, 1])*R.uniform(.7, 1.8); x, z = c+a*u+q_*v
            if pg.buffer(-.6).contains(Point(x, z)): y = h(x, z); comignolo(M, x, z, y-.3, y+R.uniform(1.1, 1.7), col if mat != 'muratura' else (1.0, .9, .78), R, R.random() < .16); break

def main(solo=None):
    vie = via_piazze(); M = Maglia(); tutte = [dict(e, pg=Polygon(e['p'])) for e in L.EDIFICI]+[dict(p=m['p'], pg=Polygon(m['p']), mon=1) for m in L.MON]; al = STRtree([t['pg'] for t in tutte]); case = [t for t in tutte if 'mon' not in t]
    for e in case: casa(M, e, tutte, al, vie, random.Random(zlib.crc32(e['nome'].encode())))
    M.salva('citta'); json.dump([dict(p=e['p'], grado=e['grado'], fonte=e['fonte']) for e in case], open(os.path.join(TMP, 'case.json'), 'w')); json.dump(FUMI, open(os.path.join(TMP, 'fumi.json'), 'w')); json.dump(FRONTI, open(os.path.join(TMP, 'fronti.json'), 'w'), default=float); print('case', len(case), 'camini accesi', len(FUMI))
if __name__ == '__main__': main()
