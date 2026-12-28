import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { U, material } from './luz.js';
import { criarSom } from './som.js';
import { MAPAS } from './mapas.js';
import { NPCS } from './npcs.js';
import { vidaMina } from './mina.js';
import { vidaMata } from './mata.js';
import { criarClima } from './clima.js';
const $ = i => document.getElementById(i), PI = Math.PI, cv = $('cv'), V3 = THREE.Vector3;
const calmo = matchMedia('(prefers-reduced-motion:reduce)').matches, toque = matchMedia('(pointer:coarse)').matches;
const R = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a), lim = (v, a, b) => Math.max(a, Math.min(b, v));
const falha = (t, e) => { $('msg').textContent = t; $('load').hidden = true; throw e };

/* ---------- arquivos, com barra de progresso ---------- */
const PESO = { 'cena.glb': 6, 'mapa.json': .3, 'luz.webp': 1, 'luzchao.webp': .2, 'chao.webp': .2, 'texturas.webp': .2 }; let feito = 0;
const respira = () => new Promise(r => setTimeout(r, 0)); // deixa a barra de progresso aparecer
async function baixar(mapa, n) { // na página única os arquivos vêm embutidos (base64, alguns compactados); nesta pasta, são baixados de modelos/
  const e = document.getElementById('arq-' + mapa + '/' + n); let b;
  if (e) { await respira(); const t = atob(e.textContent.trim()), a = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) a[i] = t.charCodeAt(i); b = new Blob([a], { type: n.endsWith('.webp') ? 'image/webp' : '' }); if (e.dataset.gz) b = await new Response(b.stream().pipeThrough(new DecompressionStream('gzip'))).blob() }
  else { const r = await fetch('modelos/' + mapa + '/' + n); if (!r.ok) throw Error(n + ' ' + r.status); b = await r.blob() }
  feito += PESO[n]; $('load').firstChild.style.width = Math.min(100, feito / 7.9 * 100) + '%'; return b }
async function imagem(mapa, n) { const b = await baixar(mapa, n), im = new Image; await new Promise((ok, erro) => { const l = new FileReader; l.onload = () => { im.onload = ok; im.onerror = () => erro(Error(n)); im.src = l.result }; l.onerror = erro; l.readAsDataURL(b) }); return im }
THREE.ColorManagement.enabled = false;
let ren; try { ren = new THREE.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' }) } catch (e) { falha('Este navegador não conseguiu iniciar o WebGL, necessário para o mapa 3D.', e) }
ren.outputColorSpace = THREE.LinearSRGBColorSpace; let dpr = Math.min(devicePixelRatio, toque ? 1.75 : 2); ren.setPixelRatio(dpr);
let atual = null; // mapa aberto
const ajustes = { npc: Object.fromEntries(NPCS.map(n => [n.id, true])), aba: NPCS[0].id, hora: null, nevoa: null, chuva: null }; // hora, névoa e chuva nulas: as de cada mapa // valem para todos os mapas, até fechar a página
async function montar(id) {
const C = MAPAS[id], fim = new AbortController, signal = fim.signal, soltar = [];
const cena = new THREE.Scene, cam = new THREE.PerspectiveCamera(65, 1, .06, 420);
const nevoaDentro = new THREE.Color(C.nevoaDentro ?? 0); cena.background = U.nevoa.value; U.energia.value = 1; U.farol.value = 0; U.expo.value = 1;
let D, gltf, imLuzChao; feito = 0;
try {
  const [glb, js, luz, lch, chao, tex] = await Promise.all([baixar(id, 'cena.glb'), baixar(id, 'mapa.json'), imagem(id, 'luz.webp'), imagem(id, 'luzchao.webp'), imagem(id, 'chao.webp'), imagem(id, 'texturas.webp')]);
  D = JSON.parse(await js.text()); gltf = await new GLTFLoader().parseAsync(await glb.arrayBuffer(), '');
  const T = (im, mip) => { const t = new THREE.Texture(im); t.flipY = false; t.generateMipmaps = !!mip; t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.anisotropy = mip ? 4 : 1; t.needsUpdate = true; return t };
  imLuzChao = lch; U.ext.value = D.extent; U.luz.value = T(luz); U.luzChao.value = T(lch); U.chao.value = T(chao, 1);
  const c = document.createElement('canvas'); c.width = tex.width; c.height = tex.height; const g = c.getContext('2d'); g.drawImage(tex, 0, 0); const a = new THREE.DataArrayTexture(new Uint8Array(g.getImageData(0, 0, c.width, c.height).data.buffer), 256, 256, tex.height / 256);
  a.wrapS = a.wrapT = THREE.RepeatWrapping; a.generateMipmaps = true; a.minFilter = THREE.LinearMipmapLinearFilter; a.magFilter = THREE.LinearFilter; a.anisotropy = 4; a.needsUpdate = true; U.tex.value = a; soltar.push(U.luz.value, U.luzChao.value, U.chao.value, a)
} catch (e) { falha('Não foi possível carregar os arquivos do mapa. Recarregue a página. Se você abriu do seu computador, use um servidor local (veja o LEIAME).', e) }

/* ---------- monta a cena a partir do arquivo do Blender ---------- */
const nos = {}; gltf.scene.updateMatrixWorld(true); gltf.scene.traverse(o => { if (o.isMesh || o.isLineSegments || o.isLine) nos[o.name] = o });
const tinta = new THREE.LineBasicMaterial({ color: C.tinta, fog: true }); cena.fog = new THREE.FogExp2(0, .02); cena.fog.color = U.nevoa.value; const relevo = !!D.relevo, cava = !!D.sub; // relevo: chão com grade de alturas; cava: também tem túneis
const matMapa = material({ ASSADA: 1 }), telhado = new THREE.Group; cena.add(telhado);
const por = (n, m, pai = cena) => { const o = nos[n]; if (!o) throw Error('falta ' + n); if (m) o.material = m; o.matrixAutoUpdate = true; pai.add(o); return o };
por('mapa', matMapa); por('ink_mapa', tinta); for (const n of D.assadas ?? []) { por(n, matMapa); if (nos['ink_' + n]) por('ink_' + n, tinta) } por('roof', matMapa, telhado); if (nos.ink_roof) por('ink_roof', tinta, telhado);
const matChao = material({ ASSADA: 1, CHAO: 1, ...(cava ? { CAVA: 1 } : {}) }); por('chao', matChao);
if (cava) { por('chao_teto', matChao, telhado); const m = material(); m.uniforms.fixa.value.set(.62, 0, 0); por('longe', m) }
const dyn = {}; for (const d of D.dyn) { const g = new THREE.Group; g.position.set(...d.p); g.rotation.order = 'YXZ'; g.rotation.y = d.c; const m = material(); m.uniforms.fixa.value.set(...d.l); if (d.m) for (const i of ['', 'ink_']) if (nos[i + d.m]) nos[i + d.n] = nos[i + d.m].clone(); /* d.m: folha de porta repetida */ por(d.n, m, g); if (nos['ink_' + d.n]) por('ink_' + d.n, tinta, g); cena.add(g); dyn[d.n] = { d, g, a: 0, on: 0 } }
const estrada = (x, z) => { if (cava) return 0; let m = 99; for (const r of D.roads) for (let i = 0; i + 1 < r.p.length; i++) { const [a, b] = r.p[i], [c, d] = r.p[i + 1], X = c - a, Z = d - b, t = lim(((x - a) * X + (z - b) * Z) / (X * X + Z * Z + 1e-9), 0, 1); m = Math.min(m, Math.hypot(x - a - X * t, z - b - Z * t) - r.w) } return m };
// relevo: grade de alturas em milímetros; na fazenda, uma fórmula
const grade = relevo && (() => { const t = atob(D.relevo.d), a = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) a[i] = t.charCodeAt(i); return new Uint16Array(a.buffer) })();
const altura = relevo ? (x, z) => { const n = D.relevo.n, k = (n - 1) / (2 * D.extent), u = lim((x + D.extent) * k, 0, n - 1.001), v = lim((z + D.extent) * k, 0, n - 1.001), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, q = j * n + i; return ((grade[q] * (1 - a) + grade[q + 1] * a) * (1 - b) + (grade[q + n] * (1 - a) + grade[q + n + 1] * a) * b) / 1000 } : (x, z) => { const r = Math.max(Math.abs(x), Math.abs(z)), k = lim((r - 25) / 14, 0, 1); return k ? k * k * (2.2 + 1.6 * Math.sin(x * .13 + 1) * Math.cos(z * .11)) * lim(estrada(x, z) / 5, .12, 1) : 0 };
const M = new THREE.Matrix4, Q = new THREE.Quaternion, Ey = new V3(0, 1, 0);
function geoMetros(base) { // posições voltam a metros, com a raiz na origem
  const geo = base.geometry; if (geo.userData.metros) return geo; geo.userData.metros = true; base.updateMatrixWorld();
  const q = geo.attributes.position, f = new Float32Array(q.count * 3), v = new V3; for (let i = 0; i < q.count; i++) v.fromBufferAttribute(q, i).applyMatrix4(base.matrixWorld).toArray(f, i * 3); geo.setAttribute('position', new THREE.BufferAttribute(f, 3)); return geo }
function repetir(n, L, def, pai = cena) { // muitas cópias em um só desenho; L = [x, z, tamanho, giro] ou [x, y, z, tamanho, giro]
  const geo = geoMetros(nos[n]), m = new THREE.InstancedMesh(geo, material({ INST: 1, ...def }), L.length); L.forEach((l, i) => { const [x, y, z, s, r] = l.length > 4 && relevo ? l : [l[0], altura(l[0], l[1]) - .05, l[1], l[2], l[3]]; M.compose(new V3(x, y, z), Q.setFromAxisAngle(Ey, r), new V3(s, s, s)); m.setMatrixAt(i, M) }); m.frustumCulled = false; pai.add(m) }
if (relevo) for (const [n, o] of Object.entries(D.repete)) repetir(o.n ?? n, toque && (n === 'mato' || o.ralo) ? o.l.filter((_, i) => i % 5 < 3) : o.l, o.vento ? { VENTO: o.vento, VENTO_V: o.v } : {}, o.teto ? telhado : cena);
else {
for (let v = 0; v < 3; v++)repetir('pinheiro' + v, D.trees.filter(t => t[4] === v), { VENTO: '.0042', VENTO_V: '1.3' });
repetir('capim', toque ? D.tufts.filter((_, i) => i % 5 < 3) : D.tufts, { VENTO: '.55', VENTO_V: '2.4' }); repetir('milho', D.corn, { VENTO: '.075', VENTO_V: '1.9' })
}

/* céu, hora do dia e chuva (clima.js), brilhos, névoa rasteira, fumaça, fogo, folhas ao vento */
const brilhoT = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.3, 'rgba(255,255,255,.35)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c) })();
const clima = criarClima({ C, D, cena, ren, nos, cava, relevo, toque, calmo, ajustes, brilhoT });
function pontos(n, tam, cor, op, blend = THREE.AdditiveBlending) { const g = new THREE.BufferGeometry; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); const m = new THREE.Points(g, new THREE.PointsMaterial({ map: brilhoT, size: tam, color: cor, transparent: true, opacity: op, depthWrite: false, blending: blend, fog: false })); m.frustumCulled = false; cena.add(m); return m }
const halos = []; { const g = {}; for (const [x, y, z, s, k] of D.halos) (g[k + s] ??= { s, k, p: [] }).p.push(x, y, z); for (const { s, k, p } of Object.values(g)) { const m = pontos(p.length / 3, s, { r: 0xff2a1c, b: 0xff6a1e, c: 0x35c8d8, v: 0x4fd878 }[k] ?? (cava ? 0xffd08a : 0xffa63d), .42); m.geometry.attributes.position.array.set(p); m.userData.eletrico = cava && k === 'g'; halos.push(m) } }
const uso = k => D.uses.find(u => u.k === k), FG = uso('_fogo'), FU = D.uses.filter(u => u.k === '_fumaca').map(u => u.p).slice(0, 6), FE = D.uses.filter(u => u.k === '_fogo2'), FA = uso('farois');
const fogoH = pontos(1, D.som ? 2.2 : 3.4, 0xff6a1e, .5); if (FG) fogoH.geometry.attributes.position.array.set([FG.p[0], FG.p[1] + .4, FG.p[2]]);
const farH = pontos(2, 1.7, 0xffe2ac, 0); if (FA) farH.geometry.attributes.position.array.set(FA.de.flat()); else farH.visible = false; if (FA) U.farolP.value.set((FA.de[0][0] + FA.de[1][0]) / 2, FA.de[0][1], (FA.de[0][2] + FA.de[1][2]) / 2); if (FA) U.farolD.value.set(...FA.para).sub(U.farolP.value).normalize();
const chamas = []; for (let i = 0; i < (FG ? 9 : 0); i++) { const m = new THREE.Mesh(new THREE.ConeGeometry(.17, .7, 5), new THREE.MeshBasicMaterial({ color: [0xff6a1a, 0xffa22e, 0xffdf70][i % 3], fog: false })), a = R(-.36, .36), b = R(-.35, .4); m.position.set(FG.p[0] + a * Math.cos(FG.ry) + b * Math.sin(FG.ry), FG.p[1] + .3, FG.p[2] - a * Math.sin(FG.ry) + b * Math.cos(FG.ry)); m.userData = { o: R(9), s: i % 3 === 2 ? .6 : 1, y: FG.p[1] }; cena.add(m); chamas.push(m) }
for (const f of FE) for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(chamas[0].geometry, chamas[i % 3].material), s = f.s; m.position.set(f.p[0] + R(-.14, .14) * s, f.p[1], f.p[2] + R(-.14, .14) * s); m.userData = { o: R(9), s: s * (i === 2 ? .55 : .95), y: f.p[1], longe: 26 }; cena.add(m); chamas.push(m) } // lareiras e tochas: só animam de perto
const faisca = pontos(46, .07, 0xffa040, .95), brasas = [...Array(46)].map(() => ({ t: 9, p: new V3, v: new V3 }));
const fumo = []; for (let i = 0; i < (FU.length > 1 ? FU.length * 5 : FU.length * 18); i++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(.42, 1), new THREE.MeshBasicMaterial({ color: C.fumo ?? 0x222a30, transparent: true, depthWrite: false })); m.userData.t = i / (FU.length > 1 ? FU.length * 5 : 18); m.userData.de = FU[i % FU.length]; cena.add(m); fumo.push(m) }
const nevoas = []; const NB = toque ? 9 : 16; for (let i = 0; i < NB; i++) { const a = i / NB * 6.28, d = cava ? R(5, 40) : R(20, 32), m = new THREE.Sprite(new THREE.SpriteMaterial({ map: brilhoT, transparent: true, opacity: 0, depthWrite: false, fog: false })); m.scale.set(R(16, 26), R(5, 8), 1); m.position.set(d * Math.cos(a), 1.6, d * Math.sin(a)); if (relevo) m.position.y = altura(m.position.x, m.position.z) + (cava ? 2.5 : 1.4); m.userData = { x: m.position.x, o: R(9) }; cena.add(m); nevoas.push(m) }
const NF = calmo ? 0 : 70, folhas = new THREE.InstancedMesh(new THREE.PlaneGeometry(.09, .06), new THREE.MeshBasicMaterial({ color: C.folha, side: THREE.DoubleSide }), Math.max(1, NF)); folhas.frustumCulled = false; folhas.count = NF; cena.add(folhas); const fo = [...Array(NF)].map(() => ({ p: new V3(R(-14, 14), R(.2, 5), R(-14, 14)), r: R(6), v: R(.6, 1.3) }));

// materiais simples, sem luz própria, acompanham a hora
let pintado = false; const pintar = () => { pintado = true; const T = clima.tom, p = (m, h) => { m.color.set(h); m.color.r *= T[0]; m.color.g *= T[1]; m.color.b *= T[2] }; p(folhas.material, C.folha); for (const m of fumo) p(m.material, C.fumo ?? 0x222a30); for (const m of nevoas) m.material.color.setRGB(...clima.luz.nevoa).multiplyScalar(1.12) };

/* ---------- jogador ---------- */
const P = { x: D.inicio?.p[0] ?? -2.2, z: D.inicio?.p[1] ?? 11.2, y: 0, vy: 0, yaw: D.inicio?.yaw ?? .25, pitch: D.inicio?.pitch ?? -.02, ar: 0, passo: 0 }, O = { a: 0, e: .92, zoom: 1, x: 0, z: 0 }; let modo = 'intro', tw = 1, de = null, tel = true, fole = 0, chama = 0, farois = 0, ft = 0, energia = 1, sub = 0, velV = 0; P.y = altura(P.x, P.z);
const eu_ = P, cols = D.cols.map(c => c[0] === 'b' ? { k: 0, x: c[1], z: c[2], hx: c[3], hz: c[4], c: Math.cos(c[5]), s: Math.sin(c[5]), tag: c[6], y: c[7] } : c[0] === 'c' ? { k: 1, x: c[1], z: c[2], r: c[3], y: c[4] } : { k: 2, x: c[1], z: c[2], X: c[3], Z: c[4], y: c[5] });
const pisos = D.floors.map(f => ({ x: f[0], z: f[1], hx: f[2], hz: f[3], c: Math.cos(f[4]), s: Math.sin(f[4]), y: f[5], t: f[6] }));
const coberto = pisos.filter(f => f.t);
// dentro do contorno da mina, abaixo do teto
const naMina = (x, z, y) => y <= 3.1 && noContorno(x, z), noContorno = (x, z) => { if (!cava || z > -21.9) return false; const S = D.sub; let d = false; for (let i = 0, j = S.length - 1; i < S.length; j = i++) { const [a, b] = S[i], [c, e] = S[j]; if ((b > z) !== (e > z) && x < (c - a) * (z - b) / (e - b) + a) d = !d } return d };
function piso(x, z, y) { if (naMina(x, z, y)) return [.012, 'pedra']; let h = altura(x, z), t = null; for (const f of pisos) { const dx = x - f.x, dz = z - f.z; if (Math.abs(dx * f.c - dz * f.s) < f.hx + .12 && Math.abs(dx * f.s + dz * f.c) < f.hz + .12 && f.y > h && f.y < y + .55) { h = f.y; t = f.t } } return [h, t] }
function colidir(P = eu_, r = .27) {
  for (let k = 0; k < 3; k++)for (const c of cols) {
    if (c.y !== undefined && Math.abs(P.y - c.y) > 2.6) continue;
    if (c.k === 0) { if (c.tag && dyn[c.tag].on || c.npc && !ajustes.npc[c.npc]) continue; const dx = P.x - c.x, dz = P.z - c.z; if (Math.abs(dx) + Math.abs(dz) > c.hx + c.hz + 1) continue; let u = dx * c.c - dz * c.s, v = dx * c.s + dz * c.c; const a = lim(u, -c.hx, c.hx), b = lim(v, -c.hz, c.hz); let du = u - a, dv = v - b, d = Math.hypot(du, dv); if (d >= r) continue; if (d < 1e-6) { const px = c.hx - Math.abs(u), pz = c.hz - Math.abs(v); if (px < pz) u = (u < 0 ? -1 : 1) * (c.hx + r); else v = (v < 0 ? -1 : 1) * (c.hz + r) } else { u = a + du / d * r; v = b + dv / d * r } P.x = c.x + u * c.c + v * c.s; P.z = c.z - u * c.s + v * c.c }
    else { if (c.npc && !ajustes.npc[c.npc]) continue; let cx = c.x, cz = c.z, rr = r + (c.r || .1); if (c.k === 2) { const X = c.X - c.x, Z = c.Z - c.z, t = lim(((P.x - c.x) * X + (P.z - c.z) * Z) / (X * X + Z * Z), 0, 1); cx += X * t; cz += Z * t } const dx = P.x - cx, dz = P.z - cz, d = Math.hypot(dx, dz); if (d < rr && d > 1e-5) { P.x = cx + dx / d * rr; P.z = cz + dz / d * rr } }
  } if (relevo) { const d = Math.hypot(P.x, P.z); if (d > D.raio) { P.x *= D.raio / d; P.z *= D.raio / d } } else { P.x = lim(P.x, -30, 30); P.z = lim(P.z, -30, 30) }
}
// um passo; na cava, paredões não se sobem: o movimento escorrega ao longo deles
function andar(P, dx, dz, desce = true) {
  if (cava) {
    const l = Math.hypot(dx, dz); if (l < 1e-6) return; const s = .4, h0 = piso(P.x, P.z, P.y)[0], sobe = (x, z) => piso(P.x + x * s, P.z + z * s, P.y)[0] - h0, ruim = v => v > s * 1.25 || (!desce && v < -s * 1.25);
    if (ruim(sobe(dx / l, dz / l))) { let gx = altura(P.x + s, P.z) - altura(P.x - s, P.z), gz = altura(P.x, P.z + s) - altura(P.x, P.z - s); const g = Math.hypot(gx, gz) || 1; gx /= g; gz /= g; const k = dx * gx + dz * gz; dx -= gx * k; dz -= gz * k; const m = Math.hypot(dx, dz); if (m < 1e-6 || ruim(sobe(dx / m, dz / m))) return }
  }
  P.x += dx; P.z += dz
}

// voo: atravessa paredes e objetos; só o chão segura. Dentro da mina coberta, o limite são as paredes da rocha
function voar(dx, dy, dz) {
  const olho = P.y + 1.62, minimo = (x, z, y) => noContorno(x, z) && (y < 3.1 || !tel) ? .3 : altura(x, z) + .3, sob = noContorno(P.x, P.z) && olho < 3.1;
  const vai = (x, z) => { const l = Math.hypot(x - P.x, z - P.z) || 1, f = .4 / l; if (sob && minimo(x + (x - P.x) * f, z + (z - P.z) * f, olho) > olho + .6) return false; P.x = x; P.z = z; return true };
  vai(P.x + dx, P.z + dz) || vai(P.x + dx, P.z) || vai(P.x, P.z + dz); const d = Math.hypot(P.x, P.z), L = cava ? 62 : 46; if (d > L) { P.x *= L / d; P.z *= L / d }
  let y = olho + dy; if (sob && tel && noContorno(P.x, P.z)) y = Math.min(y, 2.7); P.y = lim(y, minimo(P.x, P.z, olho), 60) - 1.62
}
/* ---------- controles ---------- */
const vida = cava ? vidaMina({ D, cena, P, nos, geoMetros, piso, andar, colidir, som: { gemido: (...a) => som.gemido(...a) }, luzChao: imLuzChao, R, lim, calmo }) : D.figuras ? vidaMata({ D, cena, P, nos, matMapa, tinta, cols, brilhoT, R, lim, calmo, som: { bufo: (...a) => som.bufo(...a) } }) : null;
// vagonete: corre sobre os pontos do trilho
const VG = dyn.vagonete && (() => { const u = uso('vagonete'), v = u.via, c = { k: 1, x: 0, z: 0, r: .62, y: 0 }; cols.push(c); return { u, v, c } })();
const som = criarSom(), tecla = {}, dedos = new Map; let joy = null, olhar = null, mv = [0, 0], perto = null, pinca = 0, ht;
const dica = t => { $('hint').textContent = t; $('hint').hidden = false; clearTimeout(ht); ht = setTimeout(() => $('hint').hidden = true, 9000) };
function mostrarTelhado(v) { tel = v; $('roofs').textContent = C.telhado[v ? 0 : 1] }
function irModo(m) {
  de = { p: cam.position.clone(), q: cam.quaternion.clone(), f: cam.fov, d: U.dens.value }; tw = calmo ? 1 : 0; modo = m; $('start').hidden = true; $('bar').hidden = false; const a = m === 'andar', v = m === 'voar'; $('dot').hidden = !a && !v; $('roofs').hidden = a; $('volta').hidden = a; $('voo').hidden = !v || !toque; for (const [id, q] of [['m-andar', 'andar'], ['m-voar', 'voar'], ['air', 'aereo']]) $(id).setAttribute('aria-pressed', q === m); mostrarTelhado(m !== 'aereo'); velV = 0;
  if (m === 'aereo') { O.x = 0; O.z = 0; O.zoom = 1 } if (a) { colidir(); if (P.y - piso(P.x, P.z, P.y)[0] > .3) { P.ar = 1; P.vy = 0 } else P.y = Math.max(P.y, piso(P.x, P.z, P.y)[0]) } // quem estava voando cai até o chão
  if (m === 'aereo' && document.pointerLockElement) document.exitPointerLock(); for (const k in tecla) tecla[k] = 0; joy = olhar = null; mv = [0, 0]; $('stick').hidden = true;
  dica(a ? (toque ? 'Arraste à esquerda para andar e à direita para olhar' : 'WASD anda · mouse olha · Shift corre · Espaço pula · E usa · números abrem modos, menus e clima') : v ? (toque ? 'Arraste à esquerda para voar na direção do olhar. Sobe e Desce mudam a altura' : 'WASD voa para onde você olha · Espaço sobe · C desce · Shift acelera · 1 volta a andar') : (toque ? 'Arraste para girar, use dois dedos para zoom e para mover' : 'Arraste para girar, role para zoom, WASD move, 4 ' + C.telhado[0].toLowerCase() + ', 1 volta a andar'))
}
const travar = () => { if (toque || modo !== 'andar' && modo !== 'voar') return; try { const p = cv.requestPointerLock(); p && p.catch && p.catch(() => { }) } catch (e) { } };
function usar() {
  if (!perto) return; const k = perto.k; if (k === 'gerador') { energia ^= 1; som.motor(energia) } else if (k === 'vagonete') { dyn[k].on ^= 1; som.vagonete() } else if (k === 'farois') { farois ^= 1; som.clique() } else if (k === 'fole') { fole = 1; chama = 1; som.fole(); brasas.forEach(f => { f.t = R(-.5, 0); f.p.set(FG.p[0] + R(-.25, .25), FG.p[1] + .2, FG.p[2] + R(-.25, .25)); f.v.set(Math.sin(FG.ry) * R(.2, 1.1) + R(-.4, .4), R(1, 2.8), Math.cos(FG.ry) * R(.2, 1.1) + R(-.4, .4)) }) } else if (k === 'piano') som.piano(); else if (k === 'falar') { dica(vida.falar()); som.fala() } else if (k === 'carinho') { vida.carinho(); som.bufo([-8.2, 1.7, 0]) }
  else { for (const n of [k, perto.also]) if (n) dyn[n].on ^= 1; som.porta(k[0] !== 'p' && k !== 'balcao') }
}
function irPara(i) { const s = D.places[i]; P.x = s.p[0]; P.z = s.p[1]; P.y = s.y ?? 1; P.ar = 0; P.vy = 0; colidir(); P.y = piso(P.x, P.z, s.y !== undefined ? s.y + .5 : 1)[0]; const dx = s.t[0] - P.x, dz = s.t[2] - P.z; P.yaw = Math.atan2(-dx, -dz); P.pitch = lim(Math.atan2(s.t[1] - P.y - 1.62, Math.hypot(dx, dz)), -1, 1); irModo(modo === 'voar' ? 'voar' : 'andar'); menu(false) }
const PAINEIS = { list: 'places', npc: 'b-npc', cfg: 'conf' }; // painel: botão que o abre
const menu = o => { document.documentElement.style.setProperty('--topo', $('bar').offsetHeight + 20 + 'px'); for (const k in PAINEIS) { $(k).hidden = o !== k; $(PAINEIS[k]).setAttribute('aria-expanded', o === k) } };
const alternar = k => { const abre = $(k).hidden; menu(abre && k); if (abre && document.pointerLockElement) document.exitPointerLock(); return abre }; // solta o mouse para clicar no painel
$('list').replaceChildren(); D.places.forEach((s, i) => { const b = document.createElement('button'); b.textContent = s.n; b.onclick = () => { irPara(i); travar() }; $('list').append(b) });
const rotSom = () => $('snd').setAttribute('aria-checked', som.ligado);
rotSom();
const rotClima = () => { for (const h of clima.HORAS) $('h-' + h).setAttribute('aria-pressed', h === clima.hora()); $('nev').setAttribute('aria-checked', clima.nevoa()); $('chu').setAttribute('aria-checked', clima.chuva()); som.clima(clima.hora(), clima.chuva()) };
const mudarClima = (k, v) => { ajustes[k] = v; clima.mudar(); rotClima() }, NOMES = { dia: 'Dia', tarde: 'Tarde', noite: 'Noite' }; rotClima();
const outraHora = () => { const h = clima.HORAS[(clima.HORAS.indexOf(clima.hora()) + 1) % 3]; mudarClima('hora', h); dica(NOMES[h]) }, trocaNevoa = () => { mudarClima('nevoa', !clima.nevoa()); dica(clima.nevoa() ? 'Névoa ligada' : 'Névoa desligada') }, trocaChuva = () => { mudarClima('chuva', !clima.chuva()); dica(clima.chuva() ? 'Chuva ligada' : 'Chuva desligada') };
const temNpc = k => vida?.npcs[k] || 0, abas = $('npc-abas');
const rotNpc = () => { const n = NPCS.find(n => n.id === ajustes.aba), q = temNpc(n.id); for (const b of abas.children) b.setAttribute('aria-pressed', b.dataset.id === n.id); $('npc-liga').hidden = !q; $('npc-liga').dataset.k = n.tecla; $('npc-nome').textContent = 'Mostrar ' + n.nome[0].toLowerCase() + n.nome.slice(1); $('npc-liga').setAttribute('aria-checked', ajustes.npc[n.id]); $('npc-info').textContent = q ? q + ' neste mapa' : 'Nenhum neste mapa' };
const trocarNpc = k => { if (!temNpc(k)) return; ajustes.npc[k] = !ajustes.npc[k]; ajustes.aba = k; rotNpc() };
abas.replaceChildren(...NPCS.map(n => { const b = document.createElement('button'); b.textContent = n.nome; b.dataset.id = n.id; b.onclick = () => { ajustes.aba = n.id; rotNpc() }; return b })); rotNpc();
const modoPor = m => () => { irModo(m); menu(false); cv.focus(); travar() }, foco = e => { if (e.detail) cv.focus() };
$('go').onclick = () => { irModo('andar'); cv.focus(); travar(); som.ligar(D); rotSom() }; $('air').onclick = modoPor('aereo'); $('m-voar').onclick = modoPor('voar'); $('m-andar').onclick = $('volta').onclick = modoPor('andar'); for (const k in PAINEIS) $(PAINEIS[k]).onclick = () => alternar(k); for (const h of clima.HORAS) $('h-' + h).onclick = e => { mudarClima('hora', h); foco(e) }; $('nev').onclick = e => { trocaNevoa(); foco(e) }; $('chu').onclick = e => { trocaChuva(); foco(e) }; $('npc-liga').onclick = e => { trocarNpc(ajustes.aba); foco(e) };
for (const [id, k] of [['sobe', 'Space'], ['desce', 'KeyC']]) { const b = $(id); b.onpointerdown = e => { try { b.setPointerCapture(e.pointerId) } catch (_) { } tecla[k] = 1 }; b.onpointerup = b.onpointercancel = () => tecla[k] = 0; b.oncontextmenu = e => e.preventDefault() }
 $('use').onclick = () => { usar(); cv.focus() }; $('snd').onclick = e => { som.ligar(D, !som.ligado); rotSom(); foco(e) }; $('roofs').onclick = () => { mostrarTelhado(!tel); cv.focus() };
// atalhos: os números seguem a ordem dos menus; as letras são os atalhos antigos, que continuam valendo
const telhas = () => modo === 'andar' ? dica('O atalho 4 funciona voando ou na vista aérea') : mostrarTelhado(!tel), painelPor = k => () => { if (!alternar(k)) { cv.focus(); travar() } };
const ATALHOS = { 1: modoPor('andar'), 2: modoPor('voar'), 3: modoPor('aereo'), 4: telhas, 5: painelPor('list'), 6: painelPor('npc'), 7: painelPor('cfg'), 8: () => $('snd').click(), 9: outraHora, 0: trocaChuva, N: trocaNevoa, M: menuMapas, E: () => modo === 'andar' && usar(), F: () => modoPor(modo === 'voar' ? 'andar' : 'voar')(), V: () => modoPor(modo === 'aereo' ? 'andar' : 'aereo')(), T: telhas };
for (const n of NPCS) ATALHOS[n.tecla] = () => trocarNpc(n.id);
addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey || modo === 'intro') return; const b = e.target.closest && e.target.closest('button'); if (b && (e.code === 'Space' || e.code === 'Enter')) return; if (/^(Arrow|Space)/.test(e.code)) e.preventDefault(); if (!e.repeat) { const f = ATALHOS[e.code.replace(/^(Key|Digit|Numpad)/, '')]; if (f) f(); if (e.code === 'Escape') menu(false) } tecla[e.code] = 1 }, { signal });
addEventListener('keyup', e => tecla[e.code] = 0, { signal }); addEventListener('blur', () => { for (const k in tecla) tecla[k] = 0 }, { signal });
const virar = (dx, dy, s) => { P.yaw -= dx * s; P.pitch = lim(P.pitch - dy * s, -1.45, 1.45) }, zoom = f => O.zoom = lim(O.zoom * f, .16, 1.4), mover = (dx, dy) => { const L = C.aerea.lim, k = .0009 * C.aerea.dist * O.zoom, s = Math.sin(O.a), c = Math.cos(O.a); O.x = lim(O.x - (dx * c + dy * s) * k, -L, L); O.z = lim(O.z - (-dx * s + dy * c) * k, -L, L) };
cv.addEventListener('pointerdown', e => { menu(false); try { cv.setPointerCapture(e.pointerId) } catch (_) { } dedos.set(e.pointerId, [e.clientX, e.clientY]); if (modo === 'aereo' || modo === 'intro') return; if (e.pointerType === 'mouse') { if (document.pointerLockElement) return; olhar = e.pointerId; travar(); return } if (e.clientX < innerWidth / 2 && !joy) { joy = { id: e.pointerId, x: e.clientX, y: e.clientY }; const s = $('stick'); s.hidden = false; s.style.left = e.clientX + 'px'; s.style.top = e.clientY + 'px'; s.firstChild.style.transform = '' } else if (olhar === null) olhar = e.pointerId }, { signal });
cv.addEventListener('pointermove', e => {
  if (document.pointerLockElement === cv) { virar(e.movementX, e.movementY, .0022); return } const o = dedos.get(e.pointerId); if (!o) return; const dx = e.clientX - o[0], dy = e.clientY - o[1]; dedos.set(e.pointerId, [e.clientX, e.clientY]);
  if (modo === 'aereo' || modo === 'intro') { if (dedos.size === 2) { const [a, b] = [...dedos.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinca) zoom(pinca / d); pinca = d; mover(dx / 2, dy / 2) } else { O.a -= dx * .005; O.e = lim(O.e + dy * .004, .2, 1.5) } return }
  if (joy && joy.id === e.pointerId) { let x = (e.clientX - joy.x) / 50, y = (e.clientY - joy.y) / 50, l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l } mv = [x, y]; $('stick').firstChild.style.transform = `translate(${x * 42}px,${y * 42}px)` } else if (olhar === e.pointerId) virar(dx, dy, e.pointerType === 'mouse' ? .0032 : .0055)
}, { signal });
const solta = e => { dedos.delete(e.pointerId); pinca = 0; if (joy && joy.id === e.pointerId) { joy = null; mv = [0, 0]; $('stick').hidden = true } if (olhar === e.pointerId) olhar = null }; cv.addEventListener('pointerup', solta, { signal }); cv.addEventListener('pointercancel', solta, { signal }); cv.addEventListener('wheel', e => { if (modo === 'aereo') zoom(e.deltaY > 0 ? 1.08 : .925); e.preventDefault() }, { passive: false, signal });

/* ---------- laço ---------- */
const vv = new V3, alvo = new V3, qP = new V3, qQ = new THREE.Quaternion, mm = new THREE.Matrix4, eu = new THREE.Euler(0, 0, 0, 'YXZ'), sc1 = new V3(1, 1, 1);
function tam() { ren.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix() } addEventListener('resize', tam, { signal }); tam();
let raj = .3, rotulo = '', giro = 0, dentro = false, alt = 0; // alt: 0 perto do chão, 1 bem alto (só no voo)
function passo(dt, t) {
  // rajadas: o mesmo vento move plantas, moinho, folhas, fumaça e som
  const w = .32 + .26 * Math.sin(t * .23) + .2 * Math.sin(t * .61 + 1) + .14 * Math.sin(t * 1.37 + 2); raj = lim(w, .05, 1); U.tempo.value = calmo ? 0 : t; U.rajada.value = calmo ? 0 : raj;
  if (modo === 'andar') {
    let x = mv[0], z = mv[1]; x += (tecla.KeyD || 0) - (tecla.KeyA || 0); z += (tecla.KeyS || tecla.ArrowDown || 0) - (tecla.KeyW || tecla.ArrowUp || 0); P.yaw += ((tecla.ArrowLeft || 0) - (tecla.ArrowRight || 0)) * dt * 2; const l = Math.hypot(x, z); if (l > 1) { x /= l; z /= l } const v = (tecla.ShiftLeft || tecla.ShiftRight ? 6.5 : 3.3) * (joy && l > .95 ? 1.2 : 1), s = Math.sin(P.yaw), c = Math.cos(P.yaw), ax = P.x, az = P.z, n = Math.max(1, Math.ceil(v * dt / .12));
    for (let i = 0; i < n; i++) { andar(P, (x * c + z * s) * v * dt / n, (-x * s + z * c) * v * dt / n); colidir() }
    const [g, pt] = piso(P.x, P.z, P.y); if (tecla.Space && !P.ar) { P.vy = 4.2; P.ar = 1 } if (relevo && !P.ar && P.y - g > .6) { P.ar = 1; P.vy = 0 } if (P.ar) { P.vy -= 12 * dt; P.y += P.vy * dt; if (P.y <= g) { P.y = g; P.ar = 0; som.passo(pt || 'terra') } } else P.y += (g - P.y) * Math.min(1, dt * 12);
    const and = Math.hypot(P.x - ax, P.z - az), a0 = Math.floor(P.passo / PI); P.passo += and * 2.1; if (Math.floor(P.passo / PI) !== a0 && !P.ar) som.passo(pt || (estrada(P.x, P.z) < .2 ? 'terra' : 'grama'));
    qP.set(P.x, P.y + 1.62 + (calmo ? 0 : Math.abs(Math.sin(P.passo)) * .035), P.z); qQ.setFromEuler(eu.set(P.pitch, P.yaw, 0)); dentro = cava ? pt === 'pedra' && P.z < -23.4 : !!pt && P.y > -.1 && !/varanda/.test(pt) && coberto.some(f => { const dx = P.x - f.x, dz = P.z - f.z; return f.hx * f.hz > (D.dentro ?? 5.2) && Math.abs(dx * f.c - dz * f.s) < f.hx && Math.abs(dx * f.s + dz * f.c) < f.hz });
    perto = null; let bd = 9; for (const o of D.uses) { if (!o.r || o.npc && !ajustes.npc[o.npc] || o.k === 'falar' && !dyn.balcao.on && P.y < .6) continue; const dx = o.p[0] - P.x, dz = o.p[2] - P.z, d = Math.hypot(dx, dz); if (d < o.r && d < bd && (-dx * s - dz * c) / (d || 1) > .45) { bd = d; perto = o } }
  } else if (modo === 'voar') {
    const lado = lim(mv[0] + (tecla.KeyD || 0) - (tecla.KeyA || 0), -1, 1), frente = lim(-mv[1] + (tecla.KeyW || tecla.ArrowUp || 0) - (tecla.KeyS || tecla.ArrowDown || 0), -1, 1), sobe = (tecla.Space || 0) - (tecla.KeyC || 0); P.yaw += ((tecla.ArrowLeft || 0) - (tecla.ArrowRight || 0)) * dt * 2;
    const s = Math.sin(P.yaw), c = Math.cos(P.yaw), cp = Math.cos(P.pitch), sp = Math.sin(P.pitch), alto = noContorno(P.x, P.z) && P.y < 1.5 ? 0 : Math.max(0, P.y - altura(P.x, P.z)); vv.set(-s * cp * frente + c * lado, sp * frente + sobe, -c * cp * frente - s * lado); if (vv.lengthSq() > 1) vv.normalize();
    velV += ((vv.lengthSq() ? 1 : 0) - velV) * Math.min(1, dt * 6); const v = (5 + Math.min(14, alto * .45)) * (tecla.ShiftLeft || tecla.ShiftRight ? 2.6 : 1) * velV * dt, n = Math.max(1, Math.ceil(v / .3)); for (let i = 0; i < n; i++) voar(vv.x * v / n, vv.y * v / n, vv.z * v / n);
    perto = null; dentro = cava ? noContorno(P.x, P.z) && P.y < 1.5 && P.z < -23.4 : P.y < 1.4 && coberto.some(f => { const dx = P.x - f.x, dz = P.z - f.z; return !/varanda/.test(f.t) && f.hx * f.hz > (D.dentro ?? 5.2) && Math.abs(dx * f.c - dz * f.s) < f.hx && Math.abs(dx * f.s + dz * f.c) < f.hz });
    alt += (lim((alto - 3) / 26, 0, 1) - alt) * Math.min(1, dt * 3); qP.set(P.x, P.y + 1.62, P.z); qQ.setFromEuler(eu.set(P.pitch, P.yaw, 0))
  } else { perto = null; dentro = false; const s = Math.sin(O.a), c = Math.cos(O.a), kx = (tecla.KeyD || 0) - (tecla.KeyA || 0), kz = (tecla.KeyS || 0) - (tecla.KeyW || 0); if (kx || kz) mover(-kx * dt * 260, -kz * dt * 260); const V = modo === 'intro' ? C.intro : null, d = (V || C.aerea).dist * O.zoom, e = V ? V.e : O.e, a = V ? V.a : O.a, [ax, ay, az] = (V || C.aerea).alvo; alvo.set(O.x + ax, ay, O.z + az); qP.set(alvo.x + d * Math.cos(e) * Math.sin(a), alvo.y + d * Math.sin(e), alvo.z + d * Math.cos(e) * Math.cos(a)); mm.lookAt(qP, alvo, Ey); qQ.setFromRotationMatrix(mm) }
  sub += ((cava && dentro ? 1 : 0) - sub) * Math.min(1, dt * 2.2); const muda = clima.passo(dt, t); if (cava) { U.nevoa.value.setRGB(...clima.luz.nevoa).lerp(nevoaDentro, sub); U.fundo.value.set(...clima.luz.fundo).multiplyScalar(1 - sub) }
  if (muda || !pintado) pintar();
  const solto = modo === 'andar' || modo === 'voar', a1 = modo === 'voar' ? alt : 0, A = cam.aspect, fv = solto ? (A < 1 ? 76 : 68) : lim(2 * Math.atan(.44 / A) * 180 / PI, 38, 66), fd = solto ? (clima.dens + (clima.densAerea * 1.15 - clima.dens) * a1) * (1 - sub) + (C.densDentro ?? 0) * sub : clima.densAerea / Math.max(.6, O.zoom); tw = Math.min(1, tw + dt / 1.6); const k = tw * tw * (3 - 2 * tw);
  if (de && tw < 1) { cam.position.lerpVectors(de.p, qP, k); cam.quaternion.slerpQuaternions(de.q, qQ, k); cam.fov = de.f + (fv - de.f) * k; U.dens.value = de.d + (fd - de.d) * k } else { cam.position.copy(qP); cam.quaternion.copy(qQ); cam.fov = fv; U.dens.value = fd } cam.updateProjectionMatrix(); cena.fog.density = U.dens.value; U.olho.value.copy(cam.position); U.mao.value.set(P.x, P.y + 1.7, P.z, solto ? (C.mao + ((C.maoDentro ?? C.mao) - C.mao) * sub) * k : 0);
  U.expo.value += ((solto ? 1 + (C.expoAerea - 1) * a1 : C.expoAerea) - U.expo.value) * Math.min(1, dt * 3); telhado.visible = tel; const lb = perto ? perto.t[(dyn[perto.k] ? dyn[perto.k].on : perto.k === 'farois' ? farois : perto.k === 'gerador' ? energia : 0)] + (toque ? '' : ' (E)') : ''; if (lb !== rotulo) { rotulo = lb; $('use').textContent = lb; $('use').hidden = !lb }
  for (const n in dyn) { const o = dyn[n]; if (n === 'vagonete') { const L = VG.v.length - 1, a = o.a; o.a += Math.sign(o.on - o.a) * Math.min(Math.abs(o.on - o.a), dt * .3); const w = o.a * o.a * (3 - 2 * o.a) * L, i = Math.min(L - 1, Math.floor(w)), p = VG.v[i], q = VG.v[i + 1], f = w - i; o.g.position.set(p[0] + (q[0] - p[0]) * f, .0, p[1] + (q[1] - p[1]) * f); o.g.rotation.y = Math.atan2(q[0] - p[0], q[1] - p[1]); VG.c.x = VG.u.p[0] = o.g.position.x; VG.c.z = VG.u.p[2] = o.g.position.z; if (a !== o.a) o.g.position.y = .008 * Math.sin(t * 40); const m = nos.vagonete.material.uniforms.fixa.value, k = lim((-22 - o.g.position.z) / 3, 0, 1); m.set(.5 * (1 - k) + .04, .24 * k * U.energia.value, .1 * k); continue } if (n === 'rotor') { giro -= (calmo ? 0 : .15 + raj * 1.5) * dt; o.g.rotation.z = giro; continue } if (n === 'escoras') { o.g.visible = dyn.balcao.a > .93; continue } if (n === 'fole') { fole = Math.max(0, fole - dt * 1.3); o.g.rotation.x = -.1 + .26 * Math.sin(fole * PI); continue } const f = o.on - o.a; if (f) o.a += Math.sign(f) * Math.min(Math.abs(f), dt * 1.5); const e = o.a * o.a * (3 - 2 * o.a), folga = calmo ? 0 : .025 * raj * Math.sin(t * 1.7 + o.d.p[0]) * o.a; o.g.rotation[o.d.eixo ?? 'y'] = o.d.c + (o.d.o - o.d.c) * e + (o.d.eixo ? 0 : folga) }
  ft += (farois - ft) * Math.min(1, dt * 10); U.farol.value = ft < .01 ? 0 : ft * 2.4; farH.material.opacity = .8 * ft; chama = Math.max(0, chama - dt * .45);
  const f = calmo ? 1 : 1 + .1 * Math.sin(t * 9) + .07 * Math.sin(t * 17.3), fk = 1 + chama * 1.1; U.cFogo.value.setRGB(...clima.luz.fogo).multiplyScalar(fk); U.energia.value += (energia - U.energia.value) * Math.min(1, dt * (energia ? 2.5 : 6)); if (cava) U.cLamp.value.setRGB(...clima.luz.lamp.map((v, i) => v + (C.lampDentro[i] - v) * sub)).multiplyScalar(U.energia.value * (energia && U.energia.value < .9 && !calmo ? .6 + .4 * Math.sin(t * 40) : 1)); fogoH.material.opacity = FG ? Math.min(1, .42 * f * fk) : 0; halos.forEach((h, i) => h.material.opacity = .4 * clima.halo * (h.userData.eletrico ? U.energia.value : 1) * (calmo ? 1 : 1 + .07 * Math.sin(t * 7 + i * 2)));
  for (const m of chamas) { const u = m.userData; if (u.longe && !(m.visible = Math.hypot(m.position.x - cam.position.x, m.position.z - cam.position.z) < u.longe)) continue; const q = u.s * (.75 + (calmo ? 0 : .32 * Math.sin(t * 8 + u.o))) * (1 + chama * .7); m.scale.set(u.s, q, u.s); m.position.y = u.y + .35 * q; m.rotation.y = t + u.o }
  if (FG) { const fp = faisca.geometry.attributes.position; brasas.forEach((s, i) => { s.t += dt; if (s.t > 1.5 && !calmo && Math.random() < dt * .25) { s.t = 0; s.p.set(FG.p[0] + R(-.25, .25), FG.p[1] + .2, FG.p[2] + R(-.25, .25)); s.v.set(R(-.2, .5), R(.5, 1.2), R(-.2, .5)) } if (s.t > 0 && s.t < 1.5) { s.p.addScaledVector(s.v, dt); s.v.y -= dt * .7; fp.setXYZ(i, s.p.x, s.p.y, s.p.z) } else fp.setXYZ(i, 0, -9, 0) }); fp.needsUpdate = true }
  for (const m of fumo) { const FU = m.userData.de, q = calmo ? m.userData.t : (m.userData.t + t * .05) % 1, v = .5 + raj * .8, vila = +(D.som === 'aldeia'); m.position.set(FU[0] + q * q * 4.5 * v + Math.sin(q * 9) * .4 * q, FU[1] + .1 + q * 7.5, FU[2] + q * q * 2 * v + Math.cos(q * 7) * .5 * q); m.scale.setScalar(vila ? .3 + q * 1.5 : .55 + q * 2.6); m.rotation.set(q * 3, q * 5, 0); m.material.opacity = (vila ? .34 : .6) * Math.min(1, q * 9) * (1 - q) }
  for (const m of nevoas) { m.position.x = m.userData.x + (calmo ? 0 : Math.sin(t * .07 + m.userData.o) * 5); m.material.opacity = clima.bruma * (solto ? 1 - sub : .6); m.visible = m.material.opacity > .004 }
  folhas.visible = solto && !dentro && a1 < .5; if (folhas.visible) { fo.forEach((q, i) => { q.p.x += dt * (.4 + raj * 4.2) * q.v; q.p.z += dt * (.2 + raj * 1.8) * q.v; q.p.y += dt * (Math.sin(t * 2 + q.r) * .8 * raj - .28); if (q.p.y < P.y - 1.5 || Math.abs(q.p.x - P.x) > 15 || Math.abs(q.p.z - P.z) > 15) q.p.set(P.x + R(-14, 9), P.y + R(.4, 5), P.z + R(-14, 12)); M.compose(q.p, Q.setFromEuler(eu.set(t * 3 * q.v + q.r, t * 2 + q.r, 0)), sc1); folhas.setMatrixAt(i, M) }); folhas.instanceMatrix.needsUpdate = true }
  if (vida) vida.passo(dt, t, ajustes.npc, dentro);
  som.quadro(P, P.yaw, raj, dentro, !solto)
}
for (const n of { fazenda: ['celeiro_a', 'celeiro_b'], mata: ['balcao'], aldeia: C.abertos }[id] ?? []) dyn[n].on = dyn[n].a = 1; // começam abertos
return {
  id, C, D, P, O, get modo() { return modo }, dyn, cols, cena, cam, passo, piso, colidir, andar, irPara, irModo, mostrarTelhado, ren, som, vida, naMina, clima, mudarClima,
  estado: () => ({ mapa: id, P: { ...P }, on: Object.fromEntries(Object.entries(dyn).map(([n, o]) => [n, o.on])), farois, energia, modo, npc: { ...ajustes.npc }, hora: ajustes.hora, nevoa: ajustes.nevoa, chuva: ajustes.chuva }),
  restaurar(d) { Object.assign(P, d.P); for (const n in d.on || {}) if (dyn[n]) dyn[n].on = dyn[n].a = d.on[n]; farois = d.farois || 0; energia = d.energia ?? 1; Object.assign(ajustes.npc, d.npc); rotNpc(); ajustes.hora = d.hora ?? null; ajustes.nevoa = d.nevoa ?? null; ajustes.chuva = d.chuva ?? null; clima.mudar(1); rotClima(); if (d.modo && d.modo !== 'intro') { irModo(d.modo); som.ligar(D, false); rotSom() } },
  fechar() { fim.abort(); som.fechar(); clima.fechar(); clearTimeout(ht); if (document.pointerLockElement) document.exitPointerLock(); gltf.scene.traverse(o => o.geometry?.dispose()); cena.traverse(o => { o.geometry?.dispose(); if (o.dispose) o.dispose(); for (const m of [o.material].flat()) if (m) { m.map?.dispose(); m.dispose() } }); soltar.forEach(t => t.dispose()) }
}
}

/* ---------- menu de mapas ---------- */
const painel = { bar: 0, list: 0, dot: 0, stick: 0, use: 0, hint: 0, cfg: 0, npc: 0, voo: 0 };
function menuMapas() { if (atual) { atual.fechar(); atual = null; window.__mapa = null } ren.setClearColor(0x14191c); ren.clear(); for (const k in painel) $(k).hidden = true; $('start').hidden = true; $('menu').hidden = false; $('menu').querySelector('button').focus({ preventScroll: true }) }
async function abrir(id, d) {
  const C = MAPAS[id]; $('menu').hidden = true; $('start').hidden = false; $('titulo').textContent = C.nome; $('msg').textContent = 'Carregando o mapa…'; $('go').hidden = true; $('outro').hidden = true; $('load').hidden = false; $('load').firstChild.style.width = 0; $('go').textContent = C.botao;
  try { atual = await montar(id) } catch (e) { $('outro').hidden = false; throw e }
  window.__mapa = atual; if (d && d.P) atual.restaurar(d); $('load').hidden = true; $('msg').textContent = C.texto; $('go').hidden = false; $('outro').hidden = false
}
for (const [id, C] of Object.entries(MAPAS)) { const b = $('ir-' + id); b.querySelector('b').textContent = C.nome; b.querySelector('span').textContent = C.resumo; b.onclick = () => abrir(id) }
$('mapas').onclick = $('outro').onclick = menuMapas;

let ult = performance.now(), qn = 0, qt = 0;
function quadro(n) {
  requestAnimationFrame(quadro); const dt = Math.min(.05, (n - ult) / 1000); qt += n - ult; ult = n; if (!atual) { qn = qt = 0; return }
  atual.passo(dt, n / 1000); ren.render(atual.cena, atual.cam);
  if (++qn === 60) { const ms = qt / 60; if (ms > 30 && dpr > 1 && !document.hidden) { dpr = Math.max(1, dpr - .25); ren.setPixelRatio(dpr); ren.setSize(innerWidth, innerHeight, false) } qn = qt = 0 } // aparelho lento: baixa a resolução aos poucos
}
requestAnimationFrame(quadro);
const boot = d => { if (d && d.mapa && MAPAS[d.mapa]) abrir(d.mapa, d); else { $('start').hidden = true; $('menu').hidden = false } };
const hot = window.claude && window.claude.hot; if (hot && hot.snapshot) hot.snapshot(() => atual ? atual.estado() : {});
if (hot && hot.ready) hot.ready(boot); else boot(hot && hot.data);
