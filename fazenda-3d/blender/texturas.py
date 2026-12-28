"""Pinta as texturas leves: tira de 12 camadas (256 px cada) e o chão do mapa (1024 px)."""
import sys, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
rs = np.random.RandomState(3); N = 256
def noise(n, cells, seed, wrap=True):
    r = np.random.RandomState(seed).rand(cells, cells); t = np.linspace(0, cells, n, endpoint=False); i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); j = (i + 1) % cells
    a = r[np.ix_(i, i)] * (1 - f)[None] + r[np.ix_(i, j)] * f[None]; b = r[np.ix_(j, i)] * (1 - f)[None] + r[np.ix_(j, j)] * f[None]; return a * (1 - f)[:, None] + b * f[:, None]
def fbm(n, c, s): return sum(noise(n, c * 2 ** k, s + k) / 2 ** k for k in range(3)) / 1.75
def L(v): return np.repeat(np.clip(v, 0, 1)[..., None], 3, 2)
def strokes(a, k, ln, vert=True, amp=.12, seed=0, w=1):
    r = np.random.RandomState(seed); im = Image.new('L', (N * 3, N * 3), 128); d = ImageDraw.Draw(im)
    for _ in range(k):
        x, y, l, v = r.randint(N), r.randint(N), r.randint(ln // 2, ln), int(128 + r.uniform(-1, 1) * 127 * amp * 4)
        for ox in (0, N, 2 * N):
            for oy in (0, N, 2 * N):
                q = (x + ox, y + oy, x + ox + r.randint(-2, 3), y + oy + l) if vert else (x + ox, y + oy, x + ox + l, y + oy + r.randint(-2, 3)); d.line(q, fill=max(0, min(255, v)), width=w)
    return a + (np.asarray(im.filter(ImageFilter.GaussianBlur(.6)))[N:2 * N, N:2 * N] / 255. - .5) * .5
def grain(s): return strokes(.86 + (noise(N, 4, s) - .5) * .12, 170, 90, True, .13, s)
def plain(): return strokes(.9 + (fbm(N, 4, 1) - .5) * .22, 120, 40, False, .06, 5, 2)
def plank():
    a = grain(11); n = 5; e = [round(i * N / n) for i in range(n + 1)]
    for i in range(n):
        a[:, e[i]:e[i + 1]] *= rs.uniform(.84, 1.06); a[:, e[i]:e[i] + 2] *= .32; a[:, e[i] + 2:e[i] + 4] *= 1.12; y = rs.randint(N); a[y:y + 2, e[i]:e[i + 1]] *= .62
        for k in (6, -9): a[(y + k) % N, (e[i] + e[i + 1]) // 2 - 12:(e[i] + e[i + 1]) // 2 - 9] *= .3
    return a
def stone():
    a = .9 + (fbm(N, 6, 21) - .5) * .35; rows = 5
    for r in range(rows):
        y0, y1 = round(r * N / rows), round((r + 1) * N / rows); xs = sorted((np.array([0, .24, .47, .76]) * N + r * 37 + rs.randint(-9, 9, 4)).astype(int) % N); a[y0:y0 + 3] *= .33; a[y0 + 3:y0 + 6] *= 1.12
        for i, x in enumerate(xs):
            X = xs[(i + 1) % 4]; m = (np.arange(N) >= x) & (np.arange(N) < X) if X > x else (np.arange(N) >= x) | (np.arange(N) < X); a[y0:y1, m] *= rs.uniform(.78, 1.1); a[y0:y1, [(x + k) % N for k in range(3)]] *= .35
    return a
def shingle():
    a = grain(31); rows = 5
    for r in range(rows):
        y0, y1 = round(r * N / rows), round((r + 1) * N / rows); a[y0:y1] *= np.linspace(1.08, .72, y1 - y0)[:, None]; a[y0:y0 + 3] *= .3
        for i in range(6):
            x = int((i + (r % 2) * .5) * N / 6 + rs.randint(-6, 6)) % N; X = x + 43; ix = np.arange(x, X) % N; a[y0:y1, ix] *= rs.uniform(.8, 1.1); a[y0:y1, [x, (x + 1) % N]] *= .35
    return a
def metal():
    a = strokes(.92 + (fbm(N, 3, 41) - .5) * .3, 60, 120, True, .08, 41)
    for i in range(4): x = i * 64; a[:, x:x + 3] *= .4; a[:, x + 3:x + 7] *= 1.18; a[:, x:x + 64] *= rs.uniform(.88, 1.05)
    return a
def cloth():
    y, x = np.mgrid[:N, :N]; return .9 + .05 * np.sin(x * 2 * math.pi / 8) * np.sin(y * 2 * math.pi / 8) + (fbm(N, 4, 51) - .5) * .25
def tile():
    a = .95 + (noise(N, 4, 61) - .5) * .1
    for i in range(4):
        for j in range(4): a[i * 64:i * 64 + 64, j * 64:j * 64 + 64] *= rs.uniform(.92, 1.02) * (.8 if (i + j) % 2 else 1)
        a[i * 64:i * 64 + 2] *= .5; a[:, i * 64:i * 64 + 2] *= .5
    return a
def hay():
    a = np.full((N, N), .72); a = strokes(a, 900, 50, True, .5, 71); return strokes(a, 500, 50, False, .5, 72) + .08
def flag():
    p = rs.rand(26, 2) * N; y, x = np.mgrid[:N, :N]; d = np.stack([np.hypot(np.minimum(abs(x - a), N - abs(x - a)), np.minimum(abs(y - b), N - abs(y - b))) for a, b in p]); o = np.sort(d, 0); k = d.argmin(0); v = rs.uniform(.74, 1.04, 26)[k] + (fbm(N, 6, 81) - .5) * .25; e = o[1] - o[0]; return np.where(e < 3.5, v * .4, np.where(e < 7, v * 1.08, v))
def quilt():
    c = np.array([(176, 96, 70), (206, 172, 112), (108, 124, 92), (92, 110, 128), (222, 206, 172), (146, 82, 88)]) / 255.; a = np.zeros((N, N, 3)); n = 6; s = N / n
    for i in range(n):
        for j in range(n):
            y0, y1, x0, x1 = int(i * s), int((i + 1) * s), int(j * s), int((j + 1) * s); a[y0:y1, x0:x1] = c[rs.randint(6)]; q = int(s * .28); a[y0 + q:y1 - q, x0 + q:x1 - q] = c[rs.randint(6)]; a[y0:y0 + 2, x0:x1] *= .6; a[y0:y1, x0:x0 + 2] *= .6
    return a * L(cloth())
def rug():
    y, x = np.mgrid[:N, :N]; b = np.minimum(np.minimum(x, N - 1 - x), np.minimum(y, N - 1 - y)); a = L(np.full((N, N), .95)); a[(b > 14) & (b < 22)] = (.62, .5, .36); a[(b > 32) & (b < 37)] = (.62, .5, .36)
    d = abs(x - N / 2) + abs(y - N / 2); a[(d % 44 < 7) & (b > 46)] *= .72; a[b < 4] *= .5; return a * L(cloth())
if __name__ == '__main__':
    out = sys.argv[1]; M = json.load(open(out + '/mapa.json'))
    lay = [plain(), plank(), stone(), shingle(), metal(), cloth(), tile(), grain(91), hay(), flag(), quilt(), rug()]
    strip = np.concatenate([(a if a.ndim == 3 else L(a)) for a in lay], 0); Image.fromarray((np.clip(strip, 0, 1) * 255).astype('uint8')).save(out + '/texturas.webp', quality=86)
    # chão: grama, estradas com sulcos, terra em volta das construções
    n = 1024; E = M['extent']; g = (np.arange(n) + .5) / n * 2 * E - E; X, Z = np.meshgrid(g, g); wob = (fbm(n, 24, 5) - .5) * 1.5 + (fbm(n, 90, 6) - .5) * .7
    D = np.full((n, n), 99.); rut = np.full((n, n), 99.)
    for r in M['roads']:
        w = r['w']; dr = np.full((n, n), 99.)
        for (a, b), (c, d) in zip(r['p'], r['p'][1:]): dx, dz = c - a, d - b; t = np.clip(((X - a) * dx + (Z - b) * dz) / (dx * dx + dz * dz), 0, 1); dr = np.minimum(dr, np.hypot(X - a - dx * t, Z - b - dz * t))
        D = np.minimum(D, dr - w); rut = np.minimum(rut, np.abs(dr - .72 + wob * .18)) if r.get('ruts') else rut
    for x, z, r in M['bare']: D = np.minimum(D, np.hypot(X - x, Z - z) - r)
    k = np.clip(.5 - (D + wob * .9) / .7, 0, 1)[..., None]; big = fbm(n, 10, 9)[..., None]
    grass = np.array([84, 92, 58]) * (.72 + .5 * big) + (fbm(n, 60, 12)[..., None] - .5) * 34; grass = grass * (1 - .3 * (noise(n, 14, 14)[..., None] > .72)) + np.array([22, 14, 0]) * (noise(n, 9, 15)[..., None] > .66)
    dirt = np.array([122, 98, 72]) * (.78 + .4 * fbm(n, 40, 20)[..., None]); dirt *= 1 - .3 * np.exp(-(rut / .22) ** 2)[..., None]
    img = grass * (1 - k) + dirt * k; img *= 1 - .28 * np.exp(-((D + wob * .9) / .16) ** 2)[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype('uint8')); d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(9000):
        i, j = rs.randint(4, n - 4, 2)
        if D[j, i] > .3: l = rs.randint(3, 8); d.line((i, j, i + rs.randint(-2, 3), j - l), fill=((20, 26, 12, 90) if rs.rand() < .55 else (150, 150, 92, 70)))
        elif rs.rand() < .22: r = rs.randint(1, 4); d.ellipse((i - r - 1, j - r, i + r + 1, j + r), fill=(150, 134, 112, 90), outline=(30, 22, 16, 130))
    img = np.asarray(im).astype(float); e = np.clip((np.maximum(abs(X), abs(Z)) - (E - 5)) / 4, 0, 1)[..., None]; img = img * (1 - e) + np.array([62, 70, 46]) * e
    Image.fromarray(img.astype('uint8')).save(out + '/chao.webp', quality=84)
