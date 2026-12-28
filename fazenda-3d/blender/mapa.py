"""Monta o mapa inteiro. Medidas tiradas da planta de referência: 24 px = 1 m, centro da imagem = origem."""
import json, sys
from kit import *
import kit
from pecas import *
px = lambda x, y: ((x - 512) / 24, (y - 512) / 24)
E = 34.0
BARN = (-4.1, -11.2, -.902); FORGE = (-13.0, 5.3, .533)
SID, TRIM, ROOF, BRED, TIN = 0x74654e, 0x8f7b5a, 0x8c2a24, 0x96302a, 0x56606b
dyn, trees, tufts, corn, places, uses = [], [], [], [], [], []
roads = [dict(p=[px(*q) for q in P], w=w, ruts=t) for P, w, t in [
    ([(-300, 1100), (-60, 1010), (110, 925), (250, 835), (370, 720), (440, 650), (490, 580), (555, 440), (640, 335), (735, 255), (815, 195), (1024, 165), (1320, 120)], 1.75, 1),
    ([(560, -300), (610, -90), (660, 20), (725, 105), (790, 190)], 1.35, 1), ([(-300, 330), (0, 345), (110, 350), (155, 440), (255, 505), (330, 590), (440, 640)], 1.05, 1),
    ([(440, 640), (500, 770), (570, 840), (690, 862), (775, 870), (800, 1024), (830, 1330)], 1.35, 1), ([(560, 440), (505, 375)], 1.7, 0), ([(780, 865), (780, 835)], .9, 0), ([(270, 600), (345, 640), (420, 640)], .9, 0), ([(210, 765), (260, 815)], .7, 0), ([(570, 690), (520, 700)], .7, 0)]]
bare = [(*px(200, 650), 4.6), (*px(330, 250), 4.2), (*px(105, 490), 1.7), (*px(490, 545), 2.6)]
def slope(x0, x1, a, b, t, c, layer=METAL, step=1.25, under=0x3a2d22):
    """água de telhado ao longo de x, de a=(z,y) até b=(z,y)"""
    dz, dy = b[0] - a[0], b[1] - a[1]; L_ = math.hypot(dz, dy); r = -math.atan2(dy, dz); n = max(1, round((x1 - x0) / step)); w = (x1 - x0) / n
    r = math.atan2(-dy, dz) if dz > 0 else math.atan2(dy, -dz)
    for i in range(n): box(w, t + rnd(.025), L_ + rnd(.08), x0 + w * (i + .5), (a[1] + b[1]) / 2, (a[0] + b[0]) / 2, c, layer, rx=r, grain=2, mats={'-y': (PLANK, under)}, j=.09)
def gash(x, a, b, f, s=.5):
    z, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f; dz, dy = b[0] - a[0], b[1] - a[1]; r = math.atan2(-dy, dz) if dz > 0 else math.atan2(dy, -dz)
    m = xf(x, y, z, r) @ xf(0, .075, 0, -PI / 2); prism([(q[0] * s, q[1] * s) for q in ((-1, -.2), (-.4, -1), (.3, -.7), (1, -.3), (.6, .8), (-.2, .6))], .04, 0x07090b, GLOW, m=m, back=False, ink=True, j=0)
def rail(x, z, X, Z, y=0, h=.92):
    L_ = math.hypot(X - x, Z - z); beam((x, y + h, z), (X, y + h, Z), .09, TRIM); beam((x, y + .2, z), (X, y + .2, Z), .06, TRIM); n = max(2, round(L_ / .3))
    for i in range(1, n): box(.05, h - .2, .05, x + (X - x) * i / n, y + h / 2 + .1, z + (Z - z) * i / n, TRIM, ink=False)
    solid(min(x, X) - .04, min(z, Z) - .04, max(x, X) + .04, max(z, Z) + .04)

# ============================ CASA ============================
def house():
    F, H = .45, 2.7
    out = (PLANK, SID); wd = 0x9b8a6a
    def W(p0, p1, ops=(), back=(PLAIN, 0x9a8866), ext=True, **k): wall(p0, p1, H, ops, out if ext else k.pop('front', back), back, .2 if ext else .14, F, trim=TRIM, rotf=ext, **k)
    kit_, bath_, b1, b2, b3, liv = (PLAIN, 0xa39a78), (PLAIN, 0x8fa39c), (PLAIN, 0x9c7f6a), (PLAIN, 0x84906c), (PLAIN, 0x9a6f5e), (PLAIN, 0x9c8662)
    w = lambda c, s=.55: (c - s, c + s, .95, 2.15, 'win'); d = lambda a, b: (a, b, 0, 2.1, 'door'); cur = 0xb9a582
    # externas (sentido anti-horário visto de cima)
    W((5.3, 11), (17.2, 11), [w(2.4, .7), d(5.3, 6.3), w(9.6, .6)], liv, curtain=cur)
    W((17.2, 11), (17.2, 6.2), [w(2.1, .5)], b3, curtain=0x9a4a3c); W((17.2, 6.2), (17.2, 1), [w(2.5, .5)], b2, curtain=0x6f8a5a); W((17.2, 1), (17.2, -4.5), [w(3.0, .55)], b1, curtain=0xa8785a)
    W((17.2, -4.5), (11.8, -4.5), [(1.75, 3.05, 1.35, 2.2, 'win')], b1); W((11.8, -4.5), (7.3, -4.5), [(2.1, 3.0, 1.25, 2.1, 'win')], bath_)
    W((7.3, -4.5), (7.3, 0), (), bath_); W((7.3, 0), (3, 0), [w(1.55, .5)], kit_, curtain=0xa84a34); W((3, 0), (3, 5.4), [w(2.5, .55)], kit_, curtain=0xa84a34); W((3, 5.4), (5.3, 5.4), (), kit_); W((5.3, 5.4), (5.3, 11), [d(1.3, 2.3)], liv)
    # internas
    I = lambda a, b, ops, f, k: W(a, b, ops, k, False, front=f)
    I((5.3, 5.4), (9.5, 5.4), (), liv, kit_); I((9.5, 5.4), (9.5, 0), [(1.0, 2.5, 0, 2.2, 'open')], liv, kit_); I((7.3, 0), (11.8, 0), [d(3.0, 3.95)], liv, bath_)
    I((11.8, -4.5), (11.8, 1), (), b1, bath_); I((11.8, 1), (17.2, 1), [d(.35, 1.3)], liv, b1); I((13.4, 11), (13.4, 1), [d(3.4, 4.35), d(5.9, 6.85)], b2, liv); I((13.4, 6.2), (17.2, 6.2), (), b3, b2)
    with at(0, F, 0):
        # pisos
        def slab(x0, z0, x1, z1, layer, c, surf='madeira', g=0, y=0): box(x1 - x0, .06, z1 - z0, (x0 + x1) / 2, y - .03, (z0 + z1) / 2, c, layer, skip=('-y',), grain=g, ink=False, j=.02); floor(x0, z0, x1, z1, y, surf)
        slab(3, 0, 9.5, 5.4, FLAG, 0x8d8778, 'pedra'); slab(7.3, -4.5, 11.8, 0, TILE, 0xb9bba6, 'pedra'); slab(11.8, -4.5, 17.2, 1, PLANK, 0x8a6442, g=2); slab(9.5, 0, 11.8, 1, PLANK, 0x8a6442, g=2); slab(9.5, 1, 13.4, 5.4, PLANK, 0x8a6442, g=2); slab(5.3, 5.4, 13.4, 11, PLANK, 0x8a6442, g=2); slab(13.4, 1, 17.2, 6.2, PLANK, 0x83603f, g=2); slab(13.4, 6.2, 17.2, 11, PLANK, 0x83603f, g=2)
        for x0, z0, x1, z1 in ((3, 0, 9.5, 5.4), (7.3, -4.5, 17.2, 11), (5.3, 5.4, 17.2, 11)): # fundação de pedra
            for a, b, c, e in ((x0, z0, x1, z0), (x0, z1, x1, z1), (x0, z0, x0, z1), (x1, z0, x1, z1)): box(max(abs(c - a), 0) + .24, F, abs(e - b) + .24, (a + c) / 2, -F / 2 - .02, (b + e) / 2, 0x6d6a66, STONE, skip=('+y', '-y'), ink=False)
        # portas internas entreabertas
        leaf_door(.93, 2.05, 10.32, -.1, 1.9); leaf_door(.93, 2.05, 12.17, .9, 2.0); leaf_door(.93, 2.05, 13.5, 6.65 + .92, -.35 + PI / 9); leaf_door(.93, 2.05, 13.5, 4.17 + .9, .3)
        # ---- cozinha
        with at(3.95, 0, .95, .5):
            box(.95, .75, .75, 0, .6, 0, IRON, METAL); box(1.05, .07, .85, 0, 1, 0, 0x3a4046, METAL); box(.5, .36, .04, 0, .58, .38, 0x1a1c1e, METAL); box(.36, .2, .05, 0, .56, .39, 0xff7a2a, GLOW, ink=False, j=0); cyl(.09, .09, 1.7, .2, 1.85, -.15, IRON, 7, METAL); pot(-.22, 1.03, .05, 0xa5623a)
            for a in (-1, 1): 
                for b in (-1, 1): box(.08, .24, .08, a * .4, .12, b * .3, IRON, ink=False)
            solid(-.5, -.45, .5, .45); lamp(0, .56, .7, 14, 'b')
        woodpile(.5, 3, 3.45, 1.75, .4, PI / 2)
        def counter(x0, z0, x1, z1, ry, n):
            L_ = max(x1 - x0, z1 - z0); dd = min(x1 - x0, z1 - z0); cabinet(L_, .84, dd, (x0 + x1) / 2, (z0 + z1) / 2, ry, 0x7d6b4a, 1, n, 0xa99a7c)
        counter(4.75, .1, 7.5, .7, 0, 5); counter(3.1, 2.1, 3.7, 4.6, PI / 2, 4); counter(3.1, 4.66, 8.7, 5.3, PI, 8)
        for sx, sz, r in ((5.75, .4, 0), (3.4, 2.75, PI / 2)): # pias
            with at(sx, .87, sz, r): box(.7, .05, .46, 0, .02, 0, 0xcfd2cb, PLAIN); box(.56, .012, .32, 0, .05, .02, 0x6f7f84, PLAIN, ink=False); cyl(.018, .018, .26, 0, .17, -.17, STEEL, 5, ink=False); beam((0, .3, -.17), (0, .28, .0), .03, STEEL, METAL, ink=False)
        with at(8.45, 0, .5): # geladeira e armário brancos
            for x_, h_ in ((-.4, 1.75), (.42, 1.6)): box(.78, h_, .7, x_, h_ / 2, 0, 0xc9ccc2, PLAIN); box(.72, h_ * .32, .03, x_, h_ * .82, .36, 0xd6d8ce, PLAIN); box(.72, h_ * .6, .03, x_, h_ * .33, .36, 0xd6d8ce, PLAIN); box(.03, .25, .05, x_ + .28, h_ * .58, .4, STEEL, METAL, ink=False)
            solid(-.8, -.4, .82, .36)
        with at(4.6, .87, 4.98, PI): # fogão
            box(.8, .04, .56, 0, .02, 0, 0x2f3438, METAL)
            for a in (-1, 1):
                for b in (-1, 1): cyl(.1, .1, .02, a * .19, .05, b * .13, 0x4aa0b0 if a == b else 0x15181a, 8, ink=False)
            pot(.19, .06, .13, 0x8f3a2c); pot(-.19, .06, -.13, STEEL, .1, .1)
        box(.62, .5, .02, 4.6, .42, 4.64, 0x23282c, METAL)
        for i, (x_, z_) in enumerate(((6.1, .35), (6.7, .45), (7.2, .3), (5.1, .35))): (plate(x_, .88, z_, [0xc9803a, 0x8a3b2e, 0x6f8a3a, 0xb5653a][i]) if i < 2 else jar(x_, .88, z_, [0xb5653a, 0xd0b050][i - 2], .2, .06))
        for i in range(5): jar(5.5 + i * .16, .88, 5.12, [0x8a3b2e, 0xb08a3e, 0x6f8a3a, 0xc9b58a, 0x7a4a2a][i], rnd(.12, .22), .055)
        box(.5, .03, .32, 7.0, .89, 4.95, PINE); blob(.13, .08, .09, 6.95, .96, 4.93, 0xc98a4a); box(.3, .02, .05, 7.15, .92, 5.02, STEEL, METAL, ink=False); plate(7.7, .88, 4.95, 0x6f8a3a); lathe([(.1, 0), (.17, .1)], 9, 0x5f7f8a, PLAIN, 8.3, .88, 4.98)
        for i in range(3): blob(.05, .05, .05, 8.25 + i * .06, 1.0, 4.96 + (i % 2) * .06, [0xb03a2c, 0xc9803a, 0x7a9a3a][i], sub=0)
        for i in range(3): jar(3.35, .88, 3.5 + i * .3, [0xc9b58a, 0x8a5a3a, 0x6f8a3a][i], .2, .07)
        for y_ in (1.55, 1.95): # prateleira alta
            box(2.6, .04, .24, 6.6, y_, 5.2, OAK)
            for i in range(9): x_ = 5.5 + i * .27; (jar(x_, y_ + .02, 5.2, [0xb5653a, 0x6f8a3a, 0xc9b58a, 0x5f7f8a][i % 4], rnd(.12, .2), .05) if i % 3 else lathe([(.05, 0), (.09, .1)], 7, CREAM, PLAIN, x_, y_ + .02, 5.2))
        for i in range(4): x_ = 4.0 + i * .3; box(.015, .12, .015, x_, 1.95, 5.27, IRON, ink=False); cyl(.1, .1, .035, x_, 1.76, 5.24, [0xa5623a, IRON, 0xa5623a, STEEL][i], 9, METAL, rx=PI / 2); box(.03, .2, .02, x_, 1.9, 5.25, IRON, ink=False)
        table(1.75, 1.0, .76, 6.5, 2.75, c=0x8a6442)
        for x_, z_, r in ((6.05, 2.05, 0), (6.95, 2.05, 0), (6.05, 3.45, PI), (6.95, 3.45, PI), (5.35, 2.75, PI / 2), (7.65, 2.75, -PI / 2)): chair(x_, z_, r + rnd(-.12, .12)); round_(x_, z_, .2)
        for x_, z_ in ((6.05, 2.5), (6.95, 2.55), (6.1, 3.0), (6.9, 3.0)): plate(x_, .765, z_, [0xc9803a, 0x8a3b2e][R.randrange(2)]); cyl(.03, .025, .09, x_ + .17, .81, z_ + .05, 0x9fb5b5, 6, ink=False)
        lathe([(.1, 0), (.19, .11)], 9, 0x6f5136, GRAIN, 6.5, .765, 2.78); [blob(.055, .05, .055, 6.45 + .05 * k, .88, 2.75 + .05 * (k % 2), [0xb03a2c, 0xc9a03a, 0xb03a2c][k]) for k in range(3)]
        beam((6.5, 2.68, 2.75), (6.5, 2.05, 2.75), .02, IRON, ink=False); lathe([(.26, 0), (.08, .16)], 9, 0x8f3a2c, METAL, 6.5, 1.92, 2.75, caps=False); blob(.07, .07, .07, 6.5, 1.93, 2.75, 0xffd98c, GLOW, j=0); lamp(6.5, 1.8, 2.75, 60, halo=1.8)
        # ---- banheiro
        with at(8.05, 0, -2.65): # banheira
            lathe([(.42, .14), (.5, .36), (.54, .58)], 12, 0xd8dcd4, PLAIN, sz=1.95, sx=.82, caps=False); lathe([(.5, .575), (.44, .3)], 12, 0xc6cdc8, PLAIN, sz=1.92, sx=.8, caps=False, ink=False); cyl(.47, .47, .01, 0, .44, 0, 0x7fa3ad, 12, sx=.8, sz=1.9, ink=False); lathe([(.54, .55), (.57, .6), (.5, .6)], 12, 0xe2e5dd, PLAIN, sz=1.95, sx=.82, caps=False)
            for a in (-1, 1):
                for b in (-1, 1): blob(.07, .09, .07, a * .28, .08, b * .65, BRASS)
            beam((0, .6, -1.0), (0, .92, -1.0), .035, BRASS, METAL, ink=False); beam((0, .92, -1.0), (0, .86, -.78), .035, BRASS, METAL, ink=False); solid(-.48, -1.1, .48, 1.1)
        with at(10.15, 0, -4.02): # vaso
            box(.42, .36, .18, 0, .62, -.24, 0xdfe2da, PLAIN); box(.46, .05, .22, 0, .82, -.24, 0xe6e8e0, PLAIN); lathe([(.13, 0), (.11, .2), (.21, .4)], 9, 0xdfe2da, PLAIN, 0, 0, .06, sz=1.25); cyl(.22, .22, .04, 0, .43, .06, 0xeceee6, 9, sz=1.25); solid(-.24, -.35, .24, .36)
        with at(11.35, 0, -2.2, -PI / 2): # pia
            lathe([(.13, 0), (.07, .15), (.08, .7)], 8, 0xdfe2da); lathe([(.12, .68), (.3, .84)], 10, 0xe2e5dd, sz=.8); cyl(.22, .22, .012, 0, .85, .02, 0x8fb0b5, 10, sz=.8, ink=False); beam((0, .84, -.18), (0, 1.02, -.18), .03, BRASS, ink=False); box(.6, .8, .04, 0, 1.6, -.27, BRASS); box(.5, .7, .05, 0, 1.6, -.265, 0x9fbcc4, PLAIN, ink=False); solid(-.32, -.3, .32, .26); lamp(0, 2.05, .1, 22, halo=1); cyl(.05, .05, .18, 0, 2.15, -.2, 0xffe2a4, 6, GLOW, ink=False, j=0)
        with at(8.0, 0, -.62, PI): # lavadora
            box(.72, .86, .62, 0, .43, 0, 0xc4c8c0, PLAIN); cyl(.22, .22, .04, 0, .42, .32, STEEL, 12, METAL, rx=PI / 2); cyl(.16, .16, .05, 0, .42, .33, 0x3f5a66, 12, rx=PI / 2, ink=False); box(.68, .1, .03, 0, .8, .31, 0x8f9a98); blob(.2, .12, .16, .05, .92, 0, 0xa8785a, CLOTH, rough=.2); solid(-.38, -.33, .38, .33)
        cabinet(.62, .9, .4, 9.15, -4.18, 0, 0x7a5a3c, 2); box(.3, .1, .22, 9.1, .98, -4.18, 0xd9ccb0, CLOTH); box(.3, .1, .22, 9.1, 1.08, -4.18, 0x8a3b2e, CLOTH); plant(11.3, -4.05, .95); rug(1.1, .7, 9.55, -2.3, 0, 0x6f8a88)
        # ---- quarto de casal
        rug(3.0, 2.3, 14.85, -2.2, 0, 0x7f6a58); bed(1.75, 2.2, 14.85, -3.2, 0, 0xffffff, QUILT)
        for s in (-1, 1): cabinet(.5, .55, .42, 14.85 + s * 1.3, -4.1, 0, OAK, 2); table_lamp(14.85 + s * 1.3, .6, -4.1)
        cabinet(1.5, 1.9, .55, 12.2, -2.9, PI / 2, 0x6d4c33, 1, 2); cabinet(1.2, .95, .48, 12.18, -1.25, PI / 2, OAK, 3, 2); table_lamp(12.15, 1.0, -.9, 7); box(.5, .62, .05, 12.0, 1.35, -1.35, 0x9fbcc4, PLAIN, ry=PI / 2)
        table(1.5, .45, .5, 15.1, .6, c=OAK); box(1.35, .06, .4, 15.1, .53, .6, 0x8a5a48, CLOTH); armchair(16.6, .2, -2.5, 0x8a4a34); picture(.9, .6, 17.06, 1.65, -.6, -PI / 2, 0x7f98a0, 0x4d6a44)
        # ---- quarto de solteiro
        rug(1.8, 1.2, 15.2, 3.6, 0, 0x5f6f4a); bed(.95, 2.05, 15.55, 2.2, 0, 0x6f8a56, two=False)
        for s in (-1, 1): cabinet(.42, .5, .38, 15.55 + s * .95, 1.35, 0, OAK, 1); table_lamp(15.55 + s * .95, .55, 1.35, 12)
        table(1.25, .55, .74, 15.3, 5.8, c=OAK); chair(15.3, 5.25, 0); round_(15.3, 5.2, .2); box(.3, .03, .22, 15.15, .76, 5.78, 0xd9ccb0, CLOTH, ry=.2); box(.2, .05, .16, 15.6, .77, 5.85, 0x3f5663, CLOTH, ry=-.3); lathe([(.06, 0), (.09, .16)], 7, 0x9a5a3c, PLAIN, 14.85, .74, 5.85); lathe([(.24, 0), (.05, .08), (.05, .5), (.26, .56)], 9, OAK, GRAIN, 14.1, 0, 5.75); round_(14.1, 5.75, .26); jar(14.05, .56, 5.75, 0x5f7f8a); armchair(16.65, 4.95, -2.3, 0x8a4a34); shelf_books(.9, 1.7, 14.0, 1.27, 0)
        # ---- quarto vermelho
        rug(1.8, 2.2, 14.9, 8.9, 0, 0x7a6a56); bed(1.45, 2.1, 16.0, 8.8, -PI / 2, 0x9a2f2c)
        for z_ in (7.6, 10.0): cabinet(.46, .52, .42, 16.85, z_, -PI / 2, OAK, 2); table_lamp(16.88, .57, z_, 14)
        cabinet(1.6, .85, .5, 15.6, 6.58, 0, OAK, 3, 2); box(.8, .7, .05, 15.6, 1.4, 6.36, 0x9fbcc4, PLAIN); jar(15.1, .9, 6.55, 0xa85a6a, .14); jar(15.25, .9, 6.6, 0x5f7f8a, .2, .04); cabinet(1.1, 1.85, .5, 14.2, 10.6, PI, 0x6d4c33, 1, 2)
        # ---- sala
        rug(3.1, 2.2, 8.3, 8.15, 0, 0x7d7458); table(1.6, .8, .45, 8.3, 8.1, c=0x6d4a30); lathe([(.09, 0), (.15, .1)], 9, 0xa8502f, PLAIN, 8.0, .455, 8.1); box(.34, .04, .24, 8.65, .475, 8.15, 0x3f5663, CLOTH, ry=.3); box(.3, .035, .22, 8.66, .512, 8.14, 0x8a3b2e, CLOTH, ry=.1); cyl(.035, .03, .09, 8.3, .5, 7.95, CREAM, 6, ink=False)
        sofa(8.3, 10.2, PI, 0x7d7a52); armchair(10.6, 8.0, -PI / 2 - .15, 0x8a7a4e); armchair(6.15, 10.1, 2.4, 0x8a3b2e)
        cabinet(.5, .6, .5, 5.75, 8.9, PI / 2, OAK, 1); table_lamp(5.75, .65, 8.9, 24); plant(5.85, 5.95, 1.35); shelf_books(1.5, 2.0, 8.0, 5.65, 0); picture(1.0, .7, 6.65, 1.7, 5.5, 0, 0xb08a5a, 0x4d5a3a)
        with at(13.0, 0, 9.35, -PI / 2): # piano
            box(1.45, 1.2, .42, 0, .6, -.05, 0x4a2f22); box(1.5, .06, .5, 0, 1.22, -.03, 0x3a241a); box(1.4, .12, .32, 0, .68, .28, 0x4a2f22); box(1.28, .03, .2, 0, .75, .31, 0xe8e2d0, PLAIN)
            for i in range(14): 
                if i % 7 not in (2, 6): box(.045, .04, .12, -.57 + i * .088, .775, .27, 0x15181a, PLAIN, ink=False)
            for s in (-1, 1): box(.08, .64, .1, s * .62, .32, .36, 0x3a241a)
            box(.5, .3, .02, 0, 1.0, .18, 0xe0d6bc, CLOTH, rx=-.2, ink=False); cyl(.035, .04, .2, .55, 1.35, 0, 0xe8dcc0, 6, ink=False); blob(.03, .05, .03, .55, 1.48, 0, 0xffc75a, GLOW, j=0); lamp(.55, 1.6, .15, 9, halo=.7); solid(-.75, -.3, .75, .42); uses.append(dict(k='piano', p=[round(float(v), 2) for v in world((0, .9, .4))], r=2.2, t=['Tocar piano', 'Tocar piano']))
            box(.7, .06, .32, 0, .48, .85, 0x5a2f28, CLOTH); [box(.05, .46, .05, a * .3, .23, .85 + b * .11, DARK, ink=False) for a in (-1, 1) for b in (-1, 1)]
        with at(13.2, 0, 2.6, -PI / 2): # relógio e cristaleira no corredor
            box(.5, 1.5, .3, 0, .75, 0, 0x5a3a26); box(.58, .46, .36, 0, 1.72, 0, 0x5a3a26); cyl(.17, .17, .03, 0, 1.72, .19, 0xe8dcc0, 12, rx=PI / 2); box(.02, .13, .02, 0, 1.77, .215, IRON, ink=False); box(.02, .1, .02, .035, 1.7, .215, IRON, rz=1.2, ink=False); box(.3, .9, .02, 0, .85, .155, 0x2a1c14, PLAIN); beam((0, 1.2, .175), (0, .62, .175), .02, BRASS, ink=False); cyl(.08, .08, .02, 0, .6, .18, BRASS, 9, rx=PI / 2); solid(-.3, -.2, .3, .2); uses.append(dict(k='_relogio', p=[round(float(v), 2) for v in world((0, 1.7, 0))]))
        cabinet(1.2, .9, .4, 9.8, 1.0 + .7, PI / 2, OAK, 2, 2); jar(9.8, .95, 1.4, 0x5f7f8a, .24, .06); plant(9.8, 1.95, .6, .95); rug(1.2, 3.2, 11.6, 3.4, 0, 0x7a3f34); picture(.7, .9, 9.6, 1.65, 4.75, PI / 2, 0x8a6a4a, 0x3a3026)
        for i in range(3): x_ = 12.0 + i * .28; box(.05, .06, .1, x_, 1.75, 10.86, DARK, ink=False)
        blob(.17, .4, .08, 12.0, 1.35, 10.78, 0x4d5a3a, CLOTH, ry=0); lathe([(.2, 0), (.11, .02), (.09, .13)], 8, 0x6b4e36, CLOTH, 12.56, 1.72, 10.75, rx=.5)
        for x_, z_, w_ in ((11.6, 3.2, 48), (9.2, 7.6, 55)): beam((x_, 2.68, z_), (x_, 2.2, z_), .02, IRON, ink=False); lathe([(.24, 0), (.1, .14)], 8, 0xffdc98, GLOW, x_, 2.06, z_, caps=False, j=0); lamp(x_, 1.95, z_, w_, halo=1.6)
        for x_, z_, w_ in ((14.7, -.9, 34), (15.2, 4.2, 26), (14.6, 9.0, 26), (9.6, -2.2, 34)): beam((x_, 2.68, z_), (x_, 2.4, z_), .02, IRON, ink=False); blob(.11, .09, .11, x_, 2.33, z_, 0xffdc98, GLOW, j=0); lamp(x_, 2.15, z_, w_, halo=1.2)
        # ---- varandas
        def deck(x0, z0, x1, z1): box(x1 - x0, .08, z1 - z0, (x0 + x1) / 2, -.06, (z0 + z1) / 2, 0x7a6246, PLANK, grain=2 if x1 - x0 > z1 - z0 else 0); box(x1 - x0, F - .1, z1 - z0, (x0 + x1) / 2, -F / 2 - .05, (z0 + z1) / 2, 0x2a211a, PLANK, skip=('+y', '-y'), ink=False); floor(x0, z0, x1, z1, -.02, 'madeira')
        deck(8.7, 11.1, 13.6, 13.3); deck(3.0, 5.5, 5.2, 11.0)
        for i, (x0, z0, x1, z1) in enumerate(((10.0, 13.3, 12.2, 13.65), (10.0, 13.65, 12.2, 14.0), (2.65, 6.5, 3.0, 8.5), (2.3, 6.5, 2.65, 8.5))): y = -.17 - .15 * (i % 2); box(x1 - x0, .07, z1 - z0, (x0 + x1) / 2, y, (z0 + z1) / 2, 0x7a6246, PLANK); box(x1 - x0 - .1, F + y - .02, z1 - z0 - .06, (x0 + x1) / 2, (y - F) / 2 - .02, (z0 + z1) / 2, 0x2a211a, PLAIN, skip=('-y', '+y'), ink=False); floor(x0, z0, x1, z1, y + .03, 'madeira')
        for x_, z_ in ((8.8, 13.2), (10.0, 13.2), (12.2, 13.2), (13.5, 13.2)): box(.14, 2.42, .14, x_, 1.2, z_, TRIM); round_(x_, z_, .1)
        for x_, z_ in ((3.1, 6.4), (3.1, 8.6), (3.1, 10.9)): box(.14, 2.3, .14, x_, 1.15, z_, TRIM); round_(x_, z_, .1)
        rail(8.8, 13.2, 10, 13.2); rail(12.2, 13.2, 13.5, 13.2); rail(8.8, 11.2, 8.8, 13.2); rail(13.5, 11.2, 13.5, 13.2); rail(3.1, 8.6, 3.1, 10.9); rail(3.1, 10.9, 5.2, 10.9); rail(3.1, 5.55, 3.1, 6.4)
        with at(4.4, 0, 9.9, 2.2): # cadeira de balanço
            chair(0, 0, 0, 0x8a6442); [beam((s * .18, .03, -.42), (s * .18, .03, .4), .05, DARK) for s in (-1, 1)]; round_(0, 0, .3)
        barrel(9.2, 11.6, .8); box(1.3, .06, .4, 13.0, .42, 11.9, OAK, ry=PI / 2); [box(.35, .42, .06, 13.0, .2, 11.9 + s * .5, OAK) for s in (-1, 1)]; solid(12.8, 11.2, 13.2, 12.6); lantern(9.95, 2.0, 13.0); lantern(3.3, 1.95, 8.75, 45); plant(12.55, 11.4, 1)
    # ---- entorno
    box(3.0, .42, .7, 7.3, .21, 11.75, 0x5a4634, PLANK, grain=0); box(2.85, .05, .56, 7.3, .43, 11.75, 0x3a2a1e, PLAIN); solid(5.8, 11.4, 8.8, 12.1)
    for i in range(16): x_ = 6.0 + i * .175; blob(.12, .16, .12, x_, .5, 11.75 + rnd(-.16, .16), 0x44603a, PLAIN); (blob(.05, .05, .05, x_, .68, 11.75 + rnd(-.16, .16), [0xb0483a, 0xc9a03a, 0xb87a9a][i % 3]) if i % 2 else None)
    for x_, z_, r in ((14.2, 12.0, .75), (15.9, 11.95, .85), (16.6, 12.2, .55)):
        for i in range(5): blob(r * rnd(.45, .7), r * rnd(.4, .6), r * rnd(.45, .7), x_ + rnd(-.45, .45) * r, r * .38, z_ + rnd(-.4, .4) * r, 0x3f5638, PLAIN, 0, rough=.15)
        round_(x_, z_, r * .8)
    crate(1.4, .7, .75, 5.75, -.55, c=0x8a6a48); solid(5.0, -.95, 6.5, -.15); barrel(6.75, -.6); barrel(2.45, 4.7, .95); crate(.6, .5, .5, 6.6, -2.2, c=PINE, ry=.2); round_(6.6, -2.2, .4); woodpile(1.6, 5, 6.75, -3.6, .6, PI / 2); solid(6.4, -4.4, 7.1, -2.8)
    with at(18.0, 0, 5.85): # gerador
        box(1.25, .1, 2.5, 0, .05, 0, 0x3a3f42, METAL); box(.7, .75, 1.0, 0, .5, -.55, 0x5a6b62, METAL); cyl(.3, .3, .9, 0, .5, .55, 0x7d878e, 10, METAL, rx=PI / 2); [cyl(.32, .32, .04, 0, .5, .25 + k * .3, IRON, 10, rx=PI / 2) for k in range(3)]; cyl(.05, .05, .7, .2, 1.2, -.8, IRON, 6, METAL); gear(.26, .06, 0, .55, -1.09, BRASS); box(.3, .22, .05, -.1, .62, -.02, 0x8f3a2c); cyl(.02, .02, .3, -.1, .98, -.5, IRON, 5, ink=False)
        for s in (-1, 1): beam((s * .55, .1, -1.15), (s * .55, .1, 1.15), .07, IRON, METAL); beam((s * .55, .1, 0), (s * .55, .95, 0), .05, IRON, METAL, ink=False)
        beam((-.55, .95, 0), (.55, .95, 0), .05, IRON, METAL, ink=False); solid(-.65, -1.25, .65, 1.25); uses.append(dict(k='_gerador', p=[round(float(v), 2) for v in world((0, .6, 0))])); blob(.03, .03, .03, -.1, .7, .01, 0xff5a3a, GLOW, j=0)
    beam((17.35, 1.3, 4.9), (17.6, .7, 5.0), .03, IRON, ink=False); barrel(18.0, 8.5); barrel(18.0, 9.4, .85); bucket(17.7, 10.2)
    woodpile(2.8, 7, 17.75, 2.1, .7, PI / 2); solid(17.4, .6, 18.15, 3.6); [box(.12, 1.9, .12, 18.45, .95, z_, OAK) for z_ in (.7, 3.5)]; [round_(18.45, z_, .1) for z_ in (.7, 3.5)]
    with into('roof'):
        a, b, r, x0, x1 = (-5.0, 3.08), (11.5, 3.08), (3.25, 7.25), 5.0, 17.55
        slope(x0, x1, r, b, .12, ROOF); slope(x0, x1, r, a, .12, ROOF); box(x1 - x0 + .1, .1, .36, (x0 + x1) / 2, 7.33, 3.25, 0x6a1f1c, METAL, grain=0)
        for z_ in (-5.0, 11.5): box(x1 - x0, .2, .07, (x0 + x1) / 2, 3.03, z_, 0x4c2a22, grain=0)
        for q in ((6.8, r, b, .3, .5), (14.6, r, b, .42, .6), (7.4, r, b, .8, .5), (15.6, r, b, .85, .4), (8.2, r, a, .5, .55), (13.4, r, a, .3, .5)): gash(*q)
        g = lambda z: 7.25 - .505 * abs(z - 3.25) - .1
        for x_, s in ((17.2, 1), (5.3, -1)):
            with at(x_, 0, 3.25, s * PI / 2): pts = [(-7.75, 3.15), (7.75, 3.15), (7.75, g(11)), (0, g(3.25)), (-7.75, g(11))]; prism(pts, .16, SID, PLANK, rot=True); box(.9, .9, .2, 0, 5.2, 0, 0xffc75a if s > 0 else 0x0d1216, GLOW, ink=True, j=0); box(1.1, .1, .28, 0, 4.72, 0, TRIM); box(1.1, .1, .28, 0, 5.68, 0, TRIM); [box(.1, .9, .28, k * .5, 5.2, 0, TRIM) for k in (-1, 1)]; box(.05, .9, .24, 0, 5.2, 0, TRIM, ink=False); box(.9, .05, .24, 0, 5.2, 0, TRIM, ink=False)
        for x_, z_, X_, Z_ in ((5.3, -4.5, 17.2, 11), (3, 0, 5.3, 5.4)): box(X_ - x_, .08, Z_ - z_, (x_ + X_) / 2, 3.2, (z_ + Z_) / 2, 0x6a563e, PLANK, skip=('+y', '+x', '-x', '+z', '-z'), ink=False)
        for x_ in range(6, 17, 2): box(.14, .14, 15.3, x_ + .3, 3.1, 3.25, 0x4a3626) 
        def leanto(z0, z1, ya, yb, xb):
            with at(5.25, 0, 0, -PI / 2): slope(z0, z1, (0, ya), (5.25 - xb, yb), .1, ROOF)
        leanto(-.3, 5.8, 4.15, 3.22, 2.55); leanto(5.8, 11.25, 3.12, 2.72, 2.6)
        for z_ in (0, 5.4): prism([(3, 3.1), (5.3, 3.1), (5.3, 4.05), (3, 3.3)], .14, SID, PLANK, z=z_, rot=True)
        slope(8.5, 13.8, (11.3, 3.2), (13.75, 2.78), .1, ROOF); box(5.1, .16, .12, 11.15, 2.76, 13.2, TRIM, grain=0); box(.12, .16, 5.4, 3.1, 2.7, 8.3, TRIM)
        box(.16, 2.65, .16, 5.45, 1.75, -4.35, TRIM); box(.2, .2, .2, 5.45, .3, -4.35, 0x6d6a66, STONE)
        with at(11.1, 4.45, 8.9): # água-furtada
            prism([(-1.15, 0), (1.15, 0), (1.15, 1.35), (0, 2.2), (-1.15, 1.35)], .12, SID, PLANK, rot=True); box(1.0, 1.0, .18, 0, .8, 0, 0xffc75a, GLOW, j=0); [box(.1, 1.2, .26, s * .55, .8, 0, TRIM) for s in (-1, 1)]; [box(1.25, .1, .26, 0, .8 + s * .55, 0, TRIM) for s in (-1, 1)]; box(.06, 1, .22, 0, .8, 0, TRIM, ink=False); box(1, .06, .22, 0, .8, 0, TRIM, ink=False)
            for s in (-1, 1): prism([(0, 0), (2.7, 1.35), (0, 1.35)], .1, SID, PLANK, x=s * 1.12, ry=PI / 2, rot=True)
            with at(0, 0, 0, PI / 2):
                for s in (-1, 1): slope(-.35, 4.4, (0, 2.3), (s * 1.5, 1.12), .1, ROOF, step=1.2)
        cyl(.13, .13, 2.6, 4.1, 4.9, .75, IRON, 8, METAL); lathe([(.24, 0), (.03, .2)], 8, IRON, METAL, 4.1, 6.25, .75)
    halos.append([17.45, 5.2, 3.25, 2.2, 'g'])
    for n, x_, z_, c_, o_, lt in (('porta_frente', 10.6, 11, 0, 1.75, (.25, .9, 0)), ('porta_lado', 5.3, 6.7, -PI / 2, 1.7, (.25, .7, 0))):
        with into(n, True): leaf_door(.98, 2.08, 0, 0, 0, 0x6b2f24)
        dyn.append(dict(n=n, p=[x_, F, z_], c=c_, o=c_ + o_, l=lt))
    solid(10.6, 10.9, 11.6, 11.1, 'porta_frente'); solid(5.2, 6.7, 5.4, 7.7, 'porta_lado')
    uses.append(dict(k='porta_frente', p=[11.1, 1.7, 11], r=2.6, t=['Abrir porta', 'Fechar porta'])); uses.append(dict(k='porta_lado', p=[5.3, 1.7, 7.2], r=2.4, t=['Abrir porta', 'Fechar porta']))

# ============================ CELEIRO ============================
def barn():
    LX, LZ, LOW = 6.5, 4.5, 3.4
    pf = lambda u: 7.3 - (abs(u) - 3) * (2.5 / 1.5) if abs(u) > 3 else 8.6 - abs(u) * (1.3 / 3)
    out, inn, tr = (PLANK, BRED), (PLANK, 0x7a4a36), 0xb5a893
    with at(BARN[0], 0, BARN[1], BARN[2]):
        K = dict(front=out, back=inn, t=.2, trim=tr)
        wall((-LX, LZ), (LX, LZ), LOW, [(3.2, 4.0, 1.5, 2.3, 'dark'), (9.0, 9.8, 1.5, 2.3, 'dark')], **K); wall((LX, LZ), (LX, -LZ), LOW, [(2.8, 6.2, 0, 3.2, 'door')], **K)
        wall((LX, -LZ), (-LX, -LZ), LOW, [(1.5, 2.4, 1.4, 2.3, 'win'), (3.2, 4.1, 1.4, 2.3, 'win'), (9.0, 9.8, 1.5, 2.3, 'dark')], sill=False, **K); wall((-LX, -LZ), (-LX, LZ), LOW, [(3.1, 5.9, 0, 3.0, 'door')], **K)
        box(13, .06, 9, 0, .0, 0, 0x8a7050, PLANK, grain=0, skip=('-y',), ink=False); floor(-LX, -LZ, LX, LZ, .03, 'madeira')
        for x in (-LX, LX):
            for z in (-LZ, LZ): box(.26, LOW, .26, x, LOW / 2, z, tr)
        with at(0, .03, 0):
            def stall(x0, x1, s, fill): # baia encostada na parede do lado s
                zi, zo = s * 1.75, s * 4.4
                for y in (.3, .62, .94): box(x1 - x0, .15, .06, (x0 + x1) / 2, y, zi, OAK)
                for x in (x0, x1):
                    box(.14, 1.35, .14, x, .67, zi, DARK); box(.09, 1.05, abs(zo - zi), x, .55, (zi + zo) / 2, OAK, PLANK); solid(x - .06, min(zi, zo), x + .06, max(zi, zo))
                solid(x0, zi - .06, x1, zi + .06)
                if fill == 'hay': haypile((x1 - x0) * .44, .55, 1.05, (x0 + x1) / 2, s * 3.1); haypile(.5, .5, .6, x0 + .7, s * 3.7)
                if fill == 'bales': 
                    for i, (a, y, b, r) in enumerate(((-.5, 0, 0, 0), (.6, 0, .05, .06), (-.45, 0, -.66, 0), (.65, 0, -.62, 0), (-.4, .46, -.1, .1), (.55, .46, -.4, -.08), (.05, .92, -.3, .2))): bale((x0 + x1) / 2 + a, y, s * 3.3 + b, r)
            stall(-5.9, -3.7, -1, 'bales'); stall(-3.7, -1.5, -1, 'hay'); stall(-1.5, .7, -1, 'hay')
            stall(-4.0, -2.0, 1, None); stall(-2.0, .0, 1, 'hay'); barrel(-5.9, 3.9); barrel(-5.1, 4.0, .95); barrel(-5.8, 3.0, .85); bucket(-3.4, 3.2); beam((-2.6, 0, 4.2), (-2.4, 1.6, 4.35), .045, PINE)
            cart(1.5, 3.1, 2.0, 'junk'); wheel(.5, .5, .5, 4.25, ry=.0); gear(.28, .07, 2.6, .28, 4.2, 0x8a5a3a, rx=-.3)
            for a, y, b, r in ((4.1, 0, 3.8, 0), (5.2, 0, 3.75, .1), (4.2, 0, 3.05, -.1), (5.3, 0, 3.05, 0), (4.6, .46, 3.6, .3), (5.4, .46, 3.4, 1.5)): bale(a, y, b, r)
            solid(3.5, 2.7, 6.0, 4.3)
            # ---- oficina de bugigangas
            table(3.0, .85, .9, 3.0, -3.85, c=0x7a5a3a, t=.08); table(1.5, .8, .9, 5.35, -3.9, c=0x6d5034, t=.08); table(1.5, .75, .88, 5.8, -2.45, PI / 2, c=0x7a5a3a, t=.08)
            Y = .91; C = [BRASS, 0x4f8a88, 0x9a4a30, STEEL, 0xa5623a, 0x5f6f7a]
            for i, (x, z, r) in enumerate(((1.75, -3.6, .15), (2.05, -3.75, .1), (3.55, -3.55, .13), (4.2, -3.7, .09), (5.0, -3.6, .14))): gear(r, .04, x, Y + .03, z, C[i % 6], rx=PI / 2)
            gear(.24, .05, 1.85, Y + .22, -4.15, BRASS, rx=-.15); gear(.16, .05, 2.2, Y + .15, -4.18, 0x9a4a30, rx=-.15)
            with at(2.65, Y, -4.0): # rádio aberto
                box(.5, .34, .24, 0, .17, 0, 0x6d4028); cyl(.1, .1, .03, -.12, .19, .13, 0xcfae6a, 9, rx=PI / 2); box(.14, .08, .02, .13, .24, .125, 0xffb45a, GLOW, ink=False, j=0); [cyl(.025, .025, .03, .08 + k * .1, .1, .135, BRASS, 6, rx=PI / 2, ink=False) for k in range(2)]; beam((.2, .34, -.05), (.34, .8, -.05), .012, STEEL, ink=False)
            with at(3.3, Y, -4.05): # gramofone
                box(.32, .16, .32, 0, .08, 0, 0x5a3a26); cyl(.14, .14, .02, 0, .175, 0, 0x15181a, 10); lathe([(.02, 0), (.05, .16), (.12, .3), (.24, .38)], 9, BRASS, PLAIN, .03, .24, -.08, rx=.9, caps=False); lathe([(.235, .375), (.11, .29), (.02, .05)], 9, 0x7a5a2a, PLAIN, .03, .24, -.08, rx=.9, caps=False, ink=False)
            with at(3.85, Y, -3.95): # caldeirinha de cobre
                lathe([(.13, 0), (.16, .08), (.16, .28), (.09, .38), (.03, .42)], 9, 0xb5683a, METAL); beam((.03, .4, 0), (.24, .5, 0), .03, 0xb5683a, ink=False); beam((.24, .5, 0), (.3, .02, .05), .03, 0xb5683a, ink=False); cyl(.05, .05, .03, 0, .18, .16, CREAM, 8, rx=PI / 2)
            with at(5.0, Y, -4.05): # robozinho de lata
                box(.2, .22, .16, 0, .3, 0, 0x4f8a88, METAL); box(.15, .13, .13, 0, .49, 0, STEEL, METAL); [cyl(.022, .022, .02, s * .035, .5, .07, 0xffd070, 6, GLOW, rx=PI / 2, ink=False, j=0) for s in (-1, 1)]; [box(.06, .19, .07, s * .055, .095, 0, STEEL, METAL) for s in (-1, 1)]; [beam((s * .1, .38, 0), (s * .19, .2, .06), .04, STEEL, METAL) for s in (-1, 1)]; beam((0, .55, 0), (0, .64, 0), .012, IRON, ink=False); blob(.02, .02, .02, 0, .65, 0, RED)
            with at(5.6, Y, -4.0, -.3): # relógios desmontados
                cyl(.16, .16, .06, 0, .17, 0, BRASS, 12, rx=PI / 2 - .15); cyl(.13, .13, .02, 0, .175, .035, 0xe8dcc0, 12, rx=PI / 2 - .15, ink=False); box(.015, .1, .01, 0, .21, .05, IRON, ink=False); [cyl(.03, .03, .03, s * .09, .345, -.02, BRASS, 6) for s in (-1, 1)]
            for i in range(8): jar(5.95 + (i % 2) * .16 - .15, Y - .02, -1.85 - i * .16, [0x4f8a88, 0xb5653a, 0x7a9a5a, 0xc9b58a][i % 4], rnd(.1, .2), .055)
            with at(5.8, Y - .02, -2.6): box(.36, .1, .5, 0, .05, .2, IRON, METAL); box(.14, .16, .12, 0, .16, .34, 0x4f6a78, METAL); box(.14, .16, .1, 0, .16, .14, 0x4f6a78, METAL); beam((-.18, .15, .02), (.18, .15, .02), .02, STEEL, ink=False)
            for i in range(9): x = 1.8 + R.random() * 3.6; blob(.03, .025, .03, x, Y + .01, -3.55 + rnd(-.08, .2), C[i % 6]); 
            for i in range(5): beam((1.9 + i * .7, Y + .015, -3.5), (2.1 + i * .7 + rnd(-.1, .1), Y + .015, -3.62 + rnd(-.1, .1)), .02, STEEL, METAL, ink=False)
            for i in range(4): # molas e fios
                x = 2.35 + i * 1.05
                for k in range(5): cyl(.045, .045, .012, x, Y + .02 + k * .025, -3.65, [0x9a4a30, STEEL][i % 2], 7, ink=False)
            box(4.3, 1.05, .05, 3.95, 1.95 + .55, -4.33, 0x5a4430, PLANK, grain=0) # painel de ferramentas
            for i in range(12):
                x = 1.95 + i * .36; y = 2.55 + (i % 3) * .08; box(.03, .34, .03, x, y, -4.28, PINE, ink=False); box([.16, .05, .12][i % 3], [.06, .16, .1][i % 3], .035, x, y + .18, -4.28, STEEL, METAL)
            for i in range(3): wheel(.24, 2.2 + i * 1.7, 3.08, -4.28, 0x4a4f52, n=9, t=.04)
            # peças pelo chão
            for x, z, r, c in ((1.3, -2.2, .24, 0x8a5a3a), (1.75, -2.75, .17, BRASS), (2.6, -2.0, .2, 0x4f8a88), (3.6, -2.5, .26, STEEL), (4.4, -1.9, .15, 0x9a4a30)): gear(r, .06, x, .04, z, c, rx=PI / 2)
            gear(.45, .09, 1.05, .45, -4.15, 0x7a5a3a, rx=-.18, n=12); cyl(.2, .2, .06, 2.75, .5, -2.75, OAK, 9); [beam((2.75 + .14 * math.cos(k * 2.1), 0, -2.75 + .14 * math.sin(k * 2.1)), (2.75, .5, -2.75), .04, DARK, ink=False) for k in range(3)]; round_(2.75, -2.75, .2)
            crate(.55, .4, .45, 4.4, -2.75, c=0x8a6a48, ry=.4); gear(.18, .05, 4.35, .42, -2.7, BRASS, rx=1.0); pot(4.5, .28, -2.85, 0x4f8a88, .1, .14); round_(4.4, -2.75, .35); bucket(1.15, -1.35, 0, 0x9a4a30); barrel(6.05, -1.45, .7)
            for a, b in (((1.1, 3.1, -4.2), (2.6, 2.75, -3.0)), ((2.6, 2.75, -3.0), (4.4, 2.95, -2.9)), ((4.4, 2.95, -2.9), (6.2, 3.2, -4.0))): # varal de lâmpadas
                beam(a, b, .015, IRON, ink=False)
                for k in (.25, .6, .95): q = [a[i] + (b[i] - a[i]) * k for i in range(3)]; blob(.045, .06, .045, q[0], q[1] - .07, q[2], 0xffce7a, GLOW, j=0); halos.append([*[round(float(v), 2) for v in world((q[0], q[1] - .07, q[2]))], .5, 'g'])
            lamp(2.6, 2.4, -3.0, 40); lamp(4.6, 2.5, -2.9, 40)
            lantern(-1.0, 3.2, 0, 60); beam((-1.0, 3.72, 0), (-1.0, 4.6, 0), .02, IRON, ink=False)
            for x in (-3.9, 1.0):
                for z in (-1.75, 1.75): box(.2, 3.4, .2, x, 1.7, z, OAK); round_(x, z, .16)
        # do lado de fora
        for x, z in ((.6, 5.0), (1.3, 5.3), (.0, 5.6)): barrel(x, z, 1)
        crate(1.1, .55, .7, 3.0, 5.2, fill='hay'); crate(.8, .4, .6, 4.7, 5.2, fill='hay'); solid(2.4, 4.8, 3.6, 5.6); solid(4.3, 4.9, 5.1, 5.5); haypile(1.6, .32, .9, 1.2, 6.6); haypile(.9, .3, .6, 3.2, 6.3); barrel(7.0, 4.2, .85)
        cart(-1.6, -6.2, PI / 2, 'hay')
        for a, b, y in ((-4.6, -5.3, 0), (-3.4, -5.3, 0), (-4.5, -5.95, 0), (-3.4, -5.95, 0), (-4.0, -5.6, .46)): bale(a, y, b, 0)
        solid(-5.2, -6.3, -2.8, -4.9)
        for x, z, c in ((7.0, -3.0, 0x9a8a68), (7.15, -3.6, 0x8a7a5a), (6.95, -4.1, 0x9a8a68)): blob(.32, .3, .26, x, .2, z, c, CLOTH, 1, rough=.08)
        barrel(7.1, -4.8, .75); lantern(6.95, 2.9, -4.0); beam((6.5, 3.42, -4.0), (7.0, 3.42, -4.0), .06, DARK)
        for n, z, s, xx, w, h, cl, op in (('celeiro_a', 1.7, 1, 6.62, 1.7, 3.12, PI / 2, -1.9), ('celeiro_b', -1.7, -1, 6.62, 1.7, 3.12, PI / 2, 1.9), ('fundos_a', 1.4, -1, -6.62, 1.4, 2.92, -PI / 2, 1.75), ('fundos_b', -1.4, 1, -6.62, 1.4, 2.92, -PI / 2, -1.75)):
            with into(n, True):
                box(w - .03, h, .08, s * w / 2, h / 2, 0, BRED, PLANK, grain=1)
                for y in (.1, h - .1): box(w - .03, .17, .14, s * w / 2, y, 0, tr)
                for u in (.1, w - .12): box(.16, h, .14, s * u, h / 2, 0, tr)
                beam((s * .15, .2, 0), (s * (w - .15), h - .2, 0), .11, tr); beam((s * (w - .15), .2, .01), (s * .15, h - .2, .01), .11, tr)
            p = world((xx, .04, z)); dyn.append(dict(n=n, p=[round(float(v), 3) for v in p], c=BARN[2] + cl, o=BARN[2] + cl + op, l=(.3, .35, 0)))
        solid(6.4, -1.7, 6.7, 1.7, 'celeiro_a'); solid(-6.7, -1.4, -6.4, 1.4, 'fundos_a')
        uses.append(dict(k='celeiro_a', also='celeiro_b', open=1, p=[round(float(v), 2) for v in world((6.5, 1.6, 0))], r=4.2, t=['Abrir celeiro', 'Fechar celeiro'])); uses.append(dict(k='fundos_a', also='fundos_b', p=[round(float(v), 2) for v in world((-6.5, 1.6, 0))], r=3.6, t=['Abrir porta dos fundos', 'Fechar porta dos fundos']))
        with into('roof'):
            for z in (LZ, -LZ): box(13, 1.4, .18, 0, 4.1, z, BRED, PLANK, grain=1, mats={('-z' if z > 0 else '+z'): (PLANK, 0x7a4a36)})
            for x, s in ((LX, 1), (-LX, -1)):
                with at(x, 0, 0, s * PI / 2):
                    prism([(-4.5, LOW), (4.5, LOW), (4.5, 4.8), (3, 7.3), (0, 8.6), (-3, 7.3), (-4.5, 4.8)], .18, BRED, PLANK); box(1.1, 1.25, .24, 0, 6.0, 0, 0x0d1216, GLOW, j=0); [box(.13, 1.5, .32, k * .6, 6.0, 0, tr) for k in (-1, 1)]; [box(1.35, .13, .32, 0, 6.0 + k * .68, 0, tr) for k in (-1, 1)]; box(9, .16, .26, 0, 4.5, 0, 0x6a201c); [box(.2, 1.5, .26, k * 4.45, 4.1, 0, tr) for k in (-1, 1)]
                    for a, b, q in ((3.2, 4.0, .25), (2.7, 5.9, .3), (-3.5, 5.0, .25)): prism([(a - q * .5, b - q), (a + q * .4, b - q * .8), (a + q * .6, b + .3 * q), (a, b + q * 1.3), (a - q * .6, b + .2 * q)], .24, 0x07090b, GLOW, ink=True, j=0)
            q = [(4.95, 4.25), (3.05, 7.42), (0, 8.75), (-3.05, 7.42), (-4.95, 4.25)]
            for a, b in ((q[1], q[0]), (q[2], q[1]), (q[2], q[3]), (q[3], q[4])): slope(-6.95, 7.05, a, b, .12, TIN)
            box(14.1, .1, .34, .05, 8.84, 0, 0x3a424b, METAL, grain=0)
            for a in ((3.5, q[2], q[1], .6, .55), (-1.5, q[2], q[1], .5, .4), (1.0, q[1], q[0], .5, .6), (-4, q[1], q[0], .35, .5), (2, q[2], q[3], .5, .6)): gash(*a)
            for x in (-3.9, 1.0, 5): box(.2, .2, 9, x, 4.5, 0, OAK); beam((x, 4.5, -3.4), (x, 7.2, -2.8), .16, OAK); beam((x, 4.5, 3.4), (x, 7.2, 2.8), .16, OAK)
        # silo
        with at(-2.4, 0, 6.6):
            lathe([(1.8, 0), (1.8, 6.4)], 14, 0x8a2f28, PLANK, caps=False); [lathe([(1.84, y), (1.84, y + .09)], 14, 0x3a2f2c, PLAIN, caps=False) for y in (.4, 1.9, 3.4, 4.9, 6.2)]
            lathe([(2.0, 6.35), (1.75, 7.1), (1.05, 7.7), (.25, 7.95), (.2, 8.15)], 14, 0x8a949c, METAL); round_(0, 0, 1.95)
            for s in (-1, 1): beam((1.9 * math.sin(2.4) + s * .16, 0, 1.9 * math.cos(2.4) - s * .16), (1.9 * math.sin(2.4) + s * .16, 6.3, 1.9 * math.cos(2.4) - s * .16), .04, IRON, ink=False)
            for k in range(16): y = .3 + k * .38; beam((1.9 * math.sin(2.4) - .16, y, 1.9 * math.cos(2.4) + .16), (1.9 * math.sin(2.4) + .16, y, 1.9 * math.cos(2.4) - .16), .03, IRON, ink=False)

# ============================ FERRARIA ============================
def forge():
    X, Z, H = 3.25, 3.75, 2.35; ST = (STONE, 0x7d7b78); si = (STONE, 0x85807a)
    with at(FORGE[0], 0, FORGE[1], FORGE[2]):
        K = dict(front=ST, back=si, t=.42, trim=None, topcol=0x8d8a86)
        wall((-X, Z), (X, Z), H, [(1.0, 2.8, 0, H, 'open')], **K); wall((X, Z), (X, -Z), H, [(2.75, 4.75, 0, H, 'open')], **K); wall((X, -Z), (-X, -Z), H, (), **K); wall((-X, -Z), (-X, Z), H, [(1.6, 2.5, 1.3, 1.95, 'open')], **K)
        box(2 * X, .05, 2 * Z, 0, .0, 0, 0x7d776c, FLAG, skip=('-y',), ink=False); floor(-X, -Z, X, Z, .025, 'pedra')
        with at(-1.45, 0, -2.75): # forno
            c = 0x77706a
            box(2.1, .85, 1.5, 0, .42, 0, c, STONE); box(.5, .95, 1.4, -.8, 1.32, -.05, c, STONE); box(.5, .95, 1.4, .8, 1.32, -.05, c, STONE); box(2.1, .75, 1.4, 0, 2.17, -.05, c, STONE, taper=.8); box(1.1, 3.9, .95, 0, 4.4, -.2, c, STONE); box(1.1, .95, .2, 0, 1.32, -.65, 0x2a2320, STONE)
            for s in (-1, 1): prism([(s * .56, 1.42), (s * .56, 1.82), (s * .16, 1.82)], 1.38, c, STONE, z=-.05)
            for i in range(5): a = (i - 2) * .42; box(.26, .2, .16, .68 * math.sin(a), 1.12 + .68 * math.cos(a) * .95, .68, 0x918a80, STONE, rz=-a)
            box(2.25, .09, .3, 0, .88, .74, 0x918a80, STONE)
            for a in ((-.6, 0), (.6, 0)): box(.18, .22, 1.2, a[0], 6.4, -.2, 0x8d8a86, STONE)
            for s in (-1, 1): box(1.35, .22, .18, 0, 6.4, -.2 + s * .55, 0x8d8a86, STONE)
            box(1.0, .1, 1.1, 0, .9, 0, 0xff5a14, GLOW, ink=False, j=0)
            for i in range(20): blob(rnd(.06, .13), rnd(.05, .1), rnd(.06, .13), rnd(-.42, .42), .98, rnd(-.45, .5), 0x1b1512 if i % 3 else 0xff8a2a, GLOW if i % 3 == 0 else PLAIN, j=0)
            box(.6, .34, .1, 0, .3, .76, 0x1d1a18, PLAIN); woodpile(.5, 2, 0, .72, .3, y=.14, r=.06); solid(-1.1, -.8, 1.1, .85)
            lamp(0, 1.45, .2, 95, 'b', r=.16); lamp(0, 1.35, 1.15, 60, 'b', r=.2); uses.append(dict(k='_fogo', p=[round(float(v), 3) for v in world((0, .95, .1))], ry=FORGE[2])); uses.append(dict(k='_fumaca', p=[round(float(v), 2) for v in world((0, 6.6, -.2))]))
            beam((-1.0, 1.05, .8), (-.25, 1.0, .3), .03, IRON, METAL, ink=False); beam((-.25, 1.0, .3), (-.05, 1.0, .12), .032, 0xff9a3a, GLOW, ink=False)
        # fole
        with at(.95, 0, -2.75, -.25):
            for s in (-1, 1): box(.08, .95, .08, s * .32, .47, -.35, DARK); box(.08, .8, .08, s * .32, .4, .5, DARK)
            box(.8, .08, 1.1, 0, .82, .05, DARK); P = [(0, .85), (-.36, .3), (-.38, -.25), (-.12, -.6), (.12, -.6), (.38, -.25), (.36, .3)]
            for i, (y, s, c) in enumerate(((.9, 1, 0x8a5a38), (.98, .9, 0x4a2f22), (1.05, .94, 0x5a3626), (1.12, .9, 0x4a2f22))): prism([(a * s, b * s) for a, b in P], .07, c, CLOTH if i else GRAIN, y=y, z=.05, rx=-PI / 2)
            beam((0, 1.0, -.5), (-1.05, .95, -.75), .07, IRON, METAL); solid(-.45, -.6, .45, .95); uses.append(dict(k='fole', p=[round(float(v), 2) for v in world((0, 1.1, .3))], r=2.6, t=['Soprar o fole', 'Soprar o fole']))
        # lâmina superior do fole: gira ao soprar
        with into('fole', True): prism([(0, .85), (-.36, .3), (-.38, -.25), (-.12, -.6), (.12, -.6), (.38, -.25), (.36, .3)], .05, 0x9a6a42, GRAIN, z=0, rx=-PI / 2, x=0, y=0); [box(.05, .02, .05, a, .03, b, BRASS, PLAIN, ink=False) for a, b in ((-.25, 0), (.25, 0), (0, -.45))]; beam((0, .04, .1), (0, .1, 1.15 - .1), .05, OAK)
        with at(.95, 0, -2.75, -.25): p = world((0, 1.18, .05))
        dyn.append(dict(n='fole', p=[round(float(v), 3) for v in p], c=FORGE[2] - .25, o=FORGE[2] - .25, l=(.2, .3, .5)))
        anvil(-.35, 1.0, .35); bucket(.5, .2); barrel(-2.65, -1.7, .8); cyl(.24, .24, .012, -2.65, .74, -1.7, 0x5f8594, 9, ink=False)
        for i in range(34): a, r = rnd(6.3), rnd(.62); blob(*(rnd(.1, .19),) * 3, -2.55 + r * math.cos(a) * .8, .08 + (.62 - r) * .75, .75 + r * math.sin(a), 0x1f2226, PLAIN, 0, rough=.2)
        round_(-2.55, .75, .6)
        # bancadas
        def bench(w, x, z, ry):
            table(w, .75, .86, x, z, ry, 0x7a5a3a, .09)
            with at(x, .86, z, ry):
                for i in range(6): u = -w / 2 + .2 + i * (w - .4) / 5; beam((u, .02, -.2), (u + rnd(-.1, .1), .02, .16), .035, OAK, ink=False); box([.14, .06, .1][i % 3], .05, [.07, .16, .1][i % 3], u, .03, -.2, STEEL, METAL)
                box(.62, .012, .06, .1, .012, .27, 0xaab4ba, METAL, ry=.06); box(.05, .03, .16, -.22, .015, .29, BRASS, ry=.06)
        bench(1.8, 2.55, 2.1, -PI / 2); bench(1.6, 1.25, 3.05, PI)
        with at(2.5, .87, 2.75): box(.16, .2, .14, 0, .1, 0, 0x4f5a62, METAL); box(.24, .1, .08, 0, .22, 0, 0x4f5a62, METAL)
        # ferramentas na parede
        def tools(n, x, z, ry, w):
            with at(x, 0, z, ry):
                box(w, .1, .05, 0, 1.95, 0, DARK); box(w, .08, .05, 0, 1.35, 0, DARK)
                for i in range(n):
                    u = -w / 2 + .12 + i * (w - .24) / (n - 1); k = i % 5; L_ = rnd(.42, .62); box(.03, L_, .03, u, 1.9 - L_ / 2, .05, OAK if k != 2 else STEEL, ink=False)
                    if k == 0: box(.2, .09, .09, u, 1.86 - L_, .06, STEEL, METAL)
                    elif k == 1: beam((u, 1.9 - L_, .05), (u - .07, 1.7 - L_, .05), .025, STEEL, ink=False); beam((u, 1.9 - L_, .05), (u + .07, 1.7 - L_, .05), .025, STEEL, ink=False)
                    elif k == 2: prism([(-.035, 0), (.035, 0), (.035, .5), (0, .6), (-.035, .5)], .015, 0xaab4ba, METAL, x=u, y=.95, z=.06); box(.15, .03, .03, u, 1.56, .06, BRASS)
                    elif k == 3: cyl(.11, .11, .02, u, 1.82 - L_, .06, IRON, 8, METAL, rx=PI / 2)
                    else: box(.13, .17, .02, u, 1.83 - L_, .06, IRON, METAL)
        tools(8, 1.7, -3.5, 0, 2.6); tools(6, 3.0, -2.55, -PI / 2, 1.7); tools(6, -3.0, 2.4, PI / 2, 1.7)
        crate(.75, .4, .5, -2.6, 3.0, c=0x6d5034); [beam((-2.9 + i * .12, .2, 3.0), (-2.85 + i * .12, 1.0 + rnd(.3), 3.3), .035, [STEEL, 0x6a4a3a][i % 2], METAL, ink=False) for i in range(6)]; round_(-2.6, 3.0, .45)
        lantern(1.0, 2.35, .9, 40, 1.8); beam((1.0, 2.8, .9), (1.0, 3.4, .9), .02, IRON, ink=False)
        # estrutura de madeira
        for x in (-X, X):
            for z in (-Z, 0 if x < 0 else -1.05, Z): box(.24, .5, .24, x, H + .25, z, OAK)
        box(.24, H + .5, .24, X, (H + .5) / 2, 1.05, OAK); box(.24, H + .5, .24, X, (H + .5) / 2, -1.05, OAK); [box(.24, H + .5, .24, x, (H + .5) / 2, Z, OAK) for x in (-2.3, -.4)]
        with into('roof'):
            a, b, r = (-4.05, 2.72), (4.05, 2.72), (0, 5.35)
            with at(0, 0, 0, PI / 2):
                for q in (a, b):
                    for i in range(6): # fiadas de telha de madeira, sobrepostas
                        f0, f1 = i / 6, (i + 1.12) / 6; P0 = (r[0] + (q[0] - r[0]) * f0, r[1] + (q[1] - r[1]) * f0 + .02); P1 = (r[0] + (q[0] - r[0]) * f1, r[1] + (q[1] - r[1]) * f1 + .09); slope(-4.35, 4.35, P0, P1, .07, 0x7a6450, SHINGLE, step=1.45)
                box(8.8, .14, .32, 0, 5.46, 0, 0x4a3a2e, grain=0); gash(-1.6, r, b, .5, .5); gash(1.5, r, a, .55, .5); gash(2.4, r, b, .3, .35)
            for z in (-Z, 0, Z): box(6.9, .22, .22, 0, H + .55, z, OAK); beam((-3.4, 2.95, z), (0, 5.2, z), .2, OAK); beam((3.4, 2.95, z), (0, 5.2, z), .2, OAK); box(.18, 2.2, .18, 0, 4.0, z, OAK); beam((0, 3.2, z), (-1.5, 4.1, z), .14, OAK); beam((0, 3.2, z), (1.5, 4.1, z), .14, OAK)
            for x in (-X, X): box(.22, .22, 7.8, x, H + .55, 0, OAK)
        # puxado de lenha e entorno
        with at(-X - .2, 0, -1.6, -PI / 2):
            for x in (-1.5, 1.5): box(.16, 1.9, .16, x, .95, 1.75, OAK); round_(x, 1.75, .12)
            slope(-1.8, 1.8, (0, 2.5), (2.05, 1.85), .09, 0x6d5a48, SHINGLE); woodpile(2.7, 7, 0, .55, .8); solid(-1.4, .1, 1.4, 1.0); [beam((-1.3 + k * .5, 0, 1.45), (-1.25 + k * .5, 1.5, 1.05), .06, PINE) for k in range(3)]
        with at(-X - .75, 0, 2.3, PI / 2): woodpile(2.4, 4, 0, 0, .8, r=.12); solid(-1.2, -.45, 1.2, .45)
        barrel(X + .75, 2.7); barrel(X + .7, 3.5, .9); woodpile(1.1, 3, X + .7, -3.2, .6); box(.12, 2.6, .12, X + .6, 1.3, 1.7, OAK); beam((X + .6, 2.5, 1.7), (X + 1.2, 2.5, 1.7), .07, OAK); round_(X + .6, 1.7, .12); lantern(X + 1.1, 1.98, 1.7)
        haypile(.35, .25, .35, 2.6, -4.4)

# ============================ ÁREA EXTERNA ============================
def outside():
    with at(*[px(105, 500)[0], 0, px(105, 500)[1]]): # poço
        for i in range(12):
            a = i / 12 * 2 * PI
            for k in range(3): box(.5, .26, .24, .92 * math.sin(a + k % 2 * .26), .13 + k * .26, .92 * math.cos(a + k % 2 * .26), 0x858079, STONE, ry=a + k % 2 * .26)
        cyl(.82, .82, .02, 0, .3, 0, 0x2f5262, 12, ink=False); round_(0, 0, 1.12)
        for s in (-1, 1): box(.14, 2.3, .14, s * 1.05, 1.15, 0, OAK)
        cyl(.08, .08, 2.3, 0, 1.75, 0, DARK, 7, GRAIN, rz=PI / 2); beam((1.15, 1.75, 0), (1.3, 1.45, .12), .05, IRON); beam((0, 1.7, .08), (0, 1.05, .08), .02, 0xb09a6a, ink=False); bucket(0, .08, .78, 0x7a5a3c)
        slope(-1.35, 1.35, (0, 2.85), (.95, 2.15), .08, 0x7a6450, SHINGLE); slope(-1.35, 1.35, (0, 2.85), (-.95, 2.15), .08, 0x7a6450, SHINGLE); bucket(1.4, .7)
    with at(px(648, 222)[0], 0, px(648, 222)[1]): # moinho
        C = 0x6a5844; q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; ys = [0, 2.4, 4.6, 6.6, 8.4, 10]; p = lambda a, y: (a[0] * (1.45 - 1.2 * y / 10), y, a[1] * (1.45 - 1.2 * y / 10))
        for k in range(4):
            a, b = q[k], q[(k + 1) % 4]; beam(p(a, 0), p(a, 10), .15, C); round_(a[0] * 1.45, a[1] * 1.45, .15)
            for i in range(5):
                beam(p(a, ys[i]), p(b, ys[i + 1]), .06, C, ink=False); beam(p(b, ys[i]), p(a, ys[i + 1]), .06, C, ink=False)
                if i: beam(p(a, ys[i]), p(b, ys[i]), .09, C)
        box(1, .12, 1, 0, 10.05, 0, DARK, PLANK)
        with at(0, 10.75, 0, .5):
            box(.36, .4, 1.0, 0, 0, 0, 0x4a545c, METAL); cyl(.09, .09, .8, 0, -.45, 0, IRON, 6); beam((0, 0, -.4), (0, 0, -2.8), .08, IRON, METAL); prism([(1.8, -.15), (3.4, -.7), (3.1, 0), (3.4, .7), (1.8, .15)], .05, 0x5f6b74, METAL, ry=PI / 2); w = world((0, 0, .7))
    with into('rotor', True):
        cyl(.22, .22, .28, 0, 0, 0, IRON, 9, METAL, rx=PI / 2)
        for i in range(18):
            with at(rz=i / 18 * 2 * PI): prism([(-.12, .85), (.12, .85), (.32, 2.5), (-.32, 2.5)], .03, 0x7a858d if i % 5 else 0x5f6970, METAL, ry=.45); box(.035, 2.2, .035, 0, 1.1, -.05, IRON, ink=False)
        for r in (.95, 2.15):
            for i in range(18): a, b = i / 18 * 2 * PI, (i + 1) / 18 * 2 * PI; beam((r * math.cos(a), r * math.sin(a), -.06), (r * math.cos(b), r * math.sin(b), -.06), .04, IRON, ink=False)
    dyn.append(dict(n='rotor', p=[round(float(v), 3) for v in w], c=.5, o=.5, l=(.8, 0, 0)))
    # caminhonete (frente para -x local)
    with at(*[px(487, 545)[0], 0, px(487, 545)[1]], 1.07):
        C, KK, RU = 0x7d7a66, 0x1d2022, 0x8a5030
        box(5.0, .2, 1.4, 0, .55, 0, KK, PLAIN)
        for x in (-1.65, 1.6):
            for z in (-1, 1): cyl(.42, .42, .28, x, .42, z * .84, 0x1b1d1f, 14, rx=PI / 2); cyl(.22, .22, .3, x, .42, z * .84, 0xa8a594, 9, METAL, rx=PI / 2); cyl(.08, .08, .32, x, .42, z * .84, 0x5f5b50, 6, rx=PI / 2, ink=False)
        prism([(-2.5, .62), (-.75, .62), (-.75, 1.42), (-1.6, 1.4), (-2.35, 1.26), (-2.5, 1.05)], 1.2, C, METAL); prism([(-2.3, 1.27), (-.8, 1.42), (-.8, 1.5), (-2.2, 1.36)], .5, C, METAL)
        for z in (-1, 1):
            P = [(-2.5, .62), (-2.42, .95), (-2.1, 1.08), (-1.3, 1.08), (-.95, .85), (-.8, .5)]
            for a, b in zip(P, P[1:]): beam((*a, z * .84), (*b, z * .84), .07, C, METAL, w=.36)
            P = [(1.0, .6), (1.12, .95), (1.4, 1.05), (1.85, 1.05), (2.1, .9), (2.2, .6)]
            for a, b in zip(P, P[1:]): beam((*a, z * .9), (*b, z * .9), .07, C, METAL, w=.28)
            box(1.6, .06, .26, .05, .48, z * .85, 0x4a4a42, METAL)
        box(1.55, .85, 1.62, -.05, 1.02, 0, C, METAL); prism([(-.8, 1.42), (.72, 1.42), (.62, 2.02), (-.42, 2.02)], 1.42, 0x3a5058, GLOW, j=0); prism([(-.5, 2.0), (.72, 2.0), (.6, 2.13), (-.36, 2.13)], 1.54, C, METAL)
        for z in (-1, 1): beam((-.82, 1.43, z * .74), (-.45, 2.02, z * .72), .08, C, METAL); beam((.72, 1.43, z * .74), (.64, 2.02, z * .72), .1, C, METAL); beam((-.1, 1.43, z * .74), (-.1, 2.02, z * .72), .05, C, METAL); box(.03, .75, .02, -.62, 1.02, z * .815, KK, ink=False); box(.16, .04, .04, .4, 1.25, z * .83, STEEL, METAL); box(.5, .16, .02, .3, .75, z * .815, RU, METAL, ink=False); box(.1, .18, .14, -.75, 1.55, z * .92, KK)
        box(2.0, .06, 1.5, 1.65, .78, 0, 0x6a5640, PLANK, grain=0)
        for z in (-1, 1): box(2.0, .5, .07, 1.65, 1.02, z * .76, C, METAL); box(2.06, .06, .11, 1.65, 1.29, z * .76, C, METAL)
        box(.07, .5, 1.5, .68, 1.02, 0, C, METAL); box(.07, .5, 1.5, 2.64, 1.02, 0, C, METAL); box(.02, .14, .7, 2.69, 1.02, 0, RU, METAL, ink=False)
        box(.14, .18, 1.75, -2.66, .58, 0, 0xa8a89a, METAL); box(.14, .16, 1.65, 2.76, .58, 0, 0xa8a89a, METAL); box(.05, .5, .8, -2.53, .88, 0, 0x4a4a42, METAL); [box(.04, .035, .78, -2.57, .7 + k * .09, 0, 0xb0b0a2, METAL, ink=False) for k in range(5)]
        for z in (-1, 1): cyl(.13, .13, .1, -2.52, .95, z * .66, 0xe6dfc2, 9, rx=0, rz=PI / 2); box(.04, .2, .1, 2.69, .95, z * .68, 0xff2a1c, GLOW, ink=False, j=0); halos.append([*[round(float(v), 2) for v in world((2.78, .95, z * .68))], .8, 'r'])
        for i, (x, z, c, r, h) in enumerate(((1.0, -.4, RED, .2, .42), (1.05, .15, 0x4f7a88, .2, .36), (1.5, -.25, 0x8f3a2c, .22, .45), (1.55, .35, 0x6f7a72, .18, .4), (2.0, -.4, 0x4f7a88, .19, .34), (2.05, .15, RED, .2, .4), (2.4, .4, 0x7a7a5a, .15, .3))): cyl(r * .9, r, h, x, .82 + h / 2, z, c, 9, METAL); cyl(r * .3, r * .3, .06, x, .84 + h, z, IRON, 6, ink=False)
        solid(-2.75, -1.0, 2.85, 1.0); a, b = world((-2.7, .95, 0)), world((-14, .2, 0)); uses.append(dict(k='farois', p=[round(float(v), 2) for v in world((-1, 1, 0))], r=3.6, t=['Ligar faróis', 'Desligar faróis'], de=[[round(float(v), 2) for v in world((-2.62, .95, s * .66))] for s in (-1, 1)], para=[round(float(v), 2) for v in b]))
    # cercas
    def fence(P, gate=0):
        P = [px(*q) for q in P]
        for (a, b), (c, d) in zip(P, P[1:]):
            L_ = math.hypot(c - a, d - b); n = max(1, round(L_ / 2.0)); cols.append(['s', round(a, 2), round(b, 2), round(c, 2), round(d, 2)])
            for i in range(n + 1):
                x, z = a + (c - a) * i / n, b + (d - b) * i / n; box(.18, 1.25 + rnd(.15), .18, x, .6, z, 0x6a553f, rx=rnd(-.05, .05), ry=rnd(1.0), rz=rnd(-.05, .05))
                if i < n:
                    X_, Z_ = a + (c - a) * (i + 1) / n, b + (d - b) * (i + 1) / n
                    for h in (.4, .72, 1.04):
                        if rnd() > .05: beam((x, h + rnd(-.04, .04), z), (X_, h + rnd(-.06, .06), Z_), .05, 0x735e47, w=.12)
    for P in ([(-200, 470), (0, 345), (75, 290), (222, 208)], [(553, 0), (620, 60)], [(690, 145), (750, 205), (745, 235), (616, 322)], [(810, 295), (1012, 420)], [(412, 455), (370, 470), (402, 530), (350, 565)], [(350, 820), (437, 745), (520, 850)], [(545, 870), (580, 920), (725, 920), (762, 1040)], [(0, 925), (80, 855)], [(270, 865), (180, 935), (115, 1000), (122, 1060)]): fence(P)
    # roça
    with at(px(395, 920)[0], 0, px(395, 920)[1], -.8):
        for i in range(10):
            z = -4.4 + i * .98; prism([(-.4, 0), (.4, 0), (.2, .2), (-.2, .2)], 9.6, 0x4a382a, PLAIN, 0, 0, z, ry=PI / 2)
            for k in range(17):
                x = -4.5 + k * .56 + rnd(-.12, .12); w = world((x, .18, z + rnd(-.08, .08)))
                if i > 4 or k % 3 == 0: corn.append([round(float(w[0]), 2), round(float(w[2]), 2), round(rnd(.75, 1.2) if i > 4 else rnd(.35, .6), 2), round(rnd(6.3), 2)])
                elif R.random() < .5: beam((x, .2, z), (x + rnd(-.4, .4), .3 + rnd(.3), z + rnd(-.3, .3)), .035, 0xa08a58, PLAIN, ink=False)
    # árvores secas, lenha caída, pedras, moitas
    def dead(x, z, s):
        def go(p, d, L_, t, n):
            e = p + d * L_; beam(p, e, t, 0x4a4038, ink=n > 2)
            if n:
                for _ in range(3 if n > 2 else 2): q = d + np.array([rnd(-.95, .95), rnd(-.15, .5), rnd(-.95, .95)]); go(e, q / np.linalg.norm(q), L_ * .68, t * .62, n - 1)
        go(np.array([x, -.1, z]), np.array([rnd(-.1, .1), 1, 0]), s, s * .16, 4); round_(x, z, .28)
    dead(*px(912, 945), 1.7); dead(*px(1010, 470), 1.6); dead(*px(18, 440), 1.4); dead(-19.5, 17.5, 1.5); dead(6.5, -20, 1.6)
    for x, z, a in ((120, 222, .9), (180, 160, .6)): log(2.0, .14, *[px(x, z)[0], .13, px(x, z)[1]], a)
    for x, y in ((175, 277), (825, 350), (95, 812)): 
        for k in range(6): u, v = px(x, y); log(1.5, .07, u + rnd(-.25, .25), .08 + k * .05, v + rnd(-.25, .25), rnd(3.1), rnd(-.12, .12))
    for x, y, r in ((180, 120, .35), (965, 118, .35), (630, 960, .45), (648, 966, .3), (590, 640, .15), (40, 640, .3), (985, 700, .4)): u, v = px(x, y); rockp(r, u, r * .3, v)
    for x, y, r in ((885, 138, .8), (530, 25, .9), (1003, 625, 1.0), (1015, 645, .8), (285, 745 + 25, .35), (880, 800, .5)):
        u, v = px(x, y)
        for i in range(6): blob(r * rnd(.4, .7), r * rnd(.35, .6), r * rnd(.4, .7), u + rnd(-.6, .6) * r, r * .35, v + rnd(-.5, .5) * r, 0x3f5638, PLAIN, 0, rough=.18)
        round_(u, v, r * .8)

# ---------- vegetação (modelos repetidos por instância no navegador) ----------
def plants():
    for v in range(3):
        with into(f'pinheiro{v}', True):
            cyl(.13, .24, 1.8, 0, .9, 0, 0x4a3828, 6, GRAIN, ink=False, caps=False); n = 5 + v
            for i in range(n):
                f = i / n; r = (1 - f) * 1.9 + .3; h = 2.2 - f * .7; y = 1.3 + i * 6.2 / n; o = rnd(6.3); K = 9; ring = [((r * (1.13 if k % 2 else .8)) * math.sin(2 * PI * k / K + o), y - (.22 if k % 2 else 0), (r * (1.13 if k % 2 else .8)) * math.cos(2 * PI * k / K + o)) for k in range(K)]; top = (rnd(-.05, .05), y + h, rnd(-.05, .05)); mid = (0, y + .3, 0)
                for k in range(K): a, b = ring[k], ring[(k + 1) % K]; face([a, b, top], [(k * .3, 0), (k * .3 + .3, 0), (k * .3 + .15, .8)], tint([0x2f4c3e, 0x355443, 0x2a4438][v], .14), CLOTH); face([b, a, mid], [(0, 0), (.3, 0), (.1, .3)], tint(0x1a2c24, .1), PLAIN)
    def blade(w, h, lean, ry, c, y=0, x=0, z=0):
        m = xf(x, y, z, ry=ry); face([(-w, 0, 0), (w, 0, 0), (w * .7, h * .6, lean * .45), (-w * .7, h * .6, lean * .45)], [(0, 0), (.1, 0), (.1, .3), (0, .3)], tint(c, .12), PLAIN, m); face([(-w * .7, h * .6, lean * .45), (w * .7, h * .6, lean * .45), (0, h, lean)], [(0, 0), (.1, 0), (.05, .3)], tint(c, .12), PLAIN, m)
    with into('capim', True):
        for i in range(6): blade(.035, rnd(.28, .5), rnd(.08, .22), i * 1.05 + rnd(.4), [0x7d8a4e, 0x6b7a44, 0x94955a][i % 3], x=rnd(-.08, .08), z=rnd(-.08, .08))
    with into('milho', True):
        cyl(.022, .035, 1.9, 0, .95, 0, 0x94854e, 4, ink=False, caps=False)
        for i in range(8): blade(.05, .42 - i * .02, .5 - i * .02, i * 2.5, [0x9a8a4a, 0x7f8048, 0xab9656][i % 3], .25 + i * .2)
        for k in range(4): blade(.02, .32, .12, k * 1.6, 0xb59a5a, 1.85)
        lathe([(.03, 0), (.055, .1), (.02, .26)], 5, 0xc9a24a, HAY, .06, 1.0, .03, rz=-.35, ink=False)
def seg(x, z, a, b, c, d): X, Z = c - a, d - b; t = max(0, min(1, ((x - a) * X + (z - b) * Z) / (X * X + Z * Z + 1e-9))); return math.hypot(x - a - X * t, z - b - Z * t)
def on_road(x, z): return min(min(seg(x, z, *a, *b) for a, b in zip(r['p'], r['p'][1:])) - r['w'] for r in roads)
def inside(x, z, m=.25):
    for cx, cz, hx, hz, a, *_ in regions:
        dx, dz = x - cx, z - cz; u = dx * math.cos(a) - dz * math.sin(a); v = dx * math.sin(a) + dz * math.cos(a)
        if abs(u) < hx + m and abs(v) < hz + m: return True
    for c in cols:
        if c[0] == 'c' and math.hypot(x - c[1], z - c[2]) < c[3] + m: return True
        if c[0] == 'b':
            dx, dz, a = x - c[1], z - c[2], c[5]; u = dx * math.cos(a) - dz * math.sin(a); v = dx * math.sin(a) + dz * math.cos(a)
            if abs(u) < c[3] + m and abs(v) < c[4] + m: return True
    return False
def height(x, z): # mesma fórmula no navegador
    r = max(abs(x), abs(z)); k = min(1, max(0, (r - 25) / 14)); return k * k * (2.2 + 1.6 * math.sin(x * .13 + 1) * math.cos(z * .11)) * min(1, max(.12, on_road(x, z) / 5))
def scatter():
    key = [(270, 20, 1.2), (215, 45, 1.25), (130, 60, 1.25), (70, 110, 1.1), (15, 160, 1.1), (30, 50, 1.2), (770, 30, 1.1), (835, 50, 1.2), (920, 60, 1.1), (1000, 45, 1.2), (930, 270, .95), (1000, 300, 1.15), (15, 545, .95), (20, 800, 1.0), (995, 820, 1.0), (990, 960, 1.15), (685, 1000, .75)]
    for x, y, s in key: u, v = px(x, y); trees.append([round(u, 2), round(v, 2), s, round(rnd(6.3), 2), R.randrange(3)])
    t = 0
    while len(trees) < 330 and t < 20000:
        t += 1; x, z = rnd(-52, 52), rnd(-52, 52); m = max(abs(x), abs(z))
        if m < 21.5 or on_road(x, z) < 1.3 or inside(x, z, 1): continue
        if m > 34 and R.random() < .35: continue
        if any((x - a[0]) ** 2 + (z - a[1]) ** 2 < (5 if m < 32 else 9) for a in trees): continue
        near = z > 21 and abs(x) < 34 and x + z > 20; trees.append([round(x, 2), round(z, 2), round(rnd(.5, .8) if near else rnd(.85, 1.6), 2), round(rnd(6.3), 2), R.randrange(3)])
    for a in trees:
        if max(abs(a[0]), abs(a[1])) < 34: cols.append(['c', a[0], a[1], round(.32 * a[2], 2)])
    t = 0
    while len(tufts) < 2600 and t < 60000:
        t += 1; x, z = rnd(-27, 27), rnd(-27, 27); d = on_road(x, z)
        if d < .15 or inside(x, z, .15) or any(math.hypot(x - a, z - b) < r for a, b, r in bare) or (d > 2 and R.random() < .35): continue
        u, v = x - px(395, 920)[0], z - px(395, 920)[1]; c, s = math.cos(-.8), math.sin(-.8)
        if abs(u * c - v * s) < 5 and abs(u * s + v * c) < 5.1: continue
        tufts.append([round(x, 2), round(z, 2), round(rnd(.7, 1.7), 2), round(rnd(6.3), 2)])

def build():
    for n in ('mapa', 'roof'): groups[n] = Group()
    kit.S['g'] = groups['mapa']; house(); barn(); forge(); outside(); plants(); scatter()
    rd = lambda p: [round(float(v), 2) for v in p]
    bp = lambda lx, lz: ((math.cos(BARN[2]) * lx + math.sin(BARN[2]) * lz + BARN[0]), (-math.sin(BARN[2]) * lx + math.cos(BARN[2]) * lz + BARN[1]))
    fp = lambda lx, lz: ((math.cos(FORGE[2]) * lx + math.sin(FORGE[2]) * lz + FORGE[0]), (-math.sin(FORGE[2]) * lx + math.cos(FORGE[2]) * lz + FORGE[1]))
    P = [['Casa', (11.1, 18.2), (11.1, 3.0, 11)], ['Sala', (11.6, 9.9), (8.0, 1.0, 7.6)], ['Cozinha', (8.9, 3.6), (5.2, 1.1, 2.2)], ['Quartos', (12.4, 5.2), (14.6, 1.6, .6)], ['Celeiro', bp(11, .6), (*bp(6.5, 0), 2.6)], ['Oficina', bp(2.9, -.6), (*bp(3.9, -4), 1.3)], ['Ferraria', fp(-.8, 3.0), (*fp(-1.2, -3), 1.3)], ['Caminhonete', (-4.4, 4.6), (-1, .9, 1.4)], ['Moinho', (9.6, -8.6), (5.7, 7.5, -12)], ['Poço', (-14.2, .9), (-17, 1.1, -.5)], ['Roça', (2.8, 13.2), (-4.9, .5, 17)]]
    pl = [dict(n=n, p=rd(p), t=rd(t if n in ('Casa', 'Sala', 'Cozinha', 'Quartos', 'Caminhonete', 'Moinho', 'Poço', 'Roça') else (t[0], t[2], t[1]))) for n, p, t in P]
    return dict(extent=E, roads=[dict(p=[rd(q) for q in r['p']], w=r['w'], ruts=r['ruts']) for r in roads], bare=[rd(b) for b in bare], cols=cols, floors=regions, dyn=dyn, uses=uses, halos=halos, places=pl, trees=trees, tufts=tufts, corn=corn)
