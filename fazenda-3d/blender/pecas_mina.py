"""Máquinas, trilhos, minérios e corpos da mineradora. Origem no chão, frente para +z."""
from pecas import *
YEL, YEL2, BLACK, RUBBER, ORANGE, SKIN, DEAD = 0xc9942a, 0xa87820, 0x23262a, 0x26282b, 0xc85a22, 0xb08d72, 0x7f8c6c
BLOOD = 0x5c1512
def bulb(x, y, z, w=60, halo=1.6, cage=True):
    """lâmpada elétrica pendurada"""
    blob(.075, .09, .075, x, y, z, 0xffe2a0, ELEC, 0, j=0); cyl(.05, .07, .1, x, y + .12, z, IRON, 6, ink=False)
    if cage: lathe([(.17, .06), (.05, .16)], 7, IRON, PLAIN, x, y, z, caps=False)
    lamp(x, y - .15, z, w); halos.append([*[round(float(v), 2) for v in world((x, y, z))], halo, 'g'])
def torch(x, y, z, w=60):
    beam((x, y - .45, z), (x, y, z), .06, DARK); cyl(.08, .05, .12, x, y, z, IRON, 6, ink=False); lathe([(.07, 0), (.1, .1), (.0, .36)], 5, 0xffa22e, GLOW, x, y + .04, z, caps=False, ink=False, j=0); lathe([(.04, 0), (.05, .07), (.0, .2)], 5, 0xffe27a, GLOW, x, y + .08, z + .05, caps=False, ink=False, j=0)
    lamp(x, y + .35, z, w, 'b'); halos.append([*[round(float(v), 2) for v in world((x, y + .2, z))], 1.7, 'b'])
def floor_lantern(x, z, w=26, y=0):
    cyl(.1, .12, .06, x, y + .03, z, IRON, 6); cyl(.08, .08, .2, x, y + .17, z, 0xffc04a, 6, GLOW, ink=False, j=0); lathe([(.12, .27), (.03, .37)], 6, IRON, PLAIN, x, y, z); lamp(x, y + .5, z, w, 'b'); halos.append([*[round(float(v), 2) for v in world((x, y + .18, z))], 1.3, 'b'])
def tyre(r, w, x, y, z, hub=YEL2): cyl(r, r, w, x, y, z, RUBBER, 12, rz=PI / 2); cyl(r * .55, r * .55, w * 1.06, x, y, z, hub, 8, METAL, rz=PI / 2); cyl(r * .2, r * .2, w * 1.16, x, y, z, IRON, 6, rz=PI / 2, ink=False)
def dump_truck(load=True, col=True, lights=False):
    """caminhão fora de estrada, 7,4 m de comprimento, frente +z"""
    box(1.5, .5, 6.4, 0, 1.15, 0, BLACK, METAL)
    for s in (-1, 1): tyre(.92, .72, s * 1.42, .92, 2.05); tyre(.92, .62, s * 1.02, .92, -1.75); tyre(.92, .62, s * 1.7, .92, -1.75)
    box(3.3, .22, 2.0, 0, 2.02, 2.35, YEL2, METAL); box(1.7, 1.1, 1.3, 0, 1.45, 2.95, YEL, METAL); box(1.35, .85, .06, 0, 1.48, 3.62, BLACK, METAL)
    for i in range(5): box(1.3, .04, .04, 0, 1.14 + i * .17, 3.66, 0x596067, PLAIN, ink=False)
    box(3.4, .3, .28, 0, .8, 3.65, YEL2, METAL)
    for s in (-1, 1): box(.3, .2, .06, s * 1.25, 1.3, 3.64, 0xffe2ac if lights else 0xb8b49c, ELEC if lights else PLAIN, j=0); box(.72, .5, .5, s * 1.3, 1.35, 3.35, YEL, METAL)
    with at(-.85, 2.13, 2.2):
        box(1.35, 1.25, 1.35, 0, .62, 0, YEL, METAL, taper=.94)
        box(1.1, .6, .04, 0, .78, .67, 0x20343c, GLOW, j=0); box(.04, .6, 1.0, -.67, .78, 0, 0x20343c, GLOW, j=0); box(.04, .6, 1.0, .67, .78, 0, 0x20343c, GLOW, j=0)
    for z in (1.5, 2.3, 3.1): beam((1.6, 2.1, z), (1.6, 2.9, z), .05, YEL2, METAL)
    beam((1.6, 2.9, 1.5), (1.6, 2.9, 3.1), .05, YEL2, METAL); beam((-.1, 2.9, 3.2), (1.6, 2.9, 3.2), .05, YEL2, METAL)
    for i in range(5): box(.5, .04, .06, .75, .75 + i * .27, 3.82, YEL2, PLAIN, ink=False)
    with at(0, 1.55, -.6): # caçamba
        P = [(-3.1, .75), (-2.9, .5), (-.2, .0), (1.6, .35), (1.95, 1.75), (-2.9, 1.95)]
        for s in (-1, 1): prism([(-a, b) for a, b in P], .1, YEL, METAL, s * 1.72, 0, 0, ry=PI / 2)
        for (a, b), (c, d) in zip(P[:4], P[1:5]): m = ((a + c) / 2, (b + d) / 2); L = math.hypot(c - a, d - b); box(3.4, .1, L, 0, m[1], m[0], YEL2, METAL, rx=-math.atan2(d - b, c - a))
        box(3.5, .12, 2.5, 0, 1.82, 3.05, YEL, METAL, rx=-.05)
        for z in (-2.2, -1.1, 0, 1.0):
            for s in (-1, 1): box(.12, 1.35, .16, s * 1.8, 1.1, z, YEL2, METAL)
        if load:
            blob(1.55, .85, 2.1, 0, 1.55, -.6, 0x7a5a40, ROCK, 1, rough=.14)
            for _ in range(9): rockp(rnd(.18, .38), rnd(-1.1, 1.1), 2.1 + rnd(.2), rnd(-2.1, .8), 0x83694f)
    if col: solid(-2.0, -3.9, 2.0, 3.9)
def excavator(swing=.5, boom=.75, arm=-1.5, dig=.4, col=True):
    for s in (-1, 1):
        prism([(-1.95, .45), (-1.6, .05), (1.6, .05), (1.95, .45), (1.75, .9), (-1.75, .9)], .62, RUBBER, METAL, s * 1.18, 0, 0, ry=PI / 2)
        for i in range(5): cyl(.24, .24, .66, s * 1.18, .42, -1.3 + i * .65, YEL2, 8, METAL, rz=PI / 2, ink=False)
        for i in range(9): box(.68, .06, .1, s * 1.18, .93, -1.6 + i * .4, 0x3a3e42, PLAIN, ink=False)
    box(1.8, .3, 1.8, 0, .72, 0, BLACK, METAL); cyl(.8, .8, .25, 0, 1.0, 0, IRON, 10)
    with at(0, 1.1, 0, swing):
        box(2.7, .25, 3.6, 0, .12, -.5, YEL2, METAL); box(1.7, 1.05, 1.9, .3, .75, -1.25, YEL, METAL); box(2.7, .95, .6, 0, .7, -2.15, YEL2, METAL, taper=.9)
        for i in range(4): box(.9, .05, .04, .45, .5 + i * .16, -.28, BLACK, PLAIN, ink=False)
        cyl(.07, .07, .6, .7, 1.5, -1.5, IRON, 6)
        box(1.05, 1.55, 1.5, -.8, 1.0, .55, YEL, METAL, taper=.92)
        for a in ((.84, .8, .04, -.8, 1.2, 1.29), (.04, .75, 1.1, -1.31, 1.2, .55), (.04, .75, 1.1, -.29, 1.2, .55)): box(*a[:3], *a[3:], 0x20343c, GLOW, j=0)
        with at(.35, .55, .9): # lança em plano YZ
            a = np.array([0, 0, 0.]); b = a + np.array([0, 2.6 * math.sin(boom + .25), 2.6 * math.cos(boom + .25)]); c = b + np.array([0, 2.5 * math.sin(boom - .55), 2.5 * math.cos(boom - .55)])
            beam(a, b, .5, YEL, METAL, w=.38); beam(b, c, .42, YEL, METAL, w=.36); d = c + np.array([0, 2.6 * math.sin(arm), 2.6 * math.cos(arm)]); beam(c + (c - d) * .18, d, .34, YEL, METAL, w=.3)
            for s in (-1, 1): beam(a + (s * .3, .1, .5), b + (s * .24, -.1, -.1), .13, 0x9aa2a8, METAL)
            beam(b + (0, .35, .2), c + (c - d) * .15 + (0, .1, 0), .13, 0x9aa2a8, METAL); beam(c + (d - c) * .1 + (0, .1, .3), d + (0, .3, .25), .09, 0x9aa2a8, METAL)
            with at(*d, 0, dig):
                prism([(0, .15), (.55, .1), (.75, -.45), (.45, -.95), (-.15, -.95), (-.3, -.5)], 1.05, YEL2, METAL, ry=-PI / 2)
                for i in range(5): box(.12, .28, .08, -.42 + i * .21, -1.02, -.1, 0x8d9499, METAL, rx=.3)
    if col: solid(-1.6, -2.1, 1.6, 2.1)
def light_tower(x, z, ry=0, on=True, y=0, w=420):
    with at(x, y, z, ry):
        box(1.1, .7, 1.7, 0, .65, 0, YEL, METAL); [tyre(.3, .18, s * .6, .3, -.2) for s in (-1, 1)]; beam((0, .4, .8), (0, .35, 1.7), .07, IRON); cyl(.06, .09, 5.0, 0, 3.4, -.3, 0x7d878e, 6, METAL); box(1.5, .07, .07, 0, 5.8, -.3, IRON, PLAIN)
        for i in range(4): box(.32, .28, .12, -.57 + i * .38, 5.65, -.2, IRON, PLAIN, rx=.4); box(.26, .22, .03, -.57 + i * .38, 5.62, -.13, 0xffefc4 if on else 0x5d605c, ELEC if on else PLAIN, rx=.4, ink=False, j=0)
        if on: lamp(0, 5.35, .5, w, r=.2); halos.append([*[round(float(v), 2) for v in world((0, 5.6, .0))], 4.5, 'g'])
        solid(-.6, -.95, .6, .95)
def cone(x, z, y=0, fallen=False):
    with at(x, y + (.13 if fallen else 0), z, rnd(6), 1.45 if fallen else 0): box(.36, .04, .36, 0, .02, 0, BLACK, PLAIN); lathe([(.14, .04), (.09, .24)], 7, ORANGE, PLAIN); lathe([(.09, .24), (.075, .36)], 7, 0xd8d4c8, PLAIN, ink=False, caps=False); lathe([(.075, .36), (.03, .58)], 7, ORANGE, PLAIN)
def barrier(x, z, ry, y=0):
    with at(x, y, z, ry):
        for s in (-1, 1): beam((s * .8, 0, .25), (s * .8, 1.0, 0), .07, PINE); beam((s * .8, 0, -.25), (s * .8, 1.0, 0), .07, PINE)
        for h in (.55, .9):
            for i in range(5): box(.4, .2, .04, -.8 + i * .4, h, .05, ORANGE if i % 2 == 0 else 0xd8d4c8, PLAIN, ink=False)
            box(2.0, .2, .03, 0, h, .03, DARK, PLAIN)
        solid(-1, -.15, 1, .15)
def pick(x, y, z, ry=0, rx=PI / 2):
    with at(x, y, z, ry, rx): beam((0, 0, 0), (0, .85, 0), .045, OAK, ink=False); beam((-.32, .74, 0), (0, .84, 0), .055, 0x8a9298, METAL); beam((0, .84, 0), (.32, .74, 0), .055, 0x8a9298, METAL)
def shovel(x, y, z, ry=0, rx=PI / 2):
    with at(x, y, z, ry, rx): beam((0, .25, 0), (0, 1.15, 0), .04, OAK, ink=False); prism([(-.12, .3), (.12, .3), (.12, .1), (0, -.02), (-.12, .1)], .03, 0x8a9298, METAL); box(.2, .04, .04, 0, 1.16, 0, OAK, ink=False)
def helmet(x, y, z, c=0xd2a62e, rx=0): lathe([(.17, 0), (.165, .02), (.13, .1), (.05, .15)], 8, c, PLAIN, x, y, z, rx=rx); box(.2, .015, .12, x, y + .01, z + .15, c, PLAIN, ink=False)
def sack(x, z, y=0, s=1, c=0x9a7f58): blob(.28 * s, .3 * s, .24 * s, x, y + .22 * s, z, c, CLOTH, 1, rough=.08); blob(.09 * s, .08 * s, .09 * s, x, y + .52 * s, z, c, CLOTH)
def rubble(x, z, r, n=10, c=0x5b554f, y=0, big=.3):
    for _ in range(n): a, d = rnd(6.3), r * math.sqrt(rnd()); q = rnd(.35, 1) * big; rockp(q, x + d * math.cos(a), y + q * .35, z + d * math.sin(a), c)
def crystal(x, y, z, h, r, c, rx=0, rz=0, glow=False): lathe([(r * .8, 0), (r, h * .65), (0, h)], 5, c, GLOW if glow else PLAIN, x, y, z, rx, rnd(6), rz, caps=False, j=.12)
def ore(x, z, r, c, c2=None, n=14, halo=None, y=0, glow=.3):
    """monte de minério com cristais; c2 = cor dos cristais acesos"""
    rubble(x, z, r, 7, 0x4a4642, y, r * .42)
    for i in range(n): a, d = rnd(6.3), r * rnd(.05, .8); t = rnd(.12, .34) * (.7 + r * .5); u = rnd() < glow; crystal(x + d * math.cos(a), y + max(0, .28 - d * .2), z + d * math.sin(a), t * 1.5, t * .33, c2 if u and c2 else c, rnd(-.6, .6), rnd(-.6, .6), u and c2 is not None)
    if halo: halos.append([*[round(float(v), 2) for v in world((x, y + .5, z))], r * 2.6, halo])
def coal(x, z, r, y=0, n=12, c=0x2e3036): rubble(x, z, r, n, c, y, r * .42)
def vein(x, z, y, L, ry, c, n=9): # veio de minério na parede
    with at(x, y, z, ry):
        for i in range(n): rockp(rnd(.1, .22), rnd(-L / 2, L / 2), rnd(-.35, .35), 0, c); crystal(rnd(-L / 2, L / 2), rnd(-.3, .3), 0, .25, .06, c, PI / 2 + rnd(-.4, .4), 0, i % 3 == 0)
def blood(x, z, r, y=0, drag=None):
    n = 11; ps = [(x + r * rnd(.55, 1.15) * math.cos(2 * PI * i / n), y + .02, z - r * rnd(.55, 1.15) * math.sin(2 * PI * i / n)) for i in range(n)]
    for i in range(n): face([(x, y + .02, z), ps[i], ps[(i + 1) % n]], [(0, 0), (1, 0), (1, 1)], hexc(BLOOD), PLAIN)
    for _ in range(4): a, d, q = rnd(6.3), r * rnd(1.2, 1.7), rnd(.04, .1); face([(x + d * math.cos(a) + q * math.cos(k * PI / 2.5), y + .02, z + d * math.sin(a) - q * math.sin(k * PI / 2.5)) for k in range(5)], [(0, 0)] * 5, hexc(BLOOD), PLAIN)
    if drag: X, Z = drag; d = np.array([X - x, 0, Z - z]); s = np.array([d[2], 0, -d[0]]) / np.linalg.norm(d) * .13; a = np.array([x, y + .018, z]); q = [a - s, a + s, a + d + s * .5, a + d - s * .5]; q = q if np.cross(q[1] - q[0], q[2] - q[1])[1] > 0 else q[::-1]; face(q, [(0, 0), (1, 0), (1, 1), (0, 1)], hexc(BLOOD), PLAIN)
def corpse(x, z, ry, shirt=0x8a2f28, pants=0x7a6648, y=0, pose=0, vest=None, hat=None, bl=.55, hair=0x3a2c22, suspender=False, tilt=0):
    """trabalhador caído; cabeça para -z"""
    if bl: blood(x + .15, z - .1, bl, y)
    with at(x, y, z, ry, 0, tilt):
        box(.42, .2, .56, 0, .13, -.28, shirt, CLOTH, taper=.85); box(.36, .18, .2, 0, .12, .08, pants, CLOTH)
        if vest: box(.44, .205, .3, 0, .13, -.32, vest, CLOTH); box(.45, .21, .05, 0, .13, -.24, 0xd8d6a0, PLAIN, ink=False)
        if suspender: [box(.04, .21, .52, s * .1, .135, -.28, DARK, PLAIN, ink=False) for s in (-1, 1)]
        blob(.115, .115, .14, .02, .13, -.73, SKIN, PLAIN, 1, ry=.3, rough=.03); blob(.122, .1, .13, .02, .15, -.78, hair, PLAIN, 0, ry=.2)
        A = [((-.24, -.46), (-.52, -.3), (-.6, .0)), ((.24, -.46), (.5, -.62), (.36, -.9))] if pose == 0 else [((-.24, -.46), (-.55, -.6), (-.8, -.82)), ((.24, -.46), (.4, -.15), (.18, .02))] if pose == 1 else [((-.24, -.46), (-.38, -.1), (-.42, .2)), ((.24, -.46), (.56, -.42), (.84, -.3))]
        for a, b, c in A: beam((a[0], .14, a[1]), (b[0], .1, b[1]), .12, shirt, CLOTH); beam((b[0], .1, b[1]), (c[0], .07, c[1]), .09, SKIN, PLAIN); blob(.06, .04, .07, c[0], .06, c[1], SKIN)
        Lg = [((-.1, .14), (-.2, .55), (-.24, .95)), ((.1, .14), (.32, .5), (.16, .9))] if pose != 2 else [((-.1, .14), (-.13, .56), (-.36, .92)), ((.1, .14), (.14, .58), (.2, 1.0))]
        for a, b, c in Lg: beam((a[0], .13, a[1]), (b[0], .13, b[1]), .16, pants, CLOTH); beam((b[0], .13, b[1]), (c[0], .09, c[1]), .13, pants, CLOTH); box(.11, .13, .24, c[0], .08, c[1] + .05, 0x33271e, PLAIN)
    if hat is not None: helmet(x + math.cos(ry) * .5 - math.sin(ry) * .95, y + .02, z - math.sin(ry) * .5 - math.cos(ry) * .95, hat, rx=.5)
def slumped(x, z, ry, shirt=0x8a7a60, pants=0x5c4c3a, hat=None):
    """corpo sentado contra a parede (costas para -z)"""
    blood(x, z + .3, .6)
    with at(x, 0, z, ry):
        box(.42, .56, .24, 0, .38, -.02, shirt, CLOTH, rx=-.25, taper=.88); blob(.115, .14, .115, .06, .78, .06, SKIN, PLAIN, 1, ry=.2, rough=.03); blob(.12, .1, .12, .06, .85, .03, 0x3a2c22, PLAIN)
        for s in (-1, 1): beam((s * .12, .12, .1), (s * .2, .16, .5), .16, pants, CLOTH); beam((s * .2, .16, .5), (s * .27, .08, .92), .13, pants, CLOTH); box(.11, .22, .13, s * .28, .12, .97, 0x33271e, PLAIN); beam((s * .23, .56, 0), (s * .38, .25, .16), .12, shirt, CLOTH); beam((s * .38, .25, .16), (s * .34, .06, .4), .09, SKIN)
        if hat is not None: helmet(.06, .86, .05, hat)
def rails(P, step=.62, y=0, gauge=.38):
    """trilho por uma sequência de pontos (x,z)"""
    Q = [np.array(P[0], float)]
    for a, b in zip(P, P[1:]):
        a, b = np.array(a, float), np.array(b, float); n = max(1, round(np.linalg.norm(b - a) / step)); Q += [a + (b - a) * i / n for i in range(1, n + 1)]
    nm = []
    for i in range(len(Q)): d = Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]; d /= np.linalg.norm(d); nm.append(np.array([d[1], -d[0]]))
    for i, (q, n) in enumerate(zip(Q, nm)):
        box(1.15, .08, .17, q[0], y + .04, q[1], 0x5b4230, ry=math.atan2(-n[1], n[0]) + rnd(-.05, .05))
        if i:
            for s in (-gauge, gauge): a, b = Q[i - 1] + nm[i - 1] * s, q + n * s; beam((a[0], y + .13, a[1]), (b[0], y + .13, b[1]), .07, 0x6d6560, METAL)
def minecart(load='coal', c=0x5c564c):
    for z in (-.35, .35):
        for s in (-1, 1): cyl(.17, .17, .07, s * .38, .2, z, IRON, 9, METAL, rz=PI / 2)
    box(.7, .12, 1.25, 0, .36, 0, IRON, METAL)
    prism([(-.36, 0), (.36, 0), (.5, .62), (-.5, .62)], 1.3, c, METAL, 0, .42, 0)
    for z in (-.66, .66): box(1.04, .07, .06, 0, 1.03, z, IRON, METAL)
    for s in (-1, 1): box(.06, .07, 1.38, s * .5, 1.03, 0, IRON, METAL)
    if load == 'coal':
        for _ in range(12): rockp(rnd(.12, .2), rnd(-.32, .32), 1.05 + rnd(.08), rnd(-.48, .48), 0x3a3a3e)
    elif load == 'ore':
        for i in range(12): rockp(rnd(.1, .18), rnd(-.32, .32), 1.04 + rnd(.08), rnd(-.48, .48), [0x9aa4aa, 0x6d6a68][i % 2])
def rib(x, z, ry, w, h, c=0x5d432e, t=.2):
    """arco de madeira do túnel, no plano XY local"""
    with at(x, 0, z, ry): P = [(-w / 2, 0), (-w / 2, h * .62), (-w * .3, h * .92), (w * .3, h * .92), (w / 2, h * .62), (w / 2, 0)]; [beam((a[0], a[1], rnd(-.05, .05)), (b[0], b[1], rnd(-.05, .05)), t, c) for a, b in zip(P, P[1:])]
def web(x, y, z, r, ry):
    """teia de aranha: só linhas"""
    m = xf(x, y, z, 0, ry); K = [(r * rnd(.8, 1.1) * math.cos(a * .39), r * rnd(.8, 1.1) * math.sin(a * .39)) for a in range(5)]
    for a, b in K: line((0, 0, 0), (a, b, 0), m)
    for f in (.35, .6, .85): [line((a * f, b * f, 0), (c * f, d * f, 0), m) for (a, b), (c, d) in zip(K, K[1:])]
