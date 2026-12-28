"""Estrada de terra na mata, com a carruagem-loja do médico da peste (y = 0 na estrada; frente da carruagem para -x)."""
import base64
from itens import *
from cavalo import cavalo
import kit
NOME, E, CHAO_LUZ = 'mata', 48.0, 1536
SOL = dict(energia=4.6, direcao=(.50, .62, -.95), ceu=.62)      # x leste, y norte, z baixo (eixos do Blender): sol baixo, vindo do sudoeste
FIGURAS = ['n_corpo', 'n_cabeca', 'c_corpo', 'c_pescoco', 'c_cauda']
F, ZP, XF, XT, H_ = .8, 1.4, -3.2, 3.8, 2.2                     # piso, meia largura, frente, traseira, altura das paredes
CREME, VIGA, VIGA2, VERDE, VERM, FERRO = 0xd0b384, 0x55301f, 0x6b4029, 0x24503f, 0x7e2420, 0x33383d
dyn, uses, places, sons, repete, trees = [], [], [], [], {}, []
roads = [dict(p=[(-62, 14), (-46, 12.5), (-34, 7), (-24, 2.2), (-14, .3), (0, 0), (12, .4), (22, -2.5), (33, -9), (46, -12), (62, -12)], w=2.9, ruts=1)]
bare = [(1.2, 5.2, 4.3), (4.2, 7.4, 3.2), (-4, 4.0, 2.6), (6, 1, 3.2)]
def seg(x, z, a, b, c, d): X, Z = c - a, d - b; t = np.clip(((x - a) * X + (z - b) * Z) / (X * X + Z * Z), 0, 1); return np.hypot(x - a - X * t, z - b - Z * t)
def livre(x, z): # distância até a beira da estrada ou da clareira
    d = np.min([seg(x, z, *a, *b) for a, b in zip(roads[0]['p'], roads[0]['p'][1:])], 0) - roads[0]['w']; return np.minimum(d, np.min([np.hypot(x - a, z - b) - r for a, b, r in bare], 0))
def height(x, z):
    d = livre(np.asarray(x, float), np.asarray(z, float)); k = np.clip((d - .4) / 9, 0, 1); k = k * k * (3 - 2 * k); r = np.maximum(np.abs(x), np.abs(z)); s = np.clip((E - r) / 9, 0, 1)
    return (k * (1.5 + 1.2 * np.sin(x * .16 + 1) * np.cos(z * .13) + .55 * np.sin(x * .37 + z * .29)) + .16 * np.clip(1 - np.abs(d - .7) / .7, 0, 1)) * s

# ---------- carruagem ----------
def roda(r, x, z, n=10):
    with at(x, r, z):
        N = 20; P = lambda q, i: (q * math.sin(2 * PI * i / N), q * math.cos(2 * PI * i / N))
        for i in range(N):
            a, b, c, d = P(r - .1, i), P(r - .1, i + 1), P(r - .015, i + 1), P(r - .015, i); prism([a, b, c, d], .1, VIGA2, GRAIN, ink=False)
            a, b, c, d = P(r - .015, i), P(r - .015, i + 1), P(r, i + 1), P(r, i); prism([a, b, c, d], .112, FERRO, METAL, ink=False)
            for q in (r, r - .1): line((*P(q, i), .056), (*P(q, i + 1), .056)); line((*P(q, i), -.056), (*P(q, i + 1), -.056))
            if i % 4 == 0: box(.09, .125, .12, *P(r - .055, i), 0, FERRO, METAL, rz=-2 * PI * i / N, ink=False)
        for i in range(n): a = 2 * PI * (i + .5) / n; beam((.08 * math.sin(a), .08 * math.cos(a), 0), ((r - .1) * math.sin(a), (r - .1) * math.cos(a), 0), .052, VIGA2)
        s = 1 if z > 0 else -1; lathe([(.12, -.09), (.13, 0), (.1, .1), (.062, .15), (.062, .2)], 12, VIGA2, GRAIN, 0, 0, 0, rx=s * PI / 2); lathe([(.105, .085), (.1, .12)], 12, FERRO, METAL, 0, 0, 0, rx=s * PI / 2, caps=False); cyl(.045, .045, .03, 0, 0, s * .21, FERRO, 8, METAL, rx=PI / 2)
def trelica(w, h, y, m, z, c=VIGA, ry=0, arco=True):
    """janela em arco com treliça de losangos; (m, y, z) = centro da base"""
    with at(m, y, z, ry):
        n = 8; r = w / 2; A = [(r * math.cos(PI * i / n), h - r + r * math.sin(PI * i / n)) for i in range(n + 1)]
        if arco:
            for s in (-1, 1): # cantos acima do arco
                q = [p for p in A if p[0] * s >= -1e-6]; k = (s * r, h)
                for a, b in zip(q, q[1:]): prism([a, b, k], .1, VIGA2, GRAIN, ink=False)
            for a, b in zip(A, A[1:]): beam((*a, .0), (*b, .0), .055, c, ink=False, w=.17); line((*a, .09), (*b, .09))
        face([(-r, 0, -.02), (r, 0, -.02), (r, h, -.02), (-r, h, -.02)], [(0, 0), (1, 0), (1, 1), (0, 1)], hexc(0x9a6a2c), GLOW); face([(r, 0, -.03), (-r, 0, -.03), (-r, h, -.03), (r, h, -.03)], [(0, 0), (1, 0), (1, 1), (0, 1)], hexc(0x4f6257), GLOW)
        dentro = lambda x, y_: abs(x) <= r and 0 <= y_ <= (h - r + math.sqrt(max(0, r * r - x * x)) if arco else h); q = .125
        for s in (-1, 1):
            for i in range(-8, 16):
                P = [(x, s * x + i * q) for x in np.linspace(-r, r, 23)]; P = [p for p in P if dentro(*p)]
                if len(P) > 2: beam((*P[0], .012), (*P[-1], .012), .017, c, PLAIN, ink=False); beam((*P[0], -.05), (*P[-1], -.05), .017, c, PLAIN, ink=False)
def letra(txt, h, x, y, z, c, t=.02, ry=0):
    G = dict(T=[((0, 1), (.6, 1)), ((.3, 1), (.3, 0))], R=[((0, 0), (0, 1)), ((0, 1), (.5, .95)), ((.5, .95), (.5, .55)), ((.5, .55), (0, .5)), ((.2, .5), (.55, 0))], O=[((0, .1), (0, .9)), ((0, .9), (.3, 1)), ((.3, 1), (.6, .9)), ((.6, .9), (.6, .1)), ((.6, .1), (.3, 0)), ((.3, 0), (0, .1))], C=[((.55, .9), (.3, 1)), ((.3, 1), (0, .8)), ((0, .8), (0, .2)), ((0, .2), (.3, 0)), ((.3, 0), (.55, .1))], A=[((0, 0), (.3, 1)), ((.3, 1), (.6, 0)), ((.12, .4), (.48, .4))], S=[((.55, .9), (.25, 1)), ((.25, 1), (0, .75)), ((0, .75), (.55, .3)), ((.55, .3), (.3, 0)), ((.3, 0), (0, .1))])
    W = len(txt) * .85 * h - .25 * h
    with at(x, y, z, ry):
        for i, k in enumerate(txt):
            for a, b in G[k]: beam((-W / 2 + (i * .85 + a[0]) * h, a[1] * h, 0), (-W / 2 + (i * .85 + b[0]) * h, b[1] * h, 0), h * .15, c, PLAIN, ink=False, w=h * .15)
ARCO = lambda t, d=0: ((1.78 + d) * math.sin(t * 1.0) / math.sin(1.0), 2.92 + (.86 + d) * (math.cos(t * 1.0) - math.cos(1.0)) / (1 - math.cos(1.0)) + (0 if d else 0))   # t de -1 a 1 -> (z, y)
def telhado():
    n = 14; T = [-1 + 2 * i / n for i in range(n + 1)]; X = [-4.75, -2.6, -.4, 1.9, 4.1]
    def casca(f, xs, c, esp=.06, baixo=0x5a4030):
        for i, (t, u) in enumerate(zip(T, T[1:])):
            a, b = f(t), f(u); A, B = (a[0] * 1.0, a[1] + esp), (b[0], b[1] + esp); cor = tint(c, .09)
            for x, w in zip(xs, xs[1:]):
                L = math.hypot(b[0] - a[0], b[1] - a[1]); s0 = i * L / 1.25; k = cor * (1 + rnd(-.05, .05))
                face([(x, A[1], A[0]), (x, B[1], B[0]), (w, B[1], B[0]), (w, A[1], A[0])], [(s0, x / 1.25), (s0 + L / 1.25, x / 1.25), (s0 + L / 1.25, w / 1.25), (s0, w / 1.25)], k, PLANK); face([(w, a[1], a[0]), (w, b[1], b[0]), (x, b[1], b[0]), (x, a[1], a[0])], [(s0, w), (s0 + .2, w), (s0 + .2, x), (s0, x)], tint(baixo), GRAIN)
            if i % 2 == 0: line((xs[0], A[1], A[0]), (xs[-1], A[1], A[0]))
        for t in (0, -1): a = f(T[t]); box(xs[-1] - xs[0], .09, .05, (xs[0] + xs[-1]) / 2, a[1] + .02, a[0] + (.02 if t else -.02), 0x3f7a62, GRAIN)
    def arcada(f, x, g=.17, c=VIGA2, olho=True):
        for t, u in zip(T, T[1:]): a, b = f(t), f(u); beam((x, a[1] + .05, a[0]), (x, b[1] + .05, b[0]), g, c, w=.13)
        for s in (-1, 1): a = f(s); beam((x, a[1] + .05, a[0]), (x, a[1] - .16, a[0] + s * .1), .13, c)
        if olho: argola(x, f(0)[1] + .19, 0, .1, .04, c, ry=PI / 2, n=10, layer=GRAIN)
    casca(ARCO, X, VERDE)
    for x in (-4.75, 4.1): arcada(ARCO, x)
    for x in (-3.2, 3.8): # tímpanos
        P = [ARCO(t) for t in T if abs(ARCO(t)[0]) < 1.42]; P = [(-1.4, 2.98)] + [(a, b + .02) for a, b in P] + [(1.4, 2.98)]; prism([(-a if x < 0 else -a, b) for a, b in P], .1, CREME, PLANK, x, 0, 0, ry=PI / 2)
    # lambrequim vermelho na frente
    for t, u in zip(T, T[1:]): a, b = ARCO(t), ARCO(u); prism([(-a[0], a[1]), (-b[0], b[1]), (-b[0], b[1] - .17), (-(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .25), (-a[0], a[1] - .17)], .03, VERM, PLAIN, -4.66, 0, 0, ry=PI / 2)
    # lanternim com vãos em arco
    x0, x1 = -1.5, 2.9; f = lambda t: (.92 * t if abs(t) < 1 else .92 * t, 4.0 + .3 * (1 - t * t))
    for s in (-1, 1):
        box(x1 - x0, .1, .1, (x0 + x1) / 2, 3.62, s * .8, VIGA2); box(x1 - x0, .09, .1, (x0 + x1) / 2, 3.96, s * .8, VIGA2); face([(x0, 3.6, s * .77), (x1, 3.6, s * .77), (x1, 4, s * .77), (x0, 4, s * .77)][::s], [(0, 0), (1, 0), (1, 1), (0, 1)], hexc(0x120f0c), PLAIN); face([(x0, 3.6, s * .76), (x1, 3.6, s * .76), (x1, 4, s * .76), (x0, 4, s * .76)][::-s], [(0, 0), (1, 0), (1, 1), (0, 1)], hexc(0x5a4030), PLAIN)
        for i in range(9):
            x = x0 + .05 + i * (x1 - x0 - .1) / 8; box(.09, .3, .11, x, 3.79, s * .8, VIGA2)
            if i < 8: [beam((x + k * .27 + .27 - .2 * k, 3.83, s * .8), (x + .27 + k * .02, 3.93, s * .8), .05, VIGA2, ink=False) for k in (-1, 1)]
    for x in (x0, x1):
        for z in (-.8, -.4, 0, .4, .8): box(.1, .55, .07, x, 3.86, z, VIGA2)
        prism([(-.8, 3.5), (.8, 3.5), (.8, 4.0), (0, 4.28), (-.8, 4.0)], .03, 0x120f0c, PLAIN, x, 0, 0, ry=PI / 2)
    casca(f, [x0 - .22, .7, x1 + .22], VERDE); arcada(f, x0 - .22, .13); arcada(f, x1 + .22, .13)
    for x in (-2.3, .3, 2.4): # dobradiças de ferro
        for d in (0, .16): a, b = ARCO(.62), ARCO(.8); beam((x + d, a[1] + .085, a[0]), (x + d, b[1] + .085, b[0]), .045, FERRO, METAL, w=.03); beam((x + d, ARCO(-.62)[1] + .085, ARCO(-.62)[0]), (x + d, ARCO(-.8)[1] + .085, ARCO(-.8)[0]), .045, FERRO, METAL, w=.03)
    # chaminé do fogareiro
    cyl(.07, .07, .8, -2.3, 3.95, -.95, FERRO, 9, METAL); lathe([(.13, 0), (.03, .1)], 9, FERRO, METAL, -2.3, 4.4, -.95)
def corpo():
    L = XT - XF; u = lambda x: x - XF
    # chassi e saia
    for s in (-1, 1): box(8.6, .18, .16, -.5, .62, s * .95, VIGA); box(L, .3, .07, (XF + XT) / 2, .68, s * 1.42, VIGA2, PLANK, grain=0); box(L + .06, .09, .14, (XF + XT) / 2, .82, s * 1.45, VIGA)
    for x in (-3.0, 3.05): box(.16, .16, 3.1, x, .62 if x < 0 else .8, 0, VIGA)
    for x in (-4.4, -1.5, .4, 2, 3.7): box(.14, .12, 2.7, x, .6, 0, VIGA)
    box(L, .06, 2.8, (XF + XT) / 2, F - .03, 0, 0x8a623f, PLANK, grain=0); floor(XF, -ZP, XT, ZP + .1, F, 'madeira')
    # paredes: externa em tábuas claras; interna em madeira
    kw = dict(front=(PLANK, CREME), back=(PLANK, 0x8f6f4c), t=.12, y0=F, trim=None, topcol=VIGA)
    PO, BA = (u(-1.36), u(-.36), 0, 1.98), (u(.12), u(2.32), .7, 1.95); JS = [(u(-2.62), u(-2.0), .95, 1.85), (u(2.78), u(3.4), .95, 1.85)]; JN = [(.9, 1.5, .95, 1.85)]
    wall((XF, ZP), (XT, ZP), H_, [(*PO, 'open'), (*BA, 'open'), *[(*j, 'open') for j in JS]], **kw); wall((XT, -ZP), (XF, -ZP), H_, [(L - 1.75, L - 1.15, .95, 1.85, 'open')], **kw)
    wall((XF, -ZP), (XF, ZP), H_, [(.75, 1.25, .75, 1.75, 'open'), (1.55, 2.05, .75, 1.75, 'open')], **kw); wall((XT, ZP), (XT, -ZP), H_, [], **kw)
    for a, b, c, d in JS: trelica(b - a, d - c, F + c, (a + b) / 2 + XF, ZP)
    trelica(.6, .9, F + .95, -1.75, -ZP, ry=PI)
    with at(XF, 0, 0, -PI / 2):
        for m in (-.4, .4): trelica(.5, 1.0, F + .75, m, 0, arco=False)
    # estrutura aparente
    def esqueleto(s, posts, meio):
        z = s * (ZP + .085)
        for x in posts: box(.13, H_, .07, x, F + H_ / 2, z, VIGA)
        box(L, .13, .08, (XF + XT) / 2, F + H_ - .05, z, VIGA); box(L, .1, .075, (XF + XT) / 2, F + .06, z, VIGA)
        for a, b, y in meio: box(b - a, .1, .092, (a + b) / 2, F + y, z, VIGA)
    esqueleto(1, (-3.14, -2.72, -1.9, -1.43, -.29, .05, 2.39, 2.71, 3.47, 3.74), [(-3.14, -1.43, .88), (2.39, 3.74, .88), (.05, 2.39, .63)])
    esqueleto(-1, (-3.14, -2.12, -1.38, -.4, .6, 1.6, 2.68, 3.74), [(-3.14, 3.74, .88)])
    for s, V in ((1, [(-2.7, -1.92), (-3.1, -2.74), (-1.88, -1.45), (.1, .82), (.85, 1.6), (1.62, 2.36), (2.74, 3.44)]), (-1, [(-3.1, -2.17), (-2.07, -1.43), (-1.33, -.45), (-.35, .55), (.65, 1.55), (1.65, 2.63), (2.73, 3.7)])):
        for a, b in V: # escoras em V
            y1 = F + (.58 if .05 <= a < 2.3 and s > 0 else .83); m = (a + b) / 2; z = s * (ZP + .08); beam((a + .05, y1, z), (m, F + .1, z), .075, VIGA, w=.05); beam((b - .05, y1, z), (m, F + .1, z), .075, VIGA, w=.05)
    for s in (-1, 1):
        for x in (XF, XT): box(.2, H_ + .1, .2, x, F + H_ / 2, s * ZP, VIGA)
    for x in (-3.2, -1.5, -.1, 2.45, 3.8): box(.13, .15, 2.95, x, F + H_ + .02, 0, VIGA)
    for x in (XF - .085, XT + .085):
        for y in (.06, .66, H_ - .05): box(.07, .11, 2.7, x, F + y, 0, VIGA)
        for z in (-.75, 0, .75): box(.07, H_, .11, x, F + H_ / 2, z, VIGA) if x > 0 or z == 0 else None
    # moldura do balcão, prateleira de atendimento e letreiro
    for x in (.12, 2.32): box(.07, 1.27, .2, x, F + 1.32, ZP, VIGA2)
    box(2.34, .08, .2, 1.22, F + 1.98, ZP, VIGA2); box(2.45, .07, .82, 1.22, F + .71, ZP - .02, 0x8a5a38, PLANK, grain=0); [prism([(0, 0), (.3, 0), (0, -.32)], .06, VIGA, GRAIN, x, F + .67, ZP + .1, ry=-PI / 2) for x in (.3, 1.22, 2.14)]
    box(2.3, .6, .42, 1.22, F + .33, ZP - .3, 0x7a5638, PLANK, grain=1); solid(.1, ZP - .53, 2.36, ZP)
    # porta: batentes e arco
    for x in (-1.39, -.33): box(.1, 2.05, .22, x, F + 1.0, ZP, VIGA2)
    box(1.16, .12, .24, -.86, F + 2.03, ZP, VIGA2)
    # escada
    for i, (y, z) in enumerate(((.2, 2.42), (.4, 2.12), (.6, 1.82))): box(1.12, .06, .36, -.86, y - .03, z, 0x7a5236, PLANK, grain=0); floor(-1.42, z - .2, -.3, z + .2, y, 'madeira')
    for s in (-1, 1): prism([(0, .72), (.1, .72), (1.08, .22), (1.08, 0), (.92, 0), (0, .45)], .06, VIGA2, GRAIN, -.86 + s * .6, .1, 1.5, ry=-PI / 2); solid(-.86 + s * .6 - .04, 1.5, -.86 + s * .6 + .04, 2.55)
    # estrado para o freguês
    box(2.5, .05, .95, 1.25, .285, 2.4, 0x8a6a48, PLANK, grain=2); [box(.1, .26, .9, x, .13, 2.4, VIGA) for x in (.12, 1.25, 2.38)]; floor(0, 1.75, 2.5, 2.88, .31, 'madeira')
    # rodas, eixos, molas
    for s in (-1, 1): roda(.62, -3.0, s * 1.66); roda(.8, 3.05, s * 1.66); solid(-3.6, min(s * 1.5, s * 1.8), -2.4, max(s * 1.5, s * 1.8)); solid(2.55, min(s * 1.5, s * 1.8), 3.8, max(s * 1.5, s * 1.8))
def boleia():
    box(1.5, .07, 2.7, -3.95, F - .02, 0, 0x7a5638, PLANK, grain=2); box(.1, .3, 2.75, -4.7, .72, 0, VIGA2, PLANK, grain=2); [box(1.5, .28, .07, -3.95, .68, s * 1.35, VIGA2, PLANK, grain=0) for s in (-1, 1)]; solid(-4.75, -1.42, -3.2, 1.42)
    for s in (-1, 1): box(.62, .11, .14, -4.75, .84, s * 1.2, VIGA); box(.16, .13, .16, -4.9, .84, s * 1.2, FERRO, METAL)
    with at(-3.62, F, 0, -PI / 2): # banco de encosto entalhado
        box(1.95, .1, .58, 0, .45, .05, 0x7a4a30, PLANK, grain=0); box(1.9, .4, .5, 0, .21, .05, VIGA2, PLANK, grain=0)
        prism([(-1, 0), (1, 0), (1, .55), (.8, .68), (.35, .72), (.2, .82), (-.2, .82), (-.35, .72), (-.8, .68), (-1, .55)], .07, 0x7a4a30, PLANK, 0, .45, -.27, rx=-.12)
        for i in range(4): box(1.7, .02, .02, 0, .58 + i * .13, -.24 - i * .014, VIGA, PLAIN, ink=False)
        for s in (-1, 1):
            box(.12, .52, .68, s * .98, .25, .05, VIGA2); fio([(s * .98, .5, -.2), (s * .98, .72, -.18), (s * .98, .72, .33), (s * .98, .5, .35)], .014, LATA, METAL); [fio([(s * .98, .5, -.05 + i * .13), (s * .98, .72, -.05 + i * .13)], .008, LATA, METAL, 4) for i in range(3)]
            fio([(s * .12, 1.13, -.26), (s * .22, 1.2, -.26), (s * .32, 1.13, -.26), (s * .26, 1.08, -.25)], .01, LATAO, n=4)
        box(.5, .1, .4, -.5, .54, .05, 0x7a2b26, CLOTH, taper=.92); box(.44, .3, .12, -.5, .72, -.15, 0x8a6a3a, CLOTH, rx=-.2, taper=.9)
    # lampiões dos cantos, cesto com frasco
    for s in (-1, 1): beam((-3.3, 2.85, s * 1.5), (-3.62, 2.85, s * 1.62), .05, FERRO, METAL); lantern(-3.62, 2.3, s * 1.62, 60 if s > 0 else 34, 2.6)
    with at(-3.36, 2.05, -.95, -PI / 2): argola(0, .1, .1, .17, .008, FERRO, rx=PI / 2, n=10, sx=1.3); argola(0, 0, .1, .13, .008, FERRO, rx=PI / 2, n=10, sx=1.3); [beam((.22 * math.cos(a), .1, .1 + .17 * math.sin(a)), (.17 * math.cos(a), 0, .1 + .13 * math.sin(a)), .012, FERRO, PLAIN, ink=False) for a in [i * PI / 5 for i in range(10)]]; frasco(.04, .01, .1, 0x5b8f9a, .06, .2); frasco(-.09, .01, .08, 0x8a5a9a, .045, .15)
    # timão, travessa e varais do cavalo
    beam((-4.5, .55, 0), (-5.35, .62, 0), .16, VIGA2); box(.16, .13, 1.75, -5.3, .7, 0, VIGA2); [box(.18, .15, .13, -5.3, .7, s * .72, FERRO, METAL) for s in (-1, 0, 1)]
    for s in (-1, 1): fio([(-5.25, .72, s * .7), (-5.8, .95, s * .62), (-6.7, 1.1, s * .47), (-7.1, 1.15, s * .45), (-7.45, 1.24, s * .5)], [.055, .05, .045, .04, .03], VIGA2, GRAIN, 7, ink=(0,)); box(.12, .12, .12, -5.8, .95, s * .62, FERRO, METAL); beam((-6.74, 1.05, s * .47), (-6.74, 1.24, s * .37), .035, 0x6b331b); fio([(-5.3, .72, s * .3), (-6.2, .9, s * .5), (-6.95, 1.18, s * .39)], .013, FERRO, METAL, 4); fio([(-4.0, 1.42, s * .16), (-5.4, 1.62, s * .14), (-6.62, 1.63, s * .1)], .009, 0x6b331b, n=4)
def traseira():
    with at(XT + .12, 0, 0, PI / 2): # grade com carga
        box(2.5, .08, .62, 0, .74, .3, 0x7a5638, PLANK, grain=0); [box(.09, .95, .09, s * 1.18, 1.15, .56, VIGA) for s in (-1, 1)]; [box(2.45, .07, .05, 0, y, .56, VIGA) for y in (1.12, 1.5)]; solid(-1.25, 0, 1.25, .66)
        with at(0, .78, 0): barrel(-.75, .28, .82, solid_=False); crate(.55, .45, .42, -.02, .28); galao(.52, 0, .22, 0x55613a, .1); galao(.88, 0, .24, CRUZ, -.1); mochila(-.02, .45, .28, 0x6a5a3a, .2, .8)
        corda(.95, 1.62, .6, .12, rx=0); wheel(.42, -.55, 1.95, .16, VIGA2, n=10); [beam((x, .8, .12), (x, 3.1, .1), .05, VIGA) for x in (.35, .8)]; [box(.45, .045, .06, .575, 1.0 + i * .3, .12, VIGA) for i in range(7)]
def porta():
    with into('porta', True): # origem na dobradiça; folha para +x
        w, h = 1.0, 1.93; box(w - .02, h, .06, w / 2, h / 2, 0, VERM, PLANK, grain=1)
        for s in (-1, 1):
            z = s * .035; box(.09, h, .02, .05, h / 2, z, VIGA2, ink=False); box(.09, h, .02, w - .05, h / 2, z, VIGA2, ink=False); box(w, .1, .02, w / 2, .05, z, VIGA2, ink=False); box(w, .09, .02, w / 2, h - .05, z, VIGA2, ink=False); box(w - .1, .05, .02, w / 2, 1.42, z, VIGA2, ink=False)
            box(w - .2, .34, .012, w / 2, 1.64, z * .95, 0x15120f, PLAIN, ink=False); [beam((.12 + i * .19 + k * 0, 1.47, z), (.12 + i * .19 + .19 * k, 1.81, z), .016, VIGA2, PLAIN, ink=False) for i in range(5) for k in (0, 1) if not (i == 4 and k)]; [beam((.12 + i * .19 + .19, 1.47, z), (.12 + i * .19, 1.81, z), .016, VIGA2, PLAIN, ink=False) for i in range(4)]
            for y in (.3, 1.15): box(.5, .045, .012, .28, y, z * 1.25, FERRO, METAL, ink=False)
            blob(.035, .035, .03, .87, .93, s * .065, LATAO); box(.06, .12, .012, .87, .9, z * 1.25, FERRO, METAL, ink=False)
        Z, C = .045, 0xc98a72 # arabescos pintados
        for s in (-1, 1):
            q = lambda P: [(w / 2 + s * a, b, Z) for a, b in P]
            for P in ([(0, .22), (.12, .3), (.2, .42), (.16, .54), (.07, .52), (.08, .44)], [(0, .55), (.1, .62), (.23, .66), (.28, .78), (.2, .86), (.13, .8), (.17, .73)], [(0, .85), (.08, .95), (.22, 1.0), (.27, 1.12), (.18, 1.2), (.1, 1.14)], [(0, 1.05), (.05, 1.18), (.13, 1.28), (.24, 1.3)]): fio(q(P), .009, C, n=4)
            for a, b in ((.2, .3), (.26, .55), (.28, .9), (.06, 1.32)): blob(.025, .035, .008, w / 2 + s * a, b, Z, 0xb9584a, ry=0)
        blob(.045, .07, .01, w / 2, .7, Z, 0xd0a070, ry=0); blob(.03, .045, .01, w / 2, 1.0, Z, 0xd0a070, ry=0); fio([(w / 2, .18, Z), (w / 2, 1.34, Z)], .008, C, n=4)
    dyn.append(dict(n='porta', p=[-1.36, F + .01, ZP], c=0, o=1.62, l=(.62, .5, 0))); kit.cols.append(['b', -.86, ZP, .5, .06, 0, 'porta', F]); uses.append(dict(k='porta', p=[-.86, 1.8, ZP], r=2.0, t=['Abrir porta', 'Fechar porta']))
    with into('balcao', True): # tampa do balcão, presa em cima; abre para fora
        w, h = 2.14, 1.2; box(w, h, .05, 0, -h / 2, 0, CREME, PLANK, grain=0, mats={'-z': (PLANK, 0x8f6f4c)})
        for y in (-.05, -h / 2, -h + .05): box(w, .09, .09, 0, y, 0, VIGA2)
        for x in (-1.03, 0, 1.03): box(.09, h, .085, x, -h / 2, 0, VIGA2)
        for x in (-.8, .8): box(.05, .5, .1, x, -.25, 0, FERRO, METAL)
        letra('TROCAS', .3, 0, -.47, .06, 0xe2c78a); [cruz(x, -.86, .05, .24, VERM, .02) for x in (-.52, .52)]
        for i in range(12): x = -.98 + i * .178; prism([(x - .089, 0), (x + .089, 0), (x + .06, -.13), (x - .06, -.13)], .02, VERM if i % 2 else BORDA_, CLOTH, 0, -h, 0, ink=False)
    dyn.append(dict(n='balcao', p=[1.22, F + 1.93, ZP + .09], c=0, o=-1.78, l=(.75, .6, 0), eixo='x', esc='escoras', dica=[1.22, 1.5, 1.6])); uses.append(dict(k='balcao', p=[2.3, 1.6, ZP + .1], r=1.9, t=['Abrir balcão', 'Fechar balcão']))
    a = -1.78 + PI / 2
    with into('escoras', True):
        for x in (.2, 2.24): fio([(x, F + 1.0, ZP + .1), (x, F + 1.93 + .19, ZP + .09 + .95)], .016, FERRO, METAL)
def lampiao(x, y, z, w, corrente=.3): lantern(x, y, z, w, 2.0); fio([(x, y + .5, z), (x, y + .5 + corrente, z)], .01, FERRO, n=4)
def prateleira(w, x, z, ry, ys, d=.34, h=None):
    with at(x, F, z, ry):
        for s in (-1, 1): box(.05, h or max(ys) + .06, d, s * w / 2, (h or max(ys) + .06) / 2, 0, VIGA)
        for y in ys: box(w, .035, d, 0, y, 0, 0x8a6242, PLANK, grain=0); box(w, .05, .015, 0, y + .035, d / 2, VIGA2, PLAIN, ink=False)
        solid(-w / 2 - .03, -d / 2, w / 2 + .03, d / 2)
def loja():
    # parede do fundo (norte): armas em cima, prateleiras embaixo
    box(3.0, .95, .03, .55, F + 1.6, -1.3, 0x6d4a32, PLANK, grain=0); box(3.1, .05, .07, .55, F + 2.09, -1.29, VIGA); box(3.1, .05, .07, .55, F + 1.11, -1.29, VIGA)
    def gancho(x, y): fio([(x, y, -1.29), (x, y - .01, -1.21), (x, y + .03, -1.2)], .008, FERRO, n=4)
    def pend(f, x, y, rz=0, z=-1.225, **k):
        with at(x, F + y, z, 0, 0, rz): f(**k)
    pend(fuzil, -.2, 1.92, .03, mira=True); pend(espingarda, -.25, 1.66, -.03); pend(fuzil, -.2, 1.4, 0); pend(besta, 1.35, 1.92, 0, z=-1.22 + .0) if False else None
    with at(1.0, F + 1.72, -1.19, 0, PI / 2): besta()
    with at(1.45, F + 1.24, -1.22): taco()
    pend(facao, 1.72, 1.34, -PI / 2, L=.5); pend(machado, 1.95, 1.95, -PI / 2, L=.62); pend(facao, 1.0, 1.24, 0, L=.42)
    pistola(.52, F + 1.92, -1.25, 0, True); pistola(.5, F + 1.72, -1.25, 0, True)
    for x, y in ((-.5, 1.9), (.2, 1.92), (-.5, 1.64), (.1, 1.65), (-.5, 1.38), (.2, 1.38), (.52, 1.9), (.5, 1.7), (1.95, 1.98), (1.72, 1.4)): gancho(x, F + y)
    for x, y in ((-.62, 1.8), (-.62, 1.54), (-.62, 1.27), (.68, 1.84), (1.25, 1.55)): etiqueta(x, F + y, -1.26, rx=0)
    YS = [.08, .42, .76, 1.05]; prateleira(3.0, .55, -1.15, 0, YS, .32)
    with at(.55, F, -1.15):
        y = 1.07 # topo
        with at(-1.25, y, 0): kit_medico(.3)
        latas(5, -.95, y, .03, pilha=2); [garrafa(-.42 + i * .085, y, 0) for i in range(4)]; mascara_gas(.05, y, .0, .1); radio(.36, y, 0, -.1); capacete(.72, y, 0); caixa_municao(1.02, y, .02, -.08); lanterna_mao(1.33, y, .06, .3)
        y = .78; [racao(-1.35 + i * .165, y, .03, rnd(-.1, .1)) for i in range(6)]; [remedio(-.32 + (i % 5) * .06, y, -.02 + (i // 5) * .07) for i in range(10)]; [atadura(.06 + i * .078, y, .03) for i in range(4)]; [atadura(.1 + i * .078, y + .056, .03) for i in range(3)]; caixa_municao(.62, y, 0, 0, False); caixa_municao(.95, y, 0, 0, False); [frasco(1.2 + i * .1, y, .02, c) for i, c in enumerate((0x6db36a, 0xb0563a, 0x7a5a9a))]
        y = .44; latas(7, -1.35, y, 0); latas(5, -.62, y, .02); corda(-.05, y + .02, 0); galao(.35, y, 0, CRUZ, 0, .68); galao(.62, y, 0, 0x3f6a86, 0, .68); [livro(.92, y + i * .036, 0, c, rnd(-.2, .2)) for i, c in enumerate((0x7a3a2c, 0x3f5663, 0x7e6a3c))]; ratoeira(1.25, y, 0)
        y = .1; crate(.42, .26, .28, -1.2, 0, y); [maca(-1.33 + (i % 4) * .085, y + .22, -.06 + (i // 4) * .09, [0xa8342a, 0x8a9a3a][i % 3 == 0]) for i in range(8)]; [garrafa(-.85 + i * .09, y, .02, 0x7a8a5a if i % 2 else AGUA) for i in range(5)]; sac = lambda x: (blob(.15, .13, .13, x, y + .12, 0, 0xb09a72, CLOTH, 1, rough=.06), blob(.05, .04, .05, x, y + .27, 0, 0xb09a72, CLOTH)); sac(-.2); sac(.15); kit = at(.6, y, 0)
        with kit: kit_medico(.36, 0x8a2f28, BRANCO)
        pot(1.0, y, 0, r=.1, h=.14); pot(1.27, y, 0, 0xa5623a, .09, .12)
    # balcão: o que fica à mostra, com o meio livre para o mercador
    y = F + .75
    with at(.42, y, 1.2, .15): kit_medico(.3)
    with at(.38, y, 1.58, .1): # estojo aberto com seringas
        box(.36, .03, .22, 0, .015, 0, COURO, GRAIN); box(.34, .01, .2, 0, .034, 0, 0x8a2f28, CLOTH, ink=False); [seringa(-.02, .036, -.06 + i * .055, .05) for i in range(3)]; [remedio(.13, .035, -.05 + i * .06, [0xd07a2e, 0x5a8a9a][i % 2]) for i in range(2)]
    [racao(.76 + i * .02, y + i * .036, 1.62, .1 + i * .12, False) for i in range(3)]; pistola(2.0, y + .0, 1.62, 2.6); [lathe([(.008, 0), (.008, .025), (0, .042)], 5, LATAO, PLAIN, 1.78 + .04 * (i % 3), y, 1.55 + .035 * (i // 3), ink=False) for i in range(6)]; latas(3, 1.98, y, 1.2, pilha=2); [garrafa(1.78 + i * .085, y, 1.17) for i in range(2)]; pao(2.12, y, 1.4, .3)
    with at(1.55, y, 1.64, .4): facao(.26)
    for x, z in ((.42, 1.73), (.8, 1.74), (1.45, 1.74), (1.98, 1.745)): etiqueta(x, y, z)
    [cyl(.016, .016, .005, 1.12 + .035 * math.cos(i * 2.1), y + .003 + .005 * (i % 3), 1.62 + .03 * math.sin(i * 2.1), LATAO, 7, ink=False) for i in range(8)]
    # pendurados no balcão e nas vigas
    for x, c in ((.35, 0x5e7040), (2.12, 0x8a7a48)): ervas(x, F + 1.92, ZP - .16, c, .26)
    alhos(2.24, F + 1.95, ZP - .18); [ervas(-2.95 + i * .27, F + 2.12, -.55 + .1 * (i % 2), [0x5e7040, 0x8a7a48, 0x7a4a6a, 0x6a7a4a][i % 4], .3) for i in range(5)]; alhos(-1.5, F + 2.1, -.95); corda(2.45, F + 1.8, -.6, .12, rx=0)
    lampiao(.32, F + 1.92, .0, 74, .1); lampiao(2.7, F + 1.9, .2, 46, .1); lampiao(-2.1, F + 1.9, .1, 42, .1); lamp(1.24, 2.62, 2.0, 26, r=.15)
    # traseira: remédios e carga
    prateleira(1.5, XT - .24, -.45, -PI / 2, [.08, .5, .92, 1.34], .32, 1.75)
    with at(XT - .24, F, -.45, -PI / 2):
        for i, (yy, c) in enumerate(((1.36, BRANCO), (1.36, 0x8a2f28), (.94, BRANCO))):
            with at([-.5, -.1, .5][i], yy, 0): kit_medico(.32, c, CRUZ if c == BRANCO else BRANCO)
        mochila(.42, 1.36, 0, OLIVA, 0, .72); [remedio(-.66 + (i % 6) * .062, .94, -.04 + (i // 6) * .075, [0xd07a2e, 0x5a8a9a, 0xa8342a][i % 3]) for i in range(12)]; [frasco(-.2 + i * .1, .94, .02, c) for i, c in enumerate((0x6db36a, 0x4a7a9a, 0xc4a03a, 0x8a5a9a))]
        [racao(-.6 + i * .17, .52, .02) for i in range(4)]; latas(6, .12, .52, .02, pilha=2); crate(.5, .28, .28, -.42, 0, .1); [pao(-.42, .28 + .02 * i, -.05 + i * .09, .1) for i in range(2)]; galao(.15, .1, 0, 0x55613a, 0, .7); capacete(.5, .1, 0, 0x6a6d6c); capacete(.5, .19, 0, OLIVA)
    with at(0, F, 0): crate(.6, .5, .5, 3.35, .85); barrel(2.72, 1.02, .72, solid_=False)
    round_(2.72, 1.02, .28); solid(3.05, .6, 3.65, 1.12)
    with at(3.35, F + .5, .85): mochila(0, 0, 0, 0x7a5a3a, .4, .8)
    # canto de morar: cama, mesa de alquimia, fogareiro
    with at(-2.42, F, -.92, PI / 2):
        box(.8, .3, 1.45, 0, .15, 0, VIGA2, PLANK, grain=2); box(.76, .13, 1.4, 0, .36, 0, 0xcfc4ac, CLOTH); box(.8, .07, .95, 0, .43, .22, 0xb9a58a, QUILT, mats={'+y': (QUILT, 0xd8c8b0)}, fit=True); box(.55, .11, .3, 0, .47, -.5, 0xe6dcc6, CLOTH, taper=.85); solid(-.42, -.75, .42, .75)
    with at(-2.3, F, 1.1):
        box(1.4, .05, .48, 0, .74, 0, 0x7a5638, PLANK, grain=0); [box(.06, .72, .06, a * .64, .36, b * .18, VIGA) for a in (-1, 1) for b in (-1, 1)]; solid(-.72, -.26, .72, .26)
        y = .765; livro(-.45, y, 0, 0x3f5663, .3); livro(-.44, y + .036, .01, 0x7a3a2c, -.1); frasco(-.15, y, .05, 0x6db36a, .06, .2); frasco(-.02, y, -.05, 0xb0563a, .045, .15); cyl(.05, .045, .07, .16, y + .035, 0, 0x8d8a80, 9, STONE); fio([(.16, y + .06, 0), (.21, y + .15, .02)], .012, 0x9a958a); box(.24, .006, .18, .42, y + .004, .02, 0xe6d9b4, PLAIN, ry=.15); fio([(.5, y + .015, .05), (.58, y + .02, -.06)], .004, DARK, n=4); lathe([(.035, 0), (.04, .02)], 8, LATAO, PLAIN, .28, y, .13); cyl(.016, .016, .09, .28, y + .06, .13, 0xe8dfc8, 6, ink=False); blob(.009, .02, .009, .28, y + .12, .13, 0xffd070, GLOW, j=0); lamp(.28, y + .3, .05, 7); halos.append([*[round(float(v), 2) for v in world((.28, y + .12, .13))], .5, 'g'])
    with at(-2.35, F, .62): cyl(.17, .17, .04, .0, .45, 0, 0x7a5638, 9, PLANK); [beam((.1 * math.cos(a), .43, .1 * math.sin(a)), (.16 * math.cos(a), 0, .16 * math.sin(a)), .035, VIGA) for a in (0, 2.1, 4.2)]; round_(0, 0, .17)
    box(1.5, .02, .8, -.35, F + .012, .15, 0x8a3a2c, RUG, fit=True, mats={k: (PLAIN, 0x8a3a2c) for k in ('+x', '-x', '+z', '-z')})
    # mapa e cartaz na parede da frente e do fundo
    with at(XF + .08, F + 1.55, -1.02, PI / 2): box(.34, .42, .01, 0, 0, 0, 0xd8c48c, PLAIN); cruz(.05, .05, .008, .05); [beam((-.12 + i * .08, -.12 + .05 * (i % 2), .008), (-.04 + i * .08, -.07 - .05 * (i % 2) + .02, .008), .006, 0x5a4030, PLAIN, ink=False) for i in range(3)]

# ---------- arredores ----------
def carro():
    with at(14.6, 0, 4.7, .62, 0, .04): # sedã enferrujado, de nariz para o mato
        R1, R2 = 0x7d4a30, 0x5f7470
        prism([(-2.1, .35), (2.15, .35), (2.2, .72), (1.2, .86), (-1.35, .9), (-2.15, .82)], 1.68, R2, METAL); prism([(-1.4, .88), (1.05, .86), (.5, 1.38), (-.95, 1.4)], 1.46, R1, METAL)
        for s in (-1, 1): prism([(-1.2, .92), (-.32, .92), (-.32, 1.32), (-.88, 1.33)], .02, 0x1a2224, PLAIN, 0, 0, s * .735); prism([(-.22, .92), (.86, .9), (.45, 1.31), (-.22, 1.32)], .02, 0x1a2224, PLAIN, 0, 0, s * .735); box(.9, .3, .02, .3, .58, s * .85, R1, METAL); line((-.27, .4, s * .845), (-.27, .9, s * .845)); line((.8, .4, s * .845), (.9, .86, s * .845))
        box(.04, .5, 1.3, .84, 1.12, 0, 0x2a3638, PLAIN, rz=.78); box(.05, .22, 1.7, 2.2, .45, 0, LATA, METAL); box(.05, .2, 1.7, -2.14, .5, 0, LATA, METAL)
        for s in (-1, 1): cyl(.1, .1, .05, 2.2, .68, s * .6, 0xc9c4ae, 8, rz=PI / 2)
        for x in (-1.35, 1.35):
            for s in (-1, 1): cyl(.33, .33, .2, x, .28 if (x, s) != (1.35, 1) else .2, s * .78, 0x26282b, 11, rx=PI / 2); cyl(.18, .18, .21, x, .28 if (x, s) != (1.35, 1) else .2, s * .78, R1, 8, METAL, rx=PI / 2, ink=False)
        for i in range(16): blob(rnd(.12, .3), rnd(.05, .1), rnd(.12, .28), rnd(-1.9, 2), [.92, 1.42][i % 3 == 0] if True else 0, rnd(-.6, .6), [0x5f7440, 0x4b5e34, 0x74854a][i % 3], CLOTH, rough=.2) if i % 3 == 0 and False else blob(rnd(.12, .28), .05, rnd(.12, .28), rnd(1.25, 2) * (1 if i % 2 else -1), .87, rnd(-.6, .6), [0x5f7440, 0x4b5e34, 0x74854a][i % 3], CLOTH, rough=.2)
        solid(-2.2, -.9, 2.25, .9)
def fogueira(x, z):
    with at(x, 0, z):
        for i in range(10): a = i * 2 * PI / 10; rockp(rnd(.12, .17), .52 * math.cos(a), .06, .52 * math.sin(a), 0x7c776c)
        cyl(.42, .44, .03, 0, .015, 0, 0x26211d, 10, ink=False); [log(.75, .06, .1 * math.cos(a), .1, .1 * math.sin(a), ry=a, rz=.25, c=0x4a3526) for a in (0, 1.2, 2.3, 3.5)]; blob(.2, .07, .2, 0, .07, 0, 0xd2521a, GLOW, 1, rough=.2, j=0)
        P = [(.85 * math.cos(a), 0, .85 * math.sin(a)) for a in (.5, 2.6, 4.7)]; [beam(p, (-p[0] * .08, 1.6, -p[2] * .08), .045, PINE) for p in P]; fio([(0, 1.5, 0), (0, .9, 0)], .008, FERRO, n=4); lathe([(.13, 0), (.2, .08), (.2, .2), (.17, .26)], 10, 0x2f3438, METAL, 0, .6, 0); cyl(.17, .17, .01, 0, .83, 0, 0x9a5a34, 10, ink=False); argola(0, .87, 0, .18, .007, FERRO, n=12)
        lamp(0, .5, 0, 130, 'b', r=.2); lamp(0, 1.15, .4, 40, 'b', r=.2); round_(0, 0, .75)
        uses.append(dict(k='_fogo', p=[round(float(v), 2) for v in world((0, .06, 0))], ry=0)); uses.append(dict(k='_fumaca', p=[round(float(v), 2) for v in world((0, 1.5, 0))])); halos.append([round(x, 2), .5, round(z, 2), 3.2, 'b']); sons.append(dict(k='fogo', p=[x, .4, z]))
    for a, L in ((1.0, 1.7), (2.9, 1.5)):
        X, Z = x + 1.75 * math.cos(a), z + 1.75 * math.sin(a); log(L, .2, X, .18, Z, ry=PI / 2 - a, c=0x5e4632)
        with at(X, 0, Z, PI / 2 - a): solid(-L / 2, -.2, L / 2, .2)
def beira():
    fogueira(5.6, 8.0); carro()
    with at(6.9, 0, 8.6, -.5): crate(.55, .42, .42, 0, 0); garrafa(.05, .43, .05); latas(2, -.2, .43, 0); solid(-.3, -.25, .3, .25)
    # cavalete da loja
    with at(3.15, 0, 3.7, -.3):
        for s in (-1, 1): box(.78, 1.0, .035, 0, .5, s * .17, 0x3a4a42 if s > 0 else VIGA2, PLANK, rx=-s * .3, grain=1); [beam((x, .02, s * .32), (x, 1.03, s * .02), .06, VIGA2) for x in (-.4, .4)]
        with at(0, .52, .19, 0, -.3): letra('TROCAS', .13, 0, .18, .01, 0xe8dcb4); cruz(0, -.08, .012, .26, 0xc8483a, .012); box(.5, .015, .01, 0, .1, .01, 0xe8dcb4, PLAIN, ink=False)
        solid(-.42, -.32, .42, .32)
    # placa de madeira na beira da estrada
    with at(-8.2, 0, 4.2, .35):
        beam((0, -.1, 0), (.05, 2.1, 0), .11, VIGA2)
        for y, d, w in ((1.8, 1, .95), (1.5, -1, .85)): prism([(-w / 2, -.11), (w / 2, -.11), (w / 2 + .16 * (d > 0), 0) if d > 0 else (w / 2, .0), (w / 2, .11), (-w / 2, .11), (-w / 2 - .16 * (d < 0), 0)], .05, 0x9a7650, PLANK, .05, y, .08, rz=rnd(-.05, .05), rot=True); [box(rnd(.1, .2), .03, .01, -.25 + i * .22, y, .112, 0x3a2c22, PLAIN, ink=False) for i in range(3)]
        round_(0, 0, .12)
    # cerca velha
    for x, z, n in ((-25, 9.8, 4), (17.5, -5.6, 5)):
        for i in range(n):
            X, Z = x + i * 1.9, z + (.12 * i if x < 0 else -.95 * i) - (1.35 * i * (x < 0) * .6); y = float(height(X, Z)); a = rnd(-.12, .12); beam((X, y - .1, Z), (X + a, y + 1.05, Z), .11, 0x6b5a45)
            if i: [beam((q[0], q[1] + h, q[2]), (X, y + h - (rnd(.4) if i == 3 else 0), Z), .06, 0x75634c) for h in (.45, .85)]
            q = (X, y, Z); round_(X, Z, .14)
    # tronco caído com cogumelos
    x, z = -11.5, -6.6; y = float(height(x, z)); log(5.2, .38, x, y + .3, z, ry=.35, c=0x5a4a38)
    with at(x, y, z, .35): solid(-2.6, -.35, 2.6, .35); [(cyl(.02, .025, .08, -1.8 + i * .4, .7, .1 * math.sin(i * 2), BRANCO, 5, ink=False), lathe([(.075, 0), (.05, .035), (0, .05)], 7, 0xb0452e, PLAIN, -1.8 + i * .4, .73, .1 * math.sin(i * 2))) for i in range(8)]; [blob(rnd(.2, .45), .07, .2, rnd(-2.2, 2.2), .66, 0, 0x5f7440, CLOTH, rough=.2) for _ in range(6)]
def vegetacao():
    G = [0x5a7a42, 0x6b8a48, 0x48683a, 0x7a9050]
    for v in range(3): # árvores altas, com raízes, galhos e copa cheia
        with into(f'arvore{v}', True):
            h = 6.2 + v * .9; k = [(0, 0), (.12, .05), (-.1, .2), (.15, .1)]; q = lambda y: (.25 * math.sin(y * .55 + v * 2), .22 * math.cos(y * .5 + v))
            tubo([(q(0)[0], -.3, q(0)[1], .42, .42), (q(.4)[0], .35, q(.4)[1], .29, .29), (q(2)[0], 2, q(2)[1], .23, .23), (q(4.2)[0], 4.2, q(4.2)[1], .19, .19), (q(h)[0], h, q(h)[1], .12, .12)], 7, 0x6a5844, GRAIN, caps=(0, 0))
            for i in range(4): a = i * 1.6 + v; fio([(q(0)[0] + .22 * math.cos(a), .32, q(0)[1] + .22 * math.sin(a)), (q(0)[0] + .75 * math.cos(a), -.12, q(0)[1] + .75 * math.sin(a))], [.13, .05], 0x6a5844, GRAIN, 5, caps=(0, 0))
            for i in range(4): a = i * 1.7 + v * .8; y = h * (.6 + .09 * i); L = 1.7 - i * .15; p = q(y); fio([(p[0], y, p[1]), (p[0] + L * math.cos(a), y + .85, p[1] + L * math.sin(a))], [.09, .035], 0x6a5844, GRAIN, 5, caps=(0, 0)); blob(1.05, .62, 1.05, p[0] + L * 1.15 * math.cos(a), y + 1.05, p[1] + L * 1.15 * math.sin(a), G[(i + v) % 4], CLOTH, 0, rough=.2, j=.12)
            for i in range(6): a = i * 2.4 + v; d = 1.15 if i else 0; blob(1.5 - i * .06, 1.05, 1.5 - i * .06, q(h)[0] + d * math.cos(a), h + .55 + (i % 3) * .55, q(h)[1] + d * math.sin(a), G[(i + v) % 4], CLOTH, 0, rough=.18, j=.12)
            for i in range(3): a = i * 2.2 + v; p = (q(h)[0] + 1.6 * math.cos(a), h - .1, q(h)[1] + 1.6 * math.sin(a)); fio([p, (p[0] + .05, p[1] - rnd(1.2, 2.4), p[2])], .014, 0x5a6a3a, n=3, caps=(0, 0)) # cipós
    with into('arvore_longe', True):
        tubo([(0, -.3, 0, .32, .32), (.1, 3, .1, .22, .22), (0, 6.5, 0, .14, .14)], 5, 0x5a4c3c, GRAIN, caps=(0, 0)); [blob(1.8 - i * .1, 1.2, 1.8 - i * .1, (1.2 if i else 0) * math.cos(i * 2.1), 6.4 + (i % 3) * .7, (1.2 if i else 0) * math.sin(i * 2.1), G[i % 4], CLOTH, 0, rough=.2, j=.12) for i in range(5)]
    with into('samambaia', True):
        for i in range(8):
            m = xf(0, 0, 0, ry=i * .785 + rnd(-.2, .2)); L = rnd(.6, .85); c = tint([0x5f8a44, 0x4d7638, 0x72994e][i % 3], .1); P = [(0, .05, .05), (.0, .38, .3 * L), (0, .5, .65 * L), (0, .36, L)]; W = [.03, .13, .12, .0]
            for a, b, w0, w1 in zip(P, P[1:], W, W[1:]):
                for s in (-1, 1): Q = [(a[0], a[1], a[2]), (s * w0, a[1] - .05, a[2] - .03), (s * w1, b[1] - .05, b[2] - .03), (b[0], b[1], b[2])]; face(Q if w1 else Q[:2] + [Q[3]], [(0, 0), (.1, 0), (.1, .3), (0, .3)][:4 if w1 else 3], c * (1.08 if s > 0 else .92), PLAIN, m)
    with into('arbusto', True): [blob(.5 - i * .05, .4, .5 - i * .05, .38 * math.cos(i * 2.2) * (i > 0), .3 + .16 * (i % 2), .38 * math.sin(i * 2.2) * (i > 0), G[i % 4], CLOTH, 0, rough=.22, j=.14) for i in range(4)]
    with into('capim', True):
        for i in range(7): m = xf(rnd(-.12, .12), 0, rnd(-.12, .12), ry=i * .9); h, l = rnd(.25, .55), rnd(.08, .22); c = tint([0x7a8f4a, 0x66803f, 0x8f9a55][i % 3], .1); face([(-.028, 0, 0), (.028, 0, 0), (.018, h * .6, l * .4), (-.018, h * .6, l * .4)], [(0, 0), (.1, 0), (.1, .3), (0, .3)], c, PLAIN, m); face([(-.018, h * .6, l * .4), (.018, h * .6, l * .4), (0, h, l)], [(0, 0), (.1, 0), (.05, .3)], c, PLAIN, m)
    with into('pedra', True): blob(.45, .32, .4, 0, .14, 0, 0x85887a, STONE, 0, rough=.2)
    with into('flor', True): [(fio([(0, 0, 0), (.1 * math.cos(i * 2.1), .3 + .05 * i, .1 * math.sin(i * 2.1))], .006, 0x5f8a44, n=3, caps=(0, 0)), blob(.045, .03, .045, .1 * math.cos(i * 2.1), .32 + .05 * i, .1 * math.sin(i * 2.1), [0xd8c25a, 0xc9b8d8, 0xe0d8c0][i], ry=0)) for i in range(3)]
    rd = lambda x, z, s, dy=0: [round(float(v), 2) for v in (x, float(height(x, z)) + dy, z, s, rnd(6.3))]
    ocup = lambda x, z, m: math.hypot(x - 14.6, z - 4.7) < 2.4 + m or (abs(x + 11.5) < 3 and abs(z + 6.6) < 1.6)
    ar = {0: [], 1: [], 2: []}; lg = []; pos = []; t = 0
    while len(pos) < 300 and t < 30000: # perto da estrada, mais juntas
        t += 1; x, z = rnd(-44, 44), rnd(-44, 44); d = float(livre(x, z)); m = max(abs(x), abs(z))
        if d < 1.3 or ocup(x, z, .5) or seg(x, z, -15, 6.2, -5, 6) < 2.2 or any((x - a) ** 2 + (z - b) ** 2 < (7.5 if d < 9 else 11) for a, b in pos): continue
        pos.append((x, z)); s = rnd(.85, 1.35); ar[R.randrange(3)].append(rd(x, z, s, -.1)); kit.cols.append(['c', round(x, 2), round(z, 2), round(.3 * s, 2)])
    t = 0
    while len(lg) < 420 and t < 30000:
        t += 1; x, z = rnd(-88, 88), rnd(-88, 88); m = max(abs(x), abs(z)); dist = float(livre(x, z))
        if m < 44 or dist < 1.5 or any((x - a[0]) ** 2 + (z - a[2]) ** 2 < 11 for a in lg): continue
        lg.append(rd(x, z, rnd(1, 1.6), -.1))
    def espalha(n, dmin, dmax, s0, s1, lim=40, dens=0): # mais denso junto à estrada
        L, t = [], 0
        while len(L) < n and t < 60000:
            t += 1; x, z = rnd(-lim, lim), rnd(-lim, lim); d = float(livre(x, z))
            if dmin < d < dmax and not ocup(x, z, 0) and (d < 5 or R.random() < dens): L.append(rd(x, z, rnd(s0, s1), -.02))
        return L
    perto = lambda l: math.hypot(l[0], l[2] - 2) < 17 # estas somem junto com o teto, para a vista aérea mostrar a loja
    for v in ar: repete[f'arvore{v}'] = dict(l=[l for l in ar[v] if not perto(l)], vento='.0035', v='1.0'); repete[f'arvore{v}_perto'] = dict(n=f'arvore{v}', teto=1, l=[l for l in ar[v] if perto(l)], vento='.0035', v='1.0')
    repete['arvore_longe'] = dict(l=lg); repete['samambaia'] = dict(l=espalha(460, .5, 30, .7, 1.5, dens=.35), vento='.16', v='1.5', ralo=1); repete['arbusto'] = dict(l=espalha(260, 1.0, 34, .7, 1.7, dens=.4), vento='.05', v='1.2'); repete['capim'] = dict(l=espalha(1700, .02, 18, .7, 1.6, 34, .3), vento='.5', v='2.3', ralo=1); repete['pedra'] = dict(l=espalha(150, .1, 30, .3, 1.5, dens=.4)); repete['flor'] = dict(l=espalha(150, .3, 12, .8, 1.4, 30, .2), vento='.4', v='2.0')
def extras_terreno(): return dict(extra=['arvore0', 'arvore1', 'arvore2', 'arvore0_perto', 'arvore1_perto', 'arvore2_perto', 'arvore_longe', 'arbusto', 'pedra'])
def build():
    for n in ('mapa', 'roof'): groups[n] = Group()
    kit.S['g'] = groups['mapa']; kit.S['andar'] = True
    corpo(); boleia(); traseira(); porta(); loja()
    with into('roof'): telhado()
    beira(); vegetacao()
    with at(1.24, F, .42): giro = medico()
    with at(-6.75, 0, 0, -PI / 2): g1, g2 = cavalo()
    rd = lambda p: [round(float(v), 2) for v in p]; lug = lambda n, p, t, y=0: places.append(dict(n=n, p=rd(p), y=y, t=rd(t)))
    lug('Estrada', (-13.5, 5.4), (-3, 1.7, 0)); lug('Balcão', (1.24, 2.55), (1.24, 2.05, .3), .31); lug('Dentro da loja', (-.75, -.1), (1.1, 1.9, -.9), F); lug('Canto de morar', (-1.25, -.1), (-2.7, 1.6, .15), F); lug('Cavalo', (-8.9, 2.1), (-7.0, 1.55, 0)); lug('Boleia', (-6.6, 4.4), (-3.6, 1.9, 0)); lug('Fogueira', (2.4, 6.6), (5.6, .7, 8.0)); lug('Carro abandonado', (10.6, 6.4), (14.6, .8, 4.7))
    uses.append(dict(k='falar', npc='mercador', p=[1.24, 2.3, 1.5], r=2.6, t=['Falar com o mercador'] * 2)); uses.append(dict(k='carinho', npc='cavalo', p=[-7.7, 1.7, 0], r=2.8, t=['Fazer carinho no cavalo'] * 2))
    n = 193; g_ = np.linspace(-E, E, n); X, Z = np.meshgrid(g_, g_); hh = np.array([height(x, z) for x, z in zip(X.ravel(), Z.ravel())]).reshape(n, n)
    fig = dict(mercador=dict(p=[1.24, F, .42], partes=dict(n_corpo=None, n_cabeca=giro), cols=[['c', 1.24, .42, .36, F]]), cavalo=dict(p=[-6.75, 0, 0], partes=dict(c_corpo=None, c_pescoco=g1, c_cauda=g2), cols=[['b', -6.8, 0, 1.12, .5, 0, None, 0]], sombra=[-6.6, 0, 1.45, .75]))
    return dict(extent=E, relevo=dict(n=n, d=base64.b64encode((hh * 1000).round().clip(0).astype('<u2').tobytes()).decode()), raio=40, dentro=4.5, som='mata', inicio=dict(p=[-13.5, 5.4], yaw=-1.18, pitch=.0), roads=[dict(p=[rd(q) for q in r['p']], w=r['w'], ruts=r['ruts']) for r in roads], bare=[rd(b) for b in bare], cols=kit.cols, floors=regions, dyn=dyn, uses=uses, halos=halos, places=places, sons=sons, repete=repete, figuras=fig)
