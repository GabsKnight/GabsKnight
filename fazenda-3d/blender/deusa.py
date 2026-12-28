"""A deusa Gaia: figura de galhos trançados, de braços abertos, saia de raízes e coroa de ramos. Origem no alto do pedestal, frente para +z."""
from pecas_aldeia import *
MAD, ESC, CLARO = [0x765c3f, 0x846a48, 0x644c35, 0x8c7350, 0x57412e], 0x2e2119, 0x9c8158
V = lambda *p: np.array(p, float)
def cipo(P, r, c=None, n=4, camada=GRAIN):
    """galho fino por pontos, com seção transportada ao longo do caminho; r = raio ou lista"""
    P = [np.array(p, float) for p in P]; r = r if isinstance(r, (list, tuple)) else [r] * len(P); col = tint(MAD[R.randrange(5)] if c is None else c, .1); u = None; A = []; L = 0
    for i, p in enumerate(P):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t = t / (np.linalg.norm(t) + 1e-9)
        if u is None: u = np.cross(t, V(0, 1, 0) if abs(t[1]) < .8 else V(1, 0, 0))
        u = u - t * (u @ t); u = u / (np.linalg.norm(u) + 1e-9); v = np.cross(t, u); A.append([p + (u * math.cos(2 * PI * k / n) + v * math.sin(2 * PI * k / n)) * r[i] for k in range(n)])
    for i, (a, b) in enumerate(zip(A, A[1:])):
        d = np.linalg.norm(P[i + 1] - P[i])
        for k in range(n): q = (k + 1) % n; face([a[k], a[q], b[q], b[k]], [(k * .06, L), (k * .06 + .06, L), (k * .06 + .06, L + d), (k * .06, L + d)], np.clip(col * (1 + rnd(-.06, .06)), 0, 1), camada)
        L += d
    face(A[-1], [(.03 * math.cos(2 * PI * k / n), .03 * math.sin(2 * PI * k / n)) for k in range(n)], col * 1.15, camada)
def sec(P, t):
    """seção (centro, raio a, raio b) na fração t de uma lista [(x,y,z,a,b)]"""
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1))]; return np.array([np.interp(t * d[-1], d, P[:, k]) for k in range(5)])
def enrola(P, eixo, voltas, fase, r, t0=0, t1=1, s=1, c=None, folga=.05, passos=9):
    """galho que dá voltas em torno de uma forma; eixo 'y' (corpo) ou 'x' (braço)"""
    n = max(4, int(passos * voltas)); Q = []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n; x, y, z, a, b = sec(P, t); g = fase + s * voltas * 2 * PI * i / n; k = 1 + rnd(-.015, .015); u, v = (a + folga) * math.cos(g) * k, (b + folga) * math.sin(g) * k; Q.append((x + u, y, z + v) if eixo == 'y' else (x, y + u, z + v))
    cipo(Q, [r * (.6 if i in (0, n) else 1) for i in range(n + 1)], c)
def ramo(p, d, L_, r, n, c=None):
    """galho que se divide"""
    d = d / np.linalg.norm(d); m = p + d * L_ * .5 + V(rnd(-.08, .08), rnd(-.04, .08), rnd(-.08, .08)) * L_; e = p + d * L_ + V(rnd(-.1, .1), rnd(0, .12), rnd(-.1, .1)) * L_; cipo([p, m, e], [r, r * .78, r * .5], c)
    if n:
        for q, k in ((m, .75), (e, .85), (e, .7)): ramo(q, d + V(rnd(-.75, .75), rnd(-.1, .6), rnd(-.75, .75)), L_ * k * rnd(.75, 1), r * .5, n - 1, c)
def folha(p, s=.16, c=None): c = tint([0x5f8a44, 0x72994e, 0x4d7638][R.randrange(3)] if c is None else c, .1); m = xf(*p, rnd(-.8, .8), rnd(6.3)); Q = [(0, 0, 0), (s * .4, .03, s * .5), (0, 0, s), (-s * .4, .03, s * .5)]; face(Q, [(0, 0), (.1, 0), (.1, .1), (0, .1)], c, PLAIN, m); face(Q[::-1], [(0, 0), (.1, 0), (.1, .1), (0, .1)], c * .8, PLAIN, m)
CORPO = [(0, 0, 0, 1.5, 1.35), (0, .8, 0, 1.12, 1.0), (0, 2, 0, .95, .85), (0, 3.2, .02, .92, .8), (0, 4.2, .03, .96, .78), (0, 5.0, .04, .62, .5), (0, 5.7, .05, .8, .56), (0, 6.35, .06, .98, .62), (0, 6.95, 0, 1.12, .5), (0, 7.3, -.02, .66, .4), (0, 7.6, 0, .33, .32), (0, 8.05, .04, .29, .29)]
CABECA_ = [(0, 7.85, .06, .27, .28), (0, 8.1, .08, .4, .41), (0, 8.45, .08, .52, .53), (0, 8.85, .06, .59, .6), (0, 9.25, .03, .62, .63), (0, 9.6, 0, .68, .68)]
def braco(s): return [(s * .8, 6.98, 0, .4, .38), (s * 1.6, 7.08, .02, .33, .31), (s * 2.5, 6.98, .1, .25, .24), (s * 3.3, 7.04, .22, .2, .19), (s * 3.95, 7.2, .34, .15, .15)]
def deusa():
    # miolo escuro, que aparece entre os galhos
    tubo(CORPO, 12, ESC, GRAIN, caps=(0, 0)); tubo(CABECA_, 12, 0x1c130d, GRAIN); [tubo(braco(s), 8, ESC, GRAIN, side=(0, 1, 0)) for s in (-1, 1)]
    # corpo trançado: faixas em volta, cintura apertada, faixas cruzadas no peito
    for i in range(15): enrola(CORPO, 'y', rnd(1.2, 2.2), i * 2.4, rnd(.045, .08), rnd(.42, .5), rnd(.8, .9), 1 if i % 2 else -1)
    for i in range(9): enrola(CORPO, 'y', 1.05, i * 1.3, .055, .592 + i * .007, .60 + i * .007, c=CLARO if i % 3 == 0 else None, folga=.09)
    for s in (-1, 1):
        for k in range(7): o = k * .085 - .25; cipo([(s * .98, 6.95 + o * .5, -.1), (s * .8, 6.75 + o, .5), (s * .32, 6.3 + o, .76 + .02 * k), (-s * .25, 5.85 + o, .7), (-s * .66, 5.35 + o * .8, .38), (-s * .72, 5.1 + o * .6, -.1)], .05, CLARO if k in (0, 6) else None)
        with at(s * .4, 6.28, .5): blob(.34, .33, .3, 0, 0, 0, 0x7a5b3a, GRAIN, 1, ry=0); [cipo([(-.34, o, .02), (-.2, o * .95 + .05, .25), (0, o * .9 + .07, .325), (.2, o * .95 + .05, .25), (.34, o, .02)], .036, CLARO if k == 2 else None) for k, o in enumerate(np.linspace(-.26, .2, 7))]
        for i in range(12): cipo([(s * (.32 + i * .05), 7.48 - i * .02, .1 - .03 * i), (s * (.75 + i * .06), 7.32 - i * .02, .3 - i * .05), (s * (1.35 + i * .04), 7.3 - i * .06, .2 - i * .04)], .045) # ombros
        B = braco(s)
        for i in range(13): enrola(B, 'x', rnd(1.8, 3.4), i * 1.7, rnd(.03, .055), rnd(0, .3), rnd(.75, 1), 1 if i % 2 else -1)
        for i in range(8): a = i * .8; cipo([sec(B, t)[:3] + V(0, math.cos(a + t), math.sin(a + t)) * (sec(B, t)[3] + .05) for t in np.linspace(0, 1, 7)], .045)
        for i in range(15): # dedos: ramos que se abrem na ponta do braço
            a = i * 2.4; q = .13 * math.sqrt(i / 15); ramo(V(s * 3.8, 7.17 + q * math.cos(a), .32 + q * math.sin(a)), V(s * 1.0, .3 + .75 * math.cos(a) * (i / 15 + .3), .25 + .75 * math.sin(a) * (i / 15 + .3)), rnd(.55, .85), .045, 1)
        for i in range(7): x = 1.2 + i * .4; cipo([(s * x, sec(B, (x - .8) / 3.3)[1] - .12, .1), (s * (x + rnd(-.1, .1)), 6.5 - rnd(.3), .1), (s * (x + rnd(-.15, .15)), 6.1 - rnd(.6), .1)], [.03, .022, .01]) # fiapos sob o braço
    for i in range(12): enrola(CORPO, 'y', 1.0, i * 1.1, .042, .955 + i * .0035 if i < 9 else .93, .96 + i * .0035 if i < 9 else .94, folga=.03) # pescoço
    for i in range(11): # colo: colares de galho que caem de ombro a ombro
        q = i / 10; cipo([(-.34 - .62 * q, 7.62 - .5 * q, .02), (-.3 - .42 * q, 7.36 - .52 * q, .33 + .14 * q), (0, 7.24 - .72 * q, .43 + .2 * q), (.3 + .42 * q, 7.36 - .52 * q, .33 + .14 * q), (.34 + .62 * q, 7.62 - .5 * q, .02)], .055, CLARO if i % 4 == 0 else None)
    # saia de raízes: desce da cintura e se espalha pelo pedestal
    for i in range(64):
        a = 2 * PI * i / 64 + rnd(-.05, .05); f = rnd(.85, 1.25); g = rnd(-.25, .25); h = rnd(4.0, 4.7); P = []
        for y, q in ((h, .88), (3.3, 1.0), (2.2, 1.12 + .1 * f), (1.2, 1.35 + .22 * f), (.5, 1.65 + .35 * f), (.12, 2.0 + .5 * f), (.07, 2.35 + .7 * f)): b = a + g * (1 - y / 4.5); P.append(((q + .05) * math.sin(b), y, (q * .92 + .03) * math.cos(b)))
        if i % 3 == 0: b = a + g; q = 2.5 + .75 * f; P.append((q * math.sin(b + .1), .2, q * math.cos(b + .1))); P.append(((q - .1) * math.sin(b + .2), .36, (q - .1) * math.cos(b + .2)))
        cipo(P, [.05, .075, .085, .095, .1, .085, .05, .035, .015][:len(P)])
    for i in range(16): enrola(CORPO, 'y', rnd(.5, 1.1), i * 1.9, rnd(.04, .065), rnd(.12, .25), rnd(.4, .52), 1 if i % 2 else -1, folga=.16)
    for s in (-1, 1): # ombros enfaixados
        for i in range(12): enrola(braco(s), 'x', 1.1, i * 1.9, rnd(.045, .06), i * .022, .03 + i * .024, 1 if i % 2 else -1, folga=.06)
    for i in range(7): enrola(CORPO, 'y', 1.05, i * 1.3, .045, .9 + i * .014, .912 + i * .014, folga=.05)
    # cabeça sem rosto: casulo de galhos em pé que se alarga e se abre na coroa
    def pele_(t, a, f=.03): x, y, z, p, q = sec(CABECA_, t); return V(x + (p + f) * math.sin(a), y, z + (q + f) * math.cos(a))
    for i in range(58): # galhos em pé, colados um no outro, com frestas escuras
        a = 2 * PI * i / 58 + rnd(-.03, .03); g = rnd(-.16, .16); f = rnd(.015, .06); T = (0, .16, .36, .58, .8, 1); P = [pele_(t, a + g * (t - .4), f) for t in T]; e = rnd(.25, .8); P.append(P[-1] + V(math.sin(a + g) * e * .55, e, math.cos(a + g) * e * .55)); cipo(P, [.03, .036, .043, .046, .044, .036, .008], None if i % 4 else CLARO)
    for i in range(9): a = i * 2.4 + rnd(.5); g = rnd(.7, 1.3) * (1 if i % 2 else -1); cipo([pele_(t, a + g * t, .09) for t in (.05, .25, .45, .65, .85, 1)], [.014, .026, .03, .03, .026, .01]) # galhos soltos atravessados
    for i in range(9): enrola(CABECA_, 'y', 1.05, i * 1.7, .036, .02 + i * .016, .03 + i * .016, folga=.07) # amarração do queixo
    for i in range(5): enrola(CABECA_, 'y', 1.05, i * 2.1, .034, .84 + i * .025, .86 + i * .025, folga=.08)
    for i in range(46): a = i * 2.4; q = .2 + .52 * math.sqrt(i / 46); ramo(V(q * math.sin(a), 9.5 + .1 * (1 - q), q * math.cos(a)), V(math.sin(a) * q * 1.5, 1.05, math.cos(a) * q * 1.5), rnd(.8, 1.3), .066, 2 if i % 3 else 1)
    # vida nova: folhas, musgo e flores nos galhos
    for i in range(90): a = i * 2.4; q = rnd(1.5, 2.8); folha((q * math.sin(a), .2 + rnd(.7) * (2.8 - q), q * math.cos(a)), rnd(.12, .22))
    for s in (-1, 1): [folha((s * rnd(.7, 3.6), 7.36 - rnd(.12), rnd(-.1, .35)), rnd(.13, .24)) for _ in range(34)]
