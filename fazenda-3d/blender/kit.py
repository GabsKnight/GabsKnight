"""Kit de modelagem low poly: junta peças simples em malhas únicas, com UV de textura e UV de luz.
Coordenadas em metros, Y para cima, X = leste, Z = sul (as mesmas do mapa no navegador)."""
import math, random
import numpy as np
PI = math.pi
R = random.Random(7)
def rnd(a=1.0, b=None): return R.uniform(0, a) if b is None else R.uniform(a, b)

# Camadas de textura (texturas.py desenha na mesma ordem). GLOW = brilha sozinho.
PLAIN, PLANK, STONE, SHINGLE, METAL, CLOTH, TILE, GRAIN, HAY, FLAG, QUILT, RUG = range(12)
ROCK = 12     # rocha bruta (só na mineradora)
ELEC = 14     # como GLOW, mas apaga quando o gerador é desligado
GLOW = 15
SCALE = {PLAIN: 1.5, PLANK: 1.25, STONE: 1.7, SHINGLE: 1.6, METAL: 1.6, CLOTH: .8, TILE: 1.2, GRAIN: 1.1, HAY: .9, FLAG: 2.4, QUILT: 1, RUG: 1, ROCK: 2.2}

def hexc(c): return np.array([(c >> 16) & 255, (c >> 8) & 255, c & 255]) / 255.0

class Group:
    def __init__(s): s.faces = []; s.lines = []
groups = {}
S = {'g': None, 'M': np.eye(4), 'andar': False}   # andar=True: colisões guardam a altura do chão
cols, regions = [], []

class into:
    """with into('nome'): tudo o que for criado vai para esse grupo"""
    def __init__(s, n, reset=False): s.n = n; s.reset = reset
    def __enter__(s):
        s.o = S['g'], S['M']; S['g'] = groups.setdefault(s.n, Group())
        if s.reset: S['M'] = np.eye(4)
    def __exit__(s, *a): S['g'], S['M'] = s.o

def xf(x=0, y=0, z=0, rx=0, ry=0, rz=0):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    m = np.eye(4); m[:3, :3] = Y @ X @ Z; m[:3, 3] = (x, y, z); return m
class at:
    def __init__(s, x=0, y=0, z=0, ry=0, rx=0, rz=0): s.m = xf(x, y, z, rx, ry, rz)
    def __enter__(s): s.o = S['M']; S['M'] = s.o @ s.m
    def __exit__(s, *a): S['M'] = s.o
def world(p): return (S['M'] @ np.array([p[0], p[1], p[2], 1.0]))[:3]

def tint(c, j=.07): return np.clip((hexc(c) if isinstance(c, int) else c) * (1 + rnd(-j, j)), 0, 1)
def face(pts, uv, col, layer, m=None):
    M = S['M'] if m is None else S['M'] @ m
    p = np.asarray(pts, float); S['g'].faces.append((p @ M[:3, :3].T + M[:3, 3], np.asarray(uv, float), col, layer))
def line(a, b, m=None):
    M = S['M'] if m is None else S['M'] @ m
    S['g'].lines.append((M[:3, :3] @ np.array(a, float) + M[:3, 3], M[:3, :3] @ np.array(b, float) + M[:3, 3]))

BF = {'+x': ((1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1)), '-x': ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), '+y': ((0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0)),
      '-y': ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), '+z': ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), '-z': ((1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 1, 0))}
def box(w, h, d, x, y, z, c, layer=GRAIN, rx=0, ry=0, rz=0, skip=(), mats=None, ink=True, grain=None, j=.07, taper=1, fit=False):
    """caixa centrada em (x,y,z); mats troca (camada, cor) por face; taper estreita o topo; fit estica a textura 1x na face"""
    m = xf(x, y, z, rx, ry, rz); dim = np.array([w, h, d]); col = tint(c, j); g = int(np.argmax(dim)) if grain is None else grain
    off = np.array([rnd(), rnd()])
    if not rx and not rz and y - h / 2 < .012 and '-y' not in skip: skip = tuple(skip) + ('-y',)
    def P(q):
        v = (np.array(q) - .5) * dim
        if taper != 1 and q[1] == 1: v[0] *= taper; v[2] *= taper
        return v
    for k, qs in BF.items():
        if k in skip: continue
        n = 'xyz'.index(k[1]); a, b = [i for i in range(3) if i != n]
        if a == g or (g == n and dim[a] > dim[b]): a, b = b, a
        L, C = (layer, col) if not mats or k not in mats else (mats[k][0], tint(mats[k][1], j))
        if fit: uv = [(q[a], q[b]) for q in qs]
        else: uv = [(np.array([q[a] * dim[a], q[b] * dim[b]]) / SCALE.get(L, 1)) + off for q in qs]
        face([P(q) for q in qs], uv, C, L, m)
    if ink and max(w, h, d) > .1 and sorted((w, h, d))[1] > .03:
        c8 = [P((i, k, l)) for i in (0, 1) for k in (0, 1) for l in (0, 1)]
        for a, b in ((0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)): line(c8[a], c8[b], m)

def lathe(prof, n, c, layer=PLAIN, x=0, y=0, z=0, rx=0, ry=0, rz=0, caps=True, ink=True, sx=1, sz=1, sides=True, j=.07):
    """gira um perfil [(raio, altura)...] em n lados"""
    m = xf(x, y, z, rx, ry, rz); col = tint(c, j); s = SCALE.get(layer, 1); rn = [(math.sin(2 * PI * i / n), math.cos(2 * PI * i / n)) for i in range(n)]
    ring = lambda r, yy: [(r * a * sx, yy, r * b * sz) for a, b in rn]
    v = 0
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        a, b = ring(r0, y0), ring(r1, y1); L = math.hypot(r1 - r0, y1 - y0); per = 2 * PI * max(r0, r1) / n
        for i in range(n):
            k = (i + 1) % n; q = [a[i], a[k], b[k], b[i]]; u = [(i * per / s, v), ((i + 1) * per / s, v), ((i + 1) * per / s, v + L / s), (i * per / s, v + L / s)]
            if r0 < 1e-4: q, u = q[1:], u[1:]
            elif r1 < 1e-4: q, u = q[:3], u[:3]
            face(q, u, col, layer, m)
        v += L / s
    if ink:
        for r, yy in prof:
            if r > .06:
                a = ring(r, yy)
                for i in range(n): line(a[i], a[(i + 1) % n], m)
    if caps:
        for (r, yy), up in ((prof[-1], 1), (prof[0], 0)):
            if r > 1e-4 and not (not up and y + yy < .012 and not rx and not rz):
                a = ring(r, yy); a = a if up else a[::-1]; face(a, [(p[0] / s, p[2] / s) for p in a], col, layer, m)
def cyl(rt, rb, h, x, y, z, c, n=8, layer=PLAIN, rx=0, ry=0, rz=0, **k): lathe([(rb, -h / 2), (rt, h / 2)], n, c, layer, x, y, z, rx, ry, rz, **k)

_t = (1 + 5 ** .5) / 2
IV = np.array([(-1, _t, 0), (1, _t, 0), (-1, -_t, 0), (1, -_t, 0), (0, -1, _t), (0, 1, _t), (0, -1, -_t), (0, 1, -_t), (_t, 0, -1), (_t, 0, 1), (-_t, 0, -1), (-_t, 0, 1)]); IV /= np.linalg.norm(IV[0])
IF = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
def blob(sx, sy, sz, x, y, z, c, layer=PLAIN, sub=0, rx=0, ry=None, rz=0, rough=0, j=.07):
    """pedra, almofada, folhagem: icosaedro achatado"""
    m = xf(x, y, z, rx, rnd(6.3) if ry is None else ry, rz); tri = [IV[list(f)] for f in IF]
    for _ in range(sub):
        o = []
        for a, b, q in tri:
            nn = lambda v: v / np.linalg.norm(v); ab, bq, qa = nn(a + b), nn(b + q), nn(q + a); o += [(a, ab, qa), (b, bq, ab), (q, qa, bq), (ab, bq, qa)]
        tri = o
    memo = {}
    def D(v):
        k = tuple(np.round(v, 3)); memo.setdefault(k, 1 + rnd(-rough, rough)); return np.array(v) * memo[k] * (sx, sy, sz)
    s = SCALE.get(layer, 1); col = tint(c, j)
    for t in tri: q = [D(v) for v in t]; face(q, [(p[0] / s, p[1] / s + p[2] / s) for p in q], col * (1 + rnd(-.05, .05)), layer, m)

def prism(p, t, c, layer=PLAIN, x=0, y=0, z=0, rx=0, ry=0, rz=0, ink=True, m=None, back=True, j=.07, rot=False):
    """polígono convexo (anti-horário) no plano XY com espessura t em Z"""
    m = xf(x, y, z, rx, ry, rz) if m is None else m; h = t / 2; n = len(p); s = SCALE.get(layer, 1); col = tint(c, j)
    if sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n)) < 0: p = p[::-1]
    U = (lambda q: (q[1] / s, q[0] / s)) if rot else (lambda q: (q[0] / s, q[1] / s))
    face([(a, b, h) for a, b in p], [U(q) for q in p], col, layer, m)
    if back: face([(a, b, -h) for a, b in p[::-1]], [U(q) for q in p[::-1]], col, layer, m)
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]; L = math.hypot(b[0] - a[0], b[1] - a[1])
        if t > .012: face([(*a, h), (*a, -h), (*b, -h), (*b, h)], [(0, 0), (t / s, 0), (t / s, L / s), (0, L / s)], col, layer, m)
        if ink:
            line((*a, h), (*b, h), m)
            if t > .03: line((*a, -h), (*b, -h), m)

def beam(a, b, t, c, layer=GRAIN, ink=True, w=None):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L
    ry = math.atan2(d[0], d[2]); rx = math.acos(max(-1, min(1, d[1])))
    m = xf(*((a + b) / 2), rx, ry); o = S['M']; S['M'] = o @ m
    box(w or t, L, t, 0, 0, 0, c, layer, ink=ink, skip=('_',), rz=1e-9); S['M'] = o

# --- colisões e pisos (seguem a rotação do referencial atual) ---
def ang(): return math.atan2(-S['M'][2, 0], S['M'][0, 0])
def solid(x0, z0, x1, z1, tag=None):
    c = world(((x0 + x1) / 2, 0, (z0 + z1) / 2)); cols.append(['b', *[round(float(v), 3) for v in (c[0], c[2], abs(x1 - x0) / 2, abs(z1 - z0) / 2, ang())], tag] + ([round(float(c[1]), 2)] if S['andar'] else []))
def round_(x, z, r): c = world((x, 0, z)); cols.append(['c', round(float(c[0]), 3), round(float(c[2]), 3), r] + ([round(float(c[1]), 2)] if S['andar'] else []))
def floor(x0, z0, x1, z1, y, surf):
    c = world(((x0 + x1) / 2, y, (z0 + z1) / 2)); regions.append([*[round(float(v), 3) for v in (c[0], c[2], abs(x1 - x0) / 2, abs(z1 - z0) / 2, ang(), c[1])], surf])

# --- paredes com aberturas ---
def wall(p0, p1, h, ops=(), front=(PLANK, 0x5d5140), back=(PLAIN, 0x8a7558), t=.2, y0=0, trim=0x7c6a4e, rotf=False, collide=True, topcol=0x2e251d, curtain=None, sill=True):
    """parede de p0 a p1 (x,z); 'front' olha para +z local. ops: (u0,u1,y0,y1,tipo) com tipo door | win | dark | open"""
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dz)
    with at(p0[0], y0, p0[1], math.atan2(-dz, dx)):
        us = sorted({0, L, *[u for o in ops for u in o[:2]]})
        fc, bc = tint(front[1], .03), tint(back[1], .03)
        def rect(a, b, c, d, z, col, layer, flip, rot):
            s = SCALE[layer]; q = [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]; u = [((p[1], p[0]) if rot else (p[0], p[1])) for p in q]
            q, u = (q[::-1], u[::-1]) if flip else (q, u); face(q, np.array(u) / s, col, layer)
        for a, b in zip(us, us[1:]):
            cut = sorted([(o[2], o[3]) for o in ops if o[0] < (a + b) / 2 < o[1]]); y = 0; seg = []
            for c, d in cut: seg.append((y, c)); y = d
            seg.append((y, h))
            for c, d in seg:
                if d - c < .02: continue
                rect(a, b, c, d, t / 2, fc, front[0], False, rotf); rect(a, b, c, d, -t / 2, bc, back[0], True, False)
            if collide and (not cut or cut[0][0] > .3): solid(a, -t / 2, b, t / 2)
        edge = lambda q: face(q, [(0, 0), (.1, 0), (.1, 1), (0, 1)], tint(topcol), PLAIN)
        k = t / 2; edge([(0, h, k), (L, h, k), (L, h, -k), (0, h, -k)]); edge([(0, 0, -k), (0, 0, k), (0, h, k), (0, h, -k)]); edge([(L, 0, k), (L, 0, -k), (L, h, -k), (L, h, k)])
        for z in (k, -k):
            for q in (((0, 0), (0, h)), ((L, 0), (L, h)), ((0, h), (L, h)), ((0, 0), (L, 0))): line((*q[0], z), (*q[1], z))
        for u0, u1, a, b, kind in ops:
            w, m, hh = u1 - u0, (u0 + u1) / 2, b - a
            if trim is not None:
                for s in (-1, 1): box(.1, hh + .1, t + .08, m + s * (w / 2 + .02), a + hh / 2, 0, trim)
                box(w + .3, .12, t + .1, m, b + .04, 0, trim)
                if a > .1: box(w + .34, .09, t + .16, m, a - .03, 0, trim)
            if kind in ('win', 'dark'):
                on = kind == 'win'
                face([(u0, a, .03), (u1, a, .03), (u1, b, .03), (u0, b, .03)], [(0, 0), (1, 0), (1, 1), (0, 1)], hexc(0xffc75a if on else 0x0d1216), GLOW)
                face([(u1, a, -.03), (u0, a, -.03), (u0, b, -.03), (u1, b, -.03)], [(0, 0), (1, 0), (1, 1), (0, 1)], hexc(0x20384a if on else 0x182731), GLOW)
                box(.05, hh, .12, m, a + hh / 2, 0, trim or 0x4a3823, ink=False); box(w, .05, .12, m, a + hh / 2, 0, trim or 0x4a3823, ink=False)
                if curtain:
                    cyl(.018, .018, w + .5, m, b + .14, -k - .09, 0x2a2420, 5, rz=PI / 2, ink=False)
                    for s in (-1, 1):
                        for i in range(3): box(.1, hh + .22, .05, m + s * (w / 2 + .1 - i * .095), a + hh / 2 + .02, -k - .08 - (i % 2) * .035, curtain, CLOTH, ink=False)
                if on and sill: lights_win.append((world((m, a + hh / 2, k + .12)), world((m, a + hh / 2 - .5, k + 1.2)), w, hh))
lights_win = []
