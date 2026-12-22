"""Georeferenziazione. Prima di modellare: punti di controllo -> trasformazione -> RESIDUI. Senza residui non si sa quanto la pianta e' affidabile.

  locale(lat, lon, lat0, lon0)          lat/lon -> metri scena (x est, z sud)
  adatta(sorgente, destinazione, tipo)  'simile' (scala+rotazione) o 'affine' (tollera carta deformata) -> f, residui in metri
  python geo.py punti.json              punti.json = {"tipo":"simile","pixel":[[x,y]...],"metri":[[x,z]...],"nomi":[...]}
"""
import json, math, sys
import numpy as np

def locale(lat, lon, lat0, lon0, azimut=0.0):
    k = 111132.95; x = (np.asarray(lon, float)-lon0)*111319.49*math.cos(math.radians(lat0)); z = -(np.asarray(lat, float)-lat0)*k
    a = math.radians(azimut); return np.stack([x*math.cos(a)-z*math.sin(a), x*math.sin(a)+z*math.cos(a)], -1)

def adatta(src, dst, tipo='simile'):
    s, d = np.asarray(src, float), np.asarray(dst, float); n = len(s)
    if n < (2 if tipo == 'simile' else 3): raise ValueError('troppi pochi punti di controllo')
    if tipo == 'simile':     # rotazione + scala; i pixel hanno y in giu' come z, quindi nessuna riflessione
        A = np.zeros((2*n, 4)); A[::2] = np.c_[s[:, 0], -s[:, 1], np.ones(n), np.zeros(n)]; A[1::2] = np.c_[s[:, 1], s[:, 0], np.zeros(n), np.ones(n)]
        a, b, tx, ty = np.linalg.lstsq(A, d.ravel(), rcond=None)[0]; T = np.array([[a, -b, tx], [b, a, ty]])
    else: T = np.linalg.lstsq(np.c_[s, np.ones(n)], d, rcond=None)[0].T
    f = lambda p: np.asarray(p, float)@T[:, :2].T+T[:, 2]
    return f, np.linalg.norm(f(s)-d, axis=1)

if __name__ == '__main__':
    q = json.load(open(sys.argv[1])); f, r = adatta(q['pixel'], q['metri'], q.get('tipo', 'simile'))
    for n, e in zip(q.get('nomi', range(len(r))), r): print(f'{n}: {e:.2f} m')
    print(f'scarto quadratico medio {math.sqrt((r**2).mean()):.2f} m, massimo {r.max():.2f} m, punti {len(r)}')
    if len(r) <= (2 if q.get('tipo', 'simile') == 'simile' else 3): print('ATTENZIONE: con cosi\' pochi punti i residui sono zero per costruzione; aggiungine altri')
