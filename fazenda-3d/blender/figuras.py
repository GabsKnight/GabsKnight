"""Figuras com mais polígonos: o médico da peste (mercador) e o cavalo negro. Origem nos pés, frente para +z."""
from pecas import *

def tubo(P, n, c, layer=PLAIN, side=(1, 0, 0), caps=(1, 1), mod=None, ink=(), j=.05, sq=1.0):
    """malha por seções: P = [(x, y, z, a, b)...]; a = raio ao longo de 'side', b = raio no outro eixo.
    mod(i, ang) deforma o raio (dobras de pano); subindo, ang 270° é a frente (+z). sq < 1 deixa a seção mais quadrada"""
    P = np.array(P, float); C = P[:, :3]; col = tint(c, j); s = SCALE.get(layer, 1); aneis = []
    for i in range(len(P)):
        t = C[min(i + 1, len(P) - 1)] - C[max(i - 1, 0)]; t = t / np.linalg.norm(t); u = np.array(side, float); u = u - t * (u @ t); u /= np.linalg.norm(u); v = np.cross(t, u); r = []
        for k in range(n):
            a = 2 * PI * k / n; x, y = math.cos(a), math.sin(a); x, y = math.copysign(abs(x) ** sq, x), math.copysign(abs(y) ** sq, y); m = mod(i, a) if mod else 1; r.append(C[i] + (u * x * P[i, 3] + v * y * P[i, 4]) * m)
        aneis.append(r)
    L = 0
    for i, (A, B) in enumerate(zip(aneis, aneis[1:])):
        d = np.linalg.norm(C[i + 1] - C[i]); per = 2 * PI * max(P[i, 3], P[i, 4], P[i + 1, 3]) / n
        for k in range(n):
            q = (k + 1) % n; face([A[k], A[q], B[q], B[k]], [(k * per / s, L / s), ((k + 1) * per / s, L / s), ((k + 1) * per / s, (L + d) / s), (k * per / s, (L + d) / s)], np.clip(col * (1 + rnd(-.035, .035)), 0, 1), layer)
        L += d
    for i in ink: [line(aneis[i][k], aneis[i][(k + 1) % n]) for k in range(n)]
    for on, r in ((caps[0], aneis[0][::-1]), (caps[1], aneis[-1])):
        if on: m = sum(r) / n; [face([m, r[k], r[(k + 1) % n]], [(0, 0), (.1, 0), (.1, .1)], col, layer) for k in range(n)]
    return aneis
def fio(P, r, c, layer=PLAIN, n=5, **k):
    """tubo fino por pontos, com raio constante ou lista"""
    P = [tuple(p) for p in P]; r = r if isinstance(r, (list, tuple)) else [r] * len(P); d = np.array(P[-1]) - np.array(P[0]); side = (1, 0, 0) if abs(d[0]) < .8 * np.linalg.norm(d) else (0, 0, 1); return tubo([(*p, q, q) for p, q in zip(P, r)], n, c, layer, side, **k)
def argola(x, y, z, R_, r, c, rx=0, ry=0, rz=0, n=12, m=6, sx=1, layer=PLAIN):
    with at(x, y, z, ry, rx, rz):
        A = [(R_ * sx * math.cos(2 * PI * i / n), R_ * math.sin(2 * PI * i / n)) for i in range(n + 1)]
        for (a, b), (c_, d) in zip(A, A[1:]): beam((a, b, 0), (c_, d, 0), r * 2, c, layer, ink=False)
def disco(x, y, z, r, c, rx=0, ry=0, n=10, layer=PLAIN, t=.02): cyl(r, r, t, x, y, z, c, n, layer, rx=PI / 2 + rx, ry=ry, ink=False)

ARD, ARD2, ARDE, BORDA_, COURO, COURO2, VINHO, OSSO, LATAO, PRETO, FORRO = 0x34424f, 0x2b3742, 0x232c35, 0xc9c5ba, 0x5b3b29, 0x3f2a1f, 0x5e2a22, 0xcac6ba, 0xc29b52, 0x1d1f23, 0x6d6352

def maleta():
    """maleta do médico: base no chão, alça no topo"""
    box(.27, .21, .44, 0, .105, 0, COURO, GRAIN, grain=2); prism([(-.135, 0), (.135, 0), (.135, .06), (.1, .1), (-.1, .1), (-.135, .06)], .44, COURO, GRAIN, 0, .215, 0)
    box(.285, .018, .455, 0, .212, 0, COURO2, PLAIN, ink=False)
    for a in (-1, 1):
        for b in (-1, 1): box(.06, .06, .06, a * .115, .03, b * .2, COURO2, PLAIN, ink=False); box(.05, .05, .05, a * .1, .275, b * .2, COURO2, PLAIN, ink=False)
        box(.02, .11, .1, a * .14, .2, 0, 0xa8a08c, METAL); box(.022, .05, .045, a * .145, .195, 0, COURO2, PLAIN, ink=False)
    fio([(0, .31, -.09), (0, .37, -.075), (0, .39, 0), (0, .37, .075), (0, .31, .09)], .014, COURO2)

def medico():
    """corpo em 'n_corpo' e cabeça em 'n_cabeca'; devolve o ponto de giro da cabeça"""
    F_ = lambda a: math.cos(a - 1.5 * PI)                       # 1 na frente, -1 nas costas
    with into('n_corpo'):
        for s in (-1, 1): # botas de cano dobrado, bico comprido
            x = s * .115; tubo([(x, .5, -.01, .085, .09), (x, .36, -.012, .088, .093), (x, .3, -.01, .098, .103), (x, .27, -.01, .082, .088), (x, .14, -.005, .066, .075), (x, .08, .0, .07, .085)], 10, COURO2, GRAIN, ink=(2,))
            tubo([(x, .062, -.085, .055, .055), (x, .066, -.03, .068, .066), (x * 1.05, .06, .06, .066, .06), (x * 1.12, .045, .15, .058, .043), (x * 1.18, .035, .225, .03, .03)], 9, COURO2, GRAIN); box(.13, .02, .31, x * 1.07, .01, .06, PRETO, PLAIN, ink=False)
            box(.16, .032, .19, x, .125, .0, PRETO, PLAIN, ink=False); box(.04, .045, .02, x + s * .02, .125, .1, LATAO, PLAIN, ink=False)
        # sobretudo com pregas e barra gasta
        pr = lambda i, a: 1 + (.055 * (1 - i / 6)) * math.sin(a * 9 + i * .3) + .02 * math.sin(a * 4 + 1)
        saia = tubo([(0, .235, -.01, .285, .235), (0, .42, -.01, .268, .215), (0, .62, -.005, .245, .192), (0, .82, 0, .222, .168), (0, .97, 0, .2, .148), (0, 1.06, 0, .188, .138)], 28, ARD, CLOTH, mod=pr, caps=(1, 0), ink=(0,))
        for k in range(28): # barra desfiada
            a, b = saia[0][k], saia[0][(k + 1) % 28]; d = rnd(.015, .05); face([a, a - (0, d, 0), b - (0, d * rnd(.3, 1), 0), b], [(0, 0), (0, .1), (.1, .1), (.1, 0)], tint(ARD2), CLOTH); face([b, b - (0, d * .6, 0), a - (0, d, 0), a], [(0, 0), (0, .1), (.1, .1), (.1, 0)], tint(ARDE), CLOTH)
        frente = lambda y, x: (x, y, .172 + .075 * (1.03 - y) / .8 + .004)
        for x0, x1 in ((.035, .085), (-.075, -.12)): # duas fitas claras até a barra
            Y = [1.02, .82, .62, .42, .24]; Q = [(frente(y, x0 + (x1 - x0) * i / 4)) for i, y in enumerate(Y)]
            for (a, b, c), (d, e, f) in zip(Q, Q[1:]): w = .013; face([(a - w, b, c), (d - w, e, f), (d + w, e, f), (a + w, b, c)], [(0, 0), (0, .2), (.03, .2), (.03, 0)], hexc(BORDA_), CLOTH); line((a - w, b, c), (d - w, e, f)); line((a + w, b, c), (d + w, e, f))
        # tronco, cinto, bolsas
        tubo([(0, 1.0, 0, .195, .145), (0, 1.14, .0, .2, .148), (0, 1.3, .0, .228, .158), (0, 1.43, -.005, .225, .148), (0, 1.52, -.01, .15, .115)], 18, ARD2, CLOTH, ink=())
        tubo([(0, .995, 0, .207, .157), (0, 1.055, 0, .205, .156)], 18, COURO, GRAIN, ink=(0, 1)); box(.085, .075, .02, .02, 1.025, .162, 0xa8a08c, METAL); box(.045, .04, .024, .02, 1.025, .163, COURO2, PLAIN, ink=False)
        tubo([(-.12, .93, .165, .028, .024), (-.12, .9, .17, .04, .036), (-.12, .84, .178, .068, .058), (-.12, .775, .182, .062, .054), (-.12, .74, .182, .03, .03)], 9, 0x7a4a33, CLOTH); fio([(-.12, 1.0, .165), (-.12, .92, .168)], .01, COURO2)
        with at(.2, .9, .07, 1.1): box(.13, .17, .07, 0, -.02, 0, COURO, GRAIN, taper=.94); box(.135, .08, .078, 0, .045, .002, COURO2, GRAIN, ink=False); disco(0, .01, .043, .013, LATAO)
        with at(-.21, .92, .02, -1.2): box(.1, .13, .06, 0, -.01, 0, COURO2, GRAIN); disco(0, .02, .034, .011, LATAO)
        # manto assimétrico, com barra clara: curto no ombro direito, comprido no esquerdo
        desce = lambda a: 1.17 - .15 * math.cos(a - .15 * -PI) - .02 * math.sin(a * 5); N = 32; anel = []
        for t, ex, ez in ((0, .1, .098), (.16, .17, .14), (.34, .238, .172), (.6, .268, .196), (.82, .285, .215), (1, .3, .23)):
            r = []
            for k in range(N): a = 2 * PI * k / N; yb = desce(a); y = 1.555 + (yb - 1.555) * t; d = 1 + .05 * t * math.sin(a * 8 + t * 2) + .02 * math.sin(a * 13); r.append(np.array([math.cos(a) * ex * d, y - .02 * t * abs(math.cos(a)), -math.sin(a) * ez * d + .004]))
            anel.append(r)
        cor = tint(ARD, .02)
        for i, (B, A) in enumerate(zip(anel, anel[1:])):
            for k in range(N): q = (k + 1) % N; face([A[k], A[q], B[q], B[k]], [(k * .06, -i * .1), (k * .06 + .06, -i * .1), (k * .06 + .06, -i * .1 + .1), (k * .06, -i * .1 + .1)], cor * (1 + rnd(-.05, .05)), CLOTH); face([p * (.965, 1, .965) for p in (B[k], B[q], A[q], A[k])], [(0, 0), (.1, 0), (.1, .1), (0, .1)], hexc(ARDE), CLOTH) if i > 2 else None # avesso, um pouco para dentro
        for k in range(N): q = (k + 1) % N; a, b = anel[-1][k], anel[-1][q]; e = np.array([a[0], 0, a[2]]) * .02; g_ = np.array([b[0], 0, b[2]]) * .02; h = np.array([0, .034, 0]); face([a + e - h * .4, b + g_ - h * .4, b + g_ + h, a + e + h], [(0, 0), (.1, 0), (.1, .05), (0, .05)], hexc(BORDA_), CLOTH); line(a + e - h * .4, b + g_ - h * .4); line(a + e + h, b + g_ + h)
        # gola enrolada
        for y, r, t in ((1.5, .118, .042), (1.555, .108, .04), (1.6, .098, .034)): tubo([(math.cos(a) * r, y + .012 * math.sin(a * 2 + y * 9), -math.sin(a) * r * .95, t, t) for a in [2 * PI * i / 14 for i in range(15)]], 6, ARD2, CLOTH, side=(0, 1, 0), caps=(0, 0), j=.08)
        # ombreiras em lâminas e tira de couro com botão
        for s in (-1, 1):
            for i in range(3): # lâminas curvas, uma sobre a outra
                x, y, w = s * (.165 + i * .042), 1.505 - i * .05, .15 + i * .012; Q = [(-w, -.05), (-w * .6, .0), (0, .022), (w * .6, 0), (w, -.05)]
                with at(x, y, -.005, 0, 0, -s * (.42 + i * .3)):
                    for (a, b), (c, d) in zip(Q, Q[1:]): m = ((a + c) / 2, (b + d) / 2); box(.105, .016, math.hypot(c - a, d - b) + .004, 0, m[1], m[0], ARD if i % 2 else ARD2, CLOTH, rx=-math.atan2(d - b, c - a), ink=False)
                    for z in (0,): line((s * .052, .01, -w), (s * .052, .03, 0)); line((s * .052, .03, 0), (s * .052, .01, w))
            with at(s * .175, 1.545, .03, 0, 0, -s * .45): box(.15, .014, .055, 0, 0, 0, COURO, GRAIN); lathe([(.016, 0), (.012, .012), (0, .016)], 7, LATAO, PLAIN, s * .045, .006, 0, ink=False)
        # braço direito: manga vinho, braceletes de couro, luva preta longa, segurando a maleta
        d_ = [(-.255, 1.44, 0), (-.305, 1.27, .0), (-.325, 1.13, .02), (-.325, 1.05, .035)]; tubo([(*p, a, b) for p, a, b in zip(d_, (.075, .072, .078, .06), (.085, .08, .086, .066))], 11, VINHO, CLOTH, mod=lambda i, a: 1 + .04 * math.sin(a * 5 + i * 2))
        for y, x, r in ((1.4, -.268, .094), (1.335, -.287, .092), (1.275, -.303, .09)): tubo([(x - .008, y - .03, 0, r, r + .006), (x, y + .026, 0, r * .95, r)], 11, COURO, GRAIN, ink=(0,)); disco(x - .03, y, r * .93, .009, LATAO)
        tubo([(-.325, 1.1, .03, .07, .075), (-.327, 1.07, .035, .068, .072), (-.332, .95, .06, .05, .055), (-.335, .84, .085, .041, .045), (-.335, .8, .09, .044, .046)], 10, PRETO, CLOTH, ink=(0,)); tubo([(-.335, .81, .09, .03, .046), (-.335, .76, .092, .034, .056), (-.335, .715, .092, .03, .05), (-.335, .69, .09, .018, .04)], 9, PRETO, CLOTH)
        for i in range(4): fio([(-.352, .745, .055 + i * .024), (-.352, .71, .055 + i * .024), (-.33, .69, .055 + i * .024)], .012, PRETO, CLOTH)
        with at(-.335, .31, .092): maleta()
        # braço esquerdo: sai do manto, punho vinho, luva clara sobre a bengala
        tubo([(.25, 1.42, 0, .075, .08), (.32, 1.27, .03, .07, .075), (.35, 1.15, .09, .068, .07)], 10, VINHO, CLOTH); tubo([(.345, 1.17, .07, .068, .072), (.36, 1.14, .17, .07, .068), (.365, 1.125, .25, .078, .074), (.365, 1.12, .275, .06, .058)], 11, VINHO, CLOTH, mod=lambda i, a: 1 + .06 * math.sin(a * 4 + i * 2.2), ink=(2,))
        tubo([(.365, 1.12, .25, .045, .043), (.365, 1.112, .3, .037, .033), (.365, 1.105, .33, .046, .034), (.365, 1.085, .375, .05, .036), (.365, 1.06, .405, .04, .028)], 9, 0xd6d2c8, CLOTH)
        for i in range(4): x = .333 + i * .021; fio([(x, 1.085, .39), (x, 1.062, .42), (x, 1.03, .418), (x, 1.015, .4)], [.0125, .013, .011, .009], 0xd6d2c8, CLOTH)
        fio([(.335, 1.09, .34), (.318, 1.06, .36), (.322, 1.03, .375)], [.013, .013, .01], 0xd6d2c8, CLOTH)
        # bengala com cabo prateado em bico
        fio([(.372, 1.0, .392), (.385, .5, .45), (.396, .03, .505)], [.0145, .0135, .0115], PRETO, PLAIN, 7); fio([(.396, .03, .505), (.397, .0, .508)], .013, 0x9a9c9c, METAL, 7); fio([(.371, 1.045, .388), (.374, .93, .4)], [.017, .018], 0xb9bcbc, METAL, 8)
        tubo([(.371, 1.05, .345, .012, .014), (.371, 1.066, .37, .018, .017), (.371, 1.064, .41, .017, .016), (.371, 1.052, .455, .013, .012), (.371, 1.03, .49, .004, .005)], 8, 0xb9bcbc, METAL)
        # colar de sinos
        pts = [(-.2, 1.475, .12), (-.12, 1.4, .186), (-.045, 1.36, .206), (.03, 1.355, .208), (.105, 1.385, .196), (.19, 1.465, .13)]; fio([(p[0], p[1] + .02, p[2]) for p in pts], .006, COURO2, n=4)
        for x, y, z in pts[:5]: lathe([(.004, .03), (.014, .02), (.027, -.004), (.031, -.022), (.024, -.036), (0, -.042)][::-1], 8, LATAO, PLAIN, x, y - .012, z + .02, ink=False); box(.024, .004, .004, x, y - .04, z + .047, PRETO, PLAIN, ink=False)
        # mochila, saco de dormir, ervas e pano
        with at(0, 0, -.27):
            box(.38, .46, .2, 0, 1.2, -.02, COURO, GRAIN, taper=.93); box(.4, .17, .23, 0, 1.38, -.02, COURO2, GRAIN); box(.24, .18, .07, 0, 1.1, -.15, COURO2, GRAIN)
            for s in (-1, 1): box(.035, .5, .235, s * .11, 1.21, -.022, COURO2, PLAIN, ink=False); box(.1, .22, .15, s * .235, 1.12, 0, 0x6d5744, CLOTH, taper=.9); box(.045, .035, .02, s * .11, 1.2, -.145, LATAO, PLAIN, ink=False)
            lathe([(.098, -.33), (.104, -.3), (.104, .3), (.098, .33)], 13, 0x4a3a33, CLOTH, 0, 1.56, -.01, rz=PI / 2)
            for s in (-1, 1): argola(s * .333, 1.56, -.01, .062, .009, 0x7a685a, ry=PI / 2, n=9); argola(s * .333, 1.56, -.01, .03, .008, 0x7a685a, ry=PI / 2, n=7); lathe([(.11, -.018), (.11, .018)], 13, COURO2, PLAIN, s * .19, 1.56, -.01, rz=PI / 2, caps=False, ink=False)
            for i in range(16): a = i * 2.4; ramo = np.array([-.22 + .1 * math.cos(a), .92 - .02 * (i % 5), -.02 + .1 * math.sin(a)]); prism([(0, 0), (.028, .05), (0, .15), (-.028, .05)], .008, [0x5e7040, 0x74814e, 0x4b5c36][i % 3], x=ramo[0], y=ramo[1], z=ramo[2], ry=a, rx=2.1 + rnd(-.4, .4), ink=False)
            for i in range(5): a = i * 1.3; fio([(-.21, .98, -.02), (-.22 + .06 * math.cos(a), .84, -.02 + .06 * math.sin(a))], .006, 0x5a5236, n=4)
            for i in range(5): x = .13 + i * .035; box(.036, .42 + .05 * (i % 2), .012, x, .82, -.07 + .012 * (i % 2), FORRO, CLOTH, ink=False)
        for s in (-1, 1): fio([(s * .13, 1.5, -.17), (s * .15, 1.56, -.05), (s * .15, 1.52, .07)], .016, COURO2, GRAIN, 5)
    with into('n_cabeca'):
        tubo([(0, 1.55, -.01, .075, .08), (0, 1.62, 0, .088, .098), (0, 1.69, -.004, .102, .116), (0, 1.76, -.006, .104, .12), (0, 1.83, -.008, .09, .104), (0, 1.88, -.01, .055, .065)], 16, ARD2, CLOTH, ink=())
        # máscara: placa de osso sobre o rosto, bico curvo com ponta de couro
        V = [(0, 1.622, .05, .05, .05), (0, 1.65, .038, .07, .083), (0, 1.69, .03, .087, .098), (0, 1.735, .026, .094, .104), (0, 1.78, .02, .093, .104), (0, 1.825, .01, .08, .092)]; tubo(V, 16, OSSO, PLAIN, ink=(5,), sq=.92)
        tubo([(0, 1.7, .115, .052, .058), (0, 1.688, .16, .043, .047), (0, 1.667, .205, .034, .036), (0, 1.638, .25, .026, .027)], 12, OSSO, PLAIN, caps=(0, 0), ink=(0,)); tubo([(0, 1.641, .246, .0275, .0285), (0, 1.612, .28, .02, .021), (0, 1.572, .31, .011, .012), (0, 1.545, .322, .003, .003)], 10, 0x6b4a36, GRAIN, ink=(0,))
        tubo([(0, 1.646, .238, .0305, .0315), (0, 1.639, .25, .029, .03)], 12, 0xa8a08c, METAL, caps=(0, 0))
        for s in (-1, 1): # olhos: aro e lente escura
            e = xf(s * .047, 1.752, .121, -.06, s * .36); o = S['M']; S['M'] = o @ e; lathe([(.033, -.02), (.034, .008), (.027, .012), (.025, .002)], 12, 0x37332f, METAL, rx=PI / 2, caps=False, ink=False); lathe([(.026, 0), (.014, .007), (0, .009)], 10, 0x0f1316, PLAIN, 0, 0, .0, rx=PI / 2, caps=False, ink=False, j=0); box(.008, .012, .004, -.009, .01, .009, 0x9fb2b8, GLOW, ink=False, j=0, rz=.5); S['M'] = o
            fio([(s * .05, 1.688, .112), (s * .082, 1.69, .07), (s * .102, 1.7, .0), (s * .098, 1.705, -.06)], .011, COURO, GRAIN, 5); fio([(s * .045, 1.7, .125), (s * .03, 1.735, .142), (0, 1.752, .146)], .009, COURO, GRAIN, 5)
            for i, (x, y, z) in enumerate(((.063, 1.69, .106), (.083, 1.692, .08), (.098, 1.699, .04))): blob(.0065, .0065, .0065, s * x, y, z + .008, LATAO, ry=0)
        argola(0, 1.7, .118, .053, .008, COURO, n=12)
        for i in range(5): y = 1.768 + i * .012; box(.018, .004, .004, 0, y, .13 - i * .002, 0x3a3430, PLAIN, ink=False)
        box(.004, .06, .004, 0, 1.79, .128, 0x3a3430, PLAIN, ink=False, rx=-.1)
        for i in range(4): t = i / 3; box(.016, .004, .004, 0, 1.735 - t * .04, .166 + t * .055, 0x3a3430, PLAIN, ink=False)
        # chapéu de aba larga
        with at(0, 1.825, -.012, 0, -.05, .025):
            aba = lambda i, a: 1 + (.02 * math.sin(a * 3 + 1) if i in (2, 3) else 0); M_ = 24; R_ = [(.1, .012), (.2, .008), (.3, -.006), (.355, -.028)]; ring = lambda r, y, k: np.array([r * math.sin(2 * PI * k / M_), y + .014 * math.cos(4 * PI * k / M_) * (r / .355) ** 2, r * math.cos(2 * PI * k / M_)]); cor = tint(ARD2, .02)
            for (r0, y0), (r1, y1) in zip(R_, R_[1:]):
                for k in range(M_): a, b, c, d = ring(r0, y0, k), ring(r1, y1, k), ring(r1, y1, k + 1), ring(r0, y0, k + 1); g_ = cor * (1 + rnd(-.04, .04)); u = [(0, 0), (.12, 0), (.12, .1), (0, .1)]; h = np.array([0, .014, 0]); face([a + h, b + h, c + h, d + h], u, g_, CLOTH); face([d, c, b, a], u, g_ * .7, CLOTH)
            for k in range(M_): h = np.array([0, .014, 0]); a, b = ring(.355, -.028, k), ring(.355, -.028, k + 1); face([a, b, b + h, a + h], [(0, 0), (.1, 0), (.1, .02), (0, .02)], hexc(ARDE), CLOTH); line(a + h, b + h); line(a, b)
            tubo([(0, .01, 0, .125, .132), (0, .07, 0, .118, .125), (0, .135, 0, .112, .118), (0, .147, 0, .1, .106)], 18, ARD2, CLOTH, caps=(0, 1), ink=(2,)); tubo([(0, .014, 0, .13, .137), (0, .05, 0, .126, .133)], 18, ARDE, GRAIN, caps=(0, 0), ink=(1,)); box(.05, .038, .012, .0, .033, .136, 0x8d8f8c, METAL)
    return [float(v) for v in world((0, 1.6, -.01))]

PELO, CRINA, CASCO, ARREIO = 0x2a2b31, 0x17181d, 0x4a443d, 0x5e3826
def mecha(P, w, c=CRINA, side=(1, 0, 0)):
    """mecha de crina: tubo chato que afina"""
    n = len(P); tubo([(*p, w * (.55 + .45 * math.sin(PI * min(1, (i + .6) / n))) * (1 if i < n - 1 else .12), w * .38 * (1 if i < n - 1 else .2)) for i, p in enumerate(P)], 5, c, GRAIN, side, j=.12)
def cavalo():
    """cavalo de tração, 1,68 m na cernelha: 'c_corpo', 'c_pescoco', 'c_cauda'; devolve os pontos de giro"""
    with into('c_corpo'):
        T = [(0, 1.25, -1.2, .07, .1), (0, 1.27, -1.13, .2, .25), (0, 1.27, -1.0, .295, .345), (0, 1.265, -.8, .345, .385), (0, 1.24, -.55, .345, .375), (0, 1.2, -.25, .355, .37), (0, 1.18, .05, .36, .385), (0, 1.2, .32, .335, .42), (0, 1.22, .56, .31, .42), (0, 1.22, .75, .265, .36), (0, 1.2, .9, .185, .24), (0, 1.18, .96, .06, .09)]
        tubo(T, 18, PELO, PLAIN, mod=lambda i, a: 1 + (.05 if 1 < i < 5 and math.sin(a) < -.3 and abs(math.cos(a)) > .35 else 0) - (.025 if math.sin(a) < -.93 and i < 6 else 0))
        for s in (-1, 1):
            # dianteira: paleta, antebraço, joelho, canela, pelos longos, casco
            tubo([(s * .19, 1.42, .5, .1, .15), (s * .225, 1.2, .56, .13, .19), (s * .215, 1.0, .57, .115, .16), (s * .2, .84, .56, .088, .115), (s * .195, .7, .56, .068, .082), (s * .195, .6, .575, .076, .088), (s * .195, .52, .572, .068, .074), (s * .195, .42, .56, .05, .058), (s * .195, .27, .56, .049, .057), (s * .195, .2, .57, .066, .078)], 11, PELO, PLAIN)
            tubo([(s * .19, 1.36, -.78, .14, .25), (s * .225, 1.16, -.76, .155, .27), (s * .22, .98, -.79, .13, .21), (s * .205, .84, -.86, .096, .14), (s * .2, .73, -.94, .07, .1), (s * .2, .63, -1.0, .066, .094), (s * .2, .54, -1.0, .057, .074), (s * .2, .4, -.98, .049, .06), (s * .2, .27, -.95, .05, .06), (s * .2, .2, -.93, .068, .08)], 11, PELO, PLAIN)
            for x, z in ((s * .195, .58), (s * .2, -.91)):
                tubo([(x, .33, z - .03, .055, .064), (x, .22, z - .025, .088, .105), (x, .11, z - .005, .122, .145), (x, .045, z + .005, .128, .152)], 14, CRINA, GRAIN, mod=lambda i, a: 1 + .1 * (i / 3) * math.sin(a * 7), caps=(0, 0)); tubo([(x, .0, z + .035, .1, .125), (x, .09, z + .02, .084, .1)], 11, CASCO, PLAIN, ink=(0,))
        # arreios
        def cinta(z, w, c=ARREIO, f=1.03): # em volta do tronco, na posição z
            i = max(k for k in range(len(T) - 1) if T[k][2] <= z); t = (z - T[i][2]) / (T[i + 1][2] - T[i][2]); m = [T[i][k] + (T[i + 1][k] - T[i][k]) * t for k in range(5)]; tubo([(0, m[1], z - w / 2, m[3] * f + .008, m[4] * f + .008), (0, m[1], z + w / 2, m[3] * f + .008, m[4] * f + .008)], 18, c, GRAIN, caps=(0, 0), ink=(0, 1)); return m
        cinta(.16, .09); cinta(-.86, .05, f=1.05)
        with at(0, 1.565, .16): box(.26, .06, .24, 0, .02, 0, ARREIO, GRAIN, taper=.8); box(.34, .03, .3, 0, -.012, 0, 0x7a2b26, CLOTH); [argola(s * .08, .085, 0, .028, .006, LATAO, ry=PI / 2, n=8) for s in (-1, 1)]
        for s in (-1, 1):
            fio([(s * .37, 1.32, .16), (s * .372, 1.33, -.3), (s * .37, 1.31, -.86), (s * .27, 1.24, -1.13), (0, 1.22, -1.225)], .024, ARREIO, GRAIN, 5); fio([(s * .05, 1.6, .06), (s * .05, 1.62, -.4), (s * .05, 1.66, -.86)], .015, ARREIO, GRAIN, 4)
            argola(s * .395, 1.12, .16, .05, .011, IRON, ry=PI / 2, n=9)
        # coalheira acolchoada
        tubo([(math.cos(a) * .27, 1.33 + math.sin(a) * .4, .68 - .2 * math.sin(a), .062, .062) for a in [2 * PI * i / 18 for i in range(19)]], 8, 0x4a2d20, GRAIN, side=(0, 0, 1), caps=(0, 0)); tubo([(math.cos(a) * .305, 1.33 + math.sin(a) * .44, .7 - .2 * math.sin(a), .02, .02) for a in [2 * PI * i / 18 for i in range(19)]], 5, LATAO, METAL, side=(0, 0, 1), caps=(0, 0))
        for s in (-1, 1): fio([(s * .33, 1.2, .72), (s * .42, 1.14, .4), (s * .47, 1.06, .1)], .022, ARREIO, GRAIN, 5)
        disco(0, .9, .93, .05, LATAO, rx=.1)
    with into('c_pescoco'):
        N_ = [(0, 1.2, .46, .2, .34), (0, 1.4, .64, .19, .32), (0, 1.6, .8, .155, .275), (0, 1.79, .92, .13, .235), (0, 1.96, 1.01, .113, .2), (0, 2.08, 1.1, .1, .165), (0, 2.13, 1.18, .08, .12)]; tubo(N_, 14, PELO, PLAIN)
        H = [(0, 2.14, 1.08, .06, .075), (0, 2.1, 1.16, .1, .15), (0, 2.03, 1.25, .115, .175), (0, 1.94, 1.34, .105, .152), (0, 1.84, 1.43, .084, .118), (0, 1.74, 1.51, .069, .096), (0, 1.65, 1.58, .071, .09), (0, 1.585, 1.63, .064, .076), (0, 1.555, 1.655, .035, .045)]; tubo(H, 14, PELO, PLAIN, sq=.88)
        for s in (-1, 1):
            tubo([(s * .062, 2.17, 1.12, .034, .024), (s * .072, 2.24, 1.125, .038, .024), (s * .072, 2.31, 1.14, .024, .016), (s * .066, 2.37, 1.16, .004, .004)], 7, PELO, PLAIN); tubo([(s * .066, 2.19, 1.142, .02, .008), (s * .072, 2.25, 1.147, .022, .008), (s * .07, 2.31, 1.153, .01, .005)], 5, 0x17171b, PLAIN)
            blob(.02, .028, .03, s * .103, 2.045, 1.325, 0x120d0a, PLAIN, 1, ry=0, j=0); blob(.005, .006, .006, s * .121, 2.056, 1.338, 0xcfd8da, GLOW, 0, ry=0, j=0); fio([(s * .1, 2.075, 1.29), (s * .112, 2.08, 1.325), (s * .1, 2.065, 1.365)], .011, PELO, n=5)
            blob(.012, .02, .017, s * .056, 1.63, 1.655, 0x0e0e11, PLAIN, 0, ry=0); fio([(s * .06, 1.6, 1.59), (s * .035, 1.565, 1.645)], .005, 0x0e0e11, n=4)
            # cabeçada, antolhos e rédeas
            fio([(s * .06, 2.16, 1.14), (s * .118, 2.05, 1.2), (s * .118, 1.93, 1.29), (s * .09, 1.75, 1.45), (s * .082, 1.66, 1.53)], .012, ARREIO, GRAIN, 4); argola(s * .085, 1.65, 1.53, .028, .007, LATAO, ry=PI / 2 + s * .2, n=9); box(.012, .11, .1, s * .135, 2.05, 1.27, ARREIO, GRAIN, ry=-s * .25)
            disco(s * .125, 2.07, 1.205, .02, LATAO, ry=PI / 2)
        for i, f in ((5, 1.07), (3, 1.05)): x, y, z, a, b = H[i]; t = np.array(H[i + 1][:3]) - np.array(H[i][:3]); t = t / np.linalg.norm(t) * .015; tubo([(x, y - t[1], z - t[2], a * f, b * f), (x, y + t[1], z + t[2], a * f, b * f)], 14, ARREIO, GRAIN, caps=(0, 0), sq=.88)
        fio([(-.1, 2.13, 1.21), (0, 2.16, 1.25), (.1, 2.13, 1.21)], .012, ARREIO, GRAIN, 4); disco(0, 2.135, 1.29, .022, LATAO, rx=-.6)
        # crina comprida, caindo para os dois lados, e topete
        for i in range(26):
            t = i / 25; k = t * 5; a = int(min(4, k)); f = k - a; A, B = np.array(N_[a + 1 if a < 5 else 5]), np.array(N_[min(a + 2, 6)]); q = np.array(N_[1]) * (1 - t) + np.array(N_[6]) * t if False else (A * (1 - f) + B * f if a < 5 else B)
            y, z, b = q[1], q[2], q[4]; topo = np.array([0, y + b * .72, z - b * .72]); s = 1 if i % 4 else -1; L = rnd(.36, .56) * (1.05 - .35 * t)
            mecha([topo + (0, 0, .02), topo + (s * .07, .02, -.005), topo + (s * (q[3] + .045), -.1, -.01 + rnd(-.02, .02)), topo + (s * (q[3] + .07), -.1 - L * .5, .03 + rnd(-.04, .04)), topo + (s * (q[3] + .05), -.1 - L, .0 + rnd(-.06, .06))], rnd(.042, .06), side=(0, 0, 1))
        for x in (-.035, 0, .035): mecha([(x * .5, 2.19, 1.1), (x, 2.2, 1.2), (x * 1.5, 2.12, 1.31), (x * 1.7, 2.0 + abs(x), 1.4)], .032)
    with into('c_cauda'):
        for i in range(13):
            a = i * 2.4; r = .05 * math.sqrt((i + 1) / 13); x, z = math.cos(a) * r, math.sin(a) * r * .7; L = rnd(.85, 1.08); mecha([(x * .5, 1.45, -1.14), (x, 1.46, -1.25 + z), (x * 1.7, 1.28, -1.33 + z), (x * 2.2, 1.0, -1.34 + z * 1.5), (x * 2.3 + rnd(-.03, .03), .72, -1.31 + z * 1.6), (x * 1.6 + rnd(-.03, .03), 1.45 - L, -1.27 + z)], rnd(.05, .07))
    return [[float(v) for v in world(p)] for p in ((0, 1.42, .6), (0, 1.46, -1.17))]
