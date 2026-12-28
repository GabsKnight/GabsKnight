// Som todo sintetizado: vento, folhas, grilos, coruja, fogo, gerador, moinho, relógio, passos, portas, piano.
export function criarSom() {
  let ac, master, fora, abafa, eco, mina, mata, controle = new AbortController, vento, folhas, fones = [], ligado = false, quer = true, t0 = 0, hora = 'noite', chove = false, bichos, chuvaG;
  const ruido = (s, f) => { const b = ac.createBuffer(1, ac.sampleRate * s, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = f(i / ac.sampleRate, i); return b };
  const G = (v, para) => { const g = ac.createGain(); g.gain.value = v; g.connect(para); return g };
  const F = (tipo, f, q, para) => { const b = ac.createBiquadFilter(); b.type = tipo; b.frequency.value = f; b.Q.value = q; b.connect(para); return b };
  const loop = (buf, para, rate = 1) => { const s = ac.createBufferSource(); s.buffer = buf; s.loop = true; s.playbackRate.value = rate; s.connect(para); s.start(0, Math.random() * buf.duration); return s };
  let branco;
  // fonte com posição no mapa
  const fonte = (p, vol, alcance, dentro) => { const pn = ac.createPanner(); pn.panningModel = 'equalpower'; pn.distanceModel = 'linear'; pn.refDistance = 1; pn.maxDistance = alcance; pn.positionX.value = p[0]; pn.positionY.value = p[1]; pn.positionZ.value = p[2]; pn.connect(dentro ? master : fora); return G(vol, pn) };
  function iniciar(D) {
    ac = new (window.AudioContext || window.webkitAudioContext)(); master = G(0, ac.destination); abafa = F('lowpass', 18000, .5, master); fora = G(1, abafa); mina = !!D.sub; eco = G(0, ac.destination); { const c = ac.createConvolver(); c.buffer = ruido(1.6, t => (Math.random() * 2 - 1) * Math.exp(-t * 4.2)); c.normalize = true; master.connect(c); c.connect(eco) }
    branco = ruido(4, () => Math.random() * 2 - 1);
    vento = [[260, .7, -.6], [420, 1.2, .6]].map(([f, q, pan]) => { const p = ac.createStereoPanner(); p.pan.value = pan; p.connect(fora); const g = G(0, p), fl = F('bandpass', f, q, g); loop(branco, fl, .7 + Math.random() * .3); return { g, fl, f } });
    folhas = G(0, fora); loop(branco, F('highpass', 2600, .4, folhas), .8);
    bichos = G(0, fora); chuvaG = G(0, fora); loop(branco, F('highpass', 1500, .3, G(.5, chuvaG)), .9); loop(branco, F('bandpass', 480, .4, G(.8, chuvaG)), .6); S.clima(hora, chove);
    if (mina) return iniciarMina(D); if (mata = D.som === 'mata' || D.som === 'aldeia') return iniciarMata(D);
    // grilos: três, cada um com ritmo e lado próprios
    [[4250, 1.45, 21, -.7, .012], [4680, 1.9, 26, .55, .009], [3900, 2.6, 17, .1, .008]].forEach(([f, per, tr, pan, v]) => { const p = ac.createStereoPanner(); p.pan.value = pan; p.connect(bichos); loop(ruido(per * 2, t => { const q = t % per; return q < per * .4 ? Math.sin(t * 6.283 * f) * Math.max(0, Math.sin(q * 6.283 * tr)) * Math.sin(q / (per * .4) * Math.PI) : 0 }), G(v * 2.4, p)) });
    const u = k => D.uses.find(o => o.k === k).p;
    let e = 0; const estalo = ruido(5, () => { if (Math.random() < .00022) e = Math.random(); e *= .9935; return (Math.random() * 2 - 1) * (e + .035) });
    const fg = u('_fogo'), f1 = fonte(fg, 1, 15); fones.fogo = f1; loop(estalo, F('bandpass', 1500, .4, f1)); loop(branco, F('lowpass', 170, .6, G(.5, f1)), .5); loop(estalo, F('bandpass', 1900, .5, fonte([3.95, 1, .95], .45, 7, 1)), 1.2);
    const gn = fonte(u('_gerador'), .13, 11); [46, 92, 139].forEach((f, i) => { const o = ac.createOscillator(); o.type = i ? 'triangle' : 'sawtooth'; o.frequency.value = f; o.connect(G([.35, .5, .2][i], F('lowpass', 420, 1, gn))); o.start() });
    loop(ruido(2, t => { const q = t % 1; return q < .02 ? (Math.random() * 2 - 1) * (1 - q / .02) * (t < 1 ? 1 : .6) : 0 }), F('bandpass', 2300, 3, fonte(u('_relogio'), .55, 7, 1)));
    const m = D.dyn.find(d => d.n === 'rotor').p; fones.moinho = fonte([m[0], 5, m[2]], 1, 24);
    t0 = ac.currentTime + 6
  }
  function iniciarMata(D) {
    // insetos ao fundo, fogueira e estalos de madeira
    [[5200, .9, 34, -.6, .006], [4400, 1.7, 28, .6, .006]].forEach(([f, per, tr, pan, v]) => { const p = ac.createStereoPanner(); p.pan.value = pan; p.connect(bichos); loop(ruido(per * 2, t => { const q = t % per; return q < per * .5 ? Math.sin(t * 6.283 * f) * Math.max(0, Math.sin(q * 6.283 * tr)) * Math.sin(q / (per * .5) * Math.PI) : 0 }), G(v * 2.4, p)) });
    let e = 0; const estalo = ruido(5, () => { if (Math.random() < .00022) e = Math.random(); e *= .9935; return (Math.random() * 2 - 1) * (e + .035) });
    for (const s of D.sons) if (s.k === 'fogo') { const f = fonte(s.p, .8, 13); loop(estalo, F('bandpass', 1500, .4, f)); loop(branco, F('lowpass', 170, .6, G(.4, f)), .5) }
    fones.carruagem = fonte(D.som === 'aldeia' ? [1, 3, 21.6] : [0, 2, 0], 1, 14, D.som !== 'aldeia'); t0 = ac.currentTime + 3
  }
  const canto = () => { const p = ac.createStereoPanner(), n = 2 + Math.floor(Math.random() * 4), b = 1900 + Math.random() * 1700, v = .012 + Math.random() * .02; p.pan.value = Math.random() * 1.8 - .9; p.connect(fora); for (let i = 0; i < n; i++) toque(b * (1 + (i % 2) * .18), .09 + Math.random() * .08, v, p, 'sine', b * (.8 + Math.random() * .5), i * .15) };
  const coruja = () => { const p = ac.createStereoPanner(); p.pan.value = Math.random() * 1.6 - .8; p.connect(fora); [0, .55, .8].forEach((a, i) => toque(390, i ? .32 : .42, .045, p, 'sine', 340, a)) };
  function iniciarMina(D) {
    let e = 0; const estalo = ruido(5, () => { if (Math.random() < .0002) e = Math.random(); e *= .9935; return (Math.random() * 2 - 1) * (e + .03) });
    for (const s of D.sons) {
      if (s.k === 'fogo') { const f = fonte(s.p, .55, 9, 1); loop(estalo, F('bandpass', 1600, .4, f), .85 + Math.random() * .4); loop(branco, F('lowpass', 170, .6, G(.3, f)), .5) }
      if (s.k === 'motor') { const f = fones.motor = fonte(s.p, .2, 26); [38, 76, 114, 229].forEach((q, i) => { const o = ac.createOscillator(); o.type = i % 2 ? 'triangle' : 'sawtooth'; o.frequency.value = q; o.connect(G([.45, .4, .25, .06][i], F('lowpass', 520, 1, f))); o.start() }); loop(ruido(1, t => (Math.random() * 2 - 1) * (.4 + .6 * Math.abs(Math.sin(t * 6.283 * 19)))), F('bandpass', 900, .6, G(.12, f))) }
      if (s.k === 'goteira') loop(ruido(7, t => { let v = 0; for (const [a, f] of [[.4, 1500], [2.3, 1150], [3.1, 1720], [5.6, 1300]]) { const d = t - a; if (d > 0 && d < .12) v += Math.sin(6.283 * (f + d * 5200) * d) * Math.exp(-d * 45) } return v }), fonte(s.p, .5, 16, 1), .9 + Math.random() * .2)
    }
    fones.moinho = fora; t0 = ac.currentTime + 5
  }
  const toque = (freq, dur, vol, para = master, tipo = 'sine', fim = freq, atraso = 0) => { const t = ac.currentTime + atraso, o = ac.createOscillator(), g = G(0, para); o.type = tipo; o.frequency.setValueAtTime(freq, t); o.frequency.exponentialRampToValueAtTime(fim, t + dur); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + Math.min(.03, dur * .2)); g.gain.exponentialRampToValueAtTime(.0001, t + dur); o.connect(g); o.start(t); o.stop(t + dur + .05) };
  const sopro = (f, q, dur, vol, para = master, tipo = 'bandpass', atraso = 0) => { const t = ac.currentTime + atraso, s = ac.createBufferSource(), g = G(0, para); s.buffer = branco; s.connect(F(tipo, f, q, g)); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + dur * .15); g.gain.exponentialRampToValueAtTime(.0001, t + dur); s.start(t, Math.random() * 3); s.stop(t + dur + .05) };
  const S = {
    get ligado() { return ligado },
    // chamado no clique: navegadores só liberam áudio assim
    ligar(D, on = true) { quer = on; try { if (on && !ac) iniciar(D); if (ac) { ac.resume(); master.gain.setTargetAtTime(on ? .9 : 0, ac.currentTime, .4) } ligado = on } catch (e) { ligado = false } return ligado },
    quadro(P, yaw, rajada, dentro, aereo) {
      if (!ligado || !ac) return; const t = ac.currentTime, k = aereo ? .75 : 1, L = ac.listener;
      if (L.positionX) { L.positionX.value = P.x; L.positionY.value = P.y + 1.6; L.positionZ.value = P.z; L.forwardX.value = -Math.sin(yaw); L.forwardZ.value = -Math.cos(yaw); L.forwardY.value = 0 } else { L.setPosition(P.x, P.y + 1.6, P.z); L.setOrientation(-Math.sin(yaw), 0, -Math.cos(yaw), 0, 1, 0) }
      vento.forEach((v, i) => { v.g.gain.setTargetAtTime((.05 + rajada * .3) * k * (i ? .7 : 1), t, .3); v.fl.frequency.setTargetAtTime(v.f * (.75 + rajada * .8), t, .4) }); folhas.gain.setTargetAtTime((.004 + rajada * rajada * .055) * k, t, .3);
      abafa.frequency.setTargetAtTime(dentro ? (mina ? 300 : 620) : 18000, t, .15); fora.gain.setTargetAtTime(dentro ? (mina ? .35 : .55) : 1, t, .15); eco.gain.setTargetAtTime(mina && dentro ? 1.5 : 0, t, .2);
      if (t > t0) { t0 = t + 2.5 + Math.random() * 7; const r = Math.random(); if (mata) { t0 -= 2; if (r < .6 && !dentro) { if (hora === 'noite') { if (r < .22) coruja() } else if (!chove) canto() } else if (r < .7) [0, .45].forEach(a => toque(560, .3, .018, F('bandpass', 1000, 3, fora), 'sawtooth', 400, a)); else if (r < .9) toque(120 + 60 * rajada, .7, .05, F('bandpass', 620, 4, fones.carruagem), 'sawtooth', 170 + 60 * rajada) } else if (mina) { if (r < .45) toque(95 + Math.random() * 60, 1.8, .05, F('bandpass', 520, 5, fora), 'sawtooth', 130 + Math.random() * 90); else if (r < .7 && !dentro) [0, .5].forEach(a => toque(620, .38, .02, F('bandpass', 1100, 3, fora), 'sawtooth', 430, a)); else if (dentro) sopro(300, .6, 1.4, .28, master, 'lowpass') } else if (r < .28 && hora === 'noite') coruja(); else if (r < .5 && hora !== 'noite') { if (!chove) canto() } else if (r < .75) { toque(170 + 60 * rajada, .9, .05 + .08 * rajada, F('bandpass', 700, 4, fones.moinho), 'sawtooth', 240 + 80 * rajada) } }
    },
    // grilos à noite; chuva abafa quando se está dentro de casa
    clima(h, c) { hora = h; chove = c; if (!ac) return; bichos.gain.setTargetAtTime((h === 'noite' ? 1 : h === 'tarde' ? .5 : .15) * (c ? .3 : 1), ac.currentTime, .8); chuvaG.gain.setTargetAtTime(c ? .16 : 0, ac.currentTime, .8) },
    passo(piso) { if (!ligado || !ac) return; piso = piso.replace('varanda ', ''); const v = .8 + Math.random() * .4; if (piso === 'madeira') { toque(105 * v, .11, .22, master, 'sine', 60); sopro(900 * v, 1.2, .05, .1); if (Math.random() < .06) toque(300, .22, .012, master, 'sawtooth', 380) } else if (piso === 'pedra') { sopro(2100 * v, 1.4, .045, .17); toque(150, .05, .08, master, 'sine', 80) } else if (piso === 'grama') sopro(3400 * v, .6, .13, .075); else { sopro(700 * v, .7, .11, .2); sopro(2600 * v, .8, .07, .05, master, 'bandpass', .03) } },
    porta(grande) { if (!ligado || !ac) return; toque(grande ? 130 : 260, .7, .035, F('bandpass', 900, 3, master), 'sawtooth', grande ? 190 : 390); toque(95, .22, .3, master, 'sine', 42, .55); sopro(500, 1, .1, .15, master, 'bandpass', .55) },
    // gemido de zumbi: voz grave que desce, com posição
    gemido(p, forca) { if (!ligado || !ac) return; const f = fonte(p, .5 * forca, 26, 1), a = F('bandpass', 420 + Math.random() * 200, 2.2, f), b = F('bandpass', 1050, 3, G(.5, f)), h = 78 + Math.random() * 45, d = 1.1 + Math.random() * 1.1; toque(h * 1.25, d, .8, a, 'sawtooth', h * .8); toque(h * 1.27, d, .5, b, 'sawtooth', h * .78, .03); sopro(700, 1, d, .25, f) },
    // voz abafada pela máscara e bufo do cavalo
    fala() { if (!ligado || !ac) return; const f = F('lowpass', 520, 1.5, G(1, master)), n = 5 + Math.floor(Math.random() * 4); for (let i = 0; i < n; i++) { const h = 92 + Math.random() * 34; toque(h, .15 + Math.random() * .1, .22, f, 'sawtooth', h * (.8 + Math.random() * .3), i * .19) } sopro(500, .8, 1.1, .1, master, 'lowpass', n * .19) },
    bufo(p) { if (!ligado || !ac) return; const f = fonte(p, 1, 16, 1), g = F('lowpass', 900, .7, f); for (let i = 0; i < 9; i++) sopro(420 - i * 18, 1, .07, .8 - i * .07, g, 'bandpass', i * .055); sopro(700, .5, .7, .35, g, 'bandpass', .1) },
    motor(on) { if (!ac) return; fones.motor && fones.motor.gain.setTargetAtTime(on ? .2 : 0, ac.currentTime, on ? .5 : .25); if (ligado) { toque(on ? 40 : 110, 1.1, .3, F('lowpass', 500, 1, master), 'sawtooth', on ? 120 : 32); sopro(1800, 2, .05, .4) } },
    vagonete() { if (!ligado || !ac) return; sopro(420, 1.5, 3.2, .4, master); for (let i = 0; i < 11; i++) { toque(210, .07, .09, master, 'square', 120, .2 + i * .26); sopro(2600, 3, .05, .12, master, 'bandpass', .2 + i * .26) } },
    fechar() { controle.abort(); if (ac) ac.close(); ac = null; ligado = false },
    clique() { if (ligado && ac) sopro(2400, 2, .04, .3) },
    fole() { if (!ligado || !ac) return; sopro(520, .7, .85, .5); sopro(260, .8, .9, .55, fones.fogo, 'lowpass', .15); for (let i = 0; i < 6; i++)sopro(2500, 1.5, .03, .4, fones.fogo, 'bandpass', .3 + Math.random() * .6) },
    piano() { if (!ligado || !ac) return; const n = [[0, 0], [7, .4], [12, .8], [15, 1.2], [14, 1.8], [12, 2.2], [7, 2.6], [8, 3.2], [3, 3.2], [12, 3.8], [10, 4.3], [7, 4.8], [0, 4.8]]; n.forEach(([s, a]) => { const f = 220 * 2 ** (s / 12), l = F('lowpass', 1600, .5, master); toque(f, 2.4, .13, l, 'triangle', f, a); toque(f * 2, 1.2, .035, l, 'sine', f * 2, a); toque(f / 2, 2.6, .05, l, 'sine', f / 2, a) }) }
  };
  document.addEventListener('visibilitychange', () => { if (ac) document.hidden ? ac.suspend() : quer && ac.resume() }, { signal: controle.signal });
  return S
}
