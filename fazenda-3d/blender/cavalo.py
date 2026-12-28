"""Cavalo de tração preto, em planos grandes. Origem no chão, frente para +z. Grupos: 'c_corpo', 'c_pescoco', 'c_cauda'.
Cada peça é uma sequência de seções com pontos escolhidos à mão; a cor de cada face sai da sua inclinação, como numa ilustração facetada."""
from pecas import *
V = lambda *p: np.array(p, float)
uni = lambda v: v / (np.linalg.norm(v) + 1e-9)
# cada paleta: sombra, meio, luz
PELO, FOCINHO = (0x0a0b0f, 0x181a21, 0x353946), (0x0a0a0d, 0x17171d, 0x2f3039)
CRINA, CRINA2, CRINA3 = (0x4a536a, 0x858da2, 0xcfd4de), (0x3d455a, 0x6c748b, 0xaab1c1), (0x59617a, 0x9ca3b4, 0xe2e5eb)
BRANCO, CASCO = (0xb9aca0, 0xeae1d3, 0xfffaf0), (0x2a1812, 0x4c2f21, 0x74492d)
COURO, OURO, NEGRO = (0x38190e, 0x6b331b, 0x984e28), (0x9a4c10, 0xe08e2b, 0xffcf70), (0x050609, 0x090b10, 0x141822)
LUZ = uni(V(.42, .62, .66))
CABECA = [False] # ligado enquanto a cabeça é feita: ela sai 14% maior, a partir da nuca
NUCA = np.array((0, 2.24, .45))
def cor(pal, n, extra=0, var=.07):
    t = np.clip(.4 + .6 * (n @ LUZ) + extra + rnd(-var, var), 0, 1); a, b, c = (hexc(h) for h in pal); return a + (b - a) * t * 2 if t < .5 else b + (c - b) * (t * 2 - 1)
def plano(P, pal, fora, extra=0, var=.07, guarda=None):
    """uma face; 'fora' é um ponto do lado de dentro da peça, para a face olhar para o lado certo"""
    P = [np.asarray(p, float) for p in P]; n = np.cross(P[1] - P[0], P[2] - P[0]); m = sum(P) / len(P)
    if np.linalg.norm(n) < 1e-9: return
    if n @ (m - fora) < 0: P = P[::-1]; n = -n
    if guarda is not None: guarda.extend((P[0], P[k], P[k + 1]) for k in range(1, len(P) - 1))
    if CABECA[0]: P = [NUCA + (p - NUCA) * 1.14 for p in P]
    u = uni(P[1] - P[0]); v = np.cross(uni(n), u); face(P, [((p - P[0]) @ u, (p - P[0]) @ v) for p in P], cor(pal, uni(n), extra, var), PLAIN)
def pele(R, pal, topo=True, base=True, guarda=None, var=.07, quina=0):
    """liga seções de mesmo número de pontos; pal pode ser função (seção, lado) -> paleta"""
    q = pal if callable(pal) else lambda i, k: pal; n = len(R[0]); C = [sum(r) / n for r in R]
    for i in range(len(R) - 1):
        m = (C[i] + C[i + 1]) / 2
        for k in range(n):
            j = (k + 1) % n; a, b, c, d = R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]; p = q(i, k); torto = abs(np.cross(b - a, d - a) @ (c - a)) > 2e-5
            if torto: e = rnd(-.03, .03); [plano(t, p, m, e, var * .8, guarda) for t in (((a, b, c), (a, c, d)) if (i + k) % 2 else ((a, b, d), (b, c, d)))]
            else: plano((a, b, c, d), p, m, 0, var, guarda)
    for on, r, c, o, i in ((topo, R[0], C[0], C[1], 0), (base, R[-1], C[-1], C[-2], len(R) - 2)):
        if on is not False: p = c if on is True else V(*on); [plano((p, r[k], r[(k + 1) % n]), q(i, k), o, 0, var, guarda) for k in range(n)]
def meia(P):
    """meia seção (x >= 0) -> seção inteira espelhada"""
    P = [V(*p) for p in P]; return P + [p * (-1, 1, 1) for p in P[::-1] if abs(p[0]) > 1e-6]
def prisma(x, y, z, a, b): # seção de perna: quina na frente
    return [V(x + u * a, y, z + v * b) for u, v in ((0, 1), (1, .42), (1, -.45), (0, -1), (-1, -.45), (-1, .42))]
def raio(T, o, d):
    """ponto e normal da superfície vista de o na direção d (o último atravessado)"""
    d = uni(d); best = None
    for a, b, c in T:
        e, f = b - a, c - a; h = np.cross(d, f); k = e @ h
        if abs(k) < 1e-9: continue
        s = o - a; u = s @ h / k; q = np.cross(s, e); v = d @ q / k; t = f @ q / k
        if u >= -1e-4 and v >= -1e-4 and u + v <= 1.0001 and t > 0 and (best is None or t > best[0]): n = uni(np.cross(e, f)); best = (t, n if n @ d > 0 else -n)
    return o + d * best[0], best[1]
def suave(L): # normais vizinhas em média, para a correia não quebrar
    N = [n for _, n in L]; return [(p, uni(N[max(i - 1, 0)] + 2 * N[i] + N[min(i + 1, len(N) - 1)])) for i, (p, _) in enumerate(L)]
def faixa(L, w, e, pal=COURO, borda=True):
    """correia sobre pontos com normal: largura w, espessura e, com friso mais claro nas bordas"""
    R = []
    for i, (p, n) in enumerate(L): t = uni(L[min(i + 1, len(L) - 1)][0] - L[max(i - 1, 0)][0]); b = uni(np.cross(t, n)); R.append([p + b * u * w / 2 + n * h for u, h in ((-1, -.01), (-1, e), (-.72, e * 1.25), (.72, e * 1.25), (1, e), (1, -.01))])
    for A, B in zip(R, R[1:]):
        m = (sum(A) + sum(B)) / 12
        for k in range(5): plano((A[k], A[k + 1], B[k + 1], B[k]), pal, m, .16 if borda and k in (1, 3) else -.04, .04)
    for r, o in ((R[0], R[1]), (R[-1], R[-2])): plano(r, pal, sum(o) / 6)
def aro(p, n, cima, w, h, e, pal=OURO, forma=6, miolo=.52, fundo=None):
    """peça dourada vazada, apoiada em p e virada para n"""
    n = uni(n); c = uni(cima - n * (cima @ n)); l = np.cross(c, n); F = {6: ((0, 1), (.95, .42), (.95, -.42), (0, -1), (-.95, -.42), (-.95, .42)), 4: ((1, 1), (1, -1), (-1, -1), (-1, 1)), 'losango': ((0, 1), (1, 0), (0, -1), (-1, 0))}[forma]
    P = lambda k, z: [p + l * x * w / 2 * k + c * y * h / 2 * k + n * z for x, y in F]; A, B, C, D = P(1, -.012), P(.9, e), P(miolo + .1, e), P(miolo, e * .3); m = len(F)
    for k in range(m):
        j = (k + 1) % m; plano((A[k], A[j], B[j], B[k]), pal, p - n * .05, -.05); plano((B[k], B[j], C[j], C[k]), pal, p - n * .2, .12); q = (D[k] + D[j]) / 2; plano((C[k], C[j], D[j], D[k]), pal, q * 2 - p + 0 * n - n * .05, -.25)
    if fundo: plano(D, fundo, p - n * .2)
def cravo(p, n, r=.024): t = uni(np.cross(n, V(.3, 1, .2))); b = np.cross(n, t); A = [p + (t * math.cos(a) + b * math.sin(a)) * r for a in [i * PI / 3 for i in range(6)]]; T = [q * .5 + p * .5 + n * r * .85 for q in A]; pele([A, T], OURO, topo=False)
def feixe(P, pal=CRINA, lado=(1, 0, 0), var=.09):
    """mecha grossa: P = [(ponto, largura, espessura)...]; seção de cinco lados com uma quina alta; termina em ponta"""
    R = []
    for i, (p, w, e) in enumerate(P): t = uni(V(*P[min(i + 1, len(P) - 1)][0]) - V(*P[max(i - 1, 0)][0])); u = V(*lado); u = uni(u - t * (u @ t)); v = np.cross(t, u); R.append([V(*p) + u * a * w / 2 + v * b * e / 2 for a, b in ((-1, -.2), (-.45, 1), (.5, .85), (1, -.15), (0, -1))])
    pele(R, pal, var=var)
def placa(C, W, s, pal=CRINA, esp=.05):
    """mecha de crina em degraus: cada trecho encaixa por baixo do anterior e abre um pouco na ponta; o último é pontudo"""
    for i, (a, b) in enumerate(zip(C, C[1:])):
        a, b, w = V(*a), V(*b), W[i]; fim = i == len(C) - 2; f = V(s, 0, 0); d = rnd(-.05, .05); k = rnd(-.25, .15)
        def sec(p, l, e): return [p + V(0, 0, l / 2), p + V(0, d * l, l * k) + f * e, p + V(0, 0, -l / 2) + f * e * .35, p + V(0, 0, -l / 2) - f * .025, p + V(0, 0, l / 2) - f * .025]
        if fim: m = a + (b - a) * .55; pele([sec(a + f * -.012, w * .97, esp * .85), sec(m, w * .84, esp), sec(b, w * .08, esp * .25)], pal, var=.09)
        else: pele([sec(a - f * .012 * (i > 0), w * .96, esp * .85), sec(b + f * .006, w * 1.02, esp * 1.08)], pal, var=.09)

def cavalo():
    corpo, peito = [], []
    with into('c_corpo'):
        S = [(.585, 1.44, .14, 1.37, .19, 1.18, .13, 1.01, .95), (.44, 1.6, .2, 1.5, .325, 1.2, .23, .97, .87), (.16, 1.63, .2, 1.55, .355, 1.21, .26, .94, .84), (-.12, 1.56, .2, 1.5, .34, 1.22, .26, .95, .86), (-.42, 1.57, .215, 1.505, .345, 1.24, .26, .99, .91), (-.68, 1.6, .22, 1.53, .35, 1.27, .235, 1.02, .97), (-.87, 1.51, .17, 1.45, .24, 1.25, .16, 1.08, 1.05)]
        pele([meia([(0, t, z), (ax, ay, z), (bx, by, z), (cx, cy, z), (0, d, z)]) for z, t, ax, ay, bx, by, cx, cy, d in S], PELO, topo=(0, 1.17, .675), base=(0, 1.3, -.945), guarda=corpo, var=.1); peito += corpo
        for s in (-1, 1):
            x = s * .205
            pele([prisma(s * .2, 1.36, .3, .1, .2), prisma(s * .215, 1.13, .35, .15, .235), prisma(x, .93, .36, .125, .17), prisma(x, .77, .36, .104, .135), prisma(x, .685, .36, .1, .122)], PELO, base=False, guarda=peito, var=.09)
            pele([prisma(s * .19, 1.42, -.6, .12, .24), prisma(s * .215, 1.18, -.6, .165, .28), prisma(s * .21, .98, -.65, .14, .215), prisma(x, .8, -.71, .108, .15), prisma(x, .685, -.73, .1, .125)], PELO, base=False, var=.09)
            for z in (.36, -.73):
                pele([prisma(x, .69, z, .1, .124), prisma(x, .635, z, .146, .175)], PELO, False, False, var=.05); pele([prisma(x, .635, z, .146, .175), prisma(x, .55, z, .139, .168), prisma(x, .545, z, .112, .132)], lambda i, k: (0x0f1116, 0x1f222b, 0x3b404e), False, False, var=.05)
                # bota branca: mais comprida na frente e atrás, com pontas sobre o casco
                a = prisma(x, .56, z, .112, .132); b = prisma(x, .4, z, .118, .142); c = prisma(x, .27, z, .14, .172); d = prisma(x, .185, z, .17, .214); d[0] = d[0] + V(0, -.02, .006); d[3] = d[3] + V(0, -.05, -.015)
                pele([a, V(0, -.07, 0) + a, b, c, d], lambda i, k: ((0x8d8890, 0xb9b4b8, 0xd9d6d8) if i == 0 else BRANCO), False, False, var=.06)
                for q in (-1, 1): # mechas longas atrás e dos lados
                    for a_, y0, y1, w in ((.35, .4, .1, .12), (.95, .45, .055, .13)): u = V(q * math.cos(a_), 0, -math.sin(a_)); o = V(x, 0, z); e = lambda y, k: o + V(u[0] * np.interp(y, [.05, .2, .42], [.2, .185, .125]) * k, y, u[2] * np.interp(y, [.05, .2, .42], [.245, .222, .145]) * k); feixe([(e(y0, .9), w * .5, .03), (e(y0 * .6 + y1 * .4, 1.0), w, .05), (e(y0 * .3 + y1 * .7, 1.03), w * .8, .045), (e(y1, 1.02), .01, .01)], BRANCO, (-u[2], 0, u[0]), .06)
                pele([prisma(x, .2, z, .152, .194), prisma(x, 0, z + .012, .186, .238)], CASCO, False, False, var=.08)
        # manta de couro: acompanha o lombo; almofada em relevo e três correias com fivela
        ang = lambda f, z: raio(corpo, V(0, 1.25, z), V(math.sin(f), math.cos(f), 0)); lim_ = 1.27
        def couro(z0, z1, f0, f1, e, n, extra=0):
            G = [[(lambda r: r[0] + r[1] * e)(ang(f0 + (f1 - f0) * i / n, z)) for i in range(n + 1)] for z in (z0, (z0 + z1) / 2, z1)]; G0 = [[(lambda r: r[0] - r[1] * .01)(ang(f0 + (f1 - f0) * i / n, z)) for i in range(n + 1)] for z in (z0, z1)]; o = V(0, 1.2, (z0 + z1) / 2)
            for A, B in zip(G, G[1:]): [plano((A[i], A[i + 1], B[i + 1], B[i]), COURO, o, extra, .06) for i in range(n)]
            for A, B in ((G[0], G0[0]), (G[2], G0[1])): [plano((A[i], A[i + 1], B[i + 1], B[i]), COURO, o, -.15, .03) for i in range(n)]
            for i in (0, n): [plano((G[j][i], G[j + 1][i], G0[1][i], G0[0][i]) if j == 0 else (G[1][i], G[2][i], G0[1][i]), COURO, o, -.15) for j in (0, 1)]
        couro(-.41, .09, -lim_, lim_, .03, 8); couro(-.385, .065, -lim_ + .1, lim_ - .1, .043, 8, .12)
        for s in (-1, 1):
            couro(*(-.3, -.02), *sorted((s * .5, s * .92)), .06, 2, -.12); couro(*(-.26, -.06), *sorted((s * .56, s * .86)), .072, 2, .1)
            for z in (-.33, -.16, .01):
                faixa(suave([ang(s * f, z) for f in (1.22, 1.45, 1.75, 2.1, 2.45, 2.8, PI)]), .056, .018); p, n = ang(s * 1.36, z); aro(p + n * .022, n, V(0, 1, 0), .1, .17, .03, forma=4, miolo=.5, fundo=COURO); l = uni(np.cross(V(0, 1, 0), n))
                for dy in (.0, -.105): aro(p + n * .035 + V(0, dy, 0), n, V(0, 1, 0), .105, .034, .022, forma=4, miolo=.05)
            for z in (-.3, .0): p, n = ang(s * 1.02, z); cravo(p + n * .045, n, .021)
    neck = []
    with into('c_pescoco'):
        N = [(1.2, .1, .6, .27, .44, .27, .08, -.02), (1.47, .09, .615, .215, .47, .21, .13, .02), (1.7, .078, .585, .172, .48, .165, .2, .09), (1.93, .07, .59, .148, .5, .145, .26, .16), (2.13, .06, .62, .13, .56, .13, .32, .23), (2.27, .05, .62, .1, .58, .1, .38, .3)]
        pele([meia([(fx, y, fz), (ax, y, az), (bx, y + .01, bz), (0, y + .03, tz)]) for y, fx, fz, ax, az, bx, bz, tz in N], PELO, guarda=neck, var=.1); peito += neck
        CABECA[0] = True # cabeça: testa e chanfro brancos e planos, bochecha funda, focinho escuro que alarga na narina
        K = [(2.35, .59, 2.27, .39, .07, .112, .1), (2.225, .725, 2.07, .43, .088, .15, .14), (2.09, .8, 1.945, .475, .09, .146, .14), (1.965, .862, 1.86, .575, .08, .122, .112), (1.855, .912, 1.785, .68, .074, .106, .094), (1.775, .95, 1.725, .755, .074, .104, .09)]
        hs = lambda y, z, Y, Z, w, a, b: meia([(w, y, z), (a, y + (Y - y) * .22, z + (Z - z) * .22), (b, y + (Y - y) * .8, z + (Z - z) * .8), (b * .5, Y, Z)])
        H = [hs(*k) for k in K]; lado = len(H[0]) - 1; pele(H, lambda i, k: BRANCO if k == lado else PELO, base=False, guarda=neck, var=.07)
        F = [H[-1], hs(1.70, .985, 1.665, .785, .08, .126, .1), hs(1.635, .985, 1.61, .81, .068, .1, .085), hs(1.6, .945, 1.592, .85, .045, .06, .055)]; pele(F, FOCINHO, topo=False, var=.06)
        a, b = H[-1][0], H[-1][-1]; f = V(0, .006, .012); plano((a + f, b + f, V(-.058, 1.735, .972) + f, V(0, 1.705, .986) + f, V(.058, 1.735, .972) + f), BRANCO, V(0, 1.75, .8), 0, 0)
        for s in (-1, 1):
            # olho encaixado sob a sobrancelha, narina, orelha
            p, n = V(s * .137, 2.075, .728), uni(V(s * 1, .02, .42)); c = uni(V(0, 1, .0) - n * n[1]); l = np.cross(c, n)
            q = [p + l * x + c * y + n * .012 for x, y in ((-.06, .04), (.056, .04), (.054, -.044), (-.036, -.05))]; plano(q, NEGRO, p - n, 0, 0); plano([p + l * x + c * y + n * .015 for x, y in ((-.03, .022), (.004, .024), (.0, -.004), (-.026, -.006))], ((0x35465c,) * 3), p - n, 0, 0); plano([p + l * x + c * y + n * .017 for x, y in ((-.022, .02), (-.006, .021), (-.007, .008), (-.02, .007))], ((0xdfe8ee,) * 3), p - n, 0, 0)
            A = [p + l * x + c * y + n * z for x, y, z in ((-.08, .085, -.014), (.075, .085, -.014), (.072, .038, -.014), (-.078, .034, -.014))]; B = [p + l * x + c * y + n * z for x, y, z in ((-.066, .062, .02), (.06, .062, .02), (.06, .042, .024), (-.066, .038, .024))]; pele([A, B], PELO, topo=False, var=.03)
            m = V(s * .112, 1.703, .935); plano((m + V(s * -.012, .034, .034), m + V(s * .012, .02, .0), m + V(s * .01, -.03, -.004), m + V(s * -.012, -.03, .032)), NEGRO, m - V(s, 0, .6) * .2, 0, 0)
            fr, ld = uni(V(s * .45, 0, 1)), uni(V(s * 1, 0, -.45)); E_ = lambda y, x, z, w, d: [V(x, y, z) + ld * w * a + fr * d * b for a, b in ((-.55, 1), (.55, 1), (1, .1), (.5, -1), (-.5, -1), (-1, .1))]
            pele([E_(2.265, s * .088, .5, .046, .04), E_(2.38, s * .108, .5, .08, .05), E_(2.585, s * .098, .51, .012, .012)], PELO, var=.06)
            plano([V(s * .108, y, .5) + ld * a + fr * b for y, a, b in ((2.315, 0, .054), (2.385, .036, .056), (2.53, -.002, .032), (2.385, -.036, .056))], NEGRO, V(s * .1, 2.4, .3), .1, 0)
        # cabeçada
        osso = lambda y, z, d: raio(neck[-0:], V(0, y, z), d)
        def volta(i, t, larg, e): # ponto da seção i+t da cabeça, alargado
            A, B = np.array(H[i]) * (1 - t) + np.array(H[i + 1]) * t, uni(sum(H[i + 1]) - sum(H[i])); c = sum(A) / len(A); return [[c + (p - c) * e + B * larg * h for p in A] for h in (-.5, .5)]
        def cinta(i, t, larg, e, pal, so=None):
            A, B = volta(i, t, larg, e); C, D = volta(i, t, larg, .96); m = (sum(A) + sum(B)) / (2 * len(A))
            for k in range(len(A)):
                j = (k + 1) % len(A)
                if so and k not in so: continue
                plano((A[k], A[j], B[j], B[k]), pal, m, .06, .04); plano((A[k], A[j], C[j], C[k]), pal, m + (B[k] - A[k]) * 3, .1, .02); plano((B[k], B[j], D[j], D[k]), pal, m - (B[k] - A[k]) * 3, -.2, .02)
                if so: [plano((A[q], B[q], D[q], C[q]), pal, m) for q in (k, j)]
        cinta(3, .92, .062, 1.09, COURO); cinta(3, .92, .078, 1.15, OURO, so=(lado,)); cinta(0, .8, .06, 1.07, COURO, so=(lado, 0, lado - 1))
        for s in (-1, 1):
            P = [V(s * .113, 1.835, .775), V(s * .137, 1.93, .685), V(s * .158, 2.03, .6), V(s * .162, 2.14, .545), V(s * .13, 2.27, .5)]; n = V(s, 0, .12); faixa([(p, uni(n)) for p in P], .05, .014); faixa([(p, uni(V(s, -.2, 0))) for p in (P[0], V(s * .108, 1.75, .73), V(s * .05, 1.7, .72))], .045, .012)
            aro(P[0] + V(s * .008, 0, .0), V(s, 0, .15), V(0, 1, -.35), .1, .125, .03, fundo=COURO, miolo=.42); aro(V(s * .166, 2.125, .55), V(s, .05, .1), V(0, 1, -.25), .092, .165, .03, fundo=COURO, miolo=.45); aro((P[1] + P[2]) / 2 + V(s * .01, .02, -.018), V(s, 0, .12), V(0, 1, -.9), .062, .034, .014, forma=4, miolo=.05)
        CABECA[0] = False
        # crina em placas: uma fileira de cada lado e a crista por cima
        meio = lambda y: np.interp(y, [1.2, 1.35, 1.47, 1.7, 1.93, 2.13, 2.3], [.345, .3, .232, .186, .162, .146, .12])
        M = [(.445, 2.3, .425, 1.66, .125, 1, .034, CRINA3), (.36, 2.34, .375, 1.36, .15, 2, .056, CRINA), (.27, 2.3, .30, 1.56, .13, 1, .036, CRINA2), (.2, 2.2, .20, 1.27, .155, 2, .06, CRINA), (.1, 2.03, .10, 1.45, .14, 1, .04, CRINA2), (.03, 1.88, .0, 1.24, .15, 1, .062, CRINA3), (-.05, 1.7, -.10, 1.40, .12, 1, .044, CRINA)]
        topo_c = [V(0, y, z) for y, z in ((2.395, .47), (2.425, .37), (2.385, .255), (2.27, .15), (2.1, .07), (1.92, -.02), (1.75, -.12), (1.62, -.2))]
        for s in (-1, 1):
            for z0, y0, z1, y1, w, n, sai, pal in M:
                y1 += rnd(-.05, .05); T = [0] + [(i + 1) / (n + .9) + rnd(-.05, .05) for i in range(n)] + [1]; C = [V(s * (meio(y0 + (y1 - y0) * t) + sai), y0 + (y1 - y0) * t, z0 + (z1 - z0) * t) for t in T]; placa(C, [w * (1 - .07 * i / n) for i in range(n + 1)], s, pal)
            # crista: planos largos do alto do pescoço até a raiz das placas
            for i, (a, b) in enumerate(zip(topo_c, topo_c[1:])):
                q = lambda p, e: V(s * (meio(p[1]) + e), p[1] - .13, p[2] + .035); m = V(0, (a[1] + b[1]) / 2 - .2, (a[2] + b[2]) / 2 + .1); h = lambda p: V(s * (meio(p[1]) * .62), p[1] - .025, p[2] + .012)
                pal = (CRINA3, CRINA, CRINA2)[i % 3]; plano((a, b, h(b), h(a)), pal, m, .05); plano((h(a), h(b), q(b, .075), q(a, .075)), pal, m)
                plano((q(a, .075), q(b, .075), q(b, .02) + V(0, -.03, 0), q(a, .02) + V(0, -.03, 0)), pal, m, -.2)
        CABECA[0] = True # franja: bloco grande que varre para um lado só
        feixe([((.05, 2.36, .42), .15, .1), ((.02, 2.415, .56), .2, .13), ((-.05, 2.385, .71), .215, .13), ((-.125, 2.27, .83), .2, .12), ((-.16, 2.12, .885), .13, .085), ((-.155, 1.98, .9), .012, .01)], lado=(.75, .5, .1), pal=CRINA2); feixe([((.0, 2.38, .62), .12, .09), ((-.05, 2.27, .8), .13, .085), ((-.085, 2.13, .875), .085, .05), ((-.09, 2.045, .9), .01, .008)], lado=(.8, .4, .1))
        feixe([((.06, 2.35, .45), .12, .1), ((.085, 2.37, .56), .11, .07), ((.1, 2.3, .665), .05, .04), ((.105, 2.25, .7), .008, .008)])
    CABECA[0] = False
    with into('c_corpo'): # peitoral: segue peito, pescoço e ombro
        def peitoral(f, q=0): y = 1.185 + .27 * (abs(f) / 1.75) ** 1.25; return raio(peito, V(0, y, .14), V(math.sin(f), 0, math.cos(f)))
        for s in (-1, 1):
            faixa(suave([peitoral(s * f) for f in (.0, .16, .36, .6, .85, 1.1, 1.35, 1.6, 1.85)]), .098, .03)
            for f in (.42, .78, 1.16): p, n = peitoral(s * f); cravo(p + n * .035, n, .025)
        p, n = peitoral(0); n = uni(V(0, .12, 1)); p = p + n * .03; aro(p, n, V(0, 1, 0), .225, .29, .04, forma='losango', miolo=.72, fundo=(0x9a4c10, 0xb8651a, 0xd98a30)); c = V(0, 1, -.12)
        for x, y in ((1, 1), (-1, 1), (1, -1), (-1, -1)): o = p + V(x * .029, y * .036, .018); pele([[o + V(-.02, 0, 0), o + V(0, .03, 0), o + V(.02, 0, 0), o + V(0, -.03, 0)], [o + V(-.008, 0, .02), o + V(0, .012, .02), o + V(.008, 0, .02), o + V(0, -.012, .02)]], OURO, topo=False)
        faixa(suave([raio(corpo, V(0, 1.12, .3), V(0, -math.sin(f), math.cos(f))) for f in (.1, .4, .75, 1.1, 1.5, 1.9, 2.3)]), .07, .02)
    with into('c_cauda'):
        feixe([((0, 1.5, -.86), .12, .1), ((0, 1.51, -.97), .17, .14), ((0, 1.36, -1.08), .24, .17), ((0, 1.1, -1.11), .26, .18), ((0, .86, -1.1), .25, .18), ((0, .6, -1.08), .2, .16), ((.01, .3, -1.0), .015, .015)])
        for x, z, y0, y1, w, ab in ((.1, -1.1, 1.34, .62, .13, .1), (-.1, -1.1, 1.3, .55, .13, -.1), (.05, -1.18, 1.38, .72, .14, .03), (-.05, -1.19, 1.24, .48, .14, -.04), (.13, -1.05, 1.12, .42, .12, .07), (-.13, -1.04, 1.08, .4, .12, -.07)):
            h = y0 - y1; feixe([((x * .5, y0 + .06, z + .06), w * .7, .06), ((x, y0 - h * .12, z - .02), w, .085), ((x + ab * .5, y0 - h * .5, z - .03), w * 1.12, .1)], CRINA2 if ab > 0 else CRINA); feixe([((x + ab * .45, y0 - h * .46, z - .015), w * .95, .07), ((x + ab, y0 - h * .66, z - .05), w * 1.05, .09), ((x + ab * .7, y1, z + .03), .01, .01)])
    return [[float(v) for v in world(p)] for p in ((0, 1.38, .3), (0, 1.5, -.9))]
