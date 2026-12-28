"""Mineradora: cava em espiral + mina escavada na parede norte (y = 0 no fundo da cava).
Plantas de referência: mapa 1 (entrada e câmaras) a 42 px/m, mapa 2 (salão dos pilares) a 48 px/m."""
import base64
from scipy.spatial import Delaunay
from shapely.geometry import Polygon, Point, LineString
from shapely.prepared import prep
from pecas_mina import *
import kit
NOME, E = 'mina', 64.0
SOL = dict(energia=3.4, direcao=(-.62, .50, -.60), ceu=.42)          # x leste, y norte, z baixo (eixos do Blender)
CHAO_LUZ = 1536
R0, PASSO, DEG = 17.0, 7.5, 5.5; TOPO = 3 * DEG                      # raio do fundo, largura e altura de cada degrau
# ---------- relevo ----------
def ond(th): a = 2 * PI * th; d = np.minimum(th, 1 - th) * 2 * PI; return (.07 * np.sin(2 * a + 1) + .045 * np.sin(3 * a + 2.2)) * (1 - np.exp(-(d / .75) ** 2))
def polar(x, z): th = (np.arctan2(x, -z) / (2 * PI)) % 1; return np.hypot(x, z) / (1 + ond(th)), th
def fora(re, th): # serra ao norte e oeste, mata baixa ao sul
    d = np.maximum(0, re - 50); m = np.clip(.5 + .75 * np.cos(2 * PI * (th - .93)), .1, 1.25); a = 2 * PI * th
    return .012 * d ** 1.45 + m * 46 * np.clip((d - 14) / 85, 0, 1) ** 1.35 * (1 + .34 * np.sin(5 * a + d * .05) + .22 * np.sin(11 * a + 1 - d * .07))
def degrau(s, th): k = np.floor(s); return np.clip(DEG * (k + np.clip((s - k - .7) / .3, 0, 1) + 2 * th), 0, TOPO)
def H(x, z): re, th = polar(np.asarray(x, float), np.asarray(z, float)); return degrau((re - R0) / PASSO - 2 * th, th) + fora(re, th)
def ponto(re, th): r = re * (1 + ond(th)); a = 2 * PI * th; return r * math.sin(a), -r * math.cos(a)
def estrada(nivel, th, f=.36): # ponto no meio da estrada da espiral: x, z, altura, direção
    re = R0 + PASSO * (nivel + f + 2 * th); x, z = ponto(re, th); u, w = ponto(R0 + PASSO * (nivel + f + 2 * (th + .004)), th + .004); return x, z, float(degrau(nivel + f, th)), math.atan2(u - x, w - z)

# ---------- plantas ----------
A = lambda x, y: ((x - 530) / 42, -23.2 - (700 - y) / 42)
B = lambda x, y: (.24 + (x - 525) / 48, -41 - (896 - y) / 48)
def suave(P):
    o = []
    for a, b in zip(P, P[1:] + P[:1]): a, b = np.array(a), np.array(b); o += [a * .75 + b * .25, a * .25 + b * .75]
    return o
ESQ = [(452, 600), (400, 602), (330, 622), (260, 640), (180, 640), (115, 612), (76, 565), (70, 515), (85, 475), (130, 452), (204, 448), (204, 415), (165, 385), (132, 330), (122, 265), (140, 190), (195, 150), (285, 150), (345, 200), (362, 265), (350, 330), (318, 380), (270, 412), (270, 450), (300, 462), (345, 498), (385, 532), (455, 546), (455, 480), (455, 350), (435, 310), (385, 258), (425, 195), (485, 135), (488, 0)]
DIR = [(592, 0), (592, 130), (565, 185), (520, 222), (500, 262), (503, 302), (530, 304), (537, 262), (590, 228), (645, 240), (678, 290), (700, 326), (735, 322), (752, 280), (748, 200), (770, 140), (830, 104), (890, 108), (930, 155), (942, 225), (955, 280), (1000, 302), (1035, 300), (1052, 248), (1095, 262), (1110, 320), (1118, 380), (1112, 445), (1090, 500), (1040, 540), (980, 545), (940, 512), (918, 445), (912, 390), (890, 356), (855, 362), (828, 405), (812, 470), (788, 530), (740, 562), (690, 560), (650, 532), (625, 492), (606, 480)]
HR = [(612, 896), (612, 742), (650, 722), (780, 712), (860, 712), (960, 650), (1000, 500), (1005, 250), (985, 150), (930, 98), (800, 58), (560, 38), (300, 45), (210, 90), (160, 180), (130, 300), (128, 440), (150, 550), (210, 620), (330, 660), (415, 690), (440, 745), (440, 896)]
SALA = suave([B(*p) for p in HR])
corpo = Polygon([np.array(A(*p)) for p in ESQ] + [B(440, 896)] + [B(*p) for p in HR[::-1]][1:-1] + [B(612, 896)] + [np.array(A(*p)) for p in DIR])
fr = Polygon([(-1.78, -30), (-1.78, -21.95), (1.78, -21.95), (1.78, -30)])
# suaviza as curvas sem mexer na boca do túnel
g = corpo.buffer(.35).buffer(-.7).buffer(.35).union(fr); MINA = Polygon(max(g.geoms, key=lambda q: q.area).exterior if g.geom_type != 'Polygon' else g.exterior).simplify(.03)
PM = prep(MINA); BORDA = MINA.exterior
def teto(x, z): d = BORDA.distance(Point(x, z)); alto = 2.2 if z < -44 else .95 if z > -31 else 1.15; return 2.35 + alto * (1 - math.exp(-d / (1.3 if z < -44 else .8)))
def grade(poly, passo, extra=()):
    x0, z0, x1, z1 = poly.bounds; P = list(extra); pr = prep(poly.buffer(-passo * .45))
    for i in range(int((x1 - x0) / passo) + 2):
        for j in range(int((z1 - z0) / passo) + 2):
            q = (x0 + (i + (j % 2) * .5) * passo + rnd(-.16, .16) * passo, z0 + j * passo + rnd(-.16, .16) * passo)
            if pr.contains(Point(q)): P.append(q)
    return np.array(P)

chao_f, teto_f, dyn, uses, places, sons, fogos, zumbis, repete = [], [], [], [], [], [], [], [], {}
def terreno():
    """faces do relevo; o que cobre a mina vai separado, para sumir na vista aérea"""
    N = 160; F = [0, .175, .35, .525, .7, .8, .9]; J = {}
    cob = prep(MINA.buffer(1.0)); rs = np.random.RandomState(8)
    def pv(s, th, k, f):
        re = R0 + PASSO * (s + 2 * th); cl = min(max(re, 13), 50); h = float(degrau(k + f, th)) if cl == re else (0.0 if cl == 13 else TOPO)
        x, z = ponto(cl, th % 1 if th < 1 else 0.0)
        if f > .7 and cl == re and .02 < h < TOPO - .02: q = J.setdefault((round(x, 2), round(z, 2)), rs.uniform(-.34, .34, 2)); x += q[0]; z += q[1]
        return np.array([x, h, z])
    faces, bordas = [], {}
    def quad(a, b, c, d, parede=False):
        for t in ((a, b, c), (a, c, d)):
            p = np.array(t); n = np.cross(p[1] - p[0], p[2] - p[0]); ar = np.linalg.norm(n)
            if ar < 1e-4: continue
            if n[1] < 0: p = p[::-1]
            faces.append(p)
    for j in range(N):
        t0, t1 = j / N, (j + 1) / N
        for k in range(-5, 5):
            for i, f in enumerate(F):
                f1 = F[i + 1] if i < 6 else 1.0; K = lambda f, th: pv(k + f, th, k if f < 1 else k + 1, f if f < 1 else 0)
                quad(K(f, t0), K(f1, t0), K(f1, t1), K(f, t1))
        c = lambda r, h, t: np.array([*ponto(r, t % 1)[:1], h, ponto(r, t % 1)[1]])
        quad(c(0, 0, t0), c(13, 0, t0), c(13, 0, t1), c(0, 0, t1))
        for r0, r1 in ((50, 54), (54, 58), (58, 62)):
            h = lambda r, t: c(r, TOPO + float(fora(r, t % 1)), t); quad(h(r0, t0), h(r1, t0), h(r1, t1), h(r0, t1))
    est = [(0, 0x6f7378), (3.5, 0x8a7a6c), (6.5, 0xa9753f), (10, 0xa85f34), (14, 0x91492f), (17, 0x85452e)]; dentro_, fora_ = [], []
    for p in faces:
        m = p.mean(0); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n)
        if abs(m[0]) < 1.95 and -25.2 < m[2] < -21.6 and .02 < m[1] < 3.6: continue # boca do túnel
        y = m[1] + 1.6 * math.sin(m[0] * .21 + 1) + 1.3 * math.sin(m[2] * .27) + rs.uniform(-1, 1); y = min(max(y, 0), 16.9)
        i = max(q for q in range(len(est)) if est[q][0] <= y); i = min(i, len(est) - 2); t = (y - est[i][0]) / (est[i + 1][0] - est[i][0]); c = hexc(est[i][1]) * (1 - t) + hexc(est[i + 1][1]) * t
        if n[1] < .8: # manchas largas de minério e rocha cinza, como na foto
            a_ = math.atan2(m[0], -m[2]); v = math.sin(a_ * 9 + m[1] * .35) + math.sin(a_ * 17 + 2 - m[1] * .5) + rs.uniform(-.45, .45)
            if v > 1.15: c = c * .35 + hexc(0xbd8c40) * .65
            elif v < -1.15: c = c * .35 + hexc(0x757c82) * .65
        uv = np.stack([(p[:, 0] + E) / (2 * E), 1 - (p[:, 2] + E) / (2 * E)], 1)
        (dentro_ if cob.contains(Point(m[0], m[2])) and m[1] > .5 and m[2] < -22.3 else fora_).append((p, uv, np.clip(c * rs.uniform(.86, 1.1), 0, 1), 0))
    # saia: fecha a lateral do buraco que aparece quando o relevo é retirado
    ed = {}
    key = lambda q: (round(q[0], 2), round(q[1], 2), round(q[2], 2))
    for p, *_ in dentro_:
        for a, b in ((0, 1), (1, 2), (2, 0)): ed[(key(p[a]), key(p[b]))] = (p[a], p[b])
    for (a, b), (pa, pb) in ed.items():
        if (b, a) not in ed:
            f = lambda q: np.array([q[0], min(2.3, q[1]), q[2]]); face([pa, pb, f(pb), f(pa)][::-1], [(0, 0), (.5, 0), (.5, 1), (0, 1)], tint(0x3b2c22), ROCK); face([pa, pb, f(pb), f(pa)], [(0, 0), (.5, 0), (.5, 1), (0, 1)], tint(0x3b2c22), ROCK)
    # crista dos degraus em contorno
    for j in range(N):
        t0, t1 = j / N, (j + 1) / N
        for k in range(-5, 5):
            a, b = pv(k + 1, t0, k + 1, 0), pv(k + 1, t1, k + 1, 0)
            if .5 < a[1] and .5 < b[1] and math.hypot(a[0], a[2]) < 49 and np.linalg.norm(a - b) < 4 and not cob.contains(Point(a[0], a[2])): line(a + (0, .02, 0), b + (0, .02, 0))
    # além do limite do mapa: colinas e serra
    with into('longe'):
        rr = [62, 72, 84, 98, 114, 132, 152, 175]
        P = {}
        def hp(i, j): 
            j %= N
            if (i, j) not in P: t = j / N; jj = rs.uniform(-3, 3) if i else 0; x, z = ponto(rr[i] + jj, t); P[i, j] = np.array([x, TOPO + float(fora(rr[i] + jj, t)) + (rs.uniform(-1.6, 1.6) * i / 3 if i else 0), z])
            return P[i, j]
        st = lambda i: 1 if i < 2 else 2
        for i in range(len(rr) - 1):
            for j in range(0, N, 1):
                for t in ((hp(i, j), hp(i + 1, j), hp(i + 1, j + 1)), (hp(i, j), hp(i + 1, j + 1), hp(i, j + 1))):
                    p = np.array(t); n = np.cross(p[1] - p[0], p[2] - p[0])
                    if n[1] < 0: p = p[::-1]; n = -n
                    n /= np.linalg.norm(n); v = n[1]; y = p[:, 1].mean(); L_ = .55 + .55 * max(0, float(n @ np.array([.62, .6, .5]))); c = (hexc(0x55603a) if v > .72 and y < 34 else hexc(0x9a6a48) if y < 42 else hexc(0x8d7f78)) * L_; face(p, [(q[0] / 9, q[2] / 9 + q[1] / 9) for q in p], np.clip(c * rs.uniform(.93, 1.07), 0, 1), ROCK)
    return fora_, dentro_

def tuneis():
    n = round(BORDA.length / .62); V = [np.array(BORDA.interpolate(i / n, True).coords[0]) for i in range(n)]
    if BORDA.is_ccw is False: V = V[::-1]
    ex = [np.array(BORDA.interpolate(i / n, True).coords[0]) for i in range(n)] if False else V
    nor = []
    for i in range(n): d = V[(i + 1) % n] - V[i - 1]; d /= np.linalg.norm(d) + 1e-9; q = np.array([-d[1], d[0]]); q = q if PM.contains(Point(V[i] + q * .15)) else -q; nor.append(q)
    PF = [(0, 0), (.8, 0), (.82, .17), (1.55, .3), (2.35, 0)]; prof = []
    for i in range(n): j = [0, 0, rnd(-.05, .05), rnd(-.18, .16), 0]; prof.append([np.array([V[i][0] - nor[i][0] * (o + e), y + (rnd(-.12, .12) if k == 3 else 0), V[i][1] - nor[i][1] * (o + e)]) for k, ((y, o), e) in enumerate(zip(PF, j))])
    u = 0
    for i in range(n):
        a, b = prof[i], prof[(i + 1) % n]; mz = (V[i][1] + V[(i + 1) % n][1]) / 2; L_ = np.linalg.norm(V[(i + 1) % n] - V[i])
        if mz > -22.05: u += L_; continue # boca aberta
        q0 = np.array([nor[i][0], 0, nor[i][1]]); cs = tint(0x7a756c, .1); sang = any(math.hypot(V[i][0] - sx, V[i][1] - sz) < sr for sx, sz, sr in SANGUE)
        for k in range(4):
            q = [a[k], b[k], b[k + 1], a[k + 1]]; uv = [(u / 1.2, PF[k][0] / 1.2), ((u + L_) / 1.2, PF[k][0] / 1.2), ((u + L_) / 1.2, (PF[k + 1][0] + PF[k + 1][1]) / 1.2), (u / 1.2, (PF[k + 1][0] + PF[k + 1][1]) / 1.2)]; lay = STONE if k == 0 else ROCK; c = cs if k == 0 else tint(0x6e6055 if mz > -44 else 0x625c58, .12)
            if sang and k < 2: c = tint(0x64302a, .1)
            nn = np.cross(q[1] - q[0], q[2] - q[0])
            if nn @ q0 < 0 and k != 1 or (k == 1 and nn[1] < 0): q, uv = q[::-1], uv[::-1]
            if k in (0, 1): face(q, uv, c, lay)
            else:
                face([q[0], q[1], q[2]], [uv[0], uv[1], uv[2]], c, lay); face([q[0], q[2], q[3]], [uv[0], uv[2], uv[3]], np.clip(c * rnd(.88, 1.08), 0, 1), lay)
        line(a[1], b[1]); line(a[0], b[0])
        if i % 2: line(a[2], a[3])
        kit.cols.append(['s', *[round(float(v), 2) for v in (*V[i], *V[(i + 1) % n])], 0]); u += L_
    # piso e teto na mesma malha
    P = grade(MINA, .95, V); T = Delaunay(P).simplices; h = [2.35 if i < n else teto(*P[i]) + rnd(-.13, .13) for i in range(len(P))]
    for t in T:
        c = P[t].mean(0)
        if not PM.contains(Point(c)): continue
        a, b, d = P[t]; up = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) < 0; t = t if up else t[::-1]
        face([(P[i][0], .012, P[i][1]) for i in t], [(P[i][0] / 2.4, P[i][1] / 2.4) for i in t], tint(0x8a7862 if c[1] > -44 else 0x7d7468, .05), FLAG)
        with into('roof'): face([(P[i][0], h[i], P[i][1]) for i in t[::-1]], [(P[i][0] / 2, P[i][1] / 2) for i in t[::-1]], tint(0x5d5149, .16), ROCK)
    # topo escuro da rocha em volta (só aparece na vista aérea sem o relevo)
    fora_ = MINA.buffer(3).difference(MINA); ring = [np.array(q) for q in LineString(MINA.buffer(3).exterior.coords).segmentize(1.5).coords[:-1]]; Q = np.array(list(V) + ring); pf = prep(fora_)
    for t in Delaunay(Q).simplices:
        c = Q[t].mean(0)
        if pf.contains(Point(c)) and all(H(*Q[i]) > 2.9 or H(*c) > 5 for i in t) and c[1] < -23:
            a, b, d = Q[t]; t = t if (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) < 0 else t[::-1]; face([(Q[i][0], 2.36, Q[i][1]) for i in t], [(0, 0)] * 3, hexc(0x1a1411), GLOW)
SANGUE = [(*A(415, 250), .9), (*A(452, 400), 1.2), (*A(85, 520), 1.3), (*A(320, 500), .8), (*A(210, 440), .6), (*A(928, 440), 1.6), (*A(1110, 440), 1.7), (*A(1040, 530), 1.0), (*A(605, 600), .6)]

def entrada():
    with at(0, 0, -23.2):
        for s in (-1, 1):
            box(1.5, 3.7, 3.3, s * 2.6, 1.85, .15, 0x7d766c, STONE); box(.3, 3.0, .3, s * 1.6, 1.5, 1.45, DARK); box(.3, 3.0, .3, s * 1.6, 1.5, -.1, DARK); beam((s * 1.6, 2.1, 1.45), (s * .85, 2.95, 1.45), .2, DARK)
            for i in range(5): rockp(rnd(.4, .8), s * (3.6 + rnd(1.6)), .2 + rnd(.5), .9 + rnd(.8), 0x77695a)
            solid(s * 1.85, -1.5, s * 3.4, 1.85)
        box(4.6, .42, .42, 0, 3.12, 1.5, OAK); box(3.6, .3, .3, 0, 3.1, -.1, DARK); box(6.9, .9, 3.0, 0, 3.75, .0, 0x7d766c, STONE)
        for i in range(7): box(.62, .09, 1.9, -1.9 + i * .635, 3.42, 1.75, OAK, PLANK, rx=.12)
        box(2.3, .5, .07, 0, 3.72, 2.05, 0x8a6a42, PLANK); box(2.05, .32, .03, 0, 3.72, 2.09, 0x3a2a1c, PLAIN, ink=False)
        # letras MINA 3 em barrinhas
        for i, G in enumerate(([((0, 0), (0, 2)), ((0, 2), (.5, 1)), ((.5, 1), (1, 2)), ((1, 2), (1, 0))], [((.5, 0), (.5, 2))], [((0, 0), (0, 2)), ((0, 2), (1, 0)), ((1, 0), (1, 2))], [((0, 0), (.5, 2)), ((.5, 2), (1, 0)), ((.25, .8), (.75, .8))], [], [((0, 2), (1, 2)), ((1, 2), (.4, 1.1)), ((.4, 1.1), (1, .8)), ((1, .8), (.8, 0)), ((.8, 0), (0, 0))])):
            for a, b in G: beam((-.92 + i * .33 + a[0] * .2, 3.61 + a[1] * .11, 2.115), (-.92 + i * .33 + b[0] * .2, 3.61 + b[1] * .11, 2.115), .035, 0xe0cfa0, PLAIN, ink=False)
        bulb(0, 2.75, 1.75, 110, 2.2)
    for s, z in ((-1, -19.6), (1, -19.3)): barrier(s * 3.4, z, s * .5)
    crate(1.1, .8, .8, *A(65, 765), ry=.6); crate(1.0, .8, .8, *A(110, 738), ry=.2); crate(1.1, .7, .8, *A(170, 765), ry=.5); crate(1.2, .9, .9, *A(62, 845), ry=.9); sack(*A(132, 782)); pick(*A(125, 850)[:1], .05, A(125, 850)[1], .7)
    for x, y in ((1030, 760), (1075, 755), (1100, 835)): rubble(*A(x, y), .5, 5, 0x6e6a66)
    shovel(A(930, 750)[0], .05, A(930, 750)[1], 1)

def mina():
    a = lambda x, y: A(x, y)
    # arcos de madeira nos corredores
    for z in (-26.4, -28.6): rib(0, z, 0, 3.4, 3.15)
    for y in (330, 440): x0, z0 = a(530, y)
    for z in (-38.6, -40.2, -42.0, -43.6): rib(.25 if z < -40 else .2, z, 0, 2.55 if z > -40.5 else 3.4, 3.1)
    rib(*a(237, 432), 0, 1.6, 2.7)
    # tubulação, fios e lâmpadas ao longo da entrada
    for x, h, r in ((-1.15, 2.72, .1), (-.9, 2.85, .06)): cyl(r, r, 8.5, x, h, -26.6, 0x7a5f45, 7, METAL, rx=PI / 2); cyl(r, r, 7.0, x + 1.05, h, -41.2, 0x7a5f45, 7, METAL, rx=PI / 2)
    lp = [(0, 2.65, -25.2), (.1, 2.6, -30.6), (.2, 2.6, -37.5), (.3, 2.6, -42.8)]
    for p in lp: bulb(*p, 62)
    for p, q in zip(lp, lp[1:]):
        m = ((p[0] + q[0]) / 2 + .1, 2.45, (p[2] + q[2]) / 2)
        for u, v in ((p, m), (m, q)): beam((u[0], u[1] + .2, u[2]), (v[0], v[1] + .2, v[2]), .03, BLACK, PLAIN, ink=False)
    # trilhos (mapa 1): entra reto e faz a curva para a direita
    TR = [(-.35, -12.5), (-.1, -18), a(528, 700), a(528, 500), a(533, 462), a(548, 432), a(572, 412), a(605, 402), a(680, 400), a(742, 396), a(775, 380), a(800, 350), a(822, 320), a(855, 303), a(888, 302), a(915, 314)]
    rails(TR); rails([a(545, 175), a(545, 0), B(525, 820), B(540, 745), B(558, 668)])
    # escritório do capataz
    x, z = a(605, 268)
    with at(x, 0, z, -.28):
        table(1.75, .8, .82, 0, 0); box(.95, .012, .6, -.05, .83, .02, 0xc9a870, CLOTH, ry=.1); box(.3, .03, .22, .3, .85, .12, 0xe0d4b4, PLAIN, ry=-.3); box(.02, .035, .22, .3, .855, .12, DARK, PLAIN, ry=-.3); box(.24, .06, .3, -.62, .86, -.12, 0x5a3426, CLOTH, ry=.3)
        for i in range(3): beam((-.4 + i * .22, .84, -.1 + i * .1), (-.2 + i * .22, .84, .05), .015, 0x8a2f28, PLAIN, ink=False)
        with at(.68, .83, -.1): floor_lantern(0, 0, 34)
        solid(-.9, -.45, .9, .45)
    chair(*a(640, 330), 2.6); barrel(*a(550, 288), .85); floor_lantern(*a(672, 345), 40); torch(*a(622, 238)[:1], 1.9, a(622, 238)[1] + .12, 70); lamp(a(690, 370)[0], 2.2, a(690, 370)[1], 25, 'b')
    shovel(*a(768, 332)[:1], .1, a(768, 332)[1], .4, -.2)
    # corpo encolhido no recuo
    slumped(*a(412, 268), PI / 2 - .5, 0x9a8a70, 0x6a5a48); beam((*a(425, 285)[:1], .06, a(425, 285)[1]), (a(450, 325)[0], .06, a(450, 325)[1]), .06, OAK)
    blood(*a(480, 400), .8); [beam((a(468 + i * 8, 385 + i * 20)[0], .1, a(468, 370 + i * 22)[1]), (a(492 - i * 5, 430)[0], .3 + i * .5, a(480, 450 - i * 22)[1]), .13, PINE) for i in range(3)]
    with at(*[a(565, 605)[0], 0, a(565, 605)[1]], .2): crate(.75, .6, .6, .45, 0)
    shovel(a(578, 655)[0], .06, a(578, 655)[1], .3); blood(*a(590, 620), .35)
    [beam((a(462, 680 - i * 14)[0], .08 + i * .07, a(462, 690)[1]), (a(463, 630)[0], .08 + i * .06, a(463, 636)[1]), .1, PINE) for i in range(3)]
    # câmara dos minérios
    ore(*a(800, 200), .85, 0xa8443c, 0xe07a64, 20, 'r'); ore(*a(805, 145), .5, 0xb5574a, 0xe07a64, 9); ore(*a(875, 195), .7, 0x3f8f7c, 0x6fe0c0, 18, 'c'); ore(*a(868, 142), .45, 0x3f9a94, 0x7ff0e0, 9); coal(*a(885, 242), .7); coal(*a(835, 185), .3, n=5)
    for x0, x1 in ((768, 800), (922, 895)): p, q = a(x0, 175), a(x1, 245); beam((p[0], 2.4, p[1]), (q[0], 0, q[1]), .22, PINE)
    pick(a(800, 275)[0], .06, a(800, 275)[1], -.8); round_(*a(800, 190), .8); round_(*a(875, 180), .75)
    vein(a(905, 128)[0], a(905, 128)[1], 1.5, 1.4, -.6, 0x3f9a94); vein(a(775, 140)[0], a(775, 140)[1], 1.5, 1.2, .8, 0xa8443c); bulb(a(845, 250)[0], 2.6, a(845, 250)[1], 38, 1.3)
    # recuo com caixote de minério
    with at(a(705, 510)[0], 0, a(705, 510)[1], -.5): crate(1.5, .7, .85, 0, 0); [rockp(rnd(.1, .2), rnd(-.55, .55), .62, rnd(-.25, .25), [0x8f979c, 0x5f6268][i % 2]) for i in range(12)]; solid(-.75, -.45, .75, .45)
    barrel(*a(768, 515), .8)
    # câmara do sangue, à direita
    blood(*a(950, 400), .75); blood(*a(1060, 380), .8, drag=a(990, 470)); coal(*a(1078, 300), .55, n=16); [beam((a(x, 262)[0], 0, a(x, 335 if x > 1060 else 325)[1]), (a(x, 262)[0], 2.2, a(x, 330)[1]), .16, PINE) for x in (1042, 1102)]; beam((a(1035, 330)[0], 2.2, a(1035, 330)[1]), (a(1110, 330)[0], 2.15, a(1110, 332)[1]), .18, PINE)
    shovel(a(1000, 335)[0], .06, a(1000, 335)[1], 1.1)
    for x, y in ((1078, 412), (952, 455)): blob(.4, .42, .3, a(x, y)[0], .35, a(x, y)[1], 0x6a5136, CLOTH, 1, rough=.06); box(.4, .12, .1, a(x, y)[0], .52, a(x, y)[1] + .22, DARK, CLOTH); round_(*a(x, y), .38)
    for x, y in ((985, 500), (1010, 515), (965, 490)): rubble(*a(x, y), .4, 3, 0x7a6f62, big=.35)
    with at(a(1058, 488)[0], 0, a(1058, 488)[1], -.5): crate(1.1, .75, .85, 0, 0); [crystal(rnd(-.35, .35), .5, rnd(-.25, .25), .5, .09, 0x58d8e0, rnd(-.4, .4), rnd(-.4, .4), True) for _ in range(6)]; halos.append([*[round(float(v), 2) for v in world((0, .9, 0))], 2.2, 'c']); solid(-.55, -.45, .55, .45)
    pick(a(1040, 440)[0], .06, a(1040, 440)[1], 2); corpse(*a(985, 420), 2.3, 0x6b7a50, 0x5c4c3a, pose=1, hat=0xd2a62e); torch(a(1100, 395)[0], 1.75, a(1100, 395)[1], 55)
    # câmara esquerda: explorador caído
    corpse(*a(140, 528), 1.25, 0x7a6038, 0x5e4a32, pose=1, hat=0x6b4c2c, bl=.8); blood(*a(325, 505), .5); pick(a(300, 520)[0], .06, a(300, 520)[1], .9); beam((a(130, 478)[0], .05, a(130, 478)[1]), (a(205, 492)[0], .05, a(205, 492)[1]), .05, OAK)
    with at(a(142, 592)[0], 0, a(142, 592)[1], .3): crate(1.2, .55, .8, 0, 0); [rockp(rnd(.12, .2), rnd(-.4, .4), .48, rnd(-.2, .2), 0x8a8272) for _ in range(6)]
    crate(.8, .5, .7, *a(192, 600), ry=-.3); sack(*a(242, 585)); sack(*a(268, 590), s=.8); floor_lantern(*a(255, 500), 34)
    # depósito de sucata, com teias
    sx, sz = a(240, 225)
    with at(sx, 0, sz):
        box(1.15, .95, .5, -.45, .75, -.2, 0x7a7466, METAL, ry=.3, rx=-.1); box(.4, .28, .04, -.55, .95, .1, 0x4f8f86, PLAIN, ry=.3); [cyl(.05, .05, .05, -.1 + i * .16, .55, .1, BRASS, 6, rx=PI / 2, ink=False) for i in range(3)]
        for r, x, y, z, c in ((.42, -.95, .5, .35, 0x8a5a34), (.33, -.35, .33, .6, 0x9a5a3c), (.26, .1, .26, .7, BRASS), (.4, .3, 1.15, -.35, 0x6a4a30), (.24, -.75, 1.25, -.2, 0x9a5a3c)): gear(r, .09, x, y, z, c, rx=rnd(-.5, .1), ry=rnd(-.5, .5))
        with at(.75, 0, .25, -.35): box(.85, .45, .55, 0, .23, 0, 0x6a4c33, PLANK); lathe([(.29, -.425), (.29, .425)], 8, 0x7a5a3c, PLANK, 0, .45, 0, rz=PI / 2, sx=.9); [box(.06, .5, .6, s * .3, .25, 0, BRASS, PLAIN, ink=False) for s in (-1, 1)]
        crate(.7, .6, .6, 1.05, -.55, .1, ry=.4); crate(.5, .4, .45, 1.0, -.5, .7, ry=.1); cyl(.32, .32, .2, -1.35, .45, .75, 0x596067, 10, METAL, rx=1.1, ry=.5); cyl(.2, .26, .5, -1.5, .25, -.1, 0x6d757b, 9, METAL)
        for i in range(5): beam((rnd(-1, .8), .2, rnd(-.3, .4)), (rnd(-1.3, 1.3), 1.3 + rnd(.5), rnd(-.8, 0)), .07, [STEEL, 0x8a5a34][i % 2], METAL)
        web(.2, 1.5, .1, .8, .3); web(-1.2, 1.3, -.1, .6, -.5); web(1.5, 1.1, -.2, .6, 2.6); solid(-1.6, -.9, 1.5, .8)
    for x0, y0, x1, y1 in ((150, 185, 215, 170), (330, 200, 270, 172), (145, 300, 160, 210)): p, q = a(x0, y0), a(x1, y1); beam((p[0], 0, p[1]), (q[0], 2.7, q[1]), .22, PINE)
    sack(*a(170, 345)); sack(*a(195, 365), s=.9); sack(*a(168, 378), s=.8); crate(.85, .55, .7, *a(290, 372), ry=.3); [lathe([(.02, 0), (.13, .02)], 6, IRON, METAL, a(x, y)[0], .03, a(x, y)[1]) for x, y in ((285, 300), (310, 315))]; pick(a(328, 330)[0], .05, a(328, 330)[1], .3); floor_lantern(*a(250, 330), 30)
    # carrinho antigo largado junto ao trilho e luminária
    with at(*[a(700, 448)[0], .0, a(700, 448)[1]], 1.2, 0, 0): minecart('ore', 0x6a665c); solid(-.5, -.7, .5, .7)

def salao():
    b = B
    for (x, y, r) in ((415, 250, 1.3), (738, 270, 1.25), (405, 490, 1.25), (712, 545, 1.15)): # pilares de pedra escorados
        px_, pz = b(x, y); lathe([(r * 1.0, 0), (r * .82, 1.0), (r * .72, 2.1), (r * .8, 3.2), (r * 1.1, 4.7)], 9, 0x57514c, ROCK, px_, 0, pz, caps=False, ink=False); round_(px_, pz, round(r * 1.02, 2))
        for i in range(16): t = rnd(6.3); rockp(rnd(.25, .5), px_ + r * .85 * math.cos(t), rnd(.1, 1.7), pz + r * .85 * math.sin(t), 0x4d4a48)
        for i in range(5): t = i * 1.257 + rnd(.3); u = t + 1.257; k = r * 1.12; beam((px_ + k * 1.12 * math.cos(t), 0, pz + k * 1.12 * math.sin(t)), (px_ + k * .85 * math.cos(t + .15), 2.5, pz + k * .85 * math.sin(t + .15)), .17, PINE); beam((px_ + k * math.cos(t), 1.25 + rnd(-.3, .3), pz + k * math.sin(t)), (px_ + k * math.cos(u), 1.35 + rnd(-.3, .3), pz + k * math.sin(u)), .14, OAK)
    for x, y, ry, c, p, v, h in ((265, 230, .25, 0x9a2f28, 0x8a7450, None, 1), (895, 215, 2.0, 0x8f8252, 0x8f8252, None, 1), (530, 395, 1.15, 0x8a3a30, 0x5b6a78, None, 1), (210, 475, .3, 0x9a2f28, 0x8a7450, None, 1), (855, 510, -.35, 0x7d8a94, 0x4f6274, 0xc09a3a, 1), (745, 660, -1.5, 0x9a2f28, 0x84765a, None, 1)):
        corpse(*b(x, y), ry, c, p, pose=[2, 1, 2, 0, 2, 0][(x // 7) % 6], vest=v, suspender=c == 0x9a2f28, bl=.6)
    blood(*b(860, 195), .4, drag=b(765, 185))
    for x, y in ((297, 165), (257, 420), (500, 443), (775, 612)): helmet(b(x, y)[0], .02, b(x, y)[1], rx=rnd(-.3, .3))
    for x, y, r in ((250, 470, .9), (815, 525, -.8), (850, 275, .3), (195, 265, 1.2)): pick(b(x, y)[0], .06, b(x, y)[1], r)
    ore(*b(250, 100), .95, 0xa8482c, 0xff8a4a, 16, 'b'); ore(*b(215, 125), .5, 0x5f7f88, 0x7fd8e0, 8); ore(*b(640, 82), 1.0, 0x474a6a, 0x5fd8d0, 16, 'c'); ore(*b(832, 105), .95, 0x3f8f5c, 0x8af09a, 18, 'v'); ore(*b(155, 325), .85, 0x3f8f7c, 0x7ff0d0, 13, 'c'); ore(*b(195, 312), .4, 0xa8482c, 0xff8a4a, 7); ore(*b(160, 425), .6, 0x4a4660, 0x9a80d8, 9); ore(*b(975, 350), .7, 0x40435c, 0x7a90e0, 12); ore(*b(958, 435), .85, 0x3f9a6c, 0x7ff0b0, 16, 'v'); ore(*b(300, 632), .65, 0xb08a2c, 0xffd860, 12, 'b'); ore(*b(910, 655), 1.2, 0x2f7f98, 0x5fe0f0, 20, 'c'); ore(*b(868, 642), .6, 0x8a4030, 0xff7a4a, 9)
    for x, y in ((455, 85), (315, 365), (550, 245), (785, 430), (385, 635), (630, 645), (838, 170), (785, 345), (985, 165)): coal(*b(x, y), .38, n=5, c=0x55555c)
    crate(.75, .6, .6, *b(178, 238), ry=.1); crate(.7, .55, .6, *b(525, 75), ry=.2); crate(1.0, .55, .75, *b(235, 580), ry=-.4); crate(.95, .6, .8, *b(440, 683), ry=-.6); crate(.7, .6, .9, *b(940, 575), ry=-.2); crate(.6, .45, .5, *b(570, 243), ry=.4)
    for x, y in ((400, 70), (735, 80), (195, 172), (975, 225)): torch(b(x, y)[0], 1.9, b(x, y)[1], 85); X, Z = b(x, y); beam((X, 0, Z), (X, 2.9, Z), .2, PINE)
    for x, y, w in ((258, 536, 45), (660, 340, 60), (665, 695, 45), (478, 822, 34)): floor_lantern(*b(x, y), w)
    for x, y, u, v in ((920, 140, 890, 85), (985, 280, 1000, 230), (960, 160, 985, 215), (350, 55, 420, 95)): p, q = b(x, y), b(u, v); beam((p[0], .1, p[1]), (q[0], 2.6, q[1]), .18, PINE)
    for X, Z in ((b(560, 380)), (b(560, 170))): beam((X - 7.5, 4.0, Z), (X + 7.5, 4.0, Z), .28, DARK)
    # pegadas saindo do corpo central
    for i in range(9): X, Z = b(545 + (i % 2) * 14, 490 + i * 24); face([(X - .05, .022, Z + .13), (X + .05, .022, Z + .13), (X + .05, .022, Z - .13), (X - .05, .022, Z - .13)], [(0, 0)] * 4, hexc(0x3a1a16), PLAIN)

def noestrada(k, th, f=.36, vira=0):
    x, z, y, a = estrada(k, th, f); incl = math.atan2(DEG * 2 * .004, math.dist(estrada(k, th)[:2], estrada(k, th + .004)[:2])); return at(x, y, z, a + vira, -incl if not vira else incl)
def cava():
    # máquinas
    with at(8.2, 0, 3.5, -2.2): excavator(1.0, .72, -1.7, .5)
    with at(13.2, 0, 7.2, .35): dump_truck(True)
    rubble(4.4, 4.6, 2.2, 16, 0x8a6a4c, big=.6); blob(2.6, 1.3, 2.2, 3.6, .2, 5.2, 0x8a6848, ROCK, 1, rough=.14); round_(3.6, 5.2, 2.2)
    with noestrada(1, .64): dump_truck(True, lights=False)
    with noestrada(0, .37, vira=PI): dump_truck(False)
    with noestrada(1, .93, .3): excavator(-.7, .9, -1.2, .2)
    # caminhão com faróis, parado perto da entrada
    with at(7.5, 0, -14.5, -.9):
        dump_truck(False, lights=False); p = lambda q: [round(float(v), 2) for v in world(q)]; uses.append(dict(k='farois', p=p((-1, 1, 1.5)), r=5.2, t=['Ligar faróis', 'Desligar faróis'], de=[p((s * 1.25, 1.3, 3.75)) for s in (-1, 1)], para=p((0, .3, 12))))
    # caminhão tombado
    with at(-7.5, 1.72, 14.2, .8, 0, 1.45): dump_truck(False, False)
    with at(-7.5, 0, 14.2, .8): solid(-2.6, -3.8, 1.9, 3.8)
    rubble(-10.5, 12.0, 1.8, 14, 0x8a6a4c, big=.55)
    # britador e correia
    with at(-12.2, 0, -1.5, .25):
        for x in (-1.9, 1.9):
            for z in (-1.6, 1.6): beam((x, 0, z), (x * .85, 4.4, z * .85), .24, YEL2, METAL)
        for y in (1.6, 3.2): [beam((-1.85, y, z), (1.85, y, z), .16, YEL2, METAL) for z in (-1.5, 1.5)]; [beam((x, y, -1.5), (x, y, 1.5), .16, YEL2, METAL) for x in (-1.8, 1.8)]
        for s in (-1, 1): beam((-1.8, 0, s * 1.55), (1.8, 1.6, s * 1.5), .09, YEL2, METAL)
        lathe([(.7, 2.2), (.9, 3.0), (2.3, 4.6), (2.3, 5.2)], 4, YEL, METAL, ry=PI / 4, caps=False); lathe([(2.29, 5.2), (2.29, 4.6), (.9, 3.0)], 4, 0x5a4a36, METAL, ry=PI / 4, caps=False, ink=False); blob(1.5, .6, 1.5, 0, 4.7, 0, 0x7a5a40, ROCK, 1, rough=.15)
        box(1.7, 1.3, 1.6, 0, 1.75, 0, 0x7d878e, METAL); cyl(.75, .75, .3, 1.0, 1.8, 0, IRON, 12, METAL, rz=PI / 2); cyl(.35, .35, .3, 1.0, .9, 1.0, IRON, 10, METAL, rz=PI / 2)
        box(3.0, .1, 1.1, 0, 3.4, 2.3, 0x596067, METAL); [beam((x, 3.4, 2.8), (x, 4.4, 2.8), .05, YEL2, METAL) for x in (-1.4, 0, 1.4)]; beam((-1.4, 4.4, 2.8), (1.4, 4.4, 2.8), .05, YEL2, METAL)
        for i in range(10): box(.7, .05, .24, 1.9, .3 + i * .33, 5.6 - i * .33, 0x596067, METAL, ink=False)
        for s in (-1, 1): beam((1.9 + s * .37, .1, 5.8), (1.9 + s * .37, 3.4, 2.5), .07, YEL2, METAL)
        solid(-2.1, -1.8, 2.1, 1.8); solid(1.5, 1.8, 2.3, 5.9)
    p, q = np.array([-11.6, 1.2, .4]), np.array([-4.0, 7.2, 11.5]); d = q - p; L_ = np.linalg.norm(d); s = np.array([d[2], 0, -d[0]]); s /= np.linalg.norm(s)
    beam(p, q, .16, 0x3a3e42, METAL, w=1.0)
    for k in (-.6, .6): beam(p + s * k + (0, .1, 0), q + s * k + (0, .1, 0), .12, YEL2, METAL); beam(p + s * k + (0, -.65, 0), q + s * k + (0, -.65, 0), .1, YEL2, METAL)
    for i in range(15):
        a, b = p + d * i / 15, p + d * (i + 1) / 15
        for k in (-.6, .6): beam(a + s * k + (0, .1 if i % 2 else -.65, 0), b + s * k + (0, -.65 if i % 2 else .1, 0), .06, YEL2, METAL)
        if i % 2: rockp(rnd(.16, .28), *(a + (0, .25, 0)), 0x83694f)
    for f in (.35, .68, .93):
        a = p + d * f
        for k in (-.7, .7): c = a + s * k; beam((c[0] + s[0] * k * .8, 0, c[2] + s[2] * k * .8), (c[0], c[1] - .6, c[2]), .18, YEL2, METAL); round_(c[0] + s[0] * k * .8, c[2] + s[2] * k * .8, .2)
    lathe([(3.3, 0), (1.6, 1.9), (.15, 3.3)], 11, 0x8a6a4c, ROCK, -3.2, 0, 12.6, caps=False, j=.02); rubble(-3.2, 12.6, 3.4, 16, 0x8a6a4c); round_(-3.2, 12.6, 3.0)
    # acampamento: escritório, gerador, torres
    with at(-9.5, 0, -12.5, .75):
        box(5.6, .2, 2.4, 0, .25, 0, IRON, METAL); box(5.6, 2.4, 2.4, 0, 1.55, 0, 0xa9b0a8, METAL); box(5.9, .14, 2.7, 0, 2.82, 0, 0x6d757b, METAL); box(.9, 1.95, .06, 1.5, 1.33, 1.21, 0x4f6274, METAL); blob(.05, .05, .05, 1.15, 1.3, 1.27, BRASS)
        for x in (-1.6, 0): box(1.0, .75, .05, x, 1.75, 1.21, 0xffc75a if x else 0x20343c, ELEC if x else GLOW, j=0); box(1.1, .06, .1, x, 1.35, 1.23, IRON, PLAIN); box(.05, .75, .08, x, 1.75, 1.22, IRON, PLAIN, ink=False)
        lamp(-1.6, 1.7, 1.9, 50); box(1.1, .22, .8, 1.5, .11, 1.7, PINE, PLANK); box(1.0, .6, .5, -2.2, 3.2, 0, 0x8d9499, METAL); solid(-2.85, -1.25, 2.85, 1.25); bulb(1.5, 2.55, 1.45, 60, 1.6)
        chair(.4, 2.3, .4); barrel(-2.4, 1.9, 1); barrel(-1.6, 2.1, 1); crate(1, .8, .8, -3.6, .6)
    with at(5.2, 0, -19.6, -.5):
        box(1.9, .25, 1.05, 0, .25, 0, IRON, METAL); box(1.8, 1.0, .95, 0, .88, 0, YEL, METAL); [box(.05, .6, .97, -.6 + i * .16, .9, 0, BLACK, PLAIN, ink=False) for i in range(4)]; box(.5, .4, .05, .5, 1.0, .5, 0x4f8f86, PLAIN); [cyl(.045, .045, .05, .36 + i * .14, .72, .5, [0xa8342a, 0x4f9a4c, BRASS][i], 6, rx=PI / 2, ink=False, j=0) for i in range(3)]; cyl(.07, .07, .6, -.65, 1.65, 0, IRON, 7); solid(-1, -.55, 1, .55)
        g_ = [round(float(v), 2) for v in world((.5, 1, .4))]; uses.append(dict(k='gerador', p=g_, r=2.9, t=['Ligar gerador', 'Desligar gerador'])); sons.append(dict(k='motor', p=g_, eletrico=1))
    barrel(3.6, -20.2); barrel(6.9, -20.9, .9); [beam(a, b, .05, BLACK, PLAIN, ink=False) for a, b in (((4.3, .5, -19.8), (3.0, .06, -21.0)), ((3.0, .06, -21.0), (1.95, 2.6, -21.6)), ((1.95, 2.6, -21.6), (0, 3.0, -21.6)))]
    light_tower(-5.4, -17.6, .7); light_tower(11.5, -3.0, -1.2); light_tower(-15.5, 6.5, 1.3); light_tower(0.5, 17.2, 3.0)
    x, z, y, a = estrada(1, .75, .52); light_tower(x, z, a, y=y)
    # trilho externo e vagonete: ver mina(); poças, tábuas, cones
    for x, z, r in ((3.5, -5.5, 2.2), (-3.5, 3.4, 1.5), (-13.5, 9.5, 1.3)):
        n = 13; ps = [(x + r * rnd(.75, 1.2) * math.cos(2 * PI * i / n), .02, z - r * .7 * rnd(.75, 1.2) * math.sin(2 * PI * i / n)) for i in range(n)]
        for i in range(n): face([(x, .02, z), ps[i], ps[(i + 1) % n]], [(0, 0), (1, 0), (1, 1)], hexc(0x7a5238), PLAIN); line(ps[i], ps[(i + 1) % n])
    for x, z, f in ((10.4, .5, 0), (11.8, .1, 1), (5.9, 8.2, 0), (-4.4, -10.5, 0), (-3.3, -9.2, 1), (3.5, -13.0, 0), (2.8, 15.6, 0), (15.3, 1.5, 0)): cone(x, z, 0, f)
    for x, z, r in ((-2.8, -14.8, .8), (12.8, -8.5, .3), (-15.6, -7.5, 1.4)): crate(1.1, .8, .9, x, z, ry=r); crate(.9, .7, .7, x + .1, z + .05, .8, ry=r + .4); round_(x, z, .75)
    for x, z in ((14.2, -7.4), (14.9, -6.7), (-16.3, 1.9), (1.8, 8.7)): barrel(x, z)
    beam((-6.0, .1, 6.6), (-2.2, .1, 8.4), .25, PINE); beam((-5.6, .3, 7.3), (-2.4, .12, 7.4), .2, PINE); pick(-1.6, .06, -4.2, 1); shovel(6.4, .05, -9.2, 2)
    with at(-1.7, 0, -11.2, .6): minecart('coal'); solid(-.5, -.7, .5, .7)
    # corpos
    for x, z, ry, k in ((3.2, -9.8, .8, 0), (-6.2, -6.8, 2.6, 1), (6.2, .4, -1.9, 2), (-1.0, 7.0, 1.4, 1), (-9.6, 7.6, -.5, 0), (10.4, 12.2, 2.2, 2)): corpse(x, z, ry, [0x4f6274, 0x7d8a94, 0x8a2f28][k], [0x3d4654, 0x5c4c3a, 0x4a4f5a][k], vest=[ORANGE, 0xb8c83a, ORANGE][k], pose=k, hat=[0xd2a62e, 0xd8d4c8, None][k], bl=.6)
    slumped(-7.7, -10.0, .75, ORANGE, 0x3d4654, 0xd2a62e); slumped(12.9, 3.0, 2.6, 0x7d8a94, 0x4a4f5a)
    for k, th, f, c in ((1, .55, .25, ORANGE), (0, .2, .3, 0xb8c83a), (2, .4, .5, ORANGE)):
        x, z, y, a = estrada(k, th, f)
        with at(0, 0, 0): corpse(x, z, a + 1, 0x4f6274, 0x3d4654, y + .02, 1, c, 0xd2a62e)
    # entrada falsa, tapada com tábuas, no segundo degrau a oeste
    x, z, y, a = estrada(0, .8, .69)
    with at(x, y, z, math.atan2(-x, -z)):
        box(3.4, 3.2, .5, 0, 1.5, -.35, 0x15110e, GLOW, j=0); [box(.35, 3.3, .6, s * 1.7, 1.6, 0, DARK) for s in (-1, 1)]; box(4.0, .4, .7, 0, 3.3, 0, OAK)
        for i in range(5): box(3.6, .3, .07, 0, .5 + i * .62, .22, PINE, PLANK, rz=rnd(-.14, .14))
        box(1.1, .55, .05, 0, 1.75, .3, 0xc9942a, PLAIN, rz=.06); beam((-.35, 1.6, .34), (.35, 1.9, .34), .06, 0x8a2018, PLAIN); beam((.35, 1.6, .34), (-.35, 1.9, .34), .06, 0x8a2018, PLAIN); solid(-2, -.6, 2, .3)
    # beira sul: mirante onde a visita começa
    y = TOPO; xs, zs = ponto(43, .5)
    for i in range(-5, 6):
        th = .5 + i * .012; x, z = ponto(39.3, th); u, v = ponto(39.3, th + .012); h = float(H(x, z)); h2 = float(H(u, v)); box(.14, 1.1, .14, x, h + .5, z, DARK, rx=rnd(-.07, .07)); [beam((x, h + k, z), (u, h2 + k + rnd(-.05, .05), v), .07, OAK) for k in (.5, .95)]; kit.cols.append(['s', round(x, 2), round(z, 2), round(u, 2), round(v, 2), round(h, 2)])
    with at(xs + 5.5, y + .05, zs + 2.6, -.35):
        [box(.16, 2.6, .16, s * 1.2, 1.3, 0, DARK) for s in (-1, 1)]; box(3.0, 1.1, .1, 0, 2.1, .06, YEL, PLANK); box(2.8, .1, .04, 0, 2.5, .13, BLACK, PLAIN, ink=False); box(1.9, .1, .04, -.3, 2.2, .13, BLACK, PLAIN, ink=False); box(2.3, .1, .04, -.1, 1.95, .13, BLACK, PLAIN, ink=False); round_(-1.2, 0, .15); round_(1.2, 0, .15)
    with at(xs - 6, y + .05, zs + 3.4, 1.9): dump_truck(False)
    barrier(xs + 3.4, zs - 1.0, .3, y); cone(xs - 1.8, zs - 1.6, y); cone(xs + 1.8, zs - 1.9, y, True)
    corpse(xs - 2.6, zs + .4, 2.4, 0x4f6274, 0x3d4654, y + .03, 0, ORANGE, 0xd2a62e)

def vegetacao():
    G = [0x5d7038, 0x6f7f3c, 0x4d6332]
    for v in range(3): # copa larga, de mata tropical
        with into(f'arvore{v}', True):
            t = 3.4 + v * .6; cyl(.13, .27, t + .6, 0, t / 2, 0, 0x6a5440, 6, GRAIN, ink=False, caps=False)
            for i in range(5 + v): q = i * 2.4; d = 1.25 if i else 0; blob(1.5 - i * .07, 1.05, 1.5 - i * .07, d * math.cos(q), t + 1.0 + (i % 3) * .45, d * math.sin(q), G[(i + v) % 3], CLOTH, 0, rough=.2, j=.12)
    with into('mato', True):
        for i in range(7): m = xf(rnd(-.12, .12), 0, rnd(-.12, .12), ry=i * .9); h, l = rnd(.4, .85), rnd(.1, .3); c = tint([0xb09a5a, 0x9a8a4a, 0xc4ac6a][i % 3], .1); face([(-.03, 0, 0), (.03, 0, 0), (.02, h * .6, l * .4), (-.02, h * .6, l * .4)], [(0, 0), (.1, 0), (.1, .3), (0, .3)], c, PLAIN, m); face([(-.02, h * .6, l * .4), (.02, h * .6, l * .4), (0, h, l)], [(0, 0), (.1, 0), (.05, .3)], c, PLAIN, m)
    with into('pedra', True): blob(.5, .36, .45, 0, .16, 0, 0x9a7450, ROCK, 0, rough=.2)
    rd = lambda x, z, s, dy=0: [round(float(v), 2) for v in (x, float(H(x, z)) + dy, z, s, rnd(6.3))]
    ar = {0: [], 1: [], 2: []}; pos = []; t = 0
    while len(pos) < 360 and t < 9000:
        t += 1; th = rnd(); re = 53.5 + 48 * rnd() ** 1.5; x, z = ponto(re, th)
        if abs(th - .5) < .03 and re < 58 or any((x - a) ** 2 + (z - b) ** 2 < 11 for a, b in pos) or (abs(th - .93) > .4) is False and re > 78 and R.random() < .6: continue
        pos.append((x, z)); s = rnd(1.0, 1.7); ar[R.randrange(3)].append(rd(x, z, s, -.2))
        if re < 60: kit.cols.append(['c', round(x, 2), round(z, 2), round(.3 * s, 2), round(float(H(x, z)), 2)])
    pd = []
    for k in range(-2, 4): # pedras na beira da estrada e no pé das paredes
        for i in range(230):
            th = rnd(); f = [.03, .66][R.random() < .45]; re = R0 + PASSO * (k + f + rnd(-.03, .03) + 2 * th)
            if not 19 < re < 47 or (min(th, 1 - th) < .035 and re < 27): continue
            h = float(degrau(k + f, th))
            if h <= .05 and f < .5 or h > TOPO - .3: continue
            pd.append(rd(*ponto(re, th), rnd(.5, 1.5)))
    for _ in range(170): x, z = ponto(rnd(3, 20), rnd()); pd.append(rd(x, z, rnd(.2, .6)))
    mt = []; t = 0
    while len(mt) < 1300 and t < 9000:
        t += 1; th = rnd(); re = rnd(45.5, 60) if R.random() < .85 else rnd(24, 44); x, z = ponto(re, th); u = (re - R0) / PASSO - 2 * th; f = u - math.floor(u); h = float(H(x, z))
        if re < 45 and not (f < .08 or .6 < f < .69) or (abs(th - .5) < .06 and re < 49 and R.random() < .7): continue
        mt.append(rd(x, z, rnd(.7, 1.5)))
    for v in ar: repete[f'arvore{v}'] = dict(l=ar[v], vento='.010', v='1.1')
    cob = prep(MINA.buffer(2.2)); em = lambda l: l[1] > .6 and l[2] < -22.3 and cob.contains(Point(l[0], l[2])); repete['pedra'] = dict(l=[l for l in pd if not em(l)]); repete['pedra_mina'] = dict(n='pedra', teto=1, l=[l for l in pd if em(l)]); repete['mato'] = dict(l=mt, vento='.3', v='2.2')

def personagens():
    """partes do zumbi, cada uma com a junta na origem; CLOTH recebe a cor de cada um no navegador"""
    W = 0xffffff
    with into('z_corpo', True): # origem no quadril
        box(.34, .2, .22, 0, .02, 0, 0x4a4438, GRAIN, j=0); box(.4, .5, .24, 0, .34, .02, W, CLOTH, rx=.12, taper=1.12, j=0); box(.12, .16, .02, .1, .3, .165, 0x5c1512, PLAIN, rx=.12, ink=False); box(.05, .5, .02, -.12, .36, .165, 0xd8d28a, PLAIN, rx=.12, ink=False); box(.05, .5, .02, .15, .4, .17, 0xd8d28a, PLAIN, rx=.12, ink=False); cyl(.06, .075, .14, 0, .63, .06, DEAD, 6, PLAIN, rx=.3, ink=False)
        prism([(-.2, 0), (.2, 0), (.14, -.12), (.05, -.05), (-.04, -.15), (-.12, -.04)], .24, W, CLOTH, 0, .1, .0, j=0, ink=False)
    with into('z_cabeca', True):
        blob(.125, .155, .135, 0, .13, .03, DEAD, PLAIN, 1, ry=0, rough=.04); box(.15, .07, .1, 0, .01, .09, DEAD, PLAIN, taper=1.1, ink=False); box(.1, .035, .03, 0, .045, .15, 0x2a0d0b, PLAIN, ink=False, j=0)
        for s in (-1, 1): blob(.03, .028, .02, s * .05, .15, .15, 0x1a1412, PLAIN, 0, ry=0); blob(.014, .014, .012, s * .05, .15, .168, 0xe8e07a, GLOW, 0, ry=0, j=0)
    with into('z_cabelo', True): blob(.135, .09, .14, 0, .21, -.005, 0x2e2620, PLAIN, 0, ry=.3, rough=.12)
    with into('z_capacete', True): lathe([(.19, 0), (.18, .03), (.14, .12), (.05, .17)], 9, 0xcfa030, PLAIN, 0, .17, .02); box(.22, .02, .1, 0, .18, .19, 0xcfa030, PLAIN, ink=False)
    with into('z_braco', True): # origem no ombro, estendido para baixo
        beam((0, 0, 0), (0, -.29, 0), .12, W, CLOTH); beam((0, -.28, 0), (0, -.55, .07), .085, DEAD, PLAIN); box(.09, .13, .05, 0, -.62, .09, DEAD, PLAIN, rx=-.2); [box(.018, .1, .02, -.03 + i * .03, -.71, .11, DEAD, PLAIN, rx=-.4, ink=False) for i in range(3)]
    with into('z_perna', True): # origem no quadril
        beam((0, 0, 0), (0, -.42, .03), .16, 0x4a4438, GRAIN); beam((0, -.41, .03), (0, -.8, -.01), .125, 0x4a4438, GRAIN); box(.12, .11, .26, 0, -.85, .05, 0x2b231d, PLAIN)
    with into('vagonete'): minecart('coal', 0x7a5236)

def extras_terreno(): return dict(extra=[f'arvore{v}' for v in range(3)], itens=repete)
def build():
    global chao_f, teto_f
    for n in ('mapa', 'roof'): groups[n] = Group()
    kit.S['g'] = groups['mapa']; kit.S['andar'] = True; kit.SCALE[FLAG] = 2.4
    chao_f, teto_f = terreno(); tuneis(); entrada(); mina(); salao(); cava(); vegetacao(); personagens()
    rd = lambda p: [round(float(v), 2) for v in p]; a, b = A, B
    xs, zs = ponto(43, .5); inicio = list(ponto(40.4, .5))
    def lug(n, p, t, y=0): places.append(dict(n=n, p=rd(p), y=round(y, 2), t=rd(t)))
    lug('Mirante', inicio, (0, 1, -21), TOPO); lug('Fundo da cava', (1, -1.5), (-3, 2.5, 12)); lug('Escavadeira', (4.5, -3), (9.5, 2, 5.5)); lug('Britador', (-5.5, -6.5), (-12, 3.2, -.5)); lug('Entrada da mina', (1.2, -14.5), (0, 2.2, -23)); lug('Mesa do capataz', a(620, 380), (a(605, 262)[0], 1.0, a(605, 262)[1])); lug('Minérios', a(835, 330), (a(840, 170)[0], .8, a(840, 170)[1])); lug('Sucata', a(245, 385), (a(238, 225)[0], .9, a(238, 225)[1])); lug('Salão dos pilares', b(545, 720), (b(560, 300)[0], 1.3, b(560, 300)[1]))
    # zumbis: posição, raio do passeio, roupa
    zz = lambda x, z, r, c, h, y=0: zumbis.append(dict(p=[round(float(x), 2), round(float(y), 2), round(float(z), 2)], r=r, c=c, h=h))
    for x, z, r, c, h in ((-2, -8, 6, 0xc85a22, 1), (6.5, -6, 4, 0x5a6b7a, 0), (-7.5, 3.5, 5, 0xb8c83a, 1), (-.5, 8.6, 4, 0x8a3a30, 0), (15.0, 0, 4, 0xc85a22, 1), (-13, -8, 4, 0x6b6a58, 0), (1.5, 11.0, 4, 0xb8c83a, 0)): zz(x, z, r, c, h)
    for k, th, c in ((1, .43, 0xc85a22), (0, .27, 0x5a6b7a), (1, .85, 0xb8c83a), (2, .2, 0x8a3a30)): x, z, y, _ = estrada(k, th); zz(x, z, 5, c, k == 1, y)
    for q, r, c, h in ((b(620, 190), 3.5, 0x9a2f28, 0), (b(300, 380), 3, 0xc85a22, 1), (b(840, 420), 3, 0x7a6038, 0), (a(700, 470), 2, 0x5a6b7a, 1), (a(250, 545), 1.6, 0x8a3a30, 0)): zz(*q, r, c, h)
    n = 257; g_ = np.linspace(-E, E, n); X, Z = np.meshgrid(g_, g_); alt = (H(X, Z) * 1000).round().astype('<u2')
    boca = LineString([(-.35, -12.5), (-.1, -18), A(528, 700), A(528, 500)]); tri = [rd(boca.interpolate(i / 40, True).coords[0]) for i in range(41)]
    m = [max(0, 1 - 0) * 0]; dyn.append(dict(n='vagonete', p=[*rd((tri[6][0], 0)), tri[6][1]], c=0, o=0, l=[.5, .3, .05])); uses.append(dict(k='vagonete', p=[tri[6][0], .8, tri[6][1]], r=2.4, t=['Empurrar vagonete', 'Trazer vagonete'], via=tri[6:]))
    for p, w, k, r in lamps:
        if k == 'b' and w > 50: sons.append(dict(k='fogo', p=rd(p)))
    sons.append(dict(k='goteira', p=rd((*a(850, 400)[:1], 1, a(850, 400)[1])))); sons.append(dict(k='goteira', p=rd((b(300, 300)[0], 1, b(300, 300)[1]))))
    luzes = [[*rd(p), round(w, 1), k] for p, w, k, r in lamps if p[2] < -22.5 and p[1] < 4 and PM.contains(Point(p[0], p[2]))]
    return dict(extent=E, relevo=dict(n=n, d=base64.b64encode(alt.tobytes()).decode()), sub=[rd(q) for q in list(BORDA.coords)[:-1]], raio=57, inicio=dict(p=rd(inicio), yaw=0.0, pitch=-.3), cols=kit.cols, floors=[], dyn=dyn, uses=uses, halos=halos, places=places, zumbis=zumbis, sons=sons, luzes=luzes, repete=repete)
