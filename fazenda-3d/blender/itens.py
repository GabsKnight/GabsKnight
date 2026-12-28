"""Mercadorias da carruagem-loja: mundo pós-apocalíptico. Origem na base de cada item, frente para +z."""
from figuras import *
OLIVA, OLIVA2, GUN, MAD, BRANCO, CRUZ, AGUA, LATA = 0x5d6440, 0x474d33, 0x2f3438, 0x7a4e30, 0xdcd8cc, 0xb03028, 0x7fb0c0, 0xa3a8a6
def cruz(x, y, z, t, c=CRUZ, d=.006): box(t, t * .32, d, x, y, z, c, PLAIN, ink=False, j=0); box(t * .32, t, d, x, y, z, c, PLAIN, ink=False, j=0)
def kit_medico(w=.34, c=BRANCO, cz=CRUZ):
    h = w * .68; box(w, h, w * .38, 0, h / 2, 0, c, PLAIN); box(w * 1.01, .008, w * .385, 0, h * .62, 0, 0x8d8a80, PLAIN, ink=False); cruz(0, h * .45, w * .195, h * .5, cz)
    for s in (-1, 1): box(w * .1, h * .12, .012, s * w * .33, h * .62, w * .2, LATA, METAL, ink=False)
    fio([(-w * .2, h, 0), (-w * .16, h + .03, 0), (w * .16, h + .03, 0), (w * .2, h, 0)], .008, IRON, n=4)
def lata(x, y, z, c=CRUZ, r=.037, h=.105, tampa=True): lathe([(r, 0), (r, h)], 9, LATA, METAL, x, y, z); lathe([(r * 1.02, h * .16), (r * 1.02, h * .84)], 9, c, PLAIN, x, y, z, caps=False, ink=False)
def latas(n, x, y, z, passo=.085, pilha=1):
    for k in range(pilha):
        for i in range(n - k): lata(x + (i + k * .5) * passo, y + k * .107, z + rnd(-.008, .008), [0xb03028, 0xc48a30, 0x4e7a4a, 0x3f6a86, 0xd4c8a0][R.randrange(5)])
def garrafa(x, y, z, c=AGUA, h=.24, r=.036, tampa=0x3f6a86): lathe([(r, 0), (r, h * .68), (r * .38, h * .88), (r * .38, h * .94)], 8, c, PLAIN, x, y, z, ink=False); cyl(r * .45, r * .45, h * .07, x, y + h * .97, z, tampa, 6, ink=False)
def frasco(x, y, z, c, r=.045, h=.13): lathe([(r * .9, 0), (r, h * .15), (r * .8, h * .5), (r * .3, h * .7), (r * .3, h * .9), (r * .4, h * .92)], 8, c, PLAIN, x, y, z, ink=False); cyl(r * .27, r * .3, h * .16, x, y + h * .98, z, 0x8a6a48, 5, ink=False)
def racao(x, y, z, ry=0, em_pe=True):
    with at(x, y, z, ry, 0 if em_pe else -PI / 2): box(.15, .21, .035, 0, .105, 0, 0x8a7b52, CLOTH, taper=.9); box(.11, .05, .038, 0, .12, .001, OLIVA2, PLAIN, ink=False); box(.08, .012, .039, 0, .07, .001, 0x3a3428, PLAIN, ink=False)
def remedio(x, y, z, c=0xd07a2e): cyl(.022, .022, .06, x, y + .03, z, c, 7, ink=False); cyl(.024, .024, .016, x, y + .067, z, BRANCO, 7, ink=False); box(.03, .026, .004, x, y + .03, z + .021, BRANCO, PLAIN, ink=False)
def atadura(x, y, z): cyl(.034, .034, .055, x, y + .028, z, 0xe2dccb, 9, CLOTH); cyl(.012, .012, .057, x, y + .028, z, 0x9a927e, 6, ink=False)
def seringa(x, y, z, ry=0):
    with at(x, y + .012, z, ry): cyl(.011, .011, .09, 0, 0, 0, 0xc9e0e0, 6, rz=PI / 2, ink=False); cyl(.0115, .0115, .05, -.015, 0, 0, 0x6db36a, 6, rz=PI / 2, ink=False); cyl(.003, .003, .05, -.07, 0, 0, LATA, 4, rz=PI / 2, ink=False); cyl(.014, .014, .006, .06, 0, 0, BRANCO, 6, rz=PI / 2, ink=False)
def caixa_municao(x, y, z, ry=0, aberta=True):
    with at(x, y, z, ry):
        box(.27, .15, .14, 0, .075, 0, OLIVA, METAL); box(.12, .04, .004, 0, .09, .072, 0xd2b23c, PLAIN, ink=False)
        if aberta:
            box(.27, .012, .14, 0, .2, -.115, OLIVA2, METAL, rx=-1.3)
            for i in range(9):
                for k in range(3): lathe([(.009, 0), (.009, .025), (0, .042)], 5, LATAO, PLAIN, -.115 + i * .029, .145, -.045 + k * .042, ink=False)
        else: box(.28, .02, .15, 0, .155, 0, OLIVA2, METAL)
def fuzil(mira=False):
    """deitado no eixo x, cano para -x, de lado para +z; origem no meio"""
    prism([(.5, -.11), (.5, .02), (.36, .035), (.17, .03), (.17, -.035), (.33, -.045)], .04, MAD, GRAIN); box(.34, .075, .046, .02, .015, 0, GUN, METAL); prism([(.14, -.02), (.19, -.02), (.21, -.14), (.165, -.14)], .036, MAD, GRAIN)
    prism([(-.02, -.02), (.055, -.02), (.02, -.2), (-.045, -.185)], .03, GUN, METAL); box(.24, .055, .044, -.27, .012, 0, MAD, GRAIN); fio([(-.15, .025, 0), (-.68, .025, 0)], .011, GUN, METAL, 6); box(.02, .05, .012, -.64, .05, 0, GUN, PLAIN, ink=False); argola(.11, -.04, 0, .025, .004, GUN, n=7)
    if mira: cyl(.022, .022, .2, .02, .095, 0, GUN, 8, METAL, rz=PI / 2); [box(.02, .04, .02, .02 + s * .06, .065, 0, GUN, PLAIN, ink=False) for s in (-1, 1)]; cyl(.028, .024, .04, -.09, .095, 0, GUN, 8, METAL, rz=PI / 2, ink=False)
def espingarda():
    prism([(.48, -.1), (.48, .015), (.2, .035), (.12, .03), (.12, -.02), (.24, -.03)], .042, MAD, GRAIN); box(.2, .07, .045, .05, .01, 0, 0x6a6d6c, METAL)
    for s in (-1, 1): fio([(-.04, .025, s * .013), (-.52, .025, s * .013)], .0125, GUN, METAL, 6)
    box(.2, .045, .05, -.16, .0, 0, MAD, GRAIN); argola(.1, -.035, 0, .022, .004, GUN, n=7)
def pistola(x, y, z, ry=0, em_pe=False):
    with at(x, y, z, ry, 0 if em_pe else -PI / 2): box(.17, .035, .026, 0, .02, .013, GUN, METAL); prism([(.03, .005), (.085, .005), (.105, -.09), (.055, -.09)], .026, 0x3f2f26, GRAIN, 0, 0, .013); argola(.02, -.012, .013, .016, .003, GUN, n=6)
def facao(L=.5, cabo=MAD): prism([(0, -.018), (0, .018), (-L * .8, .03), (-L, .0), (-L * .85, -.028)], .006, LATA, METAL); box(.13, .032, .022, .065, 0, 0, cabo, GRAIN)
def machado(L=.62): fio([(L, -.02, 0), (L * .5, .0, 0), (0, 0, 0)], [.017, .014, .015], MAD, GRAIN, 6); prism([(-.03, -.035), (-.03, .045), (.05, .04), (.05, -.03)], .034, 0xa13a2c, METAL); prism([(-.03, .04), (.05, .035), (.075, .135), (-.06, .15)], .02, LATA, METAL)
def taco():
    lathe([(.014, 0), (.016, .3), (.036, .6), (.038, .78), (.02, .82)], 8, 0x9a7048, GRAIN)
    for i in range(10): a = i * 2.4; y = .55 + i * .024; r = .037; beam((r * math.cos(a), y, r * math.sin(a)), (r * 1.9 * math.cos(a), y + .01, r * 1.9 * math.sin(a)), .006, LATA, PLAIN, ink=False)
def besta():
    box(.62, .05, .045, .08, 0, 0, MAD, GRAIN); prism([(.3, -.02), (.4, .02), (.4, -.1), (.36, -.12)], .04, MAD, GRAIN); fio([(-.12, .02, -.32), (-.2, .025, -.16), (-.23, .03, 0), (-.2, .025, .16), (-.12, .02, .32)], [.008, .013, .016, .013, .008], GUN, METAL); fio([(-.12, .02, -.32), (.1, .035, 0), (-.12, .02, .32)], .003, BRANCO, n=3); fio([(-.28, .04, 0), (.1, .04, 0)], .006, 0xc0a878, n=4)
def mascara_gas(x, y, z, ry=0):
    with at(x, y, z, ry):
        blob(.085, .11, .08, 0, .12, 0, 0x32383a, CLOTH, 1, ry=0)
        for s in (-1, 1): cyl(.034, .034, .02, s * .04, .15, .068, 0x22282a, 9, rx=PI / 2, ry=s * .35, ink=False); cyl(.027, .027, .024, s * .04, .15, .07, 0xa8c0b8, 9, rx=PI / 2, ry=s * .35, ink=False); cyl(.032, .036, .05, s * .06, .055, .075, OLIVA, 9, METAL, rx=PI / 2 - .3, ry=s * .5)
def radio(x, y, z, ry=0):
    with at(x, y, z, ry):
        box(.26, .17, .09, 0, .085, 0, 0x7a3a2c, PLAIN); cyl(.055, .055, .01, -.06, .08, .047, 0x2a2522, 10, rx=PI / 2, ink=False); box(.09, .04, .008, .065, .115, .046, 0xe6c877, GLOW, ink=False, j=0); [cyl(.012, .012, .02, .04 + k * .045, .05, .048, LATAO, 6, rx=PI / 2, ink=False) for k in range(2)]; fio([(.1, .17, -.02), (.2, .44, -.04)], .004, LATA, n=4)
def lanterna_mao(x, y, z, ry=0):
    with at(x, y + .024, z, ry): cyl(.02, .02, .14, 0, 0, 0, 0x2f3438, 7, METAL, rz=PI / 2); cyl(.032, .022, .05, -.09, 0, 0, 0xc48a30, 8, METAL, rz=PI / 2); cyl(.028, .028, .004, -.117, 0, 0, 0xf0ead0, 8, rz=PI / 2, ink=False)
def galao(x, y, z, c=CRUZ, ry=0, s=1):
    with at(x, y, z, ry): box(.3 * s, .38 * s, .15 * s, 0, .19 * s, 0, c, METAL); beam((-.12 * s, .06 * s, .078 * s), (.12 * s, .32 * s, .078 * s), .018 * s, IRON, PLAIN, ink=False); beam((.12 * s, .06 * s, .078 * s), (-.12 * s, .32 * s, .078 * s), .018 * s, IRON, PLAIN, ink=False); box(.16 * s, .03 * s, .03 * s, .04 * s, .42 * s, 0, c, METAL); cyl(.025 * s, .025 * s, .05 * s, -.11 * s, .4 * s, 0, IRON, 6, rz=.4)
def corda(x, y, z, r=.1, c=0xb09468, rx=PI / 2):
    for i in range(3): argola(x, y + i * .024, z, r - .006 * (i % 2), .013, c, rx=rx, n=11)
def mochila(x, y, z, c=OLIVA, ry=0, s=1):
    with at(x, y, z, ry): box(.34 * s, .42 * s, .18 * s, 0, .21 * s, 0, c, CLOTH, taper=.88); box(.32 * s, .12 * s, .21 * s, 0, .4 * s, .01, OLIVA2, CLOTH, taper=.9); box(.22 * s, .17 * s, .06 * s, 0, .14 * s, .11 * s, c, CLOTH, taper=.92); [box(.03 * s, .32 * s, .02 * s, k * .09 * s, .26 * s, .112 * s, COURO, PLAIN, ink=False) for k in (-1, 1)]; cyl(.06 * s, .06 * s, .4 * s, 0, .5 * s, 0, 0x7a6a4a, 9, CLOTH, rz=PI / 2)
def capacete(x, y, z, c=OLIVA): lathe([(.13, 0), (.128, .05), (.1, .11), (.04, .14)], 10, c, METAL, x, y, z, sz=1.15)
def pao(x, y, z, ry=0):
    with at(x, y, z, ry): tubo([(-.13, .035, 0, .02, .02), (-.09, .045, 0, .045, .05), (0, .05, 0, .05, .055), (.09, .045, 0, .045, .05), (.13, .035, 0, .02, .02)], 8, 0xb5793f, CLOTH, side=(0, 1, 0)); [box(.012, .008, .07, -.06 + i * .06, .1, 0, 0xe0b57a, PLAIN, ry=.5, ink=False) for i in range(3)]
def maca(x, y, z, c=0xa8342a): blob(.036, .034, .036, x, y + .034, z, c, PLAIN, 1); box(.005, .025, .005, x, y + .075, z, DARK, PLAIN, ink=False)
def etiqueta(x, y, z, ry=0, rx=-.25): box(.07, .045, .004, x, y + .024, z, 0xe6d9b4, PLAIN, rx=rx, ry=ry, ink=True); box(.04, .006, .005, x, y + .03, z + .001, 0x3a2c22, PLAIN, rx=rx, ry=ry, ink=False)
def ervas(x, y, z, c=0x5e7040, L=.3):
    fio([(x, y, z), (x, y - .08, z)], .005, 0xb09468, n=4)
    for i in range(9): a = i * 2.4; prism([(0, 0), (.025, L * .4), (0, L), (-.025, L * .4)], .006, tint(c, .2), x=x + .02 * math.cos(a), y=y - .06, z=z + .02 * math.sin(a), ry=a, rx=PI - rnd(.08, .35), ink=False)
def alhos(x, y, z):
    fio([(x, y, z), (x, y - .4, z)], .008, 0xb09468, n=4)
    for i in range(8): a = i * 2.2; blob(.028, .03, .028, x + .03 * math.cos(a), y - .1 - i * .04, z + .03 * math.sin(a), 0xe2d6c0, PLAIN)
def livro(x, y, z, c, ry=0, t=.035): box(.13, t, .18, x, y + t / 2, z, c, CLOTH, ry=ry); box(.122, t * .7, .175, x + .006 * math.cos(ry), y + t / 2, z, 0xd9ccb0, PLAIN, ry=ry, ink=False)
def ratoeira(x, y, z): # armadilha de urso
    with at(x, y, z): argola(0, .012, 0, .13, .008, IRON, rx=PI / 2, n=12); [box(.018, .05, .012, .13 * math.cos(i * PI / 6), .035, .13 * math.sin(i * PI / 6), LATA, METAL, ry=-i * PI / 6, taper=.1, ink=False) for i in range(12)]; cyl(.045, .045, .012, 0, .015, 0, IRON, 8, METAL)
