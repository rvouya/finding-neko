"""Suara game, dibuat dari rumus tanpa rekaman. python Alat/suara.py"""
import os
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR, KELUAR = 44100, 'Assets/Suara/'
rg = np.random.default_rng(7)
os.makedirs(KELUAR, exist_ok=True)


def pita(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
def rendah(x, a): return sosfilt(butter(2, a, 'low', fs=SR, output='sos'), x)
def waktu(d): return np.arange(int(d * SR)) / SR
def bising(d): return rg.normal(size=int(d * SR))


def simpan(nama, x, puncak):
    x = np.asarray(x) / np.abs(x).max() * puncak
    assert np.isfinite(x).all() and np.sqrt((x ** 2).mean()) > .003, nama
    wavfile.write(f'{KELUAR}{nama}.wav', SR, (x * 32767).astype(np.int16))
    print(f'{nama:10} {len(x) / SR:5.2f} s  rms {20 * np.log10(np.sqrt((x ** 2).mean())):.0f} dB')


def ulang(x, campur=1.5):
    """Sambung ujung ke awal supaya putaran tidak terdengar patah."""
    n = int(campur * SR); u = np.linspace(0, np.pi / 2, n)
    y = x[:-n].copy(); y[:n] = y[:n] * np.sin(u) + x[-n:] * np.cos(u)
    return y


def tutup(x, d=.01):
    """Redam ujung-ujungnya supaya tidak berbunyi 'klik'."""
    n = int(d * SR); x = x.copy(); x[:n // 4] *= np.linspace(0, 1, n // 4); x[-n:] *= np.linspace(1, 0, n)
    return x


# Langkah sepatu karet di beton: ketukan tumit, badan sol yang bergema pendek, lalu gesekan pasir saat ujung kaki turun
def dering(d, f, redam): t = waktu(d); return np.sin(2 * np.pi * f * t + rg.random() * 6) * np.exp(-t * redam)
for i in range(4):
    d = .3; t = waktu(d); g = .92 + .16 * rg.random(); x = np.zeros(len(t))
    def ketuk(mulai, keras, cerah):
        u = t[:len(t) - int(mulai * SR)]; n = rg.normal(size=len(u)); serang = 1 - np.exp(-u * 2500)
        s = pita(n, 300 * g, 1100 * g) * np.exp(-u * 70) * 1.6 + pita(n, 1100, 3200 * cerah) * np.exp(-u * 130) * 1.1
        s += sum(dering(len(u) / SR, f * g, r)[:len(u)] * k for f, r, k in ((170, 60, .5), (410, 85, .35), (730, 110, .2)))
        x[-len(u):] += s * serang * keras
    ketuk(0, 1, 1); ketuk(.07 + .015 * rg.random(), .5, 1.3)
    butir = (rg.random(len(t)) > .985) * rg.normal(size=len(t)); x += pita(butir, 2200, 7500) * np.interp(t, (0, .05, .1, .2, .3), (0, .6, 1, .25, 0)) * 1.3
    simpan(f'langkah{i + 1}', tutup(np.tanh(x / np.abs(x).max() * 2.2), .04), .8)

# Koin: dua nada naik
t = waktu(.55)
nada = lambda f, mulai, redam: sum(np.sin(2 * np.pi * f * m * np.clip(t - mulai, 0, 9)) * a for m, a in ((1, 1), (2.76, .3), (5.4, .12))) * np.exp(-np.clip(t - mulai, 0, 9) * redam) * (t >= mulai)
simpan('koin', tutup(nada(1318.5, 0, 22) * .7 + nada(1975.5, .07, 9), .05), .5)

# Antarmuka: sorot tombol, tekan tombol, kertas petunjuk, beli
t = waktu(.07); simpan('sorot', tutup(np.sin(2 * np.pi * 1250 * t) * np.exp(-t * 70) + .25 * pita(bising(.07), 2500, 7000) * np.exp(-t * 200)), .6)
# Tekan: cap tegas dua lapis (sabetan bising + nada naik), di wilayah 700-5000 Hz supaya terdengar di speaker laptop
t = waktu(.28); u = np.clip(t - .055, 0, 9); simpan('tekan', tutup(np.tanh(1.5 * (pita(bising(.28), 900, 5000) * np.exp(-t * 60) * .8 + np.sin(2 * np.pi * 740 * t) * np.exp(-t * 45) + np.sin(2 * np.pi * 1480 * u) * np.exp(-u * 22) * (t > .055) * .8)), .04), .8)
t = waktu(.45); kresek = np.interp(t, np.linspace(0, .45, 26), rg.random(26) ** 2); simpan('kertas', tutup(pita(bising(.45), 1500, 8000) * kresek * np.sin(np.pi * t / .45), .04), .35)
t = waktu(.9); simpan('beli', tutup(sum(np.sin(2 * np.pi * f * np.clip(t - m, 0, 9)) * np.exp(-np.clip(t - m, 0, 9) * 7) * (t >= m) for f, m in ((1046.5, 0), (1318.5, .09), (1568, .18))) + .5 * pita(bising(.9), 2500, 7000) * np.exp(-t * 50), .08), .45)

# Umpan ditaruh, dan kucing kabur (kaki menggaruk aspal)
t = waktu(.2); simpan('taruh', tutup(np.sin(2 * np.pi * 240 * t) * np.exp(-t * 45) + .6 * np.sin(2 * np.pi * 910 * t) * np.exp(-t * 60) + .3 * pita(bising(.2), 400, 2500) * np.exp(-t * 70)), .5)
x = np.zeros(int(.7 * SR))
for k in range(7):
    s = pita(bising(.09), 900, 5200) * np.exp(-waktu(.09) * 45); m = int((.03 + k * .08 + rg.random() * .015) * SR); x[m:m + len(s)] += s * (1 - k * .1)
simpan('kabur', tutup(x, .05), .45)

# Makan: kunyahan basah pendek, diputar berulang
x = np.zeros(int(1.6 * SR))
for k in range(5):
    s = pita(bising(.12), 500, 3200) * np.exp(-((waktu(.12) - .035) / .025) ** 2); m = int((.05 + k * .31 + rg.random() * .04) * SR); x[m:m + len(s)] += s * (.7 + .3 * rg.random())
simpan('makan', x, .4)

# Menang: melodi pendek pentatonik, buatan sendiri
t = waktu(2.6); x = np.zeros(len(t))
for f, m, g in ((523.25, 0, .8), (659.26, .14, .8), (783.99, .28, .8), (1046.5, .42, 1), (880, .7, .7), (1046.5, .84, 1), (1318.5, .98, .9)):
    u = np.clip(t - m, 0, 9); x += g * (t >= m) * sum(np.sin(2 * np.pi * f * h * u) * a * np.exp(-u * e) for h, a, e in ((1, 1, 3.2), (3, .22, 6), (4, .15, 9)))
simpan('menang', tutup(x, .2), .5)


def meong(d, dasar, puncak, akhir, serak):
    """Pita suara (gelombang gergaji) lewat rongga mulut yang membuka lalu menutup: m-e-o-ng."""
    t = waktu(d); u = t / d
    f = np.interp(u, (0, .22, .5, 1), (dasar, puncak, puncak * .93, akhir)) * (1 + .012 * np.sin(2 * np.pi * 6.5 * t)) + rendah(bising(d), 18) * 40
    fase = 2 * np.pi * np.cumsum(f) / SR; f1 = np.interp(u, (0, .2, .45, .8, 1), (380, 1050, 1250, 800, 420)); f2 = np.interp(u, (0, .2, .45, .8, 1), (1500, 2500, 2050, 1400, 1100))
    y = np.zeros(len(t))
    for h in range(1, 26):
        fh = f * h; y += np.sin(h * fase + h) / h ** .55 * (np.exp(-((fh - f1) / 330) ** 2) + .7 * np.exp(-((fh - f2) / 420) ** 2) + .28 * np.exp(-((fh - 4100) / 800) ** 2) + .05) * (fh < 9000)
    kuat = np.interp(u, (0, .1, .35, .75, 1), (0, .75, 1, .55, 0))
    return tutup((y * (1 + serak * np.sin(fase / 2)) + serak * .5 * pita(bising(d), 1500, 5000)) * kuat, .03)


simpan('meong1', meong(.75, 430, 640, 390, .12), .55)
simpan('meong2', meong(.95, 390, 560, 300, .25), .55)      # jutek: turun panjang dan serak
simpan('meong3', meong(.42, 520, 760, 610, .05), .5)       # pendek, senang

# Suasana jalan: angin, dengung kota jauh, jangkrik sore, burung sesekali
d = 31.5; t = waktu(d); n = bising(d)
x = pita(n, 180, 900) * (.5 + .5 * np.sin(2 * np.pi * t / 15) ** 2) * .5 + rendah(bising(d), 160) * .9
x /= np.abs(x).max(); c = np.sin(2 * np.pi * 4300 * t + 3 * np.sin(2 * np.pi * 41 * t)) * np.clip(np.sin(2 * np.pi * 14 * t), 0, 1) * np.clip(np.sin(2 * np.pi * t / 10) - .1, 0, 1); x += c * .05
for m in (3.1, 3.5, 9.7, 17.2, 17.55, 17.9, 25.4):
    v = waktu(.16); s = np.sin(2 * np.pi * (3100 * v + 2600 * v ** 2 + 18 * np.sin(2 * np.pi * 28 * v) / 28)) * np.sin(np.pi * v / .16) ** 2; i = int(m * SR); x[i:i + len(s)] += s * .07
simpan('suasana', ulang(x), .5)
