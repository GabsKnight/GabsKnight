// Vida da estrada na mata: o mercador (médico da peste) e o cavalo. O corpo é fixo; cabeça, pescoço e cauda giram nas juntas.
import * as THREE from 'three';
const FALAS = ['Aproxime-se, viajante. Não mordo. A máscara não deixa.', 'Remédio, munição ou comida? Aqui tudo se troca, nada se dá.', 'As latas estão boas. Quase todas. Cheire antes.', 'Essa tosse… Leve o kit vermelho. Confie em mim.', 'O cavalo não está à venda. Já perguntaram. Uma vez.', 'Não fique na estrada depois que escurecer.'];
export function vidaMata({ D, cena, P, nos, matMapa, tinta, cols, brilhoT, R, lim, calmo, som }) {
  const bandos = {}, junta = {};
  for (const [npc, f] of Object.entries(D.figuras)) {
    const g = bandos[npc] = new THREE.Group; cena.add(g);
    for (const [n, giro] of Object.entries(f.partes)) { // peças já vêm no lugar; a junta leva o centro de giro até a origem e traz de volta
      const j = junta[n] = new THREE.Group, c = new THREE.Group; j.rotation.order = 'YXZ'; if (giro) { j.position.set(...giro); c.position.set(...giro).negate() } j.add(c); g.add(j); nos[n].material = matMapa; c.add(nos[n]); const l = nos['ink_' + n]; if (l) { l.material = tinta; c.add(l) }
    }
    if (f.sombra) { const [x, z, a, b] = f.sombra, m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: brilhoT, color: 0x14160e, transparent: true, opacity: .75, depthWrite: false })); m.position.set(x, .03, z); m.scale.set(a, 1, b); g.add(m) }
    for (const c of f.cols) cols.push(c[0] === 'c' ? { k: 1, x: c[1], z: c[2], r: c[3], y: c[4], npc } : { k: 0, x: c[1], z: c[2], hx: c[3], hz: c[4], c: Math.cos(c[5]), s: Math.sin(c[5]), y: c[7], npc })
  }
  const M = D.figuras.mercador, C = D.figuras.cavalo, giroP = { y: 0, x: 0 }; let fala = -1, aceno = 0, afago = 0, orelha = 6, vira = 0, viraT = 4;
  return {
    bandos, junta, npcs: { mercador: 1, cavalo: 1 },
    falar() { aceno = 1; return FALAS[fala = (fala + 1) % FALAS.length] },
    carinho() { afago = 1 },
    passo(dt, t, ver) {
      for (const n in bandos) bandos[n].visible = ver[n]; const ta = calmo ? 0 : t, k = Math.min(1, dt * 3);
      // a máscara acompanha quem está por perto, até onde o pescoço alcança
      const dx = P.x - M.p[0], dz = P.z - M.p[2], d = Math.hypot(dx, dz), rumo = Math.atan2(dx, dz), ve = d < 9 && d > .3 && Math.abs(rumo) < 1.9, y = ve ? lim(rumo, -1.05, 1.05) : .18 * Math.sin(ta * .3), x = ve ? lim(-Math.atan2(P.y + 1.62 - M.p[1] - 1.72, d), -.35, .4) : .05;
      giroP.y += (y - giroP.y) * k; giroP.x += (x - giroP.x) * k; aceno = Math.max(0, aceno - dt * .55);
      junta.n_cabeca.rotation.set(giroP.x + .16 * Math.sin(aceno * 12.6) * aceno, giroP.y, .035 * Math.sin(ta * .7) + .14 * Math.sin(aceno * 3.14)); junta.n_corpo.position.y = .004 * Math.sin(ta * 1.5); junta.n_cabeca.position.y = M.partes.n_cabeca[1] + .005 * Math.sin(ta * 1.5);
      // cavalo: respira, balança a cauda, olha em volta e baixa a cabeça no carinho
      afago = Math.max(0, afago - dt * .28); if ((viraT -= dt) < 0) { viraT = R(3, 8); vira = R(-.16, .16) } if ((orelha -= dt) < 0) { orelha = R(14, 30); if (ver.cavalo && Math.hypot(P.x - C.p[0], P.z - C.p[2]) < 16) som.bufo([-8.2, 1.7, 0]) }
      const q = junta.c_pescoco, baixa = Math.sin(Math.min(1, afago * 1.6) * Math.PI / 2) * .3; // o cavalo olha para -x: abaixar é girar em z
      q.rotation.z += ((.03 * Math.sin(ta * .8) + baixa) - q.rotation.z) * k; q.rotation.y += ((afago > 0 ? lim((P.z - C.p[2]) * .12, -.2, .2) : vira) - q.rotation.y) * k * .6;
      junta.c_cauda.rotation.set(.16 * Math.sin(ta * 1.3) * (.4 + .6 * Math.max(0, Math.sin(ta * .37))), 0, -.05 - .04 * Math.sin(ta * .9)); junta.c_corpo.scale.z = 1 + .004 * Math.sin(ta * 1.1)
    }
  }
}
