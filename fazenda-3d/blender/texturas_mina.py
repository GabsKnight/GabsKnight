"""Texturas da mineradora: as 12 camadas comuns + rocha, e o chão da cava."""
import sys, json, importlib
import numpy as np
from PIL import Image, ImageDraw
from texturas import *
import mina
def rock():
    p = np.random.RandomState(5).rand(34, 2) * N; r = np.random.RandomState(6); y, x = np.mgrid[:N, :N]; X = x + (noise(N, 6, 3) - .5) * 26; Y = y + (noise(N, 6, 4) - .5) * 26
    d = np.stack([np.hypot(np.minimum(abs(X - a) % N, N - abs(X - a) % N), np.minimum(abs(Y - b) % N, N - abs(Y - b) % N) * 1.5) for a, b in p]); o = np.sort(d, 0); k = d.argmin(0); e = o[1] - o[0]
    v = r.uniform(.78, 1.05, 34)[k] + (fbm(N, 6, 31) - .5) * .4; return np.where(e < 2.2, v * .5, np.where(e < 6, v * 1.1, v))
out = sys.argv[1]; lay = [plain(), plank(), stone(), shingle(), metal(), cloth(), tile(), grain(91), hay(), flag(), quilt(), rug(), rock()]
Image.fromarray((np.clip(np.concatenate([(a if a.ndim == 3 else L(a)) for a in lay], 0), 0, 1) * 255).astype('uint8')).save(out + '/texturas.webp', quality=86)
n, E = 1536, mina.E; g = (np.arange(n) + .5) / n * 2 * E - E; X, Z = np.meshgrid(g, g); re, th = mina.polar(X, Z); h = mina.H(X, Z); u = (re - mina.R0) / mina.PASSO - 2 * th; f = u - np.floor(u); a, b = fbm(n, 14, 3), fbm(n, 60, 7)
mix = lambda p, q, t: p * (1 - t[..., None]) + np.array(q, float) * t[..., None]
c = np.ones((n, n, 3)) * np.array([150, 108, 74.]); c = mix(c, [168, 98, 56], np.clip(h / 14, 0, 1)); c = mix(c, [120, 116, 112], np.clip((fbm(n, 9, 21) - .5) * 4, 0, 1) * np.clip(1 - h / 7, 0, 1) * .7); c = mix(c, [186, 142, 82], np.clip((fbm(n, 11, 25) - .56) * 5, 0, 1) * .6)
c *= (.8 + .28 * a + .18 * b)[..., None]
na = (h > .05) & (h < mina.TOPO - .02) & (f < .7) & (re < 47)
for q in (.2, .29, .44, .53): c *= np.where(na, 1 - .2 * np.exp(-((f - q + (a - .5) * .03) / .014) ** 2), 1)[..., None]
c *= np.where(na & (f > .6), .85, 1)[..., None]
trilha = [[(4, -21), (1, -13), (3, -4), (9, -2)], [(4, -20), (10, -14), (15, -6), (14, 4), (13, 11)], [(9, -2), (4, 9), (-6, 9), (-14, 6)], [(1, -13), (-8, -8), (-14, -5)], [(0, 43), (0, 60)], [(0, 43), (-9, 44), (-20, 42)]]
def seg(p, q): dx, dz = q[0] - p[0], q[1] - p[1]; t = np.clip(((X - p[0]) * dx + (Z - p[1]) * dz) / (dx * dx + dz * dz), 0, 1); return np.hypot(X - p[0] - dx * t, Z - p[1] - dz * t)
for P in trilha: d = np.min([seg(p, q) for p, q in zip(P, P[1:])], 0) + (a - .5) * 1.6; c *= (1 - .24 * np.exp(-((d - 1.35) / .28) ** 2))[..., None]
mato = np.clip((re - 47.5 + (b - .5) * 9 + (a - .5) * 8) / 3, 0, 1); trilho = np.min([seg(p, q) for p, q in zip(trilha[4], trilha[4][1:])], 0); mato *= np.clip((trilho - 2) / 2, 0, 1); c = c * (1 - mato[..., None]) + np.array([96, 98, 52.]) * (.7 + .5 * b)[..., None] * mato[..., None]
im = Image.fromarray(np.clip(c, 0, 255).astype('uint8')); d = ImageDraw.Draw(im, 'RGBA'); r = np.random.RandomState(9)
for _ in range(12000): i, j, s = r.randint(3, n - 3), r.randint(3, n - 3), r.randint(1, 3); d.ellipse((i - s, j - s, i + s, j + s), fill=((60, 40, 28, 90) if r.rand() < .6 else (214, 176, 128, 90)))
im.save(out + '/chao.webp', quality=82)
