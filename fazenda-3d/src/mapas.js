// Um registro por mapa: textos, cores do céu e da luz, câmera aérea.
export const MAPAS = {
  fazenda: {
    nome: 'Fazenda na névoa', botao: 'Entrar na fazenda', resumo: 'Casa, celeiro com oficina e ferraria, à noite.',
    texto: 'Explore a casa, a oficina do celeiro e a ferraria: abra portas, sopre o fole, toque piano. Em Configurações você pode voar pelo mapa. Melhor com fones.', telhado: ['Tirar telhados', 'Pôr telhados'],
    nevoa: 0x22333f, tinta: 0x06090c, luzes: [[1.25, 1.62, 2.0], [3.1, 2.25, 1.35], [5.2, 2.3, .85]], dens: .023, densAerea: .0075, expoAerea: 1.7, mao: .2,
    ceu: { baixo: 0x22333f, alto: 0x0a121b, clarao: 0x5d8ba6, dir: [-.62, .3, -.72], forca: .85, astro: 0xb4d3df, raio: 6 },
    aerea: { dist: 56, alvo: [0, 1, 0], lim: 22 }, intro: { dist: 58, e: .56, a: .16, alvo: [1, -3, -1] }, bruma: { cor: 0x7d9caf, op: .12 }, folha: 0x7d7a4a
  },
  mina: {
    nome: 'Mineradora tomada', botao: 'Entrar na mineradora', resumo: 'Cava a céu aberto, zumbis e uma mina escavada na parede.',
    texto: 'Desça a estrada da cava ou pule os degraus. A entrada da mina fica no fundo, na parede em frente. Em Configurações você pode voar pelo mapa, e em NPC tirar os zumbis. Melhor com fones.', telhado: ['Abrir a mina', 'Cobrir a mina'],
    nevoa: 0xb98a63, tinta: 0x1a100a, luzes: [[1.55, 1.17, .82], [3.6, 2.7, 1.55], [5.6, 2.7, 1.0]], dens: .0085, densAerea: .0042, expoAerea: 1.12, mao: .12, maoDentro: 1.5, densDentro: .042, nevoaDentro: 0x100c0a,
    ceu: { baixo: 0xc4946a, alto: 0x4d6474, clarao: 0xffd08a, dir: [.66, .42, .55], forca: .8, astro: 0xfff0c8, raio: 9 },
    aerea: { dist: 92, alvo: [0, 3, -13], lim: 45 }, intro: { dist: 92, e: .5, a: .32, alvo: [2, 0, -4] }, bruma: { cor: 0xd9a673, op: .13 }, folha: 0x9a7450
  }
};
