"""Móveis e objetos. Cada função usa o referencial atual: origem no chão, frente para +z."""
from kit import *
OAK, DARK, PINE, IRON, STEEL, BRASS, CREAM, RED = 0x7a5a3c, 0x4a3626, 0x9a7650, 0x2c3136, 0x7d878e, 0xb08a3e, 0xd9ccb0, 0x9a2f27
lamps = []   # (pos, watts, grupo 'g' lampiões | 'b' fogo)
halos = []   # brilho suave no navegador: (pos, tamanho, tipo)
def lamp(x, y, z, w=45, k='g', halo=0, r=.07):
    p = world((x, y, z)); lamps.append(([float(v) for v in p], w, k, r))
    if halo: halos.append([*[round(float(v), 2) for v in p], halo, k])
def lantern(x, y, z, w=55, halo=2.4):
    box(.03, .2, .03, x, y + .42, z, IRON, PLAIN, ink=False); lathe([(.21, .22), (.05, .36)], 6, IRON, PLAIN, x, y, z); cyl(.11, .11, .3, x, y + .05, z, 0xffc04a, 6, GLOW, ink=False, j=0); cyl(.17, .17, .06, x, y - .13, z, IRON, 6)
    for k in range(3): box(.025, .34, .025, x + .13 * math.cos(k * 2.1), y + .05, z + .13 * math.sin(k * 2.1), IRON, PLAIN, ink=False)
    lamp(x, y - .22, z, w * .6, halo=0); lamp(x, y + .42, z, w * .25); lamp(x + .3, y + .05, z, w * .12); lamp(x - .3, y + .05, z, w * .12); halos.append([*[round(float(v), 2) for v in world((x, y + .05, z))], halo, 'g'])
def table_lamp(x, y, z, w=16):
    lathe([(.09, 0), (.05, .06), (.03, .2)], 7, BRASS, PLAIN, x, y, z); lathe([(.15, .18), (.09, .38)], 8, 0xffd98c, GLOW, x, y, z, caps=False, j=0); lathe([(.09, .38), (.149, .18)], 8, 0xffe6a8, GLOW, x, y, z, caps=False, ink=False, j=0); lamp(x, y + .55, z, w); halos.append([*[round(float(v), 2) for v in world((x, y + .28, z))], 1.1, 'g']); lamp(x, y + .12, z + .22, w * .3)
def barrel(x, z, s=1, y=0, solid_=True):
    lathe([(.27 * s, 0), (.36 * s, .3 * s), (.36 * s, .6 * s), (.28 * s, .9 * s)], 10, 0x6a4c33, GRAIN, x, y, z); lathe([(.345 * s, .2 * s), (.36 * s, .27 * s)], 10, IRON, PLAIN, x, y, z, caps=False, sx=1.03, sz=1.03); lathe([(.36 * s, .63 * s), (.345 * s, .7 * s)], 10, IRON, PLAIN, x, y, z, caps=False, sx=1.03, sz=1.03)
    if solid_: round_(x, z, round(.36 * s, 2))
def bucket(x, z, y=0, c=0x6a7680): lathe([(.13, 0), (.19, .3)], 8, c, METAL, x, y, z); cyl(.165, .165, .01, x, y + .27, z, 0x7f9fae, 8, ink=False)
def crate(w, h, d, x, z, y=0, c=PINE, fill=None, ry=0):
    with at(x, y, z, ry):
        for s in (-1, 1):
            for k in range(2): box(w, h * .42, .04, 0, h * (.24 + .5 * k), s * d / 2, c); box(.04, h * .42, d, s * w / 2, h * (.24 + .5 * k), 0, c)
        for a in (-1, 1):
            for b in (-1, 1): box(.07, h, .07, a * w / 2, h / 2, b * d / 2, DARK)
        box(w - .04, .03, d - .04, 0, h * .55 if fill else .03, 0, 0x4a3626, PLAIN, ink=False)
        if fill == 'hay': blob(w * .48, h * .4, d * .48, 0, h * .75, 0, 0xc9a04a, HAY, 1, rough=.12)
def bale(x, y, z, ry=0, s=1):
    with at(x, y, z, ry):
        box(1.05 * s, .46 * s, .6 * s, 0, .23 * s, 0, 0xc29a48, HAY, j=.12)
        for k in (-.27, .27): box(.035, .475 * s, .615 * s, k * s, .235 * s, 0, 0x6b4f26, PLAIN, ink=False)
def haypile(rx, ry_, rz, x, z, y=0): blob(rx, ry_, rz, x, y + ry_ * .25, z, 0xc09845, HAY, 1, rough=.16)
def rockp(r, x, y, z, c=0x77706a): blob(r, r * .75, r, x, y, z, c, STONE, 0, rough=.2)
def log(L, r, x, y, z, ry=0, rz=0, c=0x5e4632):
    with at(x, y, z, ry, 0, rz): lathe([(r, -L / 2), (r, L / 2)], 7, c, GRAIN, rx=0, rz=PI / 2, ink=True)
def woodpile(w, rows, x, z, L=.6, ry=0, y=0, r=.085):
    with at(x, y, z, ry):
        for i in range(rows):
            for k in range(int(w / (r * 2)) - i % 2):
                p = (-w / 2 + r + (i % 2) * r + k * 2 * r, r + i * r * 1.75, rnd(-.04, .04)); lathe([(r, -L / 2), (r, L / 2)], 6, [0x6b4e36, 0x7a5b40, 0x594130][R.randrange(3)], GRAIN, *p, rx=PI / 2)
def chair(x, z, ry=0, c=OAK, seat=None, y=0):
    with at(x, y, z, ry):
        box(.44, .05, .42, 0, .45, 0, seat or c, CLOTH if seat else GRAIN)
        for a in (-1, 1): box(.05, .45, .05, a * .18, .22, .17, c); box(.05, .98, .05, a * .18, .49, -.18, c)
        for h in (.65, .8, .93): box(.36, .07, .03, 0, h, -.18, c)
def table(w, d, h, x, z, ry=0, c=OAK, t=.06):
    with at(x, 0, z, ry):
        box(w, t, d, 0, h - t / 2, 0, c, PLANK, grain=0); box(w - .16, .09, d - .16, 0, h - t - .045, 0, DARK)
        for a in (-1, 1):
            for b in (-1, 1): box(.08, h - t, .08, a * (w / 2 - .09), (h - t) / 2, b * (d / 2 - .09), c, taper=1.25)
        solid(-w / 2, -d / 2, w / 2, d / 2)
def armchair(x, z, ry, c):
    with at(x, 0, z, ry):
        box(.72, .26, .68, 0, .25, 0, c, CLOTH); box(.5, .16, .54, 0, .45, .06, c, CLOTH, taper=.92); box(.72, .62, .18, 0, .66, -.29, c, CLOTH, rx=-.12, taper=.88)
        for s in (-1, 1): box(.15, .3, .66, s * .33, .5, .02, c, CLOTH, taper=.9)
        for a in (-1, 1):
            for b in (-1, 1): box(.06, .13, .06, a * .28, .06, b * .26, DARK, ink=False)
        solid(-.4, -.4, .4, .36)
def sofa(x, z, ry, c, w=1.95):
    with at(x, 0, z, ry):
        box(w, .28, .78, 0, .26, 0, c, CLOTH); box(w, .55, .2, 0, .66, -.32, c, CLOTH, rx=-.1, taper=.95)
        for k in (-1, 0, 1): box((w - .42) / 3 - .02, .16, .56, k * (w - .42) / 3, .47, .07, c, CLOTH, taper=.94); box((w - .42) / 3 - .04, .4, .14, k * (w - .42) / 3, .74, -.18, c, CLOTH, rx=-.18, taper=.9)
        for s in (-1, 1): box(.2, .36, .78, s * (w / 2 - .1), .5, 0, c, CLOTH, taper=.92)
        box(.34, .32, .1, -w * .3, .68, .02, 0xa8763f, CLOTH, rx=-.3, rz=.12); box(.34, .32, .1, w * .32, .68, .02, 0x8a3b2e, CLOTH, rx=-.3, rz=-.15); solid(-w / 2, -.45, w / 2, .42)
def bed(w, L, x, z, ry, blanket, layer=CLOTH, two=True):
    """cabeceira em -z"""
    with at(x, 0, z, ry):
        box(w + .1, 1.1, .09, 0, .55, -L / 2, OAK, PLANK); box(w + .22, .08, .13, 0, 1.12, -L / 2, DARK); box(w + .1, .6, .08, 0, .3, L / 2, OAK, PLANK)
        for s in (-1, 1): box(.07, .22, L, s * (w / 2 + .01), .28, 0, OAK)
        box(w - .04, .24, L - .1, 0, .42, 0, 0xcfc4ac, CLOTH, taper=.98)
        q = L * .66; box(w + .06, .1, q, 0, .56, L / 2 - q / 2 - .06, blanket, layer, mats={'+y': (layer, blanket)}, fit=layer == QUILT, taper=.97); box(w + .05, .11, .24, 0, .565, L / 2 - q - .12, 0xe6dcc6, CLOTH)
        for k in ((-.25, .25) if two else (0,)): box(w * (.42 if two else .7), .16, .4, k * w, .62, -L / 2 + .32, 0xece4d2, CLOTH, rx=-.18, rz=rnd(-.05, .05), taper=.82)
        solid(-w / 2 - .06, -L / 2, w / 2 + .06, L / 2)
def cabinet(w, h, d, x, z, ry=0, c=OAK, drawers=3, columns=1, top=None):
    with at(x, 0, z, ry):
        box(w, h, d, 0, h / 2, 0, c, GRAIN, grain=1); box(w + .06, .05, d + .05, 0, h + .02, .01, top or DARK, grain=0)
        cw, dh = (w - .08) / columns, (h - .12) / drawers
        for i in range(columns):
            for k in range(drawers):
                u = -w / 2 + .04 + cw * (i + .5); v = .08 + dh * (k + .5); box(cw - .05, dh - .05, .03, u, v, d / 2, c, grain=0 if dh < cw else 1); box(.09 if dh < cw else .03, .03 if dh < cw else .1, .03, u + (0 if dh < cw else cw * .36), v, d / 2 + .03, BRASS, PLAIN, ink=False)
        solid(-w / 2, -d / 2, w / 2, d / 2)
def shelf_books(w, h, x, z, ry=0, rows=4):
    with at(x, 0, z, ry):
        for s in (-1, 1): box(.05, h, .28, s * w / 2, h / 2, 0, DARK)
        box(w, h, .03, 0, h / 2, -.13, DARK, PLANK)
        for r in range(rows + 1): box(w, .04, .28, 0, .04 + r * (h - .06) / rows, 0, OAK)
        for r in range(rows):
            u = -w / 2 + .05
            while u < w / 2 - .1:
                b, hh = rnd(.04, .085), rnd(.2, .31)
                if R.random() > .15: box(b, hh, .18, u + b / 2, .06 + r * (h - .06) / rows + hh / 2, -.01, [0x7a3a2c, 0x3f5663, 0x7e6a3c, 0x4d5a3a, 0x8a7a5e][R.randrange(5)], CLOTH, rz=rnd(-.06, .06), ink=b > .06)
                u += b + .006
        solid(-w / 2, -.15, w / 2, .15)
def rug(w, d, x, z, ry=0, c=0x8a4a3a):
    with at(x, 0, z, ry): box(w, .02, d, 0, .012, 0, c, RUG, fit=True, mats={k: (PLAIN, c) for k in ('+x', '-x', '+z', '-z')})
def jar(x, y, z, c, h=.16, r=.05, top=0x8a7a5e): cyl(r, r, h, x, y + h / 2, z, c, 6, ink=False); cyl(r * 1.05, r * 1.05, .025, x, y + h + .01, z, top, 6, ink=False)
def plate(x, y, z, food=0xb5653a): lathe([(.07, 0), (.13, .02)], 9, CREAM, PLAIN, x, y, z); blob(.06, .03, .06, x, y + .035, z, food)
def pot(x, y, z, c=0x3a4046, r=.12, h=.15):
    cyl(r, r * .92, h, x, y + h / 2, z, c, 9); cyl(r * 1.04, r * 1.04, .02, x, y + h, z, c, 9); blob(.025, .025, .025, x, y + h + .03, z, BRASS); box(r * 2.9, .025, .04, x, y + h * .75, z, c, PLAIN, ink=False)
def gear(r, t, x, y, z, c, rx=0, ry=0, rz=0, n=9):
    with at(x, y, z, ry, rx, rz):
        cyl(r * .8, r * .8, t, 0, 0, 0, c, n, METAL, rx=PI / 2); cyl(r * .28, r * .28, t * 1.5, 0, 0, 0, IRON, 6, rx=PI / 2, ink=False)
        for i in range(n): a = (i + .5) / n * 2 * PI; box(r * .26, r * .3, t * .9, r * .86 * math.sin(a), r * .86 * math.cos(a), 0, c, PLAIN, rz=-a, ink=r > .15)
def plant(x, z, s=1, y=0, potc=0x9a5a3c):
    lathe([(.13 * s, 0), (.19 * s, .28 * s)], 8, potc, PLAIN, x, y, z)
    for i in range(12):
        a = i * 2.4; t = .35 + .5 * ((i * 7) % 5) / 5
        prism([(0, 0), (.08 * s, .22 * s), (0, .55 * s), (-.08 * s, .22 * s)], .012, [0x4d7a3c, 0x5d8c45, 0x3f6a38][i % 3], x=x, y=y + .26 * s, z=z, ry=a, rx=t, ink=False)
def leaf_door(w, h, x, z, ry, c=0x5b3a28, y=0):
    """folha de porta já aberta (portas internas)"""
    with at(x, y, z, ry):
        box(w, h, .06, w / 2, h / 2, 0, c)
        for k in (.28, .72): box(w * .68, h * .34, .09, w / 2, h * k, 0, c)
        blob(.035, .035, .035, w * .9, h * .47, .08, BRASS); blob(.035, .035, .035, w * .9, h * .47, -.08, BRASS)
def picture(w, h, x, y, z, ry, c1, c2):
    with at(x, y, z, ry): box(w, h, .04, 0, 0, 0, DARK); box(w - .1, h - .1, .05, 0, 0, 0, c1, CLOTH, ink=False); box(w - .1, (h - .1) * .4, .055, 0, -(h - .1) * .3, 0, c2, CLOTH, ink=False)
def anvil(x, z, ry=0):
    with at(x, 0, z, ry):
        lathe([(.36, 0), (.31, .1), (.31, .5)], 9, 0x6b4c33, GRAIN); cyl(.275, .275, .012, 0, .505, 0, 0xa98558, 9, ink=False); cyl(.325, .325, .05, 0, .36, 0, IRON, 9)
        box(.5, .1, .3, 0, .56, 0, 0x3a4249, METAL, taper=.8); box(.26, .16, .18, 0, .68, 0, 0x3a4249, METAL); box(.62, .15, .26, .03, .83, 0, 0x59636b, METAL)
        lathe([(.1, 0), (.02, .36)], 6, 0x59636b, METAL, -.28, .84, 0, rz=PI / 2); beam((.02, .93, .05), (.42, .93, -.08), .035, OAK); box(.1, .1, .2, 0, .95, .055, IRON, METAL, ry=.3); round_(0, 0, .42)
def wheel(r, x, y, z, c=0x5e4632, ry=0, n=10, t=.07):
    with at(x, y, z, ry):
        P = [(r * math.sin(2 * PI * i / n), r * math.cos(2 * PI * i / n)) for i in range(n)]
        for i in range(n): a, b = P[i], P[(i + 1) % n]; beam((*a, 0), (*b, 0), .07, c, w=t)
        for i in range(0, n, 2): beam((0, 0, 0), (*P[i], 0), .04, c)
        cyl(.08, .08, t * 2, 0, 0, 0, IRON, 7, rx=PI / 2)
def cart(x, z, ry=0, load=None):
    with at(x, 0, z, ry):
        with at(0, .52, 0, 0, .1):
            box(1.15, .06, 1.9, 0, 0, 0, OAK, PLANK, grain=2)
            for s in (-1, 1): box(.05, .36, 1.9, s * .58, .2, 0, OAK, PLANK, grain=2); beam((s * .4, -.03, .9), (s * .34, -.1, 2.35), .07, DARK)
            for s in (-1, 1): box(1.15, .36, .05, 0, .2, s * .95, OAK, PLANK, grain=0)
            if load == 'hay': blob(.52, .34, .88, 0, .3, 0, 0xc9a04a, HAY, 1, rough=.1)
            if load == 'junk':
                gear(.3, .06, -.2, .42, -.4, BRASS, rx=.5, rz=.3); gear(.2, .06, .25, .4, .1, 0x9a5a3c, rx=-.8); cyl(.07, .07, 1.1, .1, .4, .2, STEEL, 7, METAL, rx=1.2, rz=.5); pot(-.25, .1, .4, 0xa5623a, .18, .24); box(.4, .3, .35, .25, .22, -.55, 0x4f7a78, PLAIN, ry=.4); beam((-.4, .2, .7), (.5, .8, -.5), .05, PINE)
        for s in (-1, 1): wheel(.45, s * .7, .45, -.15, ry=PI / 2)
        solid(-.75, -1, .75, 1)
