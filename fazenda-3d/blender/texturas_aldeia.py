"""Chão da aldeia: relva úmida, caminhos de terra com sulcos, calçamento gasto e poças; mais as 12 camadas comuns."""
import sys
from texturas import *
from scipy.spatial import cKDTree
import aldeia as A
out = sys.argv[1]; lay = [plain(), plank(), stone(), shingle(), metal(), cloth(), tile(), grain(91), hay(), flag(), quilt(), rug()]
Image.fromarray((np.clip(np.concatenate([(a if a.ndim == 3 else L(a)) for a in lay], 0), 0, 1) * 255).astype('uint8')).save(out + '/texturas.webp', quality=86)
n, E = 2048, A.E; g = (np.arange(n) + .5) / n * 2 * E - E; X, Z = np.meshgrid(g, g); a, b, c = fbm(n, 26, 3), fbm(n, 110, 7), fbm(n, 11, 5); mix = lambda p, q, t: p * (1 - t[..., None]) + q * t[..., None]; cor = lambda *q: np.array(q, float) * np.ones((n, n, 1))
meio = np.full((n, n), 99.); via = np.full((n, n), 99.); sul = np.full((n, n), 99.)
for r in A.roads:
    d = np.min([A.seg(X, Z, *p, *q) for p, q in zip(r['p'], r['p'][1:])], 0); via = np.minimum(via, d - r['w']); meio = np.minimum(meio, d / r['w']); sul = np.minimum(sul, np.abs(d - r['w'] * .62))
for x, z, r in A.bare: via = np.minimum(via, np.hypot(X - x, Z - z) - r)
fora = A.fora(X, Z)
mato = mix(cor(78, 92, 54), cor(60, 74, 44), np.clip((c - .4) * 4, 0, 1)); mato = mix(mato, cor(104, 92, 60), np.clip((a - .55) * 5, 0, 1) * .55) * (.7 + .55 * b)[..., None]
mato = mix(mato, mato * np.array([.86, .84, .72]), np.clip(fora / 3, 0, 1)); terra = cor(118, 94, 72) * (.72 + .3 * a + .24 * b)[..., None]
w = (a - .5) * 1.9 + (b - .5) * .8; img = mix(mato, terra, np.clip(.5 - (via + w) / .8, 0, 1)); img = mix(img, terra * .92, np.clip(1 - np.abs(fora + .75) / .9, 0, 1) * np.clip((b - .35) * 4, 0, 1) * .7)
img *= 1 - .3 * np.exp(-((sul + (a - .5) * .25) / .16) ** 2)[..., None] * (via < .2)[..., None]
# calçamento: pedras irregulares no meio das ruas da vila
rs_ = np.random.RandomState(8); k = .47; q = np.arange(-26, 26, k); P = np.stack(np.meshgrid(q, q), -1).reshape(-1, 2) + rs_.uniform(-.17, .17, (len(q) ** 2, 2)); d, i = cKDTree(P).query(np.stack([X, Z], -1).reshape(-1, 2), 2, workers=-1); e = (d[:, 1] - d[:, 0]).reshape(n, n); i = i[:, 0].reshape(n, n)
u = np.clip(((P + E) / (2 * E) * n).astype(int), 0, n - 1); praca = np.hypot(P[:, 0] - A.G0[0], P[:, 1] - A.G0[1]); tem = ((meio[u[:, 1], u[:, 0]] + rs_.uniform(-.25, .35, len(P)) < .62) | (praca < 6.6 + rs_.uniform(-.5, .4, len(P)))) & (fora[u[:, 1], u[:, 0]] < -1.2) & (rs_.rand(len(P)) < .9)
v = rs_.uniform(.78, 1.12, len(P)); pedra = cor(112, 114, 118) * (v[i] * (.82 + .32 * b))[..., None]; m = tem[i]; img = np.where((m & (e < .085))[..., None], img * .55, img); img = np.where((m & (e >= .085))[..., None], pedra * np.where(e < .13, 1.16, 1)[..., None], img)
poca = np.clip((fbm(n, 20, 33) - .6) * 14, 0, 1) * np.clip(1 - via / .1, 0, 1) * np.clip((fora + 2) / 2, 0, 1); img = mix(img, cor(56, 56, 54), poca * .75)
im = Image.fromarray(np.clip(img, 0, 255).astype('uint8')); D = ImageDraw.Draw(im, 'RGBA')
for _ in range(30000):
    x, y = rs_.randint(4, n - 4, 2); s = rs_.randint(1, 4)
    if via[y, x] > .1: t = rs_.uniform(0, 3.1); p, q = s * math.cos(t), s * math.sin(t); D.line((x - p, y - q, x + p, y + q), fill=[(122, 128, 74, 120), (110, 84, 46, 130), (38, 46, 28, 130), (150, 140, 84, 90)][rs_.randint(4)], width=1)
    elif rs_.rand() < .25: D.ellipse((x - s, y - s, x + s, y + s), fill=(140, 130, 116, 90), outline=(50, 42, 34, 90))
e = np.clip((np.maximum(abs(X), abs(Z)) - (E - 6)) / 5, 0, 1); Image.fromarray(mix(np.asarray(im).astype(float), cor(60, 74, 50), e).astype('uint8')).save(out + '/chao.webp', quality=80)
