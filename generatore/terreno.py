"""Quota del terreno dai punti quotati di luogo.py: superficie liscia + piccola irregolarita', spianata sotto strade ed edifici. Scrive cache/quota.npz"""
import os
import numpy as np, cv2
from scipy.interpolate import RBFInterpolator
from maglia import TMP
import luogo as L

def rumore(shape, scala, seme, ott=4):
    rng = np.random.default_rng(seme); out = np.zeros(shape, np.float32); a = 1
    for _ in range(ott):
        n = (max(2, int(shape[0]/scala)+2), max(2, int(shape[1]/scala)+2)); out += a*cv2.resize(rng.standard_normal(n).astype(np.float32), (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC); a *= .5; scala = max(1.5, scala/2)
    return out

def main():
    x0, x1, z0, z1 = L.LIMITI; r = L.PASSO; W, H = int((x1-x0)/r)+1, int((z1-z0)/r)+1; q = np.array(L.QUOTE, float)
    if hasattr(L, 'quota'):      # Loano: il suolo e' una funzione (costa, torrente, piana), non una nuvola di punti
        gx, gz = np.meshgrid(x0+r*np.arange(W), z0+r*np.arange(H)); h = L.quota(gx, gz).astype(np.float32); im = np.zeros((H, W), np.uint8); px = lambda p: np.round((np.array(p, float)-[x0, z0])/r*16).astype(np.int32)
        for g in getattr(L.DENTRO.buffer(4), 'geoms', [L.DENTRO.buffer(4)]): cv2.fillPoly(im, [px(g.exterior.coords)], 255, shift=4)
        m = cv2.GaussianBlur(im.astype(np.float32)/255, (0, 0), 3/r); h += rumore(h.shape, 26/r, L.SEME)*.16*(1-m)*np.clip(h/2+.4, 0, 1)*np.clip(np.minimum(np.minimum(gx-gx.min(), gx.max()-gx), np.minimum(gz-gz.min(), gz.max()-gz))/20-.2, 0, 1)      # al bordo coincide con il terreno lontano

        np.savez(os.path.join(TMP, 'quota.npz'), h=h, x0=float(x0), z0=float(z0), r=float(r)); print('terreno', h.shape, 'quote %.1f..%.1f'%(h.min(), h.max())); return
    f = RBFInterpolator(q[:, :2], q[:, 2], kernel='thin_plate_spline', smoothing=1.0)
    gx, gz = np.meshgrid(np.linspace(x0, x1, W//4+2), np.linspace(z0, z1, H//4+2)); h = cv2.resize(f(np.c_[gx.ravel(), gz.ravel()]).reshape(gx.shape).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    # irregolarita' solo dove non si cammina: strade e piazze restano lisce
    im = np.zeros((H, W), np.uint8); px = lambda p: np.round((np.array(p, float)-[x0, z0])/r*16).astype(np.int32)
    for w, l, *_ in L.STRADE: cv2.polylines(im, [px(l)], False, 255, max(1, int(w/r)+4), shift=4)
    for p, *_ in L.PIAZZE: cv2.fillPoly(im, [px(p)], 255, shift=4)
    for e in L.EDIFICI: cv2.fillPoly(im, [px(e['p'])], 255, shift=4)
    m = cv2.GaussianBlur(im.astype(np.float32)/255, (0, 0), 3/r); h += rumore(h.shape, 26/r, L.SEME)*.38*(1-m); h = h*(1-m)+cv2.GaussianBlur(h, (0, 0), 4/r)*m
    np.savez(os.path.join(TMP, 'quota.npz'), h=h, x0=float(x0), z0=float(z0), r=float(r)); print('terreno', h.shape, 'quote %.1f..%.1f'%(h.min(), h.max()))
if __name__ == '__main__': main()
