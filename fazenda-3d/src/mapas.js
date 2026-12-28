// Um registro por mapa: textos, horários, câmera aérea. Em 'horas': cores do céu e da névoa; luzes = [sol ou lua, lampiões, fogo];
// fundo = claridade mínima; vidro = cor do céu nas janelas; tom = cor de folhas e fumaça; dens = [sem névoa, com névoa].
export const MAPAS = {
  fazenda: {
    nome: 'Fazenda na névoa', botao: 'Entrar na fazenda', resumo: 'Casa, celeiro com oficina e ferraria.',
    texto: 'Explore a casa, a oficina do celeiro e a ferraria: abra portas, sopre o fole, toque piano. Em Configurações você pode voar pelo mapa. Melhor com fones.', telhado: ['Tirar telhados', 'Pôr telhados'],
    tinta: 0x06090c, dens: [.009, .027], densAerea: [.0045, .0075], expoAerea: 1.7, mao: .2, raioAstro: 6, hora: 'noite', comNevoa: true,
    horas: {
      dia: { nevoa: 0xa9c2c6, baixo: 0xb6d0d4, alto: 0x4c8bb4, clarao: 0xfff0c4, forca: .6, astro: 0xfff6d8, dir: [-.62, .85, -.72], longe: 0x5f7d4a, luzes: [[3.3, 3.05, 2.5], [1.9, 1.5, 1.05], [4.6, 2.2, .85]], fundo: [.52, .56, .58], vidro: 0xa4c6d0, halo: .3 },
      tarde: { nevoa: 0xb98768, baixo: 0xd8986c, alto: 0x565d7c, clarao: 0xffc46a, forca: .95, astro: 0xffdc9c, dir: [-.62, .17, -.72], longe: 0x4e4c34, luzes: [[3.0, 1.85, 1.1], [2.7, 1.95, 1.15], [5, 2.3, .85]], fundo: [.24, .18, .18], vidro: 0xc8906c, halo: .7, tom: 0xffd9b8 },
      noite: { nevoa: 0x22333f, baixo: 0x22333f, alto: 0x0a121b, clarao: 0x5d8ba6, forca: .85, astro: 0xb4d3df, dir: [-.62, .3, -.72], longe: 0x26362c, luzes: [[1.25, 1.62, 2.0], [3.1, 2.25, 1.35], [5.2, 2.3, .85]], fundo: [0, 0, 0], estrelas: .7 }
    },
    aerea: { dist: 56, alvo: [0, 1, 0], lim: 22 }, intro: { dist: 58, e: .56, a: .16, alvo: [1, -3, -1] }, bruma: { op: .12 }, folha: 0x7d7a4a
  },
  mina: {
    nome: 'Mineradora tomada', botao: 'Entrar na mineradora', resumo: 'Cava a céu aberto, zumbis e uma mina escavada na parede.',
    texto: 'Desça a estrada da cava ou pule os degraus. A entrada da mina fica no fundo, na parede em frente. Em Configurações você pode voar pelo mapa, e em NPC tirar os zumbis. Melhor com fones.', telhado: ['Abrir a mina', 'Cobrir a mina'],
    tinta: 0x1a100a, dens: [.0085, .026], densAerea: [.0042, .0085], expoAerea: 1.12, mao: .12, raioAstro: 9, hora: 'tarde', comNevoa: false, maoDentro: 1.5, lampDentro: [3.6, 2.7, 1.55], densDentro: .042, nevoaDentro: 0x100c0a,
    horas: {
      dia: { nevoa: 0xc6b8a0, baixo: 0xcdc6b4, alto: 0x4f8cb6, clarao: 0xfff3cf, forca: .55, astro: 0xfff8e0, dir: [.66, .95, .55], luzes: [[1.85, 1.7, 1.45], [3.2, 2.5, 1.5], [5.6, 2.7, 1.0]], fundo: [.07, .08, .1], halo: .5 },
      tarde: { nevoa: 0xb98a63, baixo: 0xc4946a, alto: 0x4d6474, clarao: 0xffd08a, forca: .8, astro: 0xfff0c8, dir: [.66, .42, .55], luzes: [[1.55, 1.17, .82], [3.6, 2.7, 1.55], [5.6, 2.7, 1.0]], fundo: [0, 0, 0] },
      noite: { nevoa: 0x223040, baixo: 0x283848, alto: 0x080d17, clarao: 0x59748f, forca: .6, astro: 0xc4dbe4, dir: [.66, .42, .55], luzes: [[.5, .68, .98], [10, 7.6, 4.4], [6, 2.9, 1.05]], fundo: [.03, .045, .07], estrelas: .8, tom: 0x55657c }
    },
    aerea: { dist: 92, alvo: [0, 3, -13], lim: 45 }, intro: { dist: 92, e: .5, a: .32, alvo: [2, 0, -4] }, bruma: { op: .13 }, folha: 0x9a7450
  },
  mata: {
    nome: 'O mercador da estrada', botao: 'Pegar a estrada', resumo: 'Uma carruagem-loja parada no meio da mata, com um médico da peste no balcão.',
    texto: 'Siga a estrada até a carruagem. Fale com o mercador no balcão, entre pela porta para ver a loja por dentro e faça carinho no cavalo. Melhor com fones.', telhado: ['Tirar o teto', 'Pôr o teto'],
    tinta: 0x0f120c, dens: [.014, .04], densAerea: [.0055, .012], expoAerea: 1.2, mao: .16, raioAstro: 8, hora: 'dia', comNevoa: false,
    horas: {
      dia: { nevoa: 0x92aa9c, baixo: 0xa6bda8, alto: 0x5795b0, clarao: 0xffe2a4, forca: .8, astro: 0xfff2cc, dir: [-.5, .5, .62], longe: 0x4a6340, luzes: [[2.05, 1.95, 1.5], [3.7, 2.6, 1.4], [5.4, 2.5, .95]], fundo: [.05, .06, .05] },
      tarde: { nevoa: 0xa37a58, baixo: 0xc88d60, alto: 0x585d76, clarao: 0xffb95c, forca: .95, astro: 0xffd590, dir: [-.5, .2, .62], longe: 0x4a4028, luzes: [[1.95, 1.2, .7], [3.9, 2.7, 1.4], [5.6, 2.6, .95]], fundo: [.04, .03, .045], vidro: 0x8a6a50, tom: 0xffcfa4 },
      noite: { nevoa: 0x15222a, baixo: 0x1b2b34, alto: 0x070d16, clarao: 0x557a90, forca: .7, astro: 0xc0dae2, dir: [-.5, .5, .62], longe: 0x121c1a, luzes: [[.42, .6, .84], [4.4, 3.05, 1.6], [6, 2.8, 1.0]], fundo: [.015, .025, .04], vidro: 0x1a2c35, estrelas: .8, tom: 0x55687a }
    },
    aerea: { dist: 30, alvo: [-1.5, 1, 1], lim: 30 }, fumo: 0x59605a, intro: { dist: 12.5, e: .1, a: -1.12, alvo: [-1.9, 1.2, .3] }, bruma: { op: .1 }, folha: 0x8f8a3e
  },
  aldeia: {
    nome: 'Aldeia da deusa', botao: 'Chegar ao portão', resumo: 'Vila nórdica cercada de paliçada, com capela, alquimista e uma Gaia de galhos na praça.',
    texto: 'Abra o portão e entre na vila. Todas as casas, a capela e o laboratório do alquimista têm interior, e há escadas para o alto da muralha. Melhor com fones.', telhado: ['Tirar telhados', 'Pôr telhados'],
    tinta: 0x0c0c0d, dens: [.0085, .021], densAerea: [.0042, .0078], expoAerea: 1.35, mao: .2, raioAstro: 7, hora: 'noite', comNevoa: true, comChuva: true, abertos: [], fumo: 0x5a656c,
    horas: {
      dia: { nevoa: 0x9fb0b2, baixo: 0xb2c2c4, alto: 0x5c8dac, clarao: 0xfff0c8, forca: .6, astro: 0xfff6dc, dir: [-.62, .95, .5], longe: 0x42563f, luzes: [[2.0, 1.92, 1.68], [3.0, 2.2, 1.25], [5.0, 2.4, .9]], fundo: [.06, .07, .08], vidro: 0x93b2bd, halo: .4 },
      tarde: { nevoa: 0xa07a62, baixo: 0xc98f68, alto: 0x4c5673, clarao: 0xffb860, forca: .95, astro: 0xffd494, dir: [-.62, .2, .5], longe: 0x463c2c, luzes: [[1.85, 1.17, .74], [3.5, 2.45, 1.35], [5.5, 2.5, .9]], fundo: [.04, .035, .05], vidro: 0x8a6a50, halo: .7, tom: 0xffd2aa },
      noite: { nevoa: 0x1f2b36, baixo: 0x263541, alto: 0x0a111b, clarao: 0x6d8ba3, forca: .55, astro: 0xc4d8e2, dir: [-.62, .5, .5], longe: 0x16201f, luzes: [[.6, .78, 1.02], [3.9, 2.75, 1.5], [5.8, 2.6, .92]], fundo: [.015, .022, .034], estrelas: .8, tom: 0x55677a }
    },
    aerea: { dist: 62, alvo: [0, 0, 0], lim: 26 }, intro: { dist: 17, e: -.09, a: .05, alvo: [1.05, 6, 20] }, bruma: { op: .14 }, folha: 0x6a6a3e
  }
};
