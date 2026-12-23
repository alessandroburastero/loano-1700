"""Loano intorno al 1700: TUTTO cio' che e' specifico del luogo. Scena: metri, x verso levante LUNGO LA COSTA (55 gradi a nord dell'est), z verso il MARE, y in alto; mare a quota 0.
Sono gli stessi assi del modello originale, con origine presso il duomo (44,1286 N, 8,2597 E). Le note complete stanno in ../loano-1700-luoghi-e-fonti.md
Grado di certezza: D documentato, P in parte, I ipotetico. Qui posizioni attuali = P (impronte odierne OpenStreetMap), alzati e finiture = I."""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
QUI = os.path.dirname(os.path.abspath(__file__))
NOME = 'Loano 1700'
SEME = 1700
LIMITI = (-300, 420, -230, 300)
PASSO = 1.0
MARE = True
QUOTE = []; STRADE = []; SCHIERE = []; RISERVATE = []

# --- suolo: costa e torrente del modello originale; rilievo attuale (AWS Terrain Tiles) solo lontano dal borgo
def liscia(a, b, x): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def riva(x): x = np.asarray(x, float); return 176+x*.078+np.sin(x*.058)*1.3+np.sin(x*.19)*.55+liscia(240, 950, abs(x))*np.sin(x*.004)*72
def torrente(z): z = np.asarray(z, float); return np.where(z > 5, 191+(z-5)*.084, 191+(z-5)*.463+np.sin(z*.023)*liscia(40, 350, -z)*45)
_RIL = np.fromfile(os.path.join(QUI, '..', 'textures', 'rilievo.bin'), '<i2').reshape(512, 512).astype(float)
def rilievo(x, z):
    u = np.clip(252.56+(.574*x+.819*z)/54.86, 0, 510); v = np.clip(253.32-(.819*x-.574*z)/54.86, 0, 510); i, j = u.astype(int), v.astype(int); a, b = u-i, v-j; g = _RIL
    return (g[j, i]*(1-a)+g[j, i+1]*a)*(1-b)+(g[j+1, i]*(1-a)+g[j+1, i+1]*a)*b
def quota(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); d = np.hypot(x-30, z-40); q = riva(x)-z
    piana = np.where(q < 0, np.maximum(-26, q*.085), np.minimum(q*.115, 2.75)+.0085*np.clip(q-24, 0, 260))
    ril = rilievo(x, z); terra = piana+(np.maximum(ril, piana)-piana)*liscia(260, 1050, d)*liscia(20, 190, q)
    b = abs(x-torrente(z)); fondo = np.where(q > 0, np.minimum(-.55+.055*np.clip(q-6, 0, 22), .62)+.0105*np.clip(q-28, 0, None), -.75); alveo = 1-liscia(9, 13.5, b); terra = terra+(np.minimum(terra, fondo)-terra)*alveo*(1-liscia(420, 700, -z))
    lontano = np.where(ril < 1.5, -20., ril); return terra+(lontano-terra)*liscia(1200, 2300, d)

# --- cinta: tracciato interpretativo del modello originale. (da, a, porta marina subito dopo?)
CINTA = [((-111, -17), (14, -69.7)), ((14, -69.7), (176, 4)), ((176, 4), (168, 164)), ((168, 164), (54, 155)), ((45, 154.2), (7, 150.8)), ((-18, 149.7), (-121, 141)), ((-121, 141), (-119.2, 124.6)), ((-118.8, 117.4), (-111, -17))]
TORRI = [(-111, -17), (176, 4), (-121, 141), (168, 164)]
DENTRO = Polygon([(-111, -17), (14, -69.7), (176, 4), (168, 164), (54, 155), (-18, 149.7), (-121, 141)])
_g = math.radians(25.2); GIARDINO = Polygon([(117+a*math.cos(_g)-b*math.sin(_g), -2+a*math.sin(_g)+b*math.cos(_g)) for a, b in ((-47, -10), (47, -10), (47, 10), (-47, 10))]).intersection(DENTRO.buffer(-3))

# --- case: impronte ricavate dal modello originale (leggi_glb.py); derivano da dati (c) OpenStreetMap contributors, ODbL
_C = json.load(open(os.path.join(QUI, 'dati', 'case-loano.json'))); MON = json.load(open(os.path.join(QUI, 'dati', 'monumenti-loano.json')))
TINTE = dict(e5a078=(.79, .36, .19), efd9ac=(.87, .70, .42), eabc91=(.83, .51, .29), f8cd85=(.94, .62, .24), ce7758=(.63, .19, .10), d88d68=(.69, .27, .14), edbb69=(.85, .51, .14))
def tinta(h):
    """stessa famiglia di colori del modello originale, smorzata come una calce esposta al mare"""
    c = np.array(TINTE.get(h, (.85, .6, .35))); c = c/c.max()*1.05; return tuple(float(v) for v in c*.52+np.array((1.03, .92, .76))*.48)
EDIFICI = [dict(nome=c['nome'], p=[tuple(q) for q in c['p']], gronda=c['gronda'], tetto='capanna', copre=c['tetto'], col=tinta(c['muro']), mat='intonaco', grado='I', fonte='perimetro attuale OpenStreetMap; divisione in case, altezza e aspetto ipotetici') for c in _C]
INTONACI = [tinta(h) for h in TINTE]
FERMI = unary_union([Polygon(m['p']) for m in MON]+[Polygon(e['p']) for e in EDIFICI])
def _vie():
    f = FERMI.buffer(7.5).buffer(-1.5).intersection(DENTRO.buffer(-1.2)); piazza = unary_union([Polygon(m['p']) for m in MON if m['nome'].startswith(('Palazzo', 'San Gio', 'Oratorio', 'Galleria'))]).convex_hull
    v = f.union(piazza).difference(FERMI).difference(GIARDINO.buffer(1.5)); return v.buffer(-.8).buffer(.78)
VIE = _vie(); PIAZZE = [(list(g.exterior.coords), 'I', 'spazi liberi fra gli isolati attuali') for g in getattr(VIE, 'geoms', [VIE])]
# sentieri di terra fuori dalle porte: tracciato ipotetico
SENTIERI = [([(-121, 121), (-160, 116), (-230, 122), (-300, 110)], 4.0), ([(172, -2), (191, -2), (222, 2), (290, 14), (420, 4)], 4.0), ([(222, 2), (236, -60), (262, -140), (280, -230)], 3.0), ([(-10, 152), (-10, 166)], 5.0), ([(49, 154), (50, 168)], 5.0)]
def nel_giardino(a, b): return (117+a*math.cos(_g)-b*math.sin(_g), -2+a*math.sin(_g)+b*math.cos(_g))
VIALETTI = unary_union([LineString([nel_giardino(*p), nel_giardino(*q)]).buffer(1.3) for p, q in [((-45, 0), (45, 0))]+[((a, -9), (a, 9)) for a in (-44, -22, 0, 22, 44)]]+[Polygon([nel_giardino(6*math.cos(t), 6*math.sin(t)) for t in np.arange(0, 6.2, .3)])]).intersection(GIARDINO)
# barche: le sei latine del modello originale, piu' gozzi a riva e in secca (ipotetici). r = rotazione
BARCHE = [dict(tipo=t, x=x, z=z, r=r) for t, x, z, r in (('n_leudo_vele', -122, 193, .3), ('n_leudo', -77, 199, -.4), ('n_leudo_b', -42, 191, .15), ('n_leudo_vele', 42, 214, .2), ('n_leudo', 137, 206, 2.9), ('n_leudo_b', 155, 214, -.2), ('n_gozzo', -20, 184, 1.1), ('n_gozzo_b', 22, 186, -.6), ('n_gozzo_c', 85, 240, .5), ('n_gozzo_c', -160, 262, -2.6), ('n_gozzo', 101, 193, 2.0), ('n_leudo_vele', -40, 420, .1), ('n_leudo_vele', 330, 480, 2.7))]
BARCHE += [dict(tipo=t, x=x, z=float(riva(x))-d, r=r, secca=1) for t, x, d, r in (('n_gozzo', -92, 10, 1.45), ('n_gozzo_b', -87.5, 11, 1.62), ('n_gozzo', -52, 10.5, 1.4), ('n_gozzo_b', -3, 9.5, 1.7), ('n_gozzo', 1.5, 10.5, 1.5), ('n_leudo_b', 26, 11, 1.62), ('n_gozzo_b', 58, 10, 1.4), ('n_gozzo', 62.5, 11, 1.55), ('n_gozzo_b', 108, 10, 1.66), ('n_gozzo', 134, 10.5, 1.45))]
