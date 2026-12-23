"""Rilievo ATTUALE da AWS Terrain Tiles (Terrarium), per colline e per confronto. Non e' il suolo storico: sbancamenti, riporti e demolizioni vanno corretti a mano.
uso: dem.py lat lon raggio_m zoom uscita.npz     (zoom 14 ~ 7 m/px a 44 gradi; crediti nel pannello Fonti)"""
import sys, math, urllib.request
import numpy as np, cv2
def main():
    lat, lon, R, z = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]); n = 2**z
    tx = lambda lo: (lo+180)/360*n; ty = lambda la: (1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
    dla, dlo = R/111133, R/(111320*math.cos(math.radians(lat))); X0, X1, Y0, Y1 = int(tx(lon-dlo)), int(tx(lon+dlo)), int(ty(lat+dla)), int(ty(lat-dla))
    if (X1-X0+1)*(Y1-Y0+1) > 64: sys.exit('troppe tessere: abbassa lo zoom o il raggio')
    A = np.zeros(((Y1-Y0+1)*256, (X1-X0+1)*256), np.float32)
    for y in range(Y0, Y1+1):
        for x in range(X0, X1+1):
            q = urllib.request.Request(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png', headers={'User-Agent': 'terrain-fetch/1.0'}); b = cv2.imdecode(np.frombuffer(urllib.request.urlopen(q, timeout=30).read(), np.uint8), 1).astype(np.float32)
            A[(y-Y0)*256:(y-Y0+1)*256, (x-X0)*256:(x-X0+1)*256] = b[..., 2]*256+b[..., 1]+b[..., 0]/256-32768
    N = 256; g = np.linspace(-R, R, N); XX, ZZ = np.meshgrid(g, g); lo = lon+XX/(111320*math.cos(math.radians(lat))); la = lat-ZZ/111133
    u = ((lo+180)/360*n-X0)*256; v = ((1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*n-Y0)*256
    h = cv2.remap(A, u.astype(np.float32)-.5, v.astype(np.float32)-.5, cv2.INTER_LINEAR); np.savez(sys.argv[5], h=h, x0=-R, z0=-R, r=2*R/(N-1)); print('quote %.1f..%.1f'%(h.min(), h.max()))
if __name__ == '__main__': main()
