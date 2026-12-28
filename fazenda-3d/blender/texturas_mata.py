"""Texturas da estrada na mata: as 12 camadas comuns e o chão, com folhas secas, sulcos de roda e poças."""
import sys
from texturas import *
import mata
out = sys.argv[1]; lay = [plain(), plank(), stone(), shingle(), metal(), cloth(), tile(), grain(91), hay(), flag(), quilt(), rug()]
Image.fromarray((np.clip(np.concatenate([(a if a.ndim == 3 else L(a)) for a in lay], 0), 0, 1) * 255).astype('uint8')).save(out + '/texturas.webp', quality=86)
n, E = 1536, mata.E; g = (np.arange(n) + .5) / n * 2 * E - E; X, Z = np.meshgrid(g, g); a, b, c_ = fbm(n, 22, 3), fbm(n, 90, 7), fbm(n, 9, 5); P = mata.roads[0]['p']
D = np.full((n, n), 99.); [np.minimum(D, mata.seg(X, Z, *p, *q), out=D) for p, q in zip(P, P[1:])]; meio = D.copy(); D -= mata.roads[0]['w']; livre = D.copy(); [np.minimum(livre, np.hypot(X - x, Z - z) - r, out=livre) for x, z, r in mata.bare]
mix = lambda p, q, t: p * (1 - t[..., None]) + q * t[..., None]; cor = lambda *q: np.array(q, float) * np.ones((n, n, 1))
mato = mix(cor(92, 104, 58), cor(74, 82, 46), np.clip((c_ - .4) * 4, 0, 1)); mato = mix(mato, cor(122, 98, 60), np.clip((a - .5) * 5, 0, 1) * .65) * (.72 + .5 * b)[..., None]
terra = cor(150, 118, 82) * (.74 + .3 * a + .22 * b)[..., None]; k = np.clip(.5 - (livre + (a - .5) * 2.2 + (b - .5) * .8) / .9, 0, 1); img = mix(mato, terra, k)
w = (a - .5) * .5; sulco = np.exp(-((np.abs(meio + w) - 1.5) / .24) ** 2); img *= 1 - .3 * sulco[..., None]; faixa = np.exp(-((meio + w) / .55) ** 2) * np.clip((b - .42) * 5, 0, 1) * (np.hypot(X, Z) > 7); img = mix(img, mato, faixa * .7)
poca = np.clip((sulco - .35) * 3, 0, 1) * np.clip((fbm(n, 16, 33) - .58) * 14, 0, 1); img = mix(img, cor(92, 88, 72), poca * .7)
im = Image.fromarray(np.clip(img, 0, 255).astype('uint8')); d = ImageDraw.Draw(im, 'RGBA'); r = np.random.RandomState(9)
for _ in range(26000): # folhas secas, pedrinhas
    i, j = r.randint(4, n - 4, 2); f = livre[j, i]; s = r.randint(1, 4)
    if f > .1 or r.rand() < .16: t = r.uniform(0, 3.1); u, v = s * math.cos(t), s * math.sin(t); d.line((i - u, j - v, i + u, j + v), fill=[(168, 118, 56, 150), (128, 78, 40, 150), (186, 160, 80, 130), (46, 52, 28, 120)][r.randint(4)], width=2)
    elif r.rand() < .3: d.ellipse((i - s, j - s, i + s, j + s), fill=(186, 164, 132, 110), outline=(70, 54, 38, 110))
e = np.clip((np.maximum(abs(X), abs(Z)) - (E - 6)) / 5, 0, 1); img = mix(np.asarray(im).astype(float), cor(66, 86, 50), e); Image.fromarray(img.astype('uint8')).save(out + '/chao.webp', quality=82)
