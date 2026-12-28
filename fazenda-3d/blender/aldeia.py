"""Aldeia nórdica cercada de paliçada, com capela, cemitério, casas mobiliadas, alquimista e a deusa Gaia no centro.
Planta tirada da imagem de referência: 20 px = 1 m, centro da imagem = origem; portão principal ao sul."""
import base64
from pecas_aldeia import *
from deusa import deusa
import kit
NOME, E, CHAO_LUZ, LUZ = 'aldeia', 48.0, 2048, 3072
SOL = dict(energia=4.2, direcao=(.62, .5, -.95), ceu=.7)
EXTRAS, DENS = ['muro', 'deusa'], {'muro': .42, 'deusa': .5, 'roof': .8}
px = lambda x, y: ((x - 512) / 20, (y - 512) / 20)
F, H, SX, SN = .2, 2.45, 1.05, .7        # piso, pé-direito, meio do portão sul e do norte
dyn, places, repete = [], [], {}
G0 = px(517, 590)                        # centro da praça
roads = [dict(p=[px(*q) if t else q for q in P], w=w, ruts=1) for P, w, t in [
    ([(-14, 62), (-3, 50), (1.05, 40), (1.05, 30), (1.05, 21.6), (.8, 16), (.5, 9)], 1.65, 0), ([(505, -420), (520, -120), (526, 60), (522, 140), (492, 220), (445, 300), (428, 365), (440, 445), (470, 500)], 1.35, 1), ([(-420, 470), (-120, 505), (62, 508), (150, 496), (230, 502), (320, 492), (400, 505), (430, 540)], 1.3, 1),
    ([(518, 170), (560, 218), (640, 252), (700, 292), (716, 350), (690, 420), (650, 480), (605, 520)], 1.15, 1), ([(538, 120), (600, 166), (684, 168)], 1.0, 1), ([(690, 285), (735, 262), (755, 238)], .8, 1), ([(712, 368), (786, 368)], .8, 1), ([(625, 520), (740, 514), (905, 522)], .85, 1), ([(625, 640), (700, 632), (762, 628)], .9, 1), ([(590, 665), (690, 690), (748, 730), (770, 790), (787, 779)], .9, 1), ([(525, 800), (584, 780)], .8, 1),
    ([(410, 640), (355, 652), (310, 654)], .8, 1), ([(440, 680), (330, 742), (250, 762), (246, 786)], .95, 1), ([(440, 690), (405, 750), (395, 810)], .8, 1), ([(217, 446), (217, 498)], 1.0, 1), ([(442, 288), (425, 262), (380, 222), (336, 212)], .7, 1), ([(560, 480), (576, 440), (576, 414)], .9, 1), ([(118, 260), (128, 330), (135, 430), (120, 490)], .5, 1)]]
bare = [(*G0, 6.7), (SX, 24.5, 3.2), (SN, -21.5, 2.6), (-20.6, 0, 2.4)]
# plantas baixas (x0, z0, x1, z1), para nada nascer dentro delas
OCUPA = [(-18.6, -18.6, -10.9, -3.0), (-21, -17.4, -8.7, -12.4), (-16.8, -21, -12.8, -18), (-2.7, -10.7, 8.9, -4.8), (8.6, -20.9, 19.6, -13.7), (13.7, -10.7, 20.4, -5), (11.2, -5.4, 19.6, -.9), (12.4, 2.2, 20.4, 9.3), (3.5, 10.2, 10.7, 18.2), (13.7, 11, 20.4, 15.5), (12.4, 15.1, 19.6, 18.2), (-19.6, 1.4, -10, 9.2), (-19.6, 6, -13.8, 11.8), (-18.4, 13.6, -10, 20.4), (-9.2, 14.8, -4, 21.3)]
def seg(x, z, a, b, c, d): X, Z = c - a, d - b; t = np.clip(((x - a) * X + (z - b) * Z) / (X * X + Z * Z), 0, 1); return np.hypot(x - a - X * t, z - b - Z * t)
def via(x, z): return np.min([seg(x, z, *a, *b) - r['w'] for r in roads for a, b in zip(r['p'], r['p'][1:])] + [np.hypot(x - a, z - b) - r for a, b, r in bare], 0)
def fora(x, z): return np.maximum(np.maximum(np.abs(x), np.abs(z)) - 23.2, (np.abs(x) + np.abs(z)) - 41.6)   # > 0 do lado de fora da paliçada
def height(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); d = np.minimum(via(x, z) - .5, fora(x, z) - 1.6); k = np.clip(d / 10, 0, 1); k = k * k * (3 - 2 * k); r = np.maximum(np.abs(x), np.abs(z)); s = np.clip((E - r) / 7, 0, 1)
    return k * (1.7 + 1.3 * np.sin(x * .15 + 2) * np.cos(z * .12) + .5 * np.sin(x * .36 + z * .3)) * s
livre = lambda x, z, m=0: not any(a - m < x < c + m and b - m < z < d + m for a, b, c, d in OCUPA)

# ---------- construção ----------
nport = [0]
def porta(w, h, a, casa, tipo='folha_casa', abre=1.75):
    """no referencial da parede, dobradiça na origem, folha para +x; abre para dentro (-z)"""
    nport[0] += 1; n = f'pc_{nport[0]}'; dyn.append(dict(n=n, m=tipo, p=p2(0, .01, 0), c=round(a, 3), o=round(a + abre, 3), l=(.55, .34, .1))); c = world((w / 2, 0, 0)); kit.cols.append(['b', round(float(c[0]), 3), round(float(c[2]), 3), w / 2, .06, round(a, 4), n, round(float(c[1]), 2)]); uses.append(dict(k=n, p=p2(w / 2, 1.2, 0), r=2.1, t=['Abrir porta', 'Fechar porta'], casa=casa)); return n
def par(p0, p1, ops=(), h=H, fora_=(PLANK, TORA), dentro=(PLANK, 0x80644a), t=.24, y0=F, trim=VIGA, nome='', rotf=True, tipo='folha_casa'):
    """parede de p0 a p1, lado de fora à direita de quem anda; ops = (tipo, centro no eixo da parede ou None, largura)"""
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]; L_ = math.hypot(dx, dz); a = math.atan2(-dz, dx); O = []; X = []
    for o in ops:
        k, c, w = o[:3]; u = L_ / 2 if c is None else abs(c - (p0[0] if abs(dx) > abs(dz) else p0[1])); y = o[3:5] if len(o) > 4 else (0, 2.02) if k in ('porta', 'vao') else (.95, 1.8); O.append((u - w / 2, u + w / 2, *y, {'porta': 'door', 'vao': 'open', 'vitral': 'open'}.get(k, k))); X.append((k, u, w, *y))
    wall(p0, p1, h, O, fora_, dentro, t, y0, trim, rotf)
    with at(p0[0], y0, p0[1], a):
        for k, u, w, b, c in X:
            if k == 'porta':
                with at(u - w / 2, 0, 0): porta(w, c, a, nome, tipo)
                box(w + .5, F, .6, u, -F / 2, .42, PEDRA, STONE); floor(u - w / 2 - .25, .1, u + w / 2 + .25, .72, -.02, 'varanda pedra')
            if k == 'vitral': vitral(u, b, w, c - b, t)
            if k == 'win' and y0 == F: # venezianas abertas
                for s in (-1, 1): box(w / 2, c - b, .05, u + s * (w * .78 + .04), (b + c) / 2, t / 2 + .05, VERM if nome in ('salao', 'sudeste') else OLIVA if nome in ('oeste', 'alquimista') else 0x5d6b70, PLANK, grain=1); box(w / 2 - .06, .06, .02, u + s * (w * .78 + .04), (b + c) / 2, t / 2 + .085, VIGA, ink=False)
def esteio(*P, h=H, t=.34, c=VIGA, layer=GRAIN, y0=0):
    for x, z in P: box(t, h + F - y0, t, x, y0 + (h + F - y0) / 2, z, c, layer, grain=1)
def laje(x0, z0, x1, z1, layer=PLANK, c=0x7d5c40, surf='madeira', g=2, y=F):
    box(x1 - x0, .06, z1 - z0, (x0 + x1) / 2, y - .03, (z0 + z1) / 2, c, layer, skip=('-y',), grain=g, ink=False, j=.02); floor(x0, z0, x1, z1, y, surf)
    for a, b, q, e in ((x0, z0, x1, z0), (x0, z1, x1, z1), (x0, z0, x0, z1), (x1, z0, x1, z1)): box(abs(q - a) + .34, y + .02, abs(e - b) + .34, (a + q) / 2, y / 2 - .03, (b + e) / 2, PEDRA2, STONE, skip=('+y', '-y'), ink=False)
def lampiao(x, y, z, w=34, halo=1.9): lantern(x, y, z, w, halo)
def junto(x, z, ry, w=30): # lampião num braço de ferro; origem na parede, +z para fora
    with at(x, F, z, ry): beam((0, 2.3, .1), (0, 2.3, .55), .05, FERRO, METAL); beam((0, 2.05, .1), (0, 2.28, .42), .035, FERRO, METAL, ink=False); lampiao(0, 1.75, .5, w)
def lar(x, z, ry, topo, w=1.5):
    with at(x, F, z, ry): lareira(H, topo, w)

def folhas():
    """portas: um modelo para as casas, um para a capela e um para os portões, repetidos no navegador"""
    def base(w, h, c, n, ferro=True, arg=True):
        box(w + (.03 if h > 2.5 and h < 3 else -.03), h - .03, .07, w / 2, h / 2, 0, c, PLANK, grain=1)
        for s in (-1, 1):
            z = s * .05
            for y in n: box(w - .08, .12 if h < 2.5 else .2, .04, w / 2, y, z, VIGA, ink=h > 2.5); box(w * .72, .05, .015, w * .38, y, z * 1.55, FERRO, METAL, ink=False) if ferro else None
            if arg: argola(w * .86, h * .47, s * .085, .06, .011, FERRO, n=9); box(.09, .16, .02, w * .86, h * .5, s * .055, FERRO, METAL, ink=False)
    with into('folha_casa', True): base(1.05, 2.0, 0x7a4f32, (.3, 1.05, 1.72))
    with into('folha_capela', True): base(1.12, 2.75, 0x6a3a28, (.35, 1.35, 2.4)); [fio([(.56 + .33 * math.cos(a), 1.88 + .33 * math.sin(a), s * .07), (.56, 1.88, s * .07), (.56 - .33 * math.cos(a), 1.88 - .33 * math.sin(a), s * .07)], .018, OURO_, n=4) for a in (0, .785, 1.57, 2.356) for s in (-1, 1)]; [argola(.56, 1.88, s * .07, .33, .018, OURO_, n=14) for s in (-1, 1)]
    with into('folha_portao', True):
        base(1.98, 3.3, 0x5d3f28, (.35, 1.3, 2.25, 2.95), arg=False); [box(.268, 3.27 + rnd(-.03, .03), .085, .15 + i * .28, 1.65, 0, [0x7c5636, 0x835c3b, 0x744f31][i % 3], GRAIN, grain=1) for i in range(7)]; [beam((.15, .45, s * .06), (1.85, 1.2, s * .06), .13, VIGA, w=.04) for s in (-1, 1)]; [blob(.03, .03, .025, .15 + .28 * i, y, s * .08, FERRO, METAL, ry=0) for i in range(7) for y in (.35, 1.3, 2.25, 2.95) for s in (-1, 1)]; [box(.5, .1, .09, 1.7, 1.75, s * .08, 0x6b3524) for s in (-1, 1)]
    with into('folha_grade', True):
        for i in range(9): cyl(.014, .014, 1.55, .08 + i * .115, .8, 0, FERRO, 5, METAL, ink=False); lathe([(.03, 1.56), (0, 1.7)], 4, FERRO, METAL, .08 + i * .115)
        for y in (.15, 1.35): box(1.05, .04, .03, .54, y, 0, FERRO, METAL)

# ---------- capela ----------
def capela():
    x0, x1, zs, zt0, zt1, xw0, xw1, zn, zc, Hc, Fc = -18.15, -11.4, -3.6, -12.7, -17.1, -20.7, -9.0, -20.6, -18.4, 3.9, .3; m = (x0 + x1) / 2
    vi = lambda c: ('vitral', c, .85, 1.0, 3.1); K = dict(h=Hc, fora_=(STONE, PEDRA), dentro=(STONE, 0x747980), t=.45, y0=Fc, trim=None, nome='capela', rotf=False, tipo='folha_capela'); W = lambda a, b, *o: par(a, b, o, **K)
    par((x0, zs), (x1, zs), [('open', m, 2.24, 0, 2.8)], **K); W((x1, zs), (x1, zt0), vi(-5.6), vi(-8.4), vi(-11)); W((x1, zt0), (xw1, zt0), vi(-10.2)); W((xw1, zt0), (xw1, zt1), ('porta', -14.9, 1.12, 0, 2.78)); W((xw1, zt1), (x1, zt1), vi(-10.2)); W((x1, zt1), (x1, zc)); W((x1, zc), (m + 1.5, zn), vi(None)); W((m + 1.5, zn), (m - 1.5, zn), vi(None)); W((m - 1.5, zn), (x0, zc), vi(None)); W((x0, zc), (x0, zt1)); W((x0, zt1), (xw0, zt1), vi(-19.4)); W((xw0, zt1), (xw0, zt0), vi(-14.9)); W((xw0, zt0), (x0, zt0), vi(-19.4)); W((x0, zt0), (x0, zs), vi(-11), vi(-8.4), vi(-5.6))
    for s in (-1, 1): # porta dupla
        with at(m + s * 1.12, Fc, zs, 0 if s < 0 else PI): n = porta(1.12, 2.75, 0 if s < 0 else PI, 'capela', 'folha_capela', 1.75 * (1 if s < 0 else -1))
    uses[-1]['also'] = f'pc_{nport[0] - 1}'; uses[-1]['p'] = p2(m, 1.5, zs); uses[-1]['r'] = 2.6; uses.pop(-2)
    for x, z in ((x0, zs), (x1, zs), (x0, zt0), (x1, zt0), (xw0, zt0), (xw1, zt0), (xw0, zt1), (xw1, zt1), (x0, zt1), (x1, zt1), (x0, zc), (x1, zc), (m - 1.5, zn), (m + 1.5, zn), (m - 1.32, zs), (m + 1.32, zs)): box(.72, Hc + Fc + .1, .72, x, (Hc + Fc) / 2, z, PEDRA2, STONE, taper=.9); round_(x, z, .4)
    for z in (-7.0, -9.7): [box(.5, 2.7, .5, x, 1.35, z, PEDRA2, STONE, taper=.6) for x in (x0 - .35, x1 + .35)]
    prism([(m - 1.5 + .0, 3.05), (m + 1.5, 3.05), (m + 1.5, 3.3), (m, 4.0), (m - 1.5, 3.3)], .6, PEDRA2, STONE, 0, 0, zs)
    c, S_ = 0x6d7077, 'pedra'; laje(x0, zt0, x1, zs, TILE, c, S_, y=Fc); laje(xw0, zt1, xw1, zt0, TILE, c, S_, y=Fc); laje(x0, zn, x1, zt1, TILE, c, S_, y=Fc)
    for r, y in ((1.95, .1), (1.6, .2)): lathe([(r, 0), (r, y)], 16, PEDRA, FLAG, m, 0, zs + .1); lathe([(r - .3, 0), (r - .3, y)], 14, PEDRA, FLAG, xw1 + .1, 0, -14.9)
    floor(m - 1.6, zs, m + 1.6, zs + 1.5, .2, 'varanda pedra'); floor(xw1, -16, xw1 + 1.2, -13.8, .2, 'varanda pedra')
    with at(0, Fc, 0):
        # altar elevado, em degraus chanfrados
        for d, y in ((.4, .16), (0, .32)):
            Q = [(x0 + .2, -17.0), (x0 + 1.0, -16.0 + d), (m - 1.4, -14.9 + d), (m + 1.4, -14.9 + d), (x1 - 1.0, -16.0 + d), (x1 - .2, -17.0), (x1 - .2, zc), (m + 1.45, zn + .2), (m - 1.45, zn + .2), (x0 + .2, zc)]; prism([(a, -b) for a, b in Q], y, 0x7a7d85, TILE, 0, y / 2, 0, rx=-PI / 2)
            floor(m - 1.6, zn + .2, m + 1.6, -14.9 + d, y, 'pedra'); floor(x0 + .9, zn + 1, x1 - .9, -16 + d, y, 'pedra')
        with at(m, .32, 0):
            box(2.1, .95, .7, 0, .475, -17.0, 0x7a3a22, PLANK); box(2.2, .07, .8, 0, .98, -17.0, 0xb5502a, GRAIN); box(1.0, .015, .82, 0, 1.02, -17.0, LINHO, CLOTH); solid(-1.1, -17.4, 1.1, -16.6)
            for x in (-.55, 0, .55): fruteira(x, 1.03, -17.0, .15, ((0xe8dcc0, 0xd0c0a0, 0xe0a0a0) if x else (0xe8c04a, 0xb03a2c, 0xe8dcc0)))
            for x in (-.92, .92): vela(x, 1.02, -17.0, .24, 9, .7)
            box(2.4, 1.05, .8, 0, .52, zn + .85, PEDRA2, STONE); box(2.55, .09, .92, 0, 1.08, zn + .85, 0x8a8f96, STONE); solid(-1.25, zn + .3, 1.25, zn + 1.3); ramo_flor(-.75, 1.13, zn + .85, .26, 11); ramo_flor(.75, 1.13, zn + .85, .26, 11)
            # pequena Gaia de galhos no altar
            with at(0, 1.13, zn + .75):
                for i in range(12): a = i * .524; fio([(0, .5, 0), (.08 * math.cos(a), .25, .08 * math.sin(a)), (.2 * math.cos(a), 0, .2 * math.sin(a))], .018, 0x9a7a4c, GRAIN, 4)
                blob(.09, .17, .07, 0, .58, 0, 0x8a6a42, GRAIN, ry=0); blob(.065, .085, .07, 0, .85, 0, 0x9a7a4c, GRAIN, ry=0); [fio([(0, .7, 0), (s * .25, .74, .02), (s * .42, .82, .05)], [.03, .02, .008], 0x8a6a42, GRAIN, 4) for s in (-1, 1)]; [fio([(0, .9, 0), (.12 * math.cos(i * 2.4), 1.12 + .05 * (i % 3), .1 * math.sin(i * 2.4))], [.014, .005], 0x77593a, n=4) for i in range(11)]
            for x in (-2.05, 2.05): # candelabros de chão
                with at(x, 0, -18.3): lathe([(.2, 0), (.05, .08), (.035, 1.25)], 7, OURO_, METAL); [beam((0, 1.2, 0), (.26 * math.cos(a), 1.36, .26 * math.sin(a)), .025, OURO_, METAL, ink=False) for a in (0, 1.257, 2.513, 3.77, 5.03)]; [vela(.26 * math.cos(a), 1.37, .26 * math.sin(a), .13, 0, .5) for a in (0, 1.257, 2.513, 3.77, 5.03)]; lamp(0, 1.85, 0, 34, r=.2); round_(0, 0, .22)
            with at(2.6, 0, -16.9): lathe([(.36, 0), (.2, .12), (.18, .6), (.44, .85), (.46, .95)], 9, PEDRA2, STONE); cyl(.4, .4, .02, 0, .93, 0, 0x4f7f90, 9, ink=False); round_(0, 0, .45) # pia
        for i in range(5): # bancos
            z = -11.4 + i * 1.36; pew(2.15, m - 1.72, z); pew(2.15, m + 1.72, z)
        rug(1.0, 9.4, m, -8.9, 0, 0x7a2f2c)
        for x in (xw0 + 1.3, xw1 - 1.5): # altares laterais
            s = -1 if x < m else 1; box(1.5, .85, .5, x, .42, zt1 + .55, 0x6a4326, PLANK); box(1.6, .06, .58, x, .87, zt1 + .55, 0x8a5a34); ramo_flor(x - .4, .9, zt1 + .55, .16); velas(x + .35, .9, zt1 + .55, 6, .2, 12); solid(x - .8, zt1 + .25, x + .8, zt1 + .85)
        box(1.5, .5, .4, xw0 + 1.3, .25, zt0 - .6, 0x6a4326, PLANK); solid(xw0 + .5, zt0 - .85, xw0 + 2.1, zt0 - .4); banco(1.4, xw1 - 1.4, zt0 - .55)
        with at(x0 + .75, 0, -5.0, PI / 2): box(1.9, .8, .6, 0, .4, 0, 0x5d3a24, PLANK); box(2.0, .06, .7, 0, .83, 0, TORA2); livro_aberto(-.3, .86, 0); vela(.6, .86, -.1, .15, 8); caveira(.25, .86, -.1, .4); solid(-1, -.35, 1, .35)
        banqueta(x0 + 1.6, -5.0)
        for x, z, w, d in ((xw0 + 1.2, -14.6, 1.7, 2.6), (xw1 - 1.6, -15.2, 1.6, 2.0), (x1 - 1.2, -5.6, 1.8, 1.7), (x0 + 1.1, -8.2, 1.2, 1.3), (m, -18.95, 1.0, .5)): 
            with at(0, .32 if z < -18 else 0, 0): luz_colorida(x, z, w, d)
        # lustres de roda
        for z in (-6.6, -11.3):
            fio([(m, 7.5, z), (m, 3.75, z)], .012, FERRO, n=4); argola(m, 3.35, z, .62, .035, FERRO, rx=PI / 2, n=12); [beam((m, 3.75, z), (m + .62 * math.cos(a), 3.37, z + .62 * math.sin(a)), .02, FERRO, ink=False) for a in (0, 1.57, 3.14, 4.71)]; [vela(m + .62 * math.cos(a), 3.38, z + .62 * math.sin(a), .12, 0, .5) for a in [i * PI / 4 for i in range(8)]]; lamp(m, 3.2, z, 70, r=.4)
    # telhados: nave, braços e abside
    y, al, ab = Hc + Fc, 5.0, 3.1; zz = (zs + zc) / 2; telhado(m, zz, -PI / 2, zs - zc, x1 - x0, y, al, 'n', 'g', parede=TORA, tirantes=False); d = ab / al * (x1 - x0) / 2
    with into('roof'):
        for i in range(5): z = zs - 1.6 - i * 2.75; box(x1 - x0, .24, .22, m, y + .05, z, VIGA); [beam((m + s * 3.2, y + .1, z), (m, y + al - .5, z), .2, VIGA) for s in (-1, 1)]; box(3.2, .18, .16, m, y + al * .48, z, VIGA)
        P = [(x1 + .5, zc), (m + 1.72, zn - .5), (m - 1.72, zn - .5), (x0 - .5, zc)]; ap = np.array((m, y + al + .06, zc)); yb = y - .42
        for a, b in zip(P, P[1:]):
            A, B = np.array((a[0], yb, a[1])), np.array((b[0], yb, b[1]))
            for k in range(8):
                f, g = k / 8, (k + 1.15) / 8; q = [ap + (A - ap) * min(g, 1.02), ap + (A - ap) * f, ap + (B - ap) * f, ap + (B - ap) * min(g, 1.02)]; q = [v + np.array((0, .05 * (i in (0, 3)), 0)) for i, v in enumerate(q)]; q = q if k else [q[0], q[1], q[3]]; w = np.linalg.norm(q[0] - q[-1]); u = [(0, 0), (0, .6), (w / 1.6, .6), (w / 1.6, 0)] if k else [(0, 0), (w / 3, .6), (w / 1.6, 0)]
                face(q[::-1], u[::-1], tint(MUSGO if R.random() < .15 else TELHA, .12), SHINGLE); face([v - np.array((0, .06, 0)) for v in q], u, tint(0x4a3628), PLANK)
    telhado((xw0 + x0) / 2, -14.9, 0, x0 - xw0, zt0 - zt1, y, ab, 'g', ('v', d), parede=TORA, tirantes=False); telhado((xw1 + x1) / 2, -14.9, 0, xw1 - x1, zt0 - zt1, y, ab, ('v', d), 'g', parede=TORA, tirantes=False)
    with into('roof'), at(m, y + al - .9, -14.9): # torre do sino, em camadas, como nas igrejas de madeira
        box(2.2, 1.5, 2.2, 0, .45, 0, TORA, PLANK, grain=1)
        def saia(r, yy, h, r2=.0): lathe([(r * 1.414, yy), (r2 * 1.414, yy + h)], 4, TELHA, SHINGLE, ry=PI / 4, caps=False); lathe([(r2 * 1.414 + .001, yy + h - .06), (r * 1.414, yy - .01)], 4, 0x4a3628, PLANK, ry=PI / 4, caps=False, ink=False)
        saia(1.6, 1.0, .9, .75); [box(.16, 1.5, .16, a * .72, 2.4, b * .72, VIGA) for a in (-1, 1) for b in (-1, 1)]; [box(1.5, .1, .1, 0, 2.3, s * .72, VIGA) for s in (-1, 1)]; [box(.1, .1, 1.5, s * .72, 2.3, 0, VIGA) for s in (-1, 1)]
        lathe([(.36, 2.35), (.27, 2.5), (.2, 2.85), (.08, 2.95)], 9, OURO_, METAL); box(1.5, .12, .12, 0, 3.02, 0, VIGA); saia(1.15, 3.05, 2.7); [cabeca((0, 3.6, s * .4), (0, 3.95, s * .95)) for s in (-1, 1)]; cyl(.03, .03, .8, 0, 6.0, 0, FERRO, 5, METAL); argola(0, 6.2, 0, .22, .02, OURO_, n=12); beam((-.22, 6.2, 0), (.22, 6.2, 0), .03, OURO_)
    for s in (-1, 1): tigela_fogo(m + s * 2.35, zs + 1.35, 1.0, 85, .62); junto(xw1 + .22, -14.9 + s * 1.15, PI / 2, 22) if s > 0 else None
def cemiterio():
    P = [px(243, 104), px(470, 104), px(470, 214), px(453, 233)], [px(420, 262), px(405, 278), px(405, 435), px(287, 435)]
    for L_ in P:
        for a, b in zip(L_, L_[1:]):
            d = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(2, round(d / .17)); ry = math.atan2(a[1] - b[1], b[0] - a[0])
            with at(a[0], 0, a[1], ry):
                box(d, .28, .3, d / 2, .14, 0, PEDRA2, STONE); [box(d, .05, .035, d / 2, y, 0, FERRO, METAL, ink=False) for y in (.42, 1.3)]
                for i in range(1, n): X = d * i / n; box(.024, 1.2, .024, X, .85, 0, FERRO, PLAIN, ink=False); lathe([(.035, 1.42), (0, 1.58)], 4, FERRO, PLAIN, X, ink=False)
                solid(0, -.16, d, .16)
        for x, z in L_[1:-1] + [L_[0] if L_ is P[1] else L_[-1]]: box(.5, 1.75, .5, x, .87, z, PEDRA, STONE); lathe([(.42, 0), (0, .35)], 4, PEDRA2, STONE, x, 1.74, z, ry=PI / 4); round_(x, z, .34)
    a, b = px(453, 233), px(420, 262); g = math.atan2(a[1] - b[1], a[0] - b[0]) # portão de grade, duas folhas
    for p, s in ((b, 1), (a, -1)):
        with at(*[p[0], .04, p[1]], (math.atan2(-(a[1] - b[1]), a[0] - b[0])) + (0 if s > 0 else PI)): r = S['M']; an = math.atan2(-r[2, 0], r[0, 0]); porta(1.08, 1.6, an, 'cemiterio', 'folha_grade', 1.8 * s)
    u, v = uses[-1], uses[-2]; u['also'] = v['k']; u['p'] = [round((a[0] + b[0]) / 2, 2), 1, round((a[1] + b[1]) / 2, 2)]; u['t'] = ['Abrir portão', 'Fechar portão']; uses.remove(v)
    def lapide(x, z, ry, tipo, musgo=False):
        with at(x, 0, z, ry, 0, rnd(-.05, .05)):
            c = [0x7c8187, 0x6c7176, 0x868a8c][R.randrange(3)]; h = rnd(.75, 1.0)
            if tipo == 'arco': prism([(-.3, 0), (.3, 0), (.3, h * .7), (.2, h * .92), (0, h), (-.2, h * .92), (-.3, h * .7)], .16, c, STONE); fio([(-.12, h * .6, .09), (0, h * .75, .09), (.12, h * .6, .09), (0, h * .45, .09), (-.12, h * .6, .09)], .012, PEDRA2, n=4); box(.76, .1, .34, 0, .05, 0, PEDRA2, STONE)
            if tipo == 'runa': prism([(-.24, 0), (.27, 0), (.22, h * .8), (.05, h * 1.25), (-.17, h * 1.0)], .2, c, STONE); [beam((-.08, h * .3 + i * .2, .11), (.08, h * .4 + i * .2, .11), .022, 0xa03a2c, PLAIN, ink=False) for i in range(3)]; beam((0, h * .25, .11), (0, h * 1.0, .11), .022, 0xa03a2c, PLAIN, ink=False)
            if tipo in ('laje', 'arco'): box(.72, .14, 1.4, 0, .07, .95, c, STONE); solid(-.36, -.12, .36, 1.6)
            else: blob(.45, .14, .85, 0, .02, .9, 0x5a4a38, PLAIN, 1, ry=0, rough=.08); solid(-.3, -.12, .3, .12)
            if tipo == 'laje': box(.5, .03, 1.1, 0, .15, .95, PEDRA2, STONE)
            if musgo: [blob(.14, .05, .14, rnd(-.3, .3), .16, .4 + rnd(1), MUSGO, CLOTH, rough=.2) for _ in range(6)]
            if R.random() < .45: vela(.22, .14 if tipo != 'runa' else .02, .4, .1, 3, .5)
            elif R.random() < .5: ramo_flor(-.1, .16, .5, .1, 6)
    for x, z, a, t in ((343, 136, 0, 'laje'), (367, 130, 0, 'arco'), (392, 130, 0, 'arco'), (378, 176, -.5, 'laje'), (411, 178, .15, 'runa'), (444, 176, 0, 'arco'), (443, 204, PI / 2, 'laje'), (386, 258, .8, 'laje'), (311, 291, PI / 2, 'arco'), (376, 291, -PI / 2, 'arco'), (311, 316, PI / 2, 'arco'), (376, 316, -PI / 2, 'arco'), (311, 342, PI / 2, 'arco'), (376, 342, -PI / 2, 'laje'), (303, 367, PI / 2, 'runa'), (384, 366, -PI / 2, 'runa'), (384, 390, -PI / 2, 'runa'), (379, 414, -PI / 2, 'arco')): lapide(*px(x, z), a, t, x in (376, 386, 443))
    for x, z, s in ((314, 128, 1.15), (437, 130, 1.6), (322, 402, 1.35)): seca(*px(x, z), s)
def seca(x, z, s):
    from deusa import ramo, cipo, V as V_
    with at(x, 0, z):
        c = 0x4e3f36; cipo([(0, -.1, 0), (.1 * s, .8 * s, .05), (-.05, 1.6 * s, 0)], [.26 * s, .17 * s, .14 * s], c, 6); [cipo([(0, .3, 0), (.35 * s * math.cos(a), .1, .35 * s * math.sin(a)), (.85 * s * math.cos(a), -.08, .85 * s * math.sin(a))], [.12 * s, .09 * s, .03], c, 5) for a in (.3, 1.5, 2.9, 4.0, 5.2)]
        for i in range(6): a = i * 1.047 + rnd(.4); ramo(V_(-.05, 1.35 * s + .06 * i, 0), V_(math.cos(a), .75 + rnd(.5), math.sin(a)), .95 * s, .085 * s, 3, c)
        round_(0, 0, .3 * s)

# ---------- casas ----------
def deposito():
    x0, x1, z0, z1, n = 8.85, 19.3, -20.7, -13.9, 'deposito'; W = lambda a, b, *o: par(a, b, o, nome=n)
    W((x0, z1), (x1, z1), ('porta', 12.1, 1.05), ('win', 16.5, .9)); W((x1, z1), (x1, z0)); W((x1, z0), (x0, z0), ('win', 11, .8)); W((x0, z0), (x0, z1), ('porta', -17.2, 1.05)); par((12.9, z0), (12.9, -17.9), (), nome=n, t=.16, fora_=(PLANK, 0x80644a)); esteio((x0, z1), (x1, z1), (x1, z0), (x0, z0), (12.9, -17.9), (12.9, z0), (15.8, z1)); laje(x0, z0, x1, z1); telhado((x0 + x1) / 2, (z0 + z1) / 2, 0, x1 - x0, z1 - z0, H + F, 3.5); junto(13.1, z1 + .12, 0); junto(x0 - .12, -16.2, -PI / 2, 22)
    with at(0, F, 0):
        for x, z, w, h, r, f in ((9.8, -19.9, 1.0, .75, .05, None), (9.7, -18.8, .8, .6, .2, None), (12.1, -20.0, 1.0, .8, 0, None), (9.7, -14.8, .95, .8, 0, None), (10.8, -14.75, .9, .7, .1, None), (9.8, -15.8, .85, .6, .35, 'hay'), (13.7, -19.9, 1.0, .7, .1, 'hay'), (13.8, -18.7, .9, .6, -.1, None)): crate(w, h, w * .9, x, z, ry=r, fill=f); solid(x - w / 2, z - w / 2, x + w / 2, z + w / 2)
        [saco(11.0 + i * .42, -18.9 + .2 * (i % 2), s=1.05) for i in range(3)]; saco(11.1, -20.0); fruteira(13.7, .45, -19.9, .3); [barrel(x, z, s) for x, z, s in ((14.8, -20.0, 1), (15.7, -20.0, 1), (15.2, -19.1, .8), (13.6, -14.7, 1.05), (14.6, -14.65, 1.05), (15.6, -14.7, .95), (16.45, -14.65, .8))]; barrel(14.1, -14.7, .75, .95, False)
        for z, a, b in ((-20.25, 16.4, 18.9), (-17.5, 15.9, 19.0)): # varais de carne
            beam((a, 2.15, z), (b, 2.15, z), .08, VIGA); [box(.12, 2.15, .12, x, 1.07, z, VIGA) for x in (a, b)]; [carne(a + .3 + i * .44, 2.15, z, rnd(.8, 1.15)) for i in range(int((b - a) / .46))]; [round_(x, z, .12) for x in (a, b)]
        bale(18.2, 0, -14.6, .1); bale(18.4, 0, -15.5, .4); bale(18.2, .46, -15.0, .2); haypile(.8, .5, .7, 17.5, -15.0); solid(17.6, -15.9, 19, -14.2); lampiao(14.3, 1.9, -17.2, 46); fio([(14.3, 2.4, -17.2), (14.3, 3.4, -17.2)], .01, FERRO, n=4); [alhos(12.75, 2.2, -19.8 + i * .5) for i in range(3)]
    crate(.8, .6, .7, 14.3, -13.2, ry=.1, fill='hay'); crate(.8, .6, .7, 15.3, -13.2, ry=-.05); bale(16.6, 0, -13.1); bale(17.9, 0, -13.1, .1); solid(13.8, -13.6, 18.5, -12.7)
    for i, z in enumerate((-18.6, -17.3, -16.0)): crate(.75, .55 + .1 * i, 1.1, 20.0, z, ry=.1 * i - .1)
    solid(19.6, -19.2, 20.4, -15.4); [barrel(*px(*p)) for p in ((666, 196), (678, 212), (664, 216), (676, 121))]
    with at(*[px(640, 118)[0], 0, px(640, 118)[1]], .25): cart(0, 0, 0, 'hay')
    with at(px(600, 104)[0], 0, px(600, 104)[1]): table(1.5, .8, .8, 0, 0, .1); crate(.5, .4, .4, .2, 0, .8); machado_v(-.4, .8, .1, 0, .3)
def salao():
    x0, x1, z0, z1, n = -2.45, 7.9, -10.45, -5.05, 'salao'; W = lambda a, b, *o: par(a, b, o, nome=n)
    W((x0, z1), (x1, z1), ('win', -.6, .9), ('porta', 3.2, 1.05), ('win', 5.8, .9)); W((x1, z1), (x1, z0)); W((x1, z0), (x0, z0), ('win', 4.6, .95), ('win', .85, .95)); W((x0, z0), (x0, z1), ('win', -7.7, 1.0)); esteio((x0, z1), (x1, z1), (x1, z0), (x0, z0), (2.35, z1), (4.05, z1)); laje(x0, z0, x1, z1); telhado((x0 + x1) / 2, (z0 + z1) / 2, 0, x1 - x0, z1 - z0, H + F, 3.6); lar(x1 - .12, -7.7, -PI / 2, 6.3, 1.7); junto(4.35, z1 + .12, 0)
    with at(0, F, 0):
        table(2.9, 1.15, .78, 1.05, -7.8, c=TORA2); [chair(x, z, r, TORA2) for x, z, r in ((.1, -8.85, 0), (1.05, -8.85, 0), (2.0, -8.85, 0), (.1, -6.8, PI), (1.05, -6.8, PI), (2.0, -6.8, PI), (-.95, -7.8, PI / 2), (3.05, -7.8, -PI / 2))]; [round_(x, z, .2) for x, z in ((-.95, -7.8), (3.05, -7.8))]
        face([(.5, .79, -7.4), (1.75, .79, -7.5), (1.65, .79, -8.2), (.6, .79, -8.15)], [(0, 0), (1, 0), (1, .6), (0, .6)], hexc(0xdcd0ac), CLOTH); [beam((.7 + i * .3, .797, -7.6 - .1 * (i % 2)), (.95 + i * .25, .797, -7.95), .014, 0x7a3a2c, PLAIN, ink=False) for i in range(4)]; velas(2.1, .78, -7.75, 5, .13, 16); [cyl(.05, .04, .13, x, .845, z, OURO_, 7, METAL) for x, z in ((.1, -7.5), (.2, -8.2), (1.9, -8.2))]; plate(2.05, .78, -7.4)
        bau(-1.75, -9.75, .6); bau(-1.8, -5.85, 2.4); cabinet(1.5, .9, .5, .2, -5.55, PI, 0x6a4a30, 2, 3); cabinet(.6, .7, .5, 1.45, -5.5, PI, TORA2, 1); bau(3.2, -9.95, 0, 1.3, 0x7d4030); table(.6, 1.7, .5, 5.2, -7.7, c=TORA2); pele(6.0, -7.7, 1.0, 1.5); banco(1.7, 5.1, -5.6, PI); armchair(6.9, -5.95, -2.5, 0x6a3a2c); armchair(5.9, -9.7, .5, 0x6a3a2c); pot(7.1, 0, -9.7, 0x33383c, .2, .3)
        for i, x in enumerate((-1.4, 1.05, 2.7)): escudo(x, 1.75, z0 + .2, 0, .4, (VERM, 0x3d5a68, OCRE)[i])
        machado_v(1.75, 1.45, z0 + .18, 0, .7); machado_v(2.05, 1.45, z0 + .2, PI, .7); [escudo(x1 - .2, 1.85, z, -PI / 2, .36, c) for z, c in ((-9.4, VERM), (-5.9, 0x3d5a68))]
        for x in (0, 3.6): fio([(x, 4.0, -7.75), (x, 2.75, -7.75)], .012, FERRO, n=4); argola(x, 2.4, -7.75, .45, .03, FERRO, rx=PI / 2, n=10); [beam((x, 2.75, -7.75), (x + .45 * math.cos(a), 2.42, -7.75 + .45 * math.sin(a)), .018, FERRO, ink=False) for a in (0, 1.57, 3.14, 4.71)]; [vela(x + .45 * math.cos(a), 2.42, -7.75 + .45 * math.sin(a), .1, 0, .45) for a in [i * PI / 3 for i in range(6)]]; lamp(x, 2.3, -7.75, 42, r=.3)
    with at(*[px(518, 278)[0], 0, px(518, 278)[1]], -.9): cart(0, 0, 0, 'hay')
    with at(*[px(640, 432)[0], 0, px(640, 432)[1]], 1.45): cart(0, 0)
    woodpile(2.6, 5, *px(628, 290), .7); solid(4.5, -11.6, 7.1, -10.7); bau(px(505, 424)[0], z1 + .75, PI, 1.4, 0x8a3f2a); [barrel(x, z1 + .75, .75) for x in (1.2, 1.9)]; barrel(-1.75, z1 + .7, .8); barrel(9.4, -6.2, .95); crate(.6, .45, .5, px(545, 285)[0], px(545, 285)[1], ry=.4)
def casa_ne():
    xa, xb, x0, z0, zm, z1, n = 13.9, 19.35, 11.4, -10.45, -5.2, -1.1, 'nordeste'; W = lambda a, b, *o, **k: par(a, b, o, nome=n, **k); I = dict(t=.16, fora_=(PLANK, 0x80644a))
    W((x0, z1), (xb, z1), ('win', 13.3, .95), ('win', 17.4, .95)); W((xb, z1), (xb, z0)); W((xb, z0), (xa, z0), ('win', 16.1, .95)); W((xa, z0), (xa, zm), ('porta', -7.2, 1.05)); W((xa, zm), (x0, zm)); W((x0, zm), (x0, z1), ('win', -3.2, 1.0)); W((xa, zm), (xb, zm), ('vao', 14.6, .95), ('vao', 16.1, .95), **I); W((15.35, zm), (15.35, z1), **I)
    esteio((x0, z1), (xb, z1), (xb, z0), (xa, z0), (xa, zm), (x0, zm), (xb, zm), (15.35, z1), (15.35, zm)); laje(xa, z0, xb, zm); laje(x0, zm, xb, z1); a = 2.5; telhado((x0 + xb) / 2, (zm + z1) / 2, 0, xb - x0, z1 - zm, H + F, a); telhado((xa + xb) / 2, (z0 + zm) / 2, -PI / 2, zm - z0, xb - xa, H + F, a, 'g', ('v', (z1 - zm) / 2)); lar(xb - .12, -6.7, -PI / 2, 5.6, 1.4); junto(xa - .12, -8.15, -PI / 2)
    with at(0, F, 0):
        for i in range(9): box(1.0, .06, .3, 14.55, .24 + i * .25, -8.35 - i * .22, TORA2, GRAIN); box(1.0, .2, .05, 14.55, .12 + i * .25, -8.22 - i * .22, VIGA, ink=False)
        solid(14.0, -10.4, 15.1, -8.6); bed(.95, 2.0, 18.0, -9.85, -PI / 2, OCRE, two=False); pele(17.4, -8.6, .95, .2, 0x5f6a58); cabinet(.6, .6, .5, 18.85, -8.85, -PI / 2, TORA2, 2); vela(18.85, .66, -8.85, .14, 8); mesa_r(.6, 17.0, -6.9); [banqueta(17.0 + .95 * math.cos(q), -6.9 + .95 * math.sin(q)) for q in (1.2, 2.9, 4.9)]; velas(17.0, .78, -6.9, 3, .1, 14); plate(17.25, .78, -6.7); pao(16.8, .78, -6.65, .4); cabinet(.7, .8, .45, 15.55, -5.55, PI, 0x6a4a30, 2)
        table(1.9, .55, .8, 12.75, -4.75, c=TORA2); banqueta(12.8, -4.05); [jar(12.1 + i * .22, .8, -4.8, (0x8a5a3a, 0x9a8a5a, 0x7a3a2c)[i % 3], rnd(.12, .2), .06) for i in range(4)]; livro_aberto(13.2, .8, -4.7, .1); rug(1.9, 1.5, 13.0, -2.6, 0, 0x8a3a38); table(1.3, .6, .76, 13.2, -1.65, c=TORA2); chair(13.2, -2.2, 0, TORA2); vela(13.5, .76, -1.6, .16, 14); bau(12.0, -1.7, PI, .7); barrel(14.8, -1.75, .7); caveira(12.85, .76, -1.65, 2.9)
        bed(1.0, 2.1, 18.05, -1.75, -PI / 2, 0x8a2f34, two=False); pele(17.2, -3.4, 1.15, .7, 0x5a664c); cabinet(.8, .7, .45, 18.75, -4.85, 0, TORA2, 2); chair(17.4, -4.6, 0, TORA2); bucket(15.8, -2.6, 0, 0x5a6a78); bau(18.95, -3.3, -PI / 2, .8); cabinet(.5, 1.1, .4, 15.7, -1.6, PI / 2, 0x6a4a30, 3); vela(18.75, .74, -4.85, .14, 12)
    woodpile(1.5, 4, 12.75, -5.95, .6); solid(11.9, -6.4, 13.6, -5.5); bau(13.2, -9.2, -PI / 2, 1.5, 0x7a5236)
def alquimista():
    x0, x1, z0, z1, n = 12.6, 19.3, 2.4, 9.1, 'alquimista'; W = lambda a, b, *o: par(a, b, o, nome=n)
    W((x0, z1), (x1, z1), ('win', 14.7, 1.0), ('win', 17.2, 1.0)); W((x1, z1), (x1, z0)); W((x1, z0), (x0, z0), ('win', 17.2, 1.0), ('win', 14.6, 1.0)); W((x0, z0), (x0, z1), ('porta', 5.8, 1.05)); esteio((x0, z1), (x1, z1), (x1, z0), (x0, z0)); laje(x0, z0, x1, z1, FLAG, 0x7f848a, 'pedra'); telhado((x0 + x1) / 2, (z0 + z1) / 2, 0, x1 - x0, z1 - z0, H + F, 4.2, cor=0x44403f); lar(x1 - .12, 5.75, -PI / 2, 6.6, 1.7); junto(x0 - .12, 4.7, -PI / 2, 28)
    with at(0, F, 0):
        def balcao(a, b, z, ry, n): 
            with at(a, 0, z, ry):
                box(b, .07, .58, 0, .88, 0, TORA2, GRAIN); box(b - .1, .05, .5, 0, .3, 0, TORA2, PLANK); [box(.1, .86, .52, s * (b / 2 - .08), .43, 0, VIGA) for s in (-1, 1)]; solid(-b / 2, -.3, b / 2, .3)
                for i in range(n): X = -b / 2 + .2 + (b - .4) * i / max(1, n - 1); pocao(X, .915, rnd(-.12, .16), s=rnd(.95, 1.35)) if i % 4 != 3 else jar(X, .915, 0, 0x9a8a5a, .2, .07); (jar(X, .33, 0, [0x7a5236, 0x5a664c, 0x8a3b2e][i % 3], .22, .08) if i % 2 else None)
        balcao(13.95, 2.1, 2.85, 0, 8); balcao(16.55, 2.0, 2.85, 0, 7); balcao(13.05, 1.4, 4.1, PI / 2, 5); balcao(13.05, 1.7, 7.75, PI / 2, 6); balcao(17.6, 2.1, 8.65, PI, 3)
        for y in (1.95,): # prateleiras altas
            for x, w in ((15.9, 1.1),): box(w, .05, .26, x, y - .25, z0 + .28, TORA2); [pocao(x - w / 2 + .12 + i * .17, y - .22, z0 + .28, s=.9) for i in range(6)]
            box(.26, .05, 1.8, x0 + .28, y, 7.75, TORA2); [pocao(x0 + .28, y + .03, 7.0 + i * .22, s=.95) if i % 3 else livro(x0 + .28, y + .03, 7.0 + i * .22, 0x7a3a2c, PI / 2, .05) for i in range(8)]; box(1.4, .05, .26, 15.95, y - .25, z1 - .28, TORA2); [livro(15.45 + i * .16, y - .22 , z1 - .28, [0x3f5663, 0x7a3a2c, 0x5a664c][i % 3], 0, rnd(.04, .22)) for i in range(4)]; caveira(16.35, y - .22, z1 - .3, PI)
        table(1.0, 2.0, .8, 15.95, 5.7, c=TORA2); [banqueta(x, z) for x, z in ((15.1, 5.2), (15.1, 6.3), (16.85, 5.1), (16.8, 6.4))]; livro_aberto(15.9, .8, 5.65, PI / 2); almofariz(16.2, .8, 6.35); alambique(15.75, .94, 4.95, PI / 2); velas(16.25, .8, 5.05, 5, .12, 20); pocao(15.65, .8, 6.3, 0, 1.4); pocao(15.7, .8, 6.55, 2, 1.2); cogumelos(16.25, .8, 5.85, 5); fruteira(15.8, .8, 6.05, .13, (0xe8dcc0, 0xd8c8a0, 0xc8b890))
        caldeirao(14.95, 8.25, .5); caldeirao(18.6, 2.98, .4, 0xff5a2a, 'b'); caldeirao(18.65, 4.0, .34, 0xffa02a, 'b') # caldeirões verde, vermelho e âmbar
        alambique(17.2, 1.05, 8.65, PI, 0xa86a3a); almofariz(18.2, .915, 8.6); caveira(18.45, .915, 8.7, 2.8); lathe([(.09, 0), (.2, .12)], 9, 0x6f5136, GRAIN, 17.75, .915, 8.6); cabinet(.8, .9, .5, 18.85, 7.6, -PI / 2, 0x6a4a30, 3); livro(18.85, .96, 7.5, 0x4a2f5a, .2, .07); livro(18.85, 1.03, 7.52, 0x7a3a2c, -.2, .05); cogumelos(18.85, .96, 7.85, 4, 0x8a5fe0)
        for i in range(14): a = i / 14 * 2 * PI; b = a + .4; beam((16.15 + .62 * math.cos(a), .006, 7.75 + .62 * math.sin(a)), (16.15 + .62 * math.cos(b), .006, 7.75 + .62 * math.sin(b)), .025, 0xe0e4e0, PLAIN, ink=False) # círculo de giz
        for i in range(5): a, b = i * 2.513, (i + 1) * 2.513; beam((16.15 + .6 * math.cos(a), .006, 7.75 + .6 * math.sin(a)), (16.15 + .6 * math.cos(b), .006, 7.75 + .6 * math.sin(b)), .02, 0xe0e4e0, PLAIN, ink=False)
        [vela(16.15 + .62 * math.cos(i * 1.257), 0, 7.75 + .62 * math.sin(i * 1.257), .09, 0, .45) for i in range(5)]; lamp(16.15, .5, 7.75, 9)
        for i in range(15): ervas(13.4 + i * .38, 2.35 - .06 * (i % 2), 3.6, [0x5e7040, 0x8a7a4a, 0x6a4a6a, 0x4d7638][i % 4], rnd(.28, .42)); 
        beam((13.1, 2.38, 3.6), (19, 2.38, 3.6), .06, VIGA); beam((13.1, 2.38, 7.0), (19, 2.38, 7.0), .06, VIGA); [ervas(13.5 + i * .5, 2.35, 7.0, [0x8a7a4a, 0x5e7040, 0x7a3a4a][i % 3]) for i in range(7)]; alhos(17.4, 2.35, 7.0); alhos(18.1, 2.35, 7.0)
        lampiao(16, 2.15, 5.7, 40); lamp(13.6, 1.5, 3.4, 13); lamp(13.7, 1.5, 7.6, 13)
        for p, r_ in (((13.7, 1.15, 3.1), 1.0), ((16.5, 1.15, 3.0), 1.0), ((13.2, 1.15, 7.7), 1.1)): halos.append([*p2(*p), r_, 'v' if p[0] < 13.5 else 'c'])
    [barrel(20.05, z, .8) for z in (3.1, 3.9)]; crate(.6, .5, .6, 11.9, 3.5, ry=.2); crate(.6, .5, .6, 11.95, 4.25, ry=-.1); crate(.9, .6, .8, 11.6, 8.0, ry=.6); barrel(11.5, 7.0, .6); table(1.4, .5, .8, 16.1, 1.7, c=TORA2); [pocao(15.6 + i * .3, .8, 1.7, s=1.2) for i in range(4)]
    # placa: frasco pendurado
    with at(x0 - .12, F, 7.0, -PI / 2): beam((0, 2.35, 0), (0, 2.35, .85), .07, VIGA); [fio([(0, 2.33, z), (0, 2.1, z)], .008, FERRO, n=3) for z in (.3, .75)]; box(.06, .5, .6, 0, 1.85, .52, 0x4a3122, PLANK); [(prism([(-.13, -.15), (.13, -.15), (.05, .03), (.05, .15), (-.05, .15), (-.05, .03)], .01, 0x5fe08a, GLOW, s * .04, 1.85, .52, ry=PI / 2, ink=False)) for s in (-1, 1)]
def casa_s():
    x0, x1, z0, zm, z1, n = 3.75, 10.45, 11.25, 15.3, 18.0, 'sul'; W = lambda a, b, *o, **k: par(a, b, o, nome=n, **k); I = dict(t=.16, fora_=(PLANK, 0x80644a))
    W((x0, z1), (x1, z1), ('win', 5.4, .95)); W((x1, z1), (x1, z0), ('win', 13.4, 1.0)); W((x1, z0), (x0, z0), ('win', 5.3, .95), ('win', 9.6, .8)); W((x0, z0), (x0, z1), ('porta', 13.35, 1.05), ('win', 16.6, .9)); W((x0, zm), (x1, zm), ('vao', 5.4, .95), ('vao', 8.4, .95), **I); W((7.65, zm), (7.65, z1), **I); esteio((x0, z1), (x1, z1), (x1, z0), (x0, z0), (x0, zm), (x1, zm), (7.65, zm), (7.65, z1)); laje(x0, z0, x1, z1); telhado((x0 + x1) / 2, (z0 + z1) / 2, 0, x1 - x0, z1 - z0, H + F, 4.0); lar(7.75, z0 + .12, 0, 6.4); junto(x0 - .12, 14.35, -PI / 2)
    with at(0, F, 0):
        table(1.5, .9, .76, 5.9, 13.0, .35, TORA2); table(.9, .7, .74, 5.7, 12.1, .5, 0x7a5236); [chair(x, z, r, TORA2) for x, z, r in ((4.9, 13.2, 1.7), (6.9, 13.5, -1.9))]; [round_(x, z, .2) for x, z in ((4.9, 13.2), (6.9, 13.5))]; velas(5.8, .76, 12.95, 4, .1, 16); plate(6.2, .76, 13.1); pao(5.6, .76, 13.2, .5); garrafa(5.7, .74, 12.1, 0x5a664c); cabinet(.8, .8, .45, 4.4, 11.65, 0, 0x6a4a30, 2); cabinet(.45, .95, 1.0, 9.9, 11.95, 0, TORA2, 2); table(.6, 2.2, .85, 10.0, 13.6, c=TORA2); [jar(10.0, .85, 12.75 + i * .27, [0x4f7a78, 0xb5653a, 0x3f5663, 0x9a8a5a][i % 4], rnd(.14, .24), .07) for i in range(7)]; pele(8.6, 13.7, .8, 1.3, 0x7a6a58)
        bed(1.0, 2.0, 4.45, 16.75, 0, 0xb5aa98, two=False); bed(.95, 1.9, 6.95, 16.85, PI, OCRE, two=False); banqueta(5.75, 17.5); vela(5.75, .47, 17.5, .14, 14); box(2.1, .05, .28, 6.6, 1.7, zm + .22, TORA2); [livro(5.9 + i * .2, 1.73, zm + .22, [0x7a3a2c, 0x5a664c, 0x3f5663][i % 3], 0, rnd(.05, .2)) for i in range(7)]
        with at(9.5, 0, 16.9, .6): lathe([(.45, .0), (.52, .3), (.55, .52)], 11, 0x7a5236, PLANK, sz=1.6, caps=False); lathe([(.53, .515), (.47, .1)], 11, 0x5a3c28, PLANK, sz=1.58, caps=False, ink=False); cyl(.5, .5, .02, 0, .4, 0, 0x6f98a4, 11, sz=1.55, ink=False); [lathe([(.535, y), (.55, y + .05)], 11, FERRO, METAL, sz=1.62, sx=1.02, caps=False) for y in (.12, .4)]; solid(-.5, -.85, .5, .85)
        barrel(8.1, 17.4, .65); bucket(8.1, 16.75); bucket(8.1, 16.3, 0, 0x7a5236); lampiao(9.0, 1.9, 16.6, 26)
    barrel(3.05, 12.1, .85); crate(.6, .5, .5, 11.2, 17.2)
def casa_se():
    xa, xb, x0, z0, zm, z1, n = 13.95, 19.35, 12.6, 11.25, 15.3, 18.0, 'sudeste'; W = lambda a, b, *o, **k: par(a, b, o, nome=n, **k); I = dict(t=.16, fora_=(PLANK, 0x80644a))
    W((x0, z1), (xb, z1), ('win', 14.1, .9), ('win', 17.4, .95)); W((xb, z1), (xb, z0)); W((xb, z0), (xa, z0), ('win', 16.7, .95)); W((xa, z0), (xa, zm), ('porta', 13.35, 1.05)); W((xa, zm), (x0, zm)); W((x0, zm), (x0, z1)); W((xa, zm), (xb, zm), ('vao', 14.8, .9), ('vao', 16.4, .95), **I); W((15.45, zm), (15.45, z1), **I); esteio((x0, z1), (xb, z1), (xb, z0), (xa, z0), (xa, zm), (x0, zm), (xb, zm), (15.45, zm), (15.45, z1)); laje(xa, z0, xb, zm); laje(x0, zm, xb, z1)
    telhado((xa + xb) / 2, (z0 + zm) / 2, 0, xb - xa, zm - z0, H + F, 2.7, b=.42); telhado((x0 + xb) / 2, (zm + z1) / 2, 0, xb - x0, z1 - zm, H + F, 1.9, b=.42); lar(xb - .12, 13.6, -PI / 2, 5.6, 1.4); junto(xa - .12, 12.4, -PI / 2)
    with at(0, F, 0):
        cabinet(.8, .7, .45, 14.7, 11.65, 0, TORA2, 2); table(1.0, .6, .76, 16.0, 11.75, c=TORA2); chair(16.0, 12.45, PI, TORA2); round_(16, 12.45, .2); vela(16.2, .76, 11.7, .15, 16); fruteira(15.75, .76, 11.75, .16); bed(.95, 2.0, 18.1, 11.95, -PI / 2, 0x8a2f34, two=False); pele(16.9, 13.4, 1.1, .3, 0x9a7050); [banqueta(x, 14.75) for x in (15.9, 17.2)]
        cabinet(.5, .85, 1.3, 13.1, 16.7, 0, 0x6a4a30, 2); [jar(13.1, .9, 16.25 + i * .24, [0xb5653a, 0x7a9a3a, 0xd8a03a][i % 3], .16, .07) for i in range(4)]; barrel(14.6, 17.3, .7); saco(15.05, 16.5); vela(13.1, .9, 17.2, .14, 14); bed(.95, 2.0, 18.05, 17.3, -PI / 2, OLIVA, two=False); bau(18.8, 15.8, 0, .8); pele(16.7, 16.6, .7, .8, 0x9a7050); bucket(16.0, 17.5); vela(18.8, .57, 15.8, .12, 14)
    [barrel(14.6 + i * .8, 18.75, .7) for i in range(3)]
def casa_o():
    x0, x1, xm, z0, zm, zc, z1, n = -19.35, -10.2, -14.0, 2.4, 6.35, 8.95, 11.55, 'oeste'; W = lambda a, b, *o, **k: par(a, b, o, nome=n, **k); I = dict(t=.16, fora_=(PLANK, 0x80644a))
    W((x0, z1), (xm, z1), ('win', -17.4, 1.0)); W((xm, z1), (xm, zc)); W((xm, zc), (x1, zc), ('win', -12.2, 1.0)); W((x1, zc), (x1, zm), ('porta', -0 + 7.35, 1.05)); W((x1, zm), (x1, z0), ('win', 4.4, 1.0)); W((x1, z0), (x0, z0), ('win', -18.0, .8)); W((x0, z0), (x0, zm), ('win', 4.5, 1.0)); W((x0, zm), (x0, z1), ('win', 8.3, 1.0))
    W((x0, zm), (x1, zm), ('vao', -15.0, .95), ('vao', -12.9, .95), **I); W((-14.15, z0), (-14.15, zm), **I); W((xm, zc), (xm - 1.25, zc - 1.05), **I)
    esteio((x0, z1), (xm, z1), (xm, zc), (x1, zc), (x1, zm), (x1, z0), (x0, z0), (x0, zm), (-14.15, zm), (-14.15, z0)); laje(x0, z0, x1, zm); laje(x0, zm, xm, z1); laje(xm, zm, x1, zc); a = 2.5
    telhado((x0 + x1) / 2, (z0 + zm) / 2, 0, x1 - x0, zm - z0, H + F, a); telhado((x0 + xm) / 2, (zm + z1) / 2, -PI / 2, z1 - zm, xm - x0, H + F, a, ('v', (zm - z0) / 2), 'g'); telhado((xm + x1) / 2, (zm + zc) / 2, 0, x1 - xm, zc - zm, H + F, 1.4, ('v', 1.4 / a * (xm - x0) / 2), 'g', b=.42); lar(-15.9, z0 + .12, 0, 5.7); junto(x1 + .12, 8.3, PI / 2)
    with at(0, F, 0):
        bed(1.6, 2.1, -17.6, 3.65, 0, 0x8a2f34); [cabinet(.45, .55, .42, x, 2.85, 0, TORA2, 1) for x in (-18.85, -16.8)]; vela(-18.85, .6, 2.85, .14, 12); cabinet(1.0, .8, .42, -14.55, 4.4, -PI / 2, 0x6a4a30, 2); barrel(-18.85, 5.8, .65); bau(-16.7, 5.95, PI, .9)
        bed(.95, 1.95, -12.85, 2.95, PI / 2, 0x8a2f34, two=False); bed(.95, 2.0, -10.8, 3.75, 0, 0x7a4a34, two=False); pele(-12.0, 4.5, .85, 1.4, 0x7d8274); saco(-13.55, 4.6); banqueta(-13.55, 5.75); banqueta(-10.8, 5.7); vela(-10.8, .47, 5.7, .15, 14)
        bed(1.7, 2.1, -18.2, 10.3, PI / 2, 0x8a6a4a); pele(-17.6, 8.9, .8, 0, 0x5f7a50); [bucket(x, 6.9, 0, c) for x, c in ((-18.7, 0x5a6a78), (-18.2, 0x7a5236))]; pot(-17.3, 0, 6.95, 0x33383c, .22, .3); lathe([(.25, 0), (.3, .3)], 9, 0x8a4030, PLAIN, -16.2, 0, 6.95); cabinet(.8, .85, .45, -14.45, 9.4, -PI / 2, TORA2, 2); cabinet(.8, .75, .45, -14.45, 10.7, -PI / 2, 0x6a4a30, 3); vela(-14.45, .8, 10.7, .15, 18); banqueta(-15.4, 10.9)
        cabinet(.9, .85, .42, -10.75, 8.5, PI, TORA2, 2); [box(.12, .1, .28, -13.2 + i * .28, .05, 8.6, 0x4a2f22, CLOTH, taper=.7) for i in range(4)]; lampiao(-12.2, 1.85, 7.6, 26); fio([(-12.2, 2.35, 7.6), (-12.2, 3.2, 7.6)], .01, FERRO, n=4)
    with at(*[px(344, 676)[0], 0, px(344, 676)[1]], -.35): cart(0, 0)
    with at(px(288, 706)[0], 0, px(288, 706)[1]): box(2.0, .5, .9, 0, .3, 0, 0x7a5236, PLANK, grain=0); blob(.95, .22, .42, 0, .58, 0, LINHO, CLOTH, 1, ry=0, rough=.06); solid(-1, -.45, 1, .45); [log(1.2, .05, -1.4, .06, .4 + i * .2, .4 + .3 * i) for i in range(3)]
def casa_so():
    x0, x1, xp, z0, z1, n = -18.15, -10.2, -14.2, 13.85, 19.3, 'sudoeste'; W = lambda a, b, *o, **k: par(a, b, o, nome=n, **k)
    W((x0, z1), (x1, z1), ('win', -11.9, 1.0)); W((x1, z1), (x1, z0), ('win', 16.4, 1.0)); W((x1, z0), (x0, z0), ('porta', -13.3, 1.05), ('win', -16.1, 1.0)); W((x0, z0), (x0, z1), ('win', 16.4, 1.0)); W((xp, z0), (xp, 17.2), t=.16, fora_=(PLANK, 0x80644a)); box(.7, H, .7, xp, F + H / 2, 15.7, PEDRA, STONE); esteio((x0, z1), (x1, z1), (x1, z0), (x0, z0), (xp, z0), (xp, 17.2)); laje(x0, z0, x1, z1); telhado((x0 + x1) / 2, (z0 + z1) / 2, 0, x1 - x0, z1 - z0, H + F, 3.5); lar(-14.2, z1 - .12, PI, 6.2); junto(-12.4, z0 - .12, PI)
    with at(0, F, 0):
        bed(1.6, 2.1, -16.4, 18.05, PI, 0x8a2f34); pele(-16.4, 16.4, .9, 0, 0x9a7050); banqueta(-17.55, 18.6); vela(-17.55, .47, 18.6, .14, 12); cabinet(1.0, 1.7, .5, -17.6, 14.9, PI / 2, 0x6a4a30, 1, 2); barrel(-14.9, 14.5, .7); mesa_r(.85, -12.0, 16.1); [chair(-12.0 + 1.25 * math.sin(q), 16.1 + 1.25 * math.cos(q), q + PI, TORA2) for q in (.5, 2.0, 3.7, 5.2)]; velas(-11.8, .78, 16.0, 4, .1, 18); plate(-12.3, .78, 15.9); plate(-12.0, .78, 16.55, 0x8a3b2e); cabinet(.45, .9, 1.0, -10.7, 14.6, 0, TORA2, 2); cabinet(.45, .7, .9, -10.7, 18.3, 0, 0x6a4a30, 2); banco(1.4, -12.0, 18.9)
def quartel():
    x0, x1, z0, z1, n = -8.9, -4.3, 15.0, 21.0, 'quartel'; K = dict(fora_=(STONE, PEDRA), dentro=(STONE, 0x747980), t=.36, nome=n, rotf=False); W = lambda a, b, *o: par(a, b, o, **K)
    W((x0, z1), (x1, z1)); W((x1, z1), (x1, z0), ('win', 16.6, .7), ('win', 18.8, .7)); W((x1, z0), (x0, z0), ('porta', -7.35, 1.05)); W((x0, z0), (x0, z1), ('win', 17.8, .8)); [box(.55, H + F + .05, .55, x, (H + F) / 2, z, PEDRA2, STONE) for x in (x0, x1) for z in (z0, z1)]; laje(x0, z0, x1, z1); telhado((x0 + x1) / 2, (z0 + z1) / 2, -PI / 2, z1 - z0, x1 - x0, H + F, 2.9); junto(-5.3, z0 - .18, PI)
    with at(0, F, 0):
        for i in range(3): bed(.9, 1.95, -5.5, 15.95 + i * 1.3, -PI / 2, OLIVA, two=False)
        for y in (.45, 1.15): box(.06, .08, 4.8, x0 + .36, y, 18.3, VIGA)
        [box(.1, 1.3, .1, x0 + .36, .65, z, VIGA) for z in (15.9, 18.3, 20.7)]; solid(x0, 15.8, x0 + .55, 20.8)
        for i in range(9): z = 16.0 + i * .52; (lanca(x0 + .47, z, rz=.06) if i % 3 == 0 else espada(x0 + .46, 1.22, z, .85, ry=PI / 2) if i % 3 == 1 else machado_v(x0 + .46, .75, z, -PI / 2))
        [escudo(-7.9 + i * .85, .42, z1 - .36, 0 + PI, .38, c, rx=.2) for i, c in enumerate((VERM, 0x3d5a68, OCRE))]; [lanca(-5.5 + i * .16, z1 - .4, rx=-.12) for i in range(5)]; table(.8, .6, .74, -4.95, 19.95, c=TORA2); banqueta(-5.7, 19.9); vela(-4.9, .74, 20.0, .15, 16); capacete(-5.15, .74, 19.85, 0x7d858a); rug(1.1, 3.0, -6.9, 18.0, 0, 0x6a3a2c); lampiao(-6.6, 1.9, 18.0, 44); fio([(-6.6, 2.4, 18), (-6.6, 3.6, 18)], .01, FERRO, n=4)
    [barrel(-4.9 + i * .85, 14.3, .85) for i in range(2)]; crate(.6, .5, .5, -9.6, 19.2, ry=.4); barrel(-9.7, 18.3, .7)

# ---------- paliçada, portões, guaritas ----------
AN = [(SX - 2.15, 21.65), (-19.3, 21.65), (-22.3, 18.6), (-22.3, 2.15), None, (-22.3, -2.15), (-22.3, -19.4), (-19.3, -22.6), (SN - 2.15, -22.6), None, (SN + 2.15, -22.6), (19.4, -22.6), (22.5, -19.4), (22.5, 18.6), (19.4, 21.65), (SX + 2.15, 21.65)]
AL = 2.72
def murada():
    for a, b in zip(AN, AN[1:]):
        if a is None or b is None: continue
        L_ = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / L_, (b[1] - a[1]) / L_); n = round(L_ / .31); nx, nz = -u[1], u[0]; mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if nx * mx + nz * mz > 0: nx, nz = -nx, -nz        # n aponta para dentro
        kit.cols.append(['s', round(a[0], 2), round(a[1], 2), round(b[0], 2), round(b[1], 2)])
        for i in range(n + 1): j = rnd(-.03, .03); estaca(a[0] + u[0] * L_ * i / n + nx * j, a[1] + u[1] * L_ * i / n + nz * j, rnd(3.75, 4.35), rnd(.145, .17), inc=(rnd(-.05, .05), rnd(-.05, .05)))
        for y in (.9, 2.4): beam((a[0] + nx * .22, y, a[1] + nz * .22), (b[0] + nx * .22, y, b[1] + nz * .22), .14, VIGA)
        for i in range(int(L_ / 5.2)): t = (i + .5 + rnd(-.2, .2)) * 5.2; p = (a[0] + u[0] * t, a[1] + u[1] * t); beam((p[0] - nx * 1.3, -.1, p[1] - nz * 1.3), (p[0] - nx * .15, 2.3, p[1] - nz * .15), .15, TORA) # escoras do lado de fora
        # passarela
        with at(mx + nx * .85, 0, mz + nz * .85, math.atan2(-u[1], u[0])):
            k = round(L_ / 2.6); box(L_ + .2, .08, 1.25, 0, AL - .04, 0, 0x7a5c42, PLANK, grain=2, j=.02); floor(-L_ / 2 - .15, -.62, L_ / 2 + .15, .62, AL, 'varanda madeira')
            s = 1 if world((0, 0, 1))[0] * nx + world((0, 0, 1))[2] * nz > world((0, 0, 0))[0] * nx + world((0, 0, 0))[2] * nz else -1
            for i in range(k + 1): x = -L_ / 2 + L_ * i / k; box(.16, AL, .16, x, AL / 2, s * .5, VIGA); round_(x, s * .5, .12); beam((x, AL - .6, s * .5), (x + (.55 if i < k else -.55), AL - .1, s * .5), .09, VIGA, ink=False)
            box(L_, .14, .12, 0, AL - .14, s * .5, VIGA)
    # escadas para a passarela, onde a planta mostra
    for x, z, ry in ((px(293, 85)[0], -20.95, 0), (20.85, px(935, 255)[1], -PI / 2), (20.85, px(935, 710)[1], -PI / 2), (px(758, 915)[0], 20.0, PI), (-20.65, px(90, 740)[1], PI / 2)): escada(x, z, ry)
    for x, z in ((-21.0, 20.2), (-21.0, -21.1), (21.1, -21.1), (21.1, 20.2)): canto(x, z)
def escada(x, z, ry):
    """sobe para +x local, encostada na passarela (que fica em -z local)"""
    n = 9; W = .95
    with at(x, 0, z, ry):
        for i in range(n): X = (i - n / 2 + .5) * .34; Y = AL * (i + 1) / (n + 0); box(.38, .06, W, X, Y - .03, .48, TORA2, GRAIN, grain=2); floor(X - .17, 0, X + .17, W, Y - (.0 if i < n - 1 else 0), 'varanda madeira')
        for s in (.04, W - .02): beam((-n * .17 - .25, 0, s), (n * .17 - .05, AL - .12, s), .1, VIGA, w=.2)
        [box(.12, AL * f, .12, X, AL * f / 2, W - .02, VIGA) for X, f in ((.4, .62), (n * .17 - .1, .97))]; M = S['M']; c = world((.75, 0, .5)); kit.cols.append(['b', round(float(c[0]), 2), round(float(c[2]), 2), .7, .42, round(ry, 4), None, -1.6])
def balaustre(L_, x, y, z, ry):
    with at(x, y, z, ry): box(L_, .09, .1, 0, 1.0, 0, VIGA); box(L_, .07, .07, 0, .18, 0, VIGA); [box(.17, .95 + rnd(-.08, .1), .045, -L_ / 2 + L_ * (i + .5) / round(L_ / .23), .55, 0, TORA, GRAIN, rz=rnd(-.03, .03), ink=i % 2 == 0) for i in range(round(L_ / .23))]
def telha4(r, y, h, n=4):
    with into('roof'): lathe([(r * 1.414, y), (r * .75 * 1.414, y + h * .3)], 4, TELHA, SHINGLE, ry=PI / 4, caps=False); lathe([(r * .8 * 1.414, y + h * .3 - .06), (r * .4 * 1.414, y + h * .66)], 4, TELHA, SHINGLE, ry=PI / 4, caps=False); lathe([(r * .45 * 1.414, y + h * .66 - .06), (0, y + h)], 4, TELHA, SHINGLE, ry=PI / 4, caps=False); lathe([(0, y + h - .1), (r * 1.4, y - .02)], 4, 0x4a3628, PLANK, ry=PI / 4, caps=False, ink=False)
def guarita(x, z, r=1.45, h=4.75, dentro=-1):
    """torre de vigia do portão: quatro pernas, travas em X, guarda-corpo e telhado"""
    with at(x, 0, z):
        for a in (-1, 1):
            for b in (-1, 1): cyl(.14, .18, h + 2.35, a * r, (h + 2.35) / 2 - .05, b * r, TORA, 7, GRAIN); round_(a * r, b * r, .22)
        for a in range(4):
            with at(0, 0, 0, a * PI / 2):
                for y0, y1 in ((.5, 2.4), (2.6, h - .15)): beam((-r, y0, r), (r, y1, r), .13, TORA2); beam((r, y0, r), (-r, y1, r), .13, TORA2)
                box(2 * r + .7, .2, .2, 0, h - .1, r, VIGA); balaustre(2 * r - .2, 0, h, r + .02, 0) if a != (2 if dentro < 0 else 0) else balaustre(r - .2, -r / 2, h, r + .02, 0); box(2 * r + .3, .16, .16, 0, h + 2.25, r, VIGA); [beam((s * r, h + 1.7, r), (s * (r - .5), h + 2.2, r), .1, VIGA) for s in (-1, 1)]
        box(2 * r + .55, .09, 2 * r + .55, 0, h, 0, 0x7a5c42, PLANK, j=.02); floor(-r - .2, -r - .2, r + .2, r + .2, h + .04, 'varanda madeira'); telha4(r + .75, h + 2.3, 1.5); escada_mao(.35, 0, dentro * (r + .95), .35, h + .9, dentro * (r + .1)); fio([(0, h + 2.3, 0), (0, h + 1.75, 0)], .01, FERRO, n=4); lampiao(0, h + 1.3, 0, 45, 2.2)
        [beam((-r + .3 + i * .16, h + .05, -dentro * (r - .15)), (-r + .3 + i * .16, h + 1.9, -dentro * (r - .02)), .035, TORA2, ink=False) for i in range(4)]
def canto(x, z):
    a = PI / 4 if x * z > 0 else -PI / 4
    with at(x, 0, z, a):
        r = 1.65; box(2 * r + .3, .1, 2 * r + .3, 0, AL - .03, 0, 0x7a5c42, PLANK, j=.02); floor(-r - .1, -r - .1, r + .1, r + .1, AL + .02, 'varanda madeira')
        for p in (-1, 1):
            for q in (-1, 1): cyl(.13, .17, AL + 2.3, p * r, (AL + 2.3) / 2, q * r, TORA, 7, GRAIN); round_(p * r, q * r, .2)
        s = 1 if abs(world((0, 0, 1))[2]) + abs(world((0, 0, 1))[0]) > abs(x) + abs(z) else -1; [box(2 * r + .3, .16, .16, 0, AL + 2.2, k * r, VIGA) for k in (-1, 1)]; [box(.16, .16, 2 * r + .3, k * r, AL + 2.2, 0, VIGA) for k in (-1, 1)]; [beam((k * r, .3, -s * r), (-k * r, AL - .2, -s * r), .12, TORA2) for k in (-1, 1)]; telha4(r + .7, AL + 2.25, 1.6); fio([(0, AL + 2.3, 0), (0, AL + 1.9, 0)], .01, FERRO, n=4); lampiao(0, AL + 1.4, 0, 40, 2.0)
def portao(cx, cz, ry, nome, grande=False):
    """origem no meio da passagem; +z local = lado de fora"""
    with at(cx, 0, cz, ry):
        hp = 4.7 if grande else 4.1
        for s in (-1, 1):
            cyl(.2, .25, hp, s * 2.15, hp / 2 - .1, 0, TORA, 8, GRAIN); lathe([(.2, 0), (0, .3)], 8, TORA2, GRAIN, s * 2.15, hp - .1); round_(s * 2.15, 0, .26); [cyl(.26, .26, .07, s * 2.15, y, 0, 0xb09468, 8, CLOTH, ink=False) for y in (1.0, 1.09, 1.18)]
            beam((s * 1.98, hp - 1.2, 0), (s * 1.35, hp - .62, 0), .15, VIGA)
            for f in (1, -1): beam((s * 2.15, 2.75, 0), (s * 2.15, 2.75, f * .55), .06, FERRO, METAL); lampiao(s * 2.15, 2.15, f * .55, 130 if f > 0 and grande else 45, 2.6 if grande else 2.0); fio([(s * 2.15, 2.75, f * .55), (s * 2.15, 2.62, f * .55)], .012, FERRO, n=4)
        for y, L_, r in ((hp - .55, 5.4, .16), (hp - .95, 5.2, .14)): lathe([(r, -L_ / 2), (r * 1.05, L_ / 2)], 8, TORA2, GRAIN, 0, y, 0, rz=PI / 2)
        for i in range(9): X = -1.9 + i * .47; argola(X, hp - .55 - .12 * math.sin(i / 8 * PI), .2, .06, .012, FERRO, ry=(i % 2) * PI / 2, n=7) if grande else None
        if grande: # caveiras de animal, estandartes
            for s in (-1, 1):
                fio([(s * 2.2, 3.3, .2), (s * 2.7, 2.75, .28), (s * 3.3, 2.65, .3), (s * 3.9, 3.0, .28)], .03, FERRO, METAL, 5)
            with at(0, hp - .3, .15): blob(.13, .12, .17, 0, .1, 0, 0xd8cfb8, PLAIN, 1, ry=0); prism([(-.09, 0), (.09, 0), (.05, -.3), (-.05, -.3)], .13, 0xcfc4a8, PLAIN, 0, .08, .08); [fio([(s * .1, .16, 0), (s * .32, .26, .02), (s * .5, .5, .06), (s * .46, .72, .1)], [.04, .035, .025, .008], 0xb8ab8a, n=6) for s in (-1, 1)]; [blob(.03, .035, .02, s * .055, .07, .155, 0x120e0c, ry=0) for s in (-1, 1)]
        for s in (-1, 1):
            with at(s * 2.0, .05, 0, 0 if s < 0 else PI): M = S['M']; an = math.atan2(-M[2, 0], M[0, 0]); porta(1.99, 3.3, an, nome, 'folha_portao', 1.72 * (1 if s < 0 else -1))
        u, v = uses[-1], uses[-2]; u['also'] = v['k']; u['p'] = p2(0, 1.4, 0); u['r'] = 3.4; u['t'] = ['Abrir portão', 'Fechar portão']; uses.remove(v)
def fora_do_muro():
    for x, z, ry in ((px(453, 995)[0], px(453, 995)[1], .2), (px(613, 995)[0], px(613, 995)[1], -.25), (6.6, 24.6, .1), (-5.0, 24.7, -.1)): # cavalos de frisa
        with at(x, 0, z, ry): log(1.9, .07, 0, .55, 0); [beam((X, 0, -s * .5), (X, 1.15, s * .5), .06, TORA2) for X in (-.7, -.35, 0, .35, .7) for s in (-1, 1)]; solid(-.95, -.3, .95, .3)
    for s in (-1, 1): # tochas do caminho
        x, z = SX + s * 2.7, 27.6; beam((x, -.1, z), (x + s * .05, 1.75, z), .1, TORA); lathe([(.07, 1.7), (.14, 1.95)], 7, FERRO, METAL, x + s * .05, 0, z); fogo(x + s * .05, 1.92, z, 120, .42, 2.2); round_(x, z, .15)
def praca():
    with at(G0[0], 0, G0[1]):
        for r, y0, y1 in ((5.0, 0, .2), (4.55, .2, .4), (4.1, .4, .6)):
            lathe([(r, y0), (r, y1)], 26, PEDRA, STONE, caps=False); cyl(r, r, .02, 0, y1 - .01, 0, 0x7d8188, 26, FLAG)
            for i in range(4):
                with at(0, 0, 0, i * PI / 4 + .2): floor(-r * .924, -r * .383, r * .924, r * .383, y1, 'varanda pedra')
        [lathe([(r + .04, .604), (r - .04, .606)], 26, 0x4f5358, PLAIN, caps=False, ink=False) for r in (3.4, 2.55)]
        for i in range(16): a = i * PI / 8; beam((2.55 * math.cos(a), .603, 2.55 * math.sin(a)), (3.4 * math.cos(a), .603, 3.4 * math.sin(a)), .03, 0x4f5358, PLAIN, ink=False)
        for a in (-1, 1): # pilares com fogo
            for b in (-1, 1):
                x, z = a * 3.55, b * 3.55
                with at(x, 0, z, PI / 4): box(1.15, .9, 1.15, 0, .45, 0, PEDRA, STONE); box(1.35, .14, 1.35, 0, .95, 0, PEDRA2, STONE); box(1.25, .12, 1.25, 0, .06, 0, PEDRA2, STONE); fio([(-.22, .25, .585), (0, .7, .585), (.22, .25, .585), (-.28, .52, .585), (.28, .52, .585), (-.22, .25, .585)], .018, PEDRA2, n=4); solid(-.62, -.62, .62, .62)
                tigela_fogo(x, z, .42, 95, .7, 1.0, 2.6)
        with into('deusa', False), at(0, .6, -.55): deusa(); kit.R.seed(77) # mexer na estátua não muda o resto do mapa
        c0 = np.array([G0[0], .6, G0[1] - .55]); g_ = groups['deusa'] # cresce 30%: a saia de raízes continua cabendo no pedestal
        for i, (p, u, c, l) in enumerate(g_.faces): q = p - c0; k = np.clip(q[:, 1] / 3.2, 0, 1); k = 1 + .3 * k * k * (3 - 2 * k); g_.faces[i] = (np.stack([q[:, 0] * k, q[:, 1] * 1.3, q[:, 2] * k], 1) + c0, u, c, l)
        [lamp(s * 2.9, 5.6, 3.4, 150, 'b', r=.3) for s in (-1, 1)]; lamp(0, 11.5, 4.2, 110, 'b', r=.3); lamp(0, 8, -4.2, 90, 'g', r=.3); round_(0, -.55, 2.0); y = .61 # clarão das fogueiras subindo pela deusa
        for x, z in ((-2.75, .1), (-1.95, 1.9), (2.0, 1.85), (2.75, .1)): # círculos de velas
            with at(x, y, z): argola(0, .01, 0, .42, .012, 0xe8c04a, rx=PI / 2, n=14); argola(0, .01, 0, .27, .01, 0xe8c04a, rx=PI / 2, n=12); velas(0, 0, 0, 6, .2, 22); [vela(.42 * math.cos(i * 1.257), 0, .42 * math.sin(i * 1.257), .09, 0, .5) for i in range(5)]
        for x, z, k in ((-2.45, -1.35, 0), (-2.5, 1.1, 0), (2.6, -1.4, 1), (2.55, 1.05, 2), (-1.15, 2.2, 3), (.75, 2.35, 4), (1.3, 2.15, 3), (-.55, 2.45, 1), (-1.6, 1.35, 5), (1.55, 1.3, 3), (-2.9, -.7, 4)): # oferendas
            with at(x, y, z): [lambda: ramo_flor(0, .02, 0, .22, 13, (0xe8c04a, 0xd8a03a)), lambda: fruteira(0, 0, 0, .3, (0xb03a2c, 0x8a2f34, 0xd8583f)), lambda: (saco(0, 0, 0, .6, 0x5d4632), pao(.3, 0, .1, .6)), lambda: ramo_flor(0, .02, 0, .16, 9, (0xe0709a, 0xd8583f, 0xd0a0e0)), lambda: (lathe([(.1, 0), (.17, .12)], 9, OURO_, METAL), cyl(.14, .14, .01, 0, .1, 0, 0xe8a03a, 9, ink=False)), lambda: (caveira(0, 0, 0, .3, 1.3), vela(.2, 0, 0, .1, 0))][k]()
        with at(.0, y, 3.0): lathe([(.3, 0), (.24, .12), (.48, .34), (.5, .42)], 11, 0x7a3a22, METAL); [log(.6, .05, .06 * math.cos(a), .42, .06 * math.sin(a), ry=a, rz=.2, c=0x33231a) for a in (0, 1.2, 2.4)]; fogo(0, .36, 0, 170, 1.0, 3.2, principal=True); lamp(0, 1.4, .5, 60, 'b', r=.2); round_(0, 0, .5); uses.append(dict(k='_fumaca', p=p2(0, 1.4, 0)))
def arredores():
    bau(px(90, 325)[0] + .4, px(90, 325)[1], PI / 2, 1.5, 0x7a5236); barrel(*px(100, 455), .8); [log(1.8, .1, px(x, y)[0], .1, px(x, y)[1], a) for x, y, a in ((180, 100, .3), (465, 800, .8), (470, 812, 1.0))]
    for x, y, a in ((470, 868, 0), (690, 575, .2)): # secadores de peixe
        with at(*[px(x, y)[0], 0, px(x, y)[1]], a): [beam((s * .9, 0, z), (s * .9, 1.7, 0), .07, TORA2) for s in (-1, 1) for z in (-.4, .4)]; beam((-1.1, 1.65, 0), (1.1, 1.65, 0), .06, VIGA); [(fio([(X, 1.62, 0), (X, 1.5, 0)], .005, 0xb09468, n=3), blob(.05, .17, .02, X, 1.32, 0, 0x9aa3a6, METAL, ry=0), prism([(-.05, 0), (.05, 0), (0, .08)], .01, 0x8a9396, x=X, y=1.1)) for X in (-.75, -.45, -.15, .15, .45, .75)]; solid(-1.1, -.35, 1.1, .35)
    with at(*[px(385, 545)[0], 0, px(385, 545)[1]]): # poço
        lathe([(.85, 0), (.8, .75)], 11, PEDRA, STONE, caps=False); lathe([(.6, .75), (.62, .2)], 11, PEDRA2, STONE, caps=False, ink=False); lathe([(.86, .75), (.58, .76)], 11, PEDRA2, STONE, caps=False); cyl(.6, .6, .02, 0, .3, 0, 0x2a4552, 11, ink=False); [box(.13, 2.1, .13, s * .82, 1.05, 0, VIGA) for s in (-1, 1)]; cyl(.07, .07, 1.7, 0, 1.75, 0, TORA2, 6, GRAIN, rz=PI / 2); fio([(0, 1.7, .05), (0, 1.0, .05)], .012, 0xb09468, n=4); bucket(0, .05, .72, 0x7a5236); round_(0, 0, .95)
        with into('roof'): [box(2.2, .06, .85, 0, 2.28, s * .33, TELHA, SHINGLE, rx=s * .7, grain=2) for s in (-1, 1)]

# ---------- mata em volta ----------
def vegetacao():
    for v in range(3):
        with into(f'pinheiro{v}', True):
            H_ = 11.5 + v * 1.6; tubo([(0, -.4, 0, .36, .36), (.03, 1, .02, .25, .25), (0, H_ * .55, 0, .17, .17), (0, H_ * .93, 0, .05, .05)], 6, 0x4e3c30, GRAIN, caps=(0, 0)); n = 7 + v; o = rnd(6)
            for i in range(4): a = o + i * 1.7; y = 1.6 + i * .5; fio([(0, y, 0), (rnd(.6, 1.0) * math.cos(a), y - .1, rnd(.6, 1.0) * math.sin(a))], [.05, .012], 0x4e3c30, n=3, caps=(0, 0))
            for i in range(n):
                f = i / n; r = (1 - f) ** .85 * 2.3 + .28; y = H_ * .3 + H_ * .66 * f; h = 2.3 - 1.0 * f; o += .7; K = 10; ring = [((r * (1.15 if k % 2 else .68)) * math.sin(2 * PI * k / K + o), y - (.5 if k % 2 else -.05), (r * (1.15 if k % 2 else .68)) * math.cos(2 * PI * k / K + o)) for k in range(K)]; top, mid = (0, y + h, 0), (0, y + .35, 0)
                for k in range(K): a, b = ring[k], ring[(k + 1) % K]; face([a, b, top], [(k * .3, 0), (k * .3 + .3, 0), (k * .3 + .15, .8)], tint([0x34503f, 0x3d5945, 0x2d4638][v], .15), CLOTH); face([b, a, mid], [(0, 0), (.3, 0), (.1, .3)], tint(0x1b2b22, .1), PLAIN)
    with into('pinheiro_longe', True):
        for i in range(4): r = 2.5 - i * .55; lathe([(r, 2.4 + i * 2.3), (0, 5.8 + i * 2.3)], 6, 0x2f4a3b, CLOTH, ry=i * .5, ink=False)
        cyl(.2, .3, 3, 0, 1.2, 0, 0x4e3c30, 5, caps=False, ink=False)
    with into('samambaia', True):
        for i in range(8):
            m = xf(0, 0, 0, ry=i * .785 + rnd(-.2, .2)); L_ = rnd(.6, .85); c = tint([0x55794a, 0x466a3c, 0x688a50][i % 3], .1); P = [(0, .05, .05), (.0, .38, .3 * L_), (0, .5, .65 * L_), (0, .36, L_)]; W = [.03, .13, .12, .0]
            for a, b, w0, w1 in zip(P, P[1:], W, W[1:]):
                for s in (-1, 1): Q = [(a[0], a[1], a[2]), (s * w0, a[1] - .05, a[2] - .03), (s * w1, b[1] - .05, b[2] - .03), (b[0], b[1], b[2])]; face(Q if w1 else Q[:2] + [Q[3]], [(0, 0), (.1, 0), (.1, .3), (0, .3)][:4 if w1 else 3], c * (1.08 if s > 0 else .92), PLAIN, m)
    G = [0x4d6a40, 0x5a7848, 0x3f5a38, 0x6a8048]
    with into('arbusto', True): [blob(.5 - i * .05, .4, .5 - i * .05, .38 * math.cos(i * 2.2) * (i > 0), .3 + .16 * (i % 2), .38 * math.sin(i * 2.2) * (i > 0), G[i % 4], CLOTH, 0, rough=.22, j=.14) for i in range(4)]
    with into('capim', True):
        for i in range(7): m = xf(rnd(-.12, .12), 0, rnd(-.12, .12), ry=i * .9); h, l = rnd(.2, .45), rnd(.08, .2); c = tint([0x6d8046, 0x5b7340, 0x858c52][i % 3], .1); face([(-.028, 0, 0), (.028, 0, 0), (.018, h * .6, l * .4), (-.018, h * .6, l * .4)], [(0, 0), (.1, 0), (.1, .3), (0, .3)], c, PLAIN, m); face([(-.018, h * .6, l * .4), (.018, h * .6, l * .4), (0, h, l)], [(0, 0), (.1, 0), (.05, .3)], c, PLAIN, m)
    with into('pedra', True): blob(.45, .3, .4, 0, .12, 0, 0x7c8087, STONE, 0, rough=.2)
    with into('calcada', True): P = [(rnd(.85, 1.1) * .26 * math.cos(i * PI / 3), rnd(.85, 1.1) * .21 * math.sin(i * PI / 3)) for i in range(6)]; prism(P, .08, 0x83878d, STONE, rx=-PI / 2, back=False, ink=False)
    with into('flor', True): [(fio([(0, 0, 0), (.1 * math.cos(i * 2.1), .25 + .05 * i, .1 * math.sin(i * 2.1))], .006, 0x5f8a44, n=3, caps=(0, 0)), blob(.04, .03, .04, .1 * math.cos(i * 2.1), .27 + .05 * i, .1 * math.sin(i * 2.1), [0xd8c25a, 0xc9b8d8, 0xe0d8c0][i], ry=0)) for i in range(3)]
    rd = lambda x, z, s, dy=0.: [round(float(v), 2) for v in (x, float(height(x, z)) + dy, z, s, rnd(6.3))]; pos, ar, t = [], {0: [], 1: [], 2: []}, 0
    for x, z in ((-6.4, 27.4), (8.6, 27.2), (-5.2, 32), (7.6, 32.6), (-6.5, 36.5), (8.6, 37.5)): pos.append((x, z)); ar[len(pos) % 3].append(rd(x, z, rnd(.95, 1.15), -.1)); kit.cols.append(['c', x, z, .34]) # emolduram o portão
    while len(pos) < 280 and t < 40000:
        t += 1; x, z = rnd(-46, 46), rnd(-46, 46); f = float(fora(x, z))
        if f < 2.6 or float(via(x, z)) < 1.4 or any((x - a) ** 2 + (z - b) ** 2 < 8 for a, b in pos) or (abs(x - SX) < 6 and 24 < z < 39): continue
        pos.append((x, z)); s = rnd(.75, 1.25); ar[R.randrange(3)].append(rd(x, z, s, -.1)); kit.cols.append(['c', round(x, 2), round(z, 2), round(.3 * s, 2)])
    lg, t = [], 0
    while len(lg) < 430 and t < 30000:
        t += 1; x, z = rnd(-92, 92), rnd(-92, 92)
        if max(abs(x), abs(z)) < 46.5 or float(via(x, z)) < 2 or any((x - a[0]) ** 2 + (z - a[2]) ** 2 < 11 for a in lg): continue
        lg.append(rd(x, z, rnd(.9, 1.4), -.1))
    def espalha(n, a, b, s0, s1, dentro, lim=42, beira=0): # dentro: 1 = só na vila, 0 = só fora, 2 = tanto faz
        L_, t = [], 0
        while len(L_) < n and t < 60000:
            t += 1; x, z = rnd(-lim, lim), rnd(-lim, lim); f = float(fora(x, z)); d = float(via(x, z))
            if not a < d < b or abs(f) < .9 or (dentro == 1 and f > -.9) or (dentro == 0 and f < 0) or not livre(x, z, .25) or (beira and d > 2.5 and R.random() < beira): continue
            L_.append(rd(x, z, rnd(s0, s1), -.02))
        return L_
    for v in ar: repete[f'pinheiro{v}'] = dict(l=ar[v], vento='.0022', v='1.0')
    moitas = [rd(*px(x, y), s) for x, y, s in ((345, 450, 1.5), (365, 448, 1.3), (330, 452, 1.1), (682, 300, 1.4), (684, 322, 1.3), (708, 482, 1.6), (745, 545, 1.9), (765, 540, 1.5), (322, 578, 1.5), (322, 598, 1.4), (728, 762, 1.2), (577, 858, 1.0), (92, 820, 1.6), (90, 845, 1.4), (240, 760, .7), (345, 195, .9), (312, 270, 1.0), (295, 268, .9))]; [kit.cols.append(['c', m[0], m[2], round(.4 * m[3], 2)]) for m in moitas]
    repete['pinheiro_longe'] = dict(l=lg); repete['samambaia'] = dict(l=espalha(420, .4, 30, .7, 1.5, 0, beira=.6), vento='.16', v='1.5', ralo=1); repete['arbusto'] = dict(l=moitas + espalha(140, 3, 30, .7, 1.6, 0, beira=.4) + espalha(26, .8, 9, .5, 1.0, 1), vento='.05', v='1.2'); repete['capim'] = dict(l=espalha(1500, .1, 12, .7, 1.5, 1, 22, .25) + espalha(700, .05, 14, .8, 1.7, 0, 38, .5), vento='.5', v='2.3', ralo=1); repete['pedra'] = dict(l=espalha(110, .1, 30, .3, 1.4, 0) + espalha(45, .05, 5, .2, .5, 1)); repete['flor'] = dict(l=espalha(130, .3, 9, .8, 1.4, 1, 22), vento='.4', v='2.0')
    L_, t = [], 0; g = {}
    while len(L_) < 950 and t < 60000: # calçamento irregular no meio dos caminhos
        t += 1; r = roads[R.randrange(len(roads) - 1)]; i = R.randrange(len(r['p']) - 1); a, b = r['p'][i], r['p'][i + 1]; k = rnd(); w = min(r['w'] * .62, .95); x, z = a[0] + (b[0] - a[0]) * k + rnd(-w, w), a[1] + (b[1] - a[1]) * k + rnd(-w, w)
        if float(fora(x, z)) > -1.5 or not livre(x, z, .3) or math.hypot(x - G0[0], z - G0[1]) < 5.1: continue
        c = (int(x // .5), int(z // .5))
        if any((x - q[0]) ** 2 + (z - q[2]) ** 2 < .2 for u in (-1, 0, 1) for v in (-1, 0, 1) for q in g.get((c[0] + u, c[1] + v), ())): continue
        q = rd(x, z, rnd(.7, 1.2), rnd(-.022, .0)); L_.append(q); g.setdefault(c, []).append(q)
    t = 0
    while t < 9000:
        t += 1; a = rnd(6.3); q = rnd(5.25, 6.6); x, z = G0[0] + q * math.cos(a), G0[1] + q * math.sin(a); c = (int(x // .5), int(z // .5))
        if not any((x - q[0]) ** 2 + (z - q[2]) ** 2 < .2 for u in (-1, 0, 1) for v in (-1, 0, 1) for q in g.get((c[0] + u, c[1] + v), ())): q = rd(x, z, rnd(.75, 1.2), rnd(-.022, 0)); L_.append(q); g.setdefault(c, []).append(q)
    repete['calcada'] = dict(l=L_)
def extras_terreno(): return dict(extra=['pinheiro0', 'pinheiro1', 'pinheiro2', 'pinheiro_longe', 'arbusto', 'pedra'])
def build():
    for n in ('mapa', 'roof', *EXTRAS): groups[n] = Group()
    kit.S['g'] = groups['mapa']; kit.S['andar'] = True; folhas(); praca()
    capela(); cemiterio(); deposito(); salao(); casa_ne(); alquimista(); casa_s(); casa_se(); casa_o(); casa_so(); quartel(); arredores()
    with into('muro', False):
        murada(); portao(SX, 21.65, 0, 'sul', True); portao(SN, -22.6, PI, 'norte'); portao(-22.3, 0, -PI / 2, 'oeste')
        guarita(SX - 3.95, 22.2); guarita(SX + 3.95, 22.2); guarita(SN - 3.9, -23.0, dentro=1); guarita(SN + 3.9, -23.0, dentro=1); guarita(-22.8, -3.9, dentro=-1); guarita(-22.8, 3.9, dentro=1); fora_do_muro()
    vegetacao(); rd = lambda p: [round(float(v), 2) for v in p]; lug = lambda n, p, t, y=0: places.append(dict(n=n, p=rd(p), y=y, t=rd(t)))
    lug('Portão principal', (SX, 33.5), (SX, 4.9, 21)); lug('Praça da deusa', (.9, 16.2), (.25, 7.2, 3.4)); lug('Capela', (-14.8, 1.2), (-14.8, 3.4, -4)); lug('Dentro da capela', (-14.8, -4.9), (-14.8, 2.4, -17), .3); lug('Cemitério', (-5.6, -13.2), (-10, 1.2, -16)); lug('Alquimista', (8.6, 6.4), (13, 1.7, 5.8)); lug('Dentro da alquimista', (13.45, 5.8), (17.5, 1.1, 5.9), F); lug('Salão', (3.2, -2.9), (3.2, 1.9, -5.4)); lug('Dentro do salão', (3.9, -5.9), (.2, 1.0, -8.2), F); lug('Depósito', (11.4, -14.9), (17, 1.1, -19), F); lug('Quartel', (-7.3, 15.75), (-6.6, 1.0, 20), F); lug('Casa a oeste', (-11.2, 7.4), (-17, 1.0, 7.4), F); lug('Casa a sudoeste', (-13.0, 14.7), (-12.6, .9, 18), F); lug('Casa ao sul', (4.5, 13.9), (9, 1.0, 12.4), F); lug('Casa a nordeste', (14.6, -7.4), (18.6, 1.0, -7), F); lug('Alto da muralha', (21.5, .6), (.3, 6, 3.4), AL)
    n = 241; g_ = np.linspace(-E, E, n); X, Z = np.meshgrid(g_, g_); hh = height(X, Z)
    return dict(extent=E, relevo=dict(n=n, d=base64.b64encode((hh * 1000).round().clip(0).astype('<u2').tobytes()).decode()), raio=41, dentro=1.2, som='aldeia', assadas=EXTRAS, inicio=dict(p=[SX, 33.5], yaw=0, pitch=.1), roads=[dict(p=[rd(q) for q in r['p']], w=r['w'], ruts=r['ruts']) for r in roads], bare=[rd(b) for b in bare], cols=kit.cols, floors=regions, dyn=dyn, uses=uses, halos=halos, places=places, sons=sons, repete=repete)
