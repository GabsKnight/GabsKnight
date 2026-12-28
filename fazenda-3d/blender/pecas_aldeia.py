"""Peças da aldeia nórdica: telhados com cabeças de dragão, lareiras, vitrais, paliçada, móveis rústicos e alquimia."""
from figuras import *
from itens import pao, garrafa, alhos, ervas, livro, capacete
TORA, TORA2, VIGA, TELHA, MUSGO, PEDRA, PEDRA2, FERRO, OCRE, VERM, OLIVA, LINHO = 0x6b4a32, 0x7d5a3e, 0x4a3122, 0x4d4036, 0x4a4a34, 0x6f747b, 0x585c63, 0x2e3337, 0x8f7638, 0x7c2b2a, 0x5f6644, 0xcfc4a8
uses, sons = [], []
p2 = lambda *p: [round(float(v), 2) for v in world(p)]
# ---------- fogo ----------
def fogo(x, y, z, w=60, s=.6, halo=2.0, som=True, principal=False):
    """chama animada no navegador; s = tamanho"""
    blob(.3 * s, .1 * s, .3 * s, x, y + .04, z, 0xd2521a, GLOW, 1, rough=.2, j=0); lamp(x, y + .55 * s + .15, z, w, 'b', r=.12); halos.append([*p2(x, y + .3 * s, z), halo, 'b'])
    uses.append(dict(k='_fogo' if principal else '_fogo2', p=p2(x, y + .03, z), ry=0, s=s))
    if som: sons.append(dict(k='fogo', p=p2(x, y, z)))
def vela(x, y, z, h=.16, w=5, halo=.55, c=0xe6dcc0): cyl(.024, .028, h, x, y + h / 2, z, c, 6, ink=False); blob(.018, .04, .018, x, y + h + .035, z, 0xffc75a, GLOW, ry=0, j=0); (lamp(x, y + h + .12, z, w, r=.03) if w else None); halos.append([*p2(x, y + h + .04, z), halo, 'g'])
def velas(x, y, z, n=5, r=.16, w=9):
    for i in range(n): a = i * 2.4; vela(x + r * math.sqrt(i / n) * math.cos(a), y, z + r * math.sqrt(i / n) * math.sin(a), .08 + .05 * (i % 3), 0, .4)
    lamp(x, y + .35, z, w, r=.08)
def tigela_fogo(x, z, h=.95, w=70, s=.6, y=0, halo=2.2):
    with at(x, y, z):
        for a in (.5, 2.6, 4.7): beam((.3 * math.cos(a), 0, .3 * math.sin(a)), (.12 * math.cos(a), h - .1, .12 * math.sin(a)), .045, FERRO, METAL)
        lathe([(.1, h - .14), (.27, h - .04), (.33, h + .08)], 9, FERRO, METAL); cyl(.29, .29, .02, 0, h + .04, 0, 0x1d1512, 9, ink=False); [log(.42, .04, .05 * math.cos(a), h + .08, .05 * math.sin(a), ry=a, rz=.2, c=0x33231a) for a in (0, 1.3, 2.5)]; fogo(0, h + .06, 0, w, s, halo); round_(0, 0, .32)
def lareira(H, topo, w=1.5, lado=0):
    """origem na face de dentro da parede; boca para +z; a chaminé sobe por fora (z < 0)"""
    for s in (-1, 1): box(.3, 1.15, .62, s * (w / 2 - .15), .575, .31, PEDRA, STONE)
    box(w + .16, .22, .72, 0, 1.24, .34, PEDRA2, STONE); box(w - .5, 1.13, .06, 0, .565, .05, 0x14110f, PLAIN, ink=False); box(w + .3, .07, 1.0, 0, .035, .5, PEDRA2, FLAG); box(w * .8, H - 1.35, .5, 0, 1.35 + (H - 1.35) / 2, .25, PEDRA, STONE, taper=.8)
    [log(.6, .06, 0, .15 + .1 * i, .3 + .06 * i, ry=rnd(-.3, .3), c=0x3a271c) for i in range(3)]; fogo(0, .14, .34, 42, .5, 1.7); lamp(0, .8, .95, 26, 'b', r=.15)
    box(w * .95, H + .1, .62, 0, H / 2, -.56, PEDRA, STONE)
    with into('roof'): h = topo - H; box(w * .72, h, .5, 0, H + h / 2, -.56, PEDRA, STONE); box(w * .86, .16, .64, 0, topo, -.56, PEDRA2, STONE); box(w * .42, .1, .28, 0, topo + .08, -.56, 0x0d0c0c, PLAIN, ink=False)
    solid(-w / 2 - .05, -.9, w / 2 + .05, .68); pot(w * .32, 1.35, .42, 0x33383c, .09, .12); uses.append(dict(k='_fumaca', p=p2(0, topo + .1, -.56)))
# ---------- telhado de duas águas ----------
def cabeca(a, b, t=.09, k=1.25):
    """cabeça de dragão na ponta de uma tábua que vai de a até b"""
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.linalg.norm(b - a); n = np.array([1., 0, 0]); v = np.cross(n, u); v = v if v[1] > 0 else -v; m = np.eye(4); m[:3, 0] = u; m[:3, 1] = v; m[:3, 2] = np.cross(u, v); m[:3, 3] = b
    prism([(k * p, k * q) for p, q in ((-.05, -.1), (.2, -.1), (.42, -.02), (.62, -.1), (.68, .02), (.5, .12), (.36, .26), (.18, .2), (-.05, .1))], t, VIGA, GRAIN, m=m)
def telhado(cx, cz, ry, L, W, y, alt, e0='g', e1='g', b=.55, cor=TELHA, dragao=True, parede=TORA2, tirantes=True, camada=SHINGLE):
    """cumeeira ao longo do x local. Pontas: 'g' empena de tábuas | ('v', d) encontra outra água, a cumeeira avança d | 'n' aberta"""
    with into('roof'), at(cx, y, cz, ry):
        th = math.atan2(alt, W / 2); S_ = math.hypot(alt, W / 2); T = S_ + b; n = max(4, round(T / .62)); ov = lambda e, f: .5 if e == 'g' else e[1] * (1 - f) if e != 'n' else 0
        for s in (-1, 1):
            for i in range(n):
                t = (i + .5) * T / n; f = min(1, t / S_); x0, x1 = -L / 2 - ov(e0, f), L / 2 + ov(e1, f); k = max(1, round((x1 - x0) / 2.1)); w = (x1 - x0) / k
                for q in range(k): box(w, .07 + rnd(.02), T / n + .12, x0 + w * (q + .5), alt - t * math.sin(th) + .05, s * t * math.cos(th), MUSGO if R.random() < .2 else cor, camada, rx=s * (th - .06), grain=2, mats={'-y': (PLANK, 0x4a3628)}, j=.07)
        xa, xb = -L / 2 - ov(e0, 0), L / 2 + ov(e1, 0); box(xb - xa, .16, .2, (xa + xb) / 2, alt + .1, 0, VIGA)
        for e, s in ((e0, -1), (e1, 1)):
            if e != 'g': continue
            prism([(-W / 2, 0), (W / 2, 0), (0, alt)], .2, parede, PLANK, s * (L / 2 - .1), 0, 0, ry=PI / 2, rot=True); X = s * (L / 2 + .5); c, d = math.cos(th), math.sin(th)
            for z in (-1, 1):
                p, q = (X, alt - T * d + .04, z * T * c), (X + s * .03 * z, alt + .62 * d + .06, -z * .62 * c); beam(p, q, .24, VIGA, w=.08)
                if dragao: cabeca(p, q)
            box(.16, .16, .5, X - s * .25, alt - .1, 0, VIGA); [cyl(.11, .11, .1, X - s * .28, alt - T * d * .5 - .06, z * T * c * .5, VIGA, 6, GRAIN, rz=PI / 2, ink=False) for z in (-1, 1)]
        if tirantes:
            k = max(1, round(L / 2.7))
            for i in range(k): x = -L / 2 + L * (i + .5) / k; box(.16, .18, W, x, .05, 0, VIGA); box(.13, alt - .2, .13, x, alt / 2, 0, VIGA); [beam((x, .1, z * W * .3), (x, alt * .62, 0), .1, VIGA) for z in (-1, 1)]
# ---------- vitral ----------
VIDRO = [0x4aa3e8, 0x8a5fe0, 0xe85f9a, 0xf0b63c, 0x4fd0b0, 0xe86a4a, 0xbfe6f5, 0x6f7ff0]
def vitral(m, y, w, h, t=.4):
    """no referencial da parede: centro m, base y"""
    nx, ny = 3, max(4, round(h / .38)); G = [[(m - w / 2 + w * i / nx + (rnd(-.07, .07) if 0 < i < nx else 0), y + h * j / ny + (rnd(-.06, .06) if 0 < j < ny else 0)) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            a, b, c, d = G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]
            for q in (((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))):
                cr = hexc(VIDRO[R.randrange(8)]) * rnd(.72, 1.0); face([(*p, .02) for p in q], [(0, 0), (.1, 0), (.1, .1)], cr, GLOW); face([(*p, -.02) for p in q[::-1]], [(0, 0), (.1, 0), (.1, .1)], cr, GLOW)
    for j in range(1, ny): box(w, .025, .06, m, y + h * j / ny, 0, FERRO, PLAIN, ink=False)
    for i in range(1, nx): box(.025, h, .06, m - w / 2 + w * i / nx, y + h / 2, 0, FERRO, PLAIN, ink=False)
    for s in (-1, 1): prism([(m + s * (w / 2 + .02), y + h - w * .62), (m + s * (w / 2 + .02), y + h + .02), (m + s * .02, y + h + .02)], t * .8, PEDRA2, STONE)
    lamp(m, y + h * .5, -t / 2 - .35, 9, r=.2); lamp(m, y + h * .5, t / 2 + .3, 7, r=.2)
def luz_colorida(x, z, w, d, n=15):
    """manchas de cor que o vitral deixa no piso"""
    for i in range(n):
        a, r = rnd(6.3), math.sqrt(rnd()); u, v, s = x + w / 2 * r * math.cos(a), z + d / 2 * r * math.sin(a), rnd(.16, .34); q = [(u + s * math.cos(a + k * PI / 2.5), .006 + i * .0009, v - s * math.sin(a + k * PI / 2.5)) for k in range(5)]; face(q, [(p[0] / 1.2, p[2] / 1.2) for p in q], hexc(VIDRO[i % 8]) * .55 + hexc(0x8a8d95) * .42, TILE)
# ---------- paliçada ----------
def estaca(x, z, h, r, y=-.1, inc=(0, 0)):
    n = 6; c = tint([0x6e4d34, 0x7b583c, 0x5e412c, 0x836246][R.randrange(4)], .08); o = rnd(1); A = lambda q, yy, k: [(x + inc[0] * k + q * math.cos(o + 2 * PI * i / n), yy, z + inc[1] * k + q * math.sin(o + 2 * PI * i / n)) for i in range(n)]; a, b, t = A(r * 1.05, y, 0), A(r * .94, h - .5, 1), (x + inc[0] * 1.1, h, z + inc[1] * 1.1)
    for i in range(n): k = (i + 1) % n; face([a[k], a[i], b[i], b[k]], [(r * i, 0), (r * i + r, 0), (r * i + r, h / 1.1), (r * i, h / 1.1)], c * rnd(.94, 1.05), GRAIN); face([b[k], b[i], t], [(0, 0), (r, 0), (r / 2, .5)], c * 1.22, GRAIN)
    for i in range(0, n, 2): line(a[i], b[i]); line(b[i], t)
# ---------- móveis e objetos ----------
def banco(w, x, z, ry=0, y=0, h=.44, d=.34):
    with at(x, y, z, ry): box(w, .07, d, 0, h, 0, TORA2, GRAIN); [box(.08, h, d * .85, s * (w / 2 - .14), h / 2, 0, VIGA) for s in (-1, 1)]; solid(-w / 2, -d / 2, w / 2, d / 2)
def banqueta(x, z, y=0): cyl(.19, .18, .06, x, y + .44, z, TORA2, 8, GRAIN); [beam((x + .14 * math.cos(a), y, z + .14 * math.sin(a)), (x + .08 * math.cos(a), y + .42, z + .08 * math.sin(a)), .045, VIGA) for a in (.4, 2.5, 4.6)]; round_(x, z, .2)
def pew(w, x, z):
    with at(x, 0, z): box(w, .06, .4, 0, .44, 0, TORA2, GRAIN); box(w, .5, .06, 0, .76, .2, TORA2, GRAIN, rx=.1); box(w + .04, .06, .1, 0, 1.03, .23, VIGA); [box(.08, 1.0, .5, s * w / 2, .5, .03, VIGA) for s in (-1, 1)]; solid(-w / 2 - .04, -.22, w / 2 + .04, .28)
def mesa_r(r, x, z, h=.74): cyl(r, r, .07, x, h, z, TORA2, 11, PLANK); cyl(.09, .13, h, x, h / 2, z, VIGA, 7, GRAIN); [beam((x + r * .6 * math.cos(a), .04, z + r * .6 * math.sin(a)), (x, .3, z), .08, VIGA) for a in (.4, 1.97, 3.54, 5.1)]; round_(x, z, round(r * .92, 2))
def bau(x, z, ry=0, w=.85, c=0x6a4326):
    with at(x, 0, z, ry): box(w, .36, .48, 0, .18, 0, c, PLANK, grain=0); prism([(-.25, 0), (.25, 0), (.2, .13), (.08, .19), (-.08, .19), (-.2, .13)], w + .02, c, PLANK, 0, .37, 0, ry=PI / 2); [box(.06, .39, .51, s * w * .32, .19, 0, FERRO, METAL, ink=False) for s in (-1, 1)]; box(.1, .13, .03, 0, .33, .25, OURO_, METAL, ink=False); solid(-w / 2, -.25, w / 2, .25)
OURO_ = 0xb58a3a
def pele(x, z, r=.8, ry=0, c=0x8a705a, y=0):
    with at(x, y, z, ry): P = [(r * k * math.cos(a), r * k * .72 * math.sin(a)) for a, k in ((0, .85), (.5, 1.15), (.9, .75), (1.57, .8), (2.2, .75), (2.65, 1.15), (3.14, .9), (3.65, 1.15), (4.1, .75), (4.71, .8), (5.3, .75), (5.8, 1.15))]; face([(a, .014, -b) for a, b in P], [(a, b) for a, b in P], tint(c), CLOTH); face([(a * .55, .02, -b * .5) for a, b in P], [(a, b) for a, b in P], tint(c) * .82, CLOTH)
def saco(x, z, y=0, s=1, c=0xa8977a): blob(.27 * s, .3 * s, .24 * s, x, y + .24 * s, z, c, CLOTH, 1, rough=.08); blob(.1 * s, .09 * s, .1 * s, x, y + .55 * s, z, c, CLOTH)
def carne(x, y, z, s=1): c = [0x8f3230, 0xa8423a, 0x7a2a2c][R.randrange(3)]; fio([(x, y, z), (x, y - .2, z)], .008, FERRO, n=3); tubo([(x, y - .16, z, .02, .02), (x, y - .32 * s, z, .07 * s, .06 * s), (x + .02, y - .62 * s, z, .13 * s, .09 * s), (x, y - .85 * s, z, .06 * s, .05 * s)], 6, c, CLOTH, ink=()); blob(.08 * s, .04, .06 * s, x + .02, y - .45 * s, z + .05 * s, 0xd9b5a0, PLAIN)
def escudo(x, y, z, ry=0, r=.36, c=VERM, c2=LINHO, rx=0):
    with at(x, y, z, ry, rx):
        for i in range(8): a, b = i * PI / 4, (i + 1) * PI / 4; prism([(0, 0), (r * math.cos(a), r * math.sin(a)), (r * math.cos(b), r * math.sin(b))], .05, c if i % 2 else c2, PLAIN, ink=False)
        lathe([(.1, 0), (.09, .05), (.03, .09)], 8, 0x7d858a, METAL, 0, 0, .02, rx=PI / 2); argola(0, 0, .0, r, .022, FERRO, n=12, layer=METAL)
def lanca(x, z, y=0, h=2.1, rx=0, rz=0):
    with at(x, y, z, 0, rx, rz): cyl(.018, .02, h - .3, 0, (h - .3) / 2, 0, TORA2, 5, GRAIN, ink=False); lathe([(.02, h - .32), (.05, h - .2), (0, h)], 4, 0x98a2a6, METAL, sz=.35)
def espada(x, y, z, L=.85, rz=0, ry=0, rx=0):
    with at(x, y, z, ry, rx, rz): prism([(-.028, 0), (.028, 0), (.02, -L), (0, -L - .08), (-.02, -L)], .012, 0xa3adb0, METAL); box(.2, .035, .04, 0, .015, 0, OURO_, METAL); cyl(.016, .016, .14, 0, .1, 0, 0x4a2c20, 5, ink=False); blob(.03, .025, .025, 0, .19, 0, OURO_)
def machado_v(x, y, z, ry=0, rz=0):
    with at(x, y, z, ry, 0, rz): cyl(.018, .02, .75, 0, .37, 0, TORA2, 5, GRAIN, ink=False); prism([(0, .6), (0, .72), (.16, .8), (.2, .66), (.15, .5)], .03, 0x98a2a6, METAL)
def escada_mao(x0, y0, z0, x1, y1, z1, w=.45):
    a, b = np.array([x0, y0, z0], float), np.array([x1, y1, z1], float); d = b - a; h = np.array([d[2], 0, -d[0]]); h = h / (np.linalg.norm(h) + 1e-9) * w / 2; [beam(a + s * h, b + s * h, .06, TORA2) for s in (-1, 1)]; n = round(np.linalg.norm(d) / .33); [beam(a + d * i / n - h, a + d * i / n + h, .04, VIGA, ink=False) for i in range(1, n)]
# ---------- alquimia ----------
POCAO = [0x5fe08a, 0xe0559a, 0x8a5fe0, 0xf0a03a, 0x4ab8e8, 0xd84a3a, 0xc8e05a]
def pocao(x, y, z, k=None, s=1, brilho=True):
    c = POCAO[R.randrange(7) if k is None else k]; f = R.randrange(3); L_ = GLOW if brilho else PLAIN; v = 0xa9c4c4
    if f == 0: lathe([(.02 * s, 0), (.07 * s, .03 * s), (.075 * s, .08 * s), (.03 * s, .13 * s)], 8, c, L_, x, y, z, ink=False, j=.03); lathe([(.028 * s, .125 * s), (.022 * s, .2 * s), (.03 * s, .21 * s)], 7, v, PLAIN, x, y, z, ink=False)
    elif f == 1: lathe([(.07 * s, 0), (.03 * s, .13 * s)], 7, c, L_, x, y, z, ink=False, j=.03); lathe([(.03 * s, .13 * s), (.022 * s, .22 * s), (.03 * s, .23 * s)], 7, v, PLAIN, x, y, z, ink=False)
    else: cyl(.04 * s, .04 * s, .13 * s, x, y + .065 * s, z, c, 7, L_, ink=False, j=.03); cyl(.025 * s, .04 * s, .05 * s, x, y + .155 * s, z, v, 7, ink=False)
    cyl(.018 * s, .022 * s, .035 * s, x, y + (.235 if f == 1 else .215 if f == 0 else .195) * s, z, 0x8a6a48, 5, ink=False)
def alambique(x, y, z, ry=0, c=0xb5703a):
    with at(x, y, z, ry): lathe([(.09, .0), (.17, .1), (.16, .22), (.06, .32), (.1, .4), (.05, .48)], 9, c, METAL); fio([(0, .45, 0), (.18, .5, 0), (.34, .32, 0), (.42, .14, 0)], [.035, .03, .02, .015], c, METAL, 6); [beam((.12 * math.cos(a), -.14, .12 * math.sin(a)), (.1 * math.cos(a), .04, .1 * math.sin(a)), .02, FERRO, ink=False) for a in (.3, 2.4, 4.5)]; pocao(.46, -.14, 0, 0, 1.3)
def caldeirao(x, z, r=.42, c=0x4fe07a, halo='v', lenha=True):
    with at(x, 0, z):
        [beam((r * .8 * math.cos(a), 0, r * .8 * math.sin(a)), (r * .7 * math.cos(a), .25, r * .7 * math.sin(a)), .06, FERRO, METAL) for a in (.5, 2.6, 4.7)]; lathe([(r * .55, .16), (r * .95, .32), (r, .52), (r * .82, .72), (r * .95, .78)], 11, 0x24282b, METAL, caps=False); lathe([(r * .9, .775), (r * .8, .7)], 11, 0x1b1e20, METAL, caps=False, ink=False); cyl(r * .83, r * .83, .02, 0, .69, 0, c, 11, GLOW, ink=False, j=0); argola(0, .77, 0, r * .95, .022, FERRO, rx=PI / 2, n=11)
        for i in range(6): a = i * 2.3; blob(.05 + .02 * (i % 3), .04, .05, r * .5 * math.cos(a), .71, r * .5 * math.sin(a), 0xb8ffc8 if halo == 'v' else 0xffd0a0, GLOW, ry=0, j=0)
        halos.append([*p2(0, .95, 0), 2.0, halo]); lamp(0, 1.1, 0, 7, r=.1); round_(0, 0, r)
def caveira(x, y, z, ry=0, s=1):
    with at(x, y, z, ry): blob(.075 * s, .07 * s, .09 * s, 0, .085 * s, 0, 0xd8cfb8, PLAIN, 1, ry=0); box(.085 * s, .05 * s, .07 * s, 0, .025 * s, .045 * s, 0xcfc4a8, PLAIN, ink=False); [blob(.02 * s, .022 * s, .012 * s, q * .03 * s, .08 * s, .082 * s, 0x15110f, ry=0) for q in (-1, 1)]
def livro_aberto(x, y, z, ry=0):
    with at(x, y, z, ry): box(.42, .02, .3, 0, .01, 0, 0x5a2f24, CLOTH); [box(.19, .035, .27, s * .098, .035, 0, 0xe0d4b4, PLAIN, rz=s * .1, ink=False) for s in (-1, 1)]; [box(.13, .004, .012, s * .1, .058, -.09 + k * .045, 0x4a3a30, PLAIN, rz=s * .1, ink=False) for s in (-1, 1) for k in range(5)]
def almofariz(x, y, z): lathe([(.05, 0), (.08, .08), (.07, .08)], 8, 0x8d9196, STONE, x, y, z); beam((x, y + .04, z), (x + .07, y + .18, z + .02), .025, 0xa8abb0, PLAIN, ink=False)
def cogumelos(x, y, z, n=4, c=0xb0452e):
    for i in range(n): a = i * 2.1; u, v, h = x + .09 * math.cos(a), z + .09 * math.sin(a), .07 + .03 * (i % 3); cyl(.012, .017, h, u, y + h / 2, v, 0xdcd2bc, 5, ink=False); lathe([(.045, 0), (.03, .025), (0, .035)], 7, c, PLAIN, u, y + h, v, ink=False)
def ramo_flor(x, y, z, r=.14, n=9, cores=(0xe0709a, 0xe8c04a, 0xd8d0f0, 0xd8583f)):
    for i in range(n): a = i * 2.4; q = r * math.sqrt(i / n); blob(.045, .035, .045, x + q * math.cos(a), y + .05 + .03 * (i % 2), z + q * math.sin(a), cores[i % len(cores)], ry=0); (blob(.05, .02, .05, x + q * 1.2 * math.cos(a + .6), y + .02, z + q * 1.2 * math.sin(a + .6), 0x5a7a40, ry=0) if i % 2 else None)
def fruteira(x, y, z, r=.2, cores=(0xb03a2c, 0xd8a03a, 0x7a9a3a)): lathe([(r * .5, 0), (r, .09)], 9, 0x6f5136, GRAIN, x, y, z); [blob(.055, .052, .055, x + r * .55 * math.cos(i * 2.4) * (i > 0), y + .1 + .04 * (i == 0), z + r * .55 * math.sin(i * 2.4) * (i > 0), cores[i % len(cores)], ry=0) for i in range(6)]
