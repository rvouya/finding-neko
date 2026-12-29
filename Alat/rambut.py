"""Cat ulang rambut tengkuk yang ikut berwarna syal. python Alat/rambut.py tekstur_asli.png uv.npz keluar.png"""
import sys
import numpy as np
from PIL import Image, ImageFilter

I = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float); N = I.shape[0]; D = np.load(sys.argv[2])
pos = np.full((N, N, 3), np.nan)
for p, u in zip(D['P'], D['U'] * [N, -N] + [0, N]):   # posisi 3D tiap piksel tekstur
    if p[:, 2].max() < .97: continue
    a, b = np.floor(u.min(0)).astype(int) - 1, np.ceil(u.max(0)).astype(int) + 2; x, y = np.meshgrid(np.arange(max(a[0], 0), min(b[0], N)), np.arange(max(a[1], 0), min(b[1], N)))
    e, f = u[1] - u[0], u[2] - u[0]; det = e[0] * f[1] - e[1] * f[0]
    if abs(det) < 1e-9: continue
    qx, qy = x + .5 - u[0][0], y + .5 - u[0][1]; s = (qx * f[1] - qy * f[0]) / det; t = (e[0] * qy - e[1] * qx) / det; t0 = 1.2 / max(np.abs(det) ** .5, 1)
    m = (s > -t0) & (t > -t0) & (s + t < 1 + t0); pos[y[m], x[m]] = p[0] + s[m][:, None] * (p[1] - p[0]) + t[m][:, None] * (p[2] - p[0])
x, y, z = np.moveaxis(pos, 2, 0); terang = I.max(2); jenuh = (terang - I.min(2)) / np.maximum(terang, 1)
print('kepala y', np.nanpercentile(y[z > 1.05], (0, 25, 50, 75, 100)).round(3), 'x', np.nanmin(x[z > 1.05]).round(3), np.nanmax(x[z > 1.05]).round(3))
batas = np.interp(y, (-.12, -.02, .05, .09, .115), (1.075, 1.045, 1.018, 1.003, .98))   # tepi atas syal: tinggi di depan, rendah di tengkuk
belakang = (y > -.12) & (z > batas); krem = np.maximum(np.clip((terang - 105) / 30, 0, 1) * np.clip((.5 - jenuh) / .1, 0, 1), np.clip((terang - 45) / 25, 0, 1) * np.clip((.36 - jenuh) / .06, 0, 1)); k = np.where(belakang, krem, 0)
k = np.maximum(k, np.asarray(Image.fromarray((k * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.5))) / 255 * belakang)[..., None]
coklat = np.array((114, 84, 64)); gelap = np.clip((z - .93) / .13, .62, 1); alur = 1 + .16 * np.sin(np.arctan2(x, y + .1) * 70 + z * 60); warna = coklat * np.nan_to_num(gelap * alur * (.75 + .25 * terang / 190), nan=1)[..., None]
O = I * (1 - k) + warna * k; Image.fromarray(O.clip(0, 255).astype('uint8')).save(sys.argv[3]); print('piksel dicat', int((k > .5).sum()))
