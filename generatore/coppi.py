"""Superficie dei tetti in coppi, calcolata: 12 file per 7 corsi su 2,52 m. Colore, rilievo e cavita' vengono dalla stessa forma, quindi combaciano. Scrive web/tex/coppi_*"""
import os
import numpy as np, cv2
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'tex'); N, C, K, M = 2048, 12, 7, 2.52
def rum(n, s, g):      # rumore ripetibile ai bordi
    a = g.standard_normal((s, s)).astype(np.float32); a = np.pad(a, 3, mode='wrap'); k = n/s; r = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); q = int(3*k); return r[q:q+n, q:q+n]
def main():
    g = np.random.default_rng(1700); y, x = np.mgrid[0:N, 0:N].astype(np.float32)/N; H = np.full((N, N), -1., np.float32); col = np.zeros((N, N, 3), np.float32); bordo = np.zeros((N, N), np.float32)
    L, P = M/C, M/K; fino = rum(N, 256, g)*.5+rum(N, 512, g)*.5; med = rum(N, 40, g); largo = rum(N, 9, g)
    toni = np.array([(.62, .30, .18), (.70, .38, .24), (.55, .27, .17), (.74, .47, .32), (.60, .40, .29), (.48, .28, .20), (.78, .55, .40)], np.float32)
    toni = toni*np.array([.93, 1.10, 1.08], np.float32)      # cotto spento dal sale, meno rosso
    for tipo in (0, 1):      # 0 canali (concavi), 1 coperte (convesse)
        for c in range(C):
            for k in range(K):
                cx = (c+(.5 if tipo else 0))*L+g.normal(0, .006); y0 = k*P+g.normal(0, .012); rot = g.normal(0, .018); t = toni[g.integers(len(toni))]*g.uniform(.82, 1.12)
                dx = (x*M-cx+M/2) % M-M/2; dy = (y*M-y0+M/2) % M-M/2; dx = dx-rot*dy; v = dy/P      # v: 0 testa in alto, 1 bordo in basso (l'immagine ha il colmo in alto)
                r = (.078+.012*v) if tipo else (.088-.008*v); u = dx/r; ok = (np.abs(u) < 1) & (v > -.12) & (v < 1.03+.03*np.cos(u*2.2))
                h = (.062*np.sqrt(np.clip(1-u*u, 0, 1))+.030+.016*v) if tipo else (-.030*np.sqrt(np.clip(1-u*u, 0, 1))+.026+.014*v); h = h+.0015*fino; ok &= h > H
                H[ok] = h[ok]; s = 1+.10*med+.07*fino; s = s*(1-.35*np.clip(v-.93, 0, .1)*10); col[ok] = (t[None, None]*s[..., None])[ok]
    cop = cv2.GaussianBlur(np.tile(H, (3, 3)), (0, 0), 26)[N:2*N, N:2*N]; cav = np.clip(1+(H-cop)*16, .25, 1.0); col *= (.55+.45*cav)[..., None]
    lic = np.clip((largo*.5+med*.7+fino*.35-.75)*1.6, 0, 1)[..., None]; col = col*(1-lic*.6)+np.array((.52, .50, .40), np.float32)*lic*.6; nero = np.clip((-largo*.6+med*.5-.5)*1.2, 0, 1)[..., None]; col *= 1-.38*nero
    Hb = np.tile(H, (2, 2)); Hb = cv2.GaussianBlur(np.roll(np.tile(H, (3, 3)), 0), (0, 0), 1.2)[N:2*N, N:2*N]; px = M/N; gx = (np.roll(Hb, -1, 1)-np.roll(Hb, 1, 1))/(2*px); gy = (np.roll(Hb, -1, 0)-np.roll(Hb, 1, 0))/(2*px); n = np.dstack([-gx, gy, np.full_like(gx, 1.15)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    q = lambda im: cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA); s8 = lambda a: np.clip(a*255+.5, 0, 255).astype(np.uint8); nn = q(n.astype(np.float32)); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
    cv2.imwrite(OUT+'/coppi_diff.webp', s8(np.clip(q(col), 0, 1))[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 88]); cv2.imwrite(OUT+'/coppi_nor.jpg', s8(nn*.5+.5)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
    cv2.imwrite(OUT+'/coppi_arm.webp', s8(np.dstack([q(cav), np.clip(q(.86+.05*med), 0, 1), np.zeros((1024, 1024), np.float32)]))[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 85]); print('coppi scritti')
if __name__ == '__main__': main()
