// Vida da mineradora: zumbis (partes repetidas por instância), urubus e vagonete.
import * as THREE from 'three';
import { U, material } from './luz.js';
export function vidaMina({ D, cena, P, nos, geoMetros, piso, andar, colidir, som, luzChao, R, lim, calmo }) {
  const V3 = THREE.Vector3, PI = Math.PI, n = D.zumbis.length;
  // luz em cada posição: na cava vem do mapa de luz do chão; dentro da mina, da soma das lâmpadas próximas
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(luzChao, 0, 0, 256, 256); const px = cx.getImageData(0, 0, 256, 256).data;
  const luzEm = (z, sub, o) => {
    if (sub) { let g = 0, b = 0; for (const [x, y, w, W, k] of D.luzes) { const d = Math.max(1, (z.x - x) ** 2 + (z.z - w) ** 2 + (y - 1.2) ** 2), v = W / (39.5 * d); if (k === 'g') g += v; else b += v } o[0] = .03; o[1] = Math.sqrt(Math.min(4, g) / 4); o[2] = Math.sqrt(Math.min(4, b) / 4) }
    else { const i = lim(Math.floor((z.x + D.extent) / (2 * D.extent) * 256), 0, 255), j = lim(Math.floor((z.z + D.extent) / (2 * D.extent) * 256), 0, 255), q = (j * 256 + i) * 4; o[0] = Math.max(.24, px[q] / 255); o[1] = px[q + 1] / 255; o[2] = px[q + 2] / 255 }
  };
  const zs = D.zumbis.map((z, i) => ({ x: z.p[0], y: z.p[1], z: z.p[2], casa: z.p, raio: z.r, cor: new THREE.Color(z.c), cap: z.h, yaw: R(6.28), alvo: null, pausa: R(4), fase: R(6), vel: 0, braco: 0, preso: 0, geme: R(2, 12), luz: [0, 0, 0], esc: R(.94, 1.06), manco: R(.35, .9), i }));
  const tintaI = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { nevoa: U.nevoa, dens: U.dens, olho: U.olho }, vertexShader: 'precision highp float;in vec3 position;in mat4 instanceMatrix;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP;void main(){vec4 p=instanceMatrix*vec4(position,1.);vP=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}', fragmentShader: 'precision highp float;in vec3 vP;uniform vec3 nevoa,olho;uniform float dens;out vec4 cor;void main(){float z=length(vP-olho)*dens;cor=vec4(mix(nevoa,vec3(.05,.035,.025),exp(-z*z)),1.);}' });
  const partes = {};
  for (const [k, c] of [['corpo', 1], ['cabeca', 1], ['cabelo', 1], ['capacete', 1], ['braco', 2], ['perna', 2]]) {
    const N = n * c, g = geoMetros(nos['z_' + k]), cor = new Float32Array(N * 3), luz = new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3); zs.forEach((z, i) => { for (let j = 0; j < c; j++) z.cor.toArray(cor, (i * c + j) * 3) });
    g.setAttribute('iCor', new THREE.InstancedBufferAttribute(cor, 3)); g.setAttribute('iLuz', luz); const m = new THREE.InstancedMesh(g, material({ INST: 1, LUZI: 1 }), N); m.frustumCulled = false; cena.add(m);
    const l = nos['ink_z_' + k]; if (l) { const a = geoMetros(l), b = new THREE.InstancedBufferGeometry; b.setAttribute('position', a.attributes.position); if (a.index) b.setIndex(a.index); b.setAttribute('instanceMatrix', m.instanceMatrix); b.instanceCount = N; const t = new THREE.LineSegments(b, tintaI); t.frustumCulled = false; cena.add(t) }
    partes[k] = { m, c, luz }
  }
  const raiz = new THREE.Matrix4, corpo = new THREE.Matrix4, A = new THREE.Matrix4, B = new THREE.Matrix4, q = new THREE.Quaternion, e = new THREE.Euler(0, 0, 0, 'YXZ'), p = new V3, um = new V3(1, 1, 1), zero = new THREE.Matrix4().makeScale(0, 0, 0);
  const T = (x, y, z, rx = 0, ry = 0, rz = 0, s = um) => A.compose(p.set(x, y, z), q.setFromEuler(e.set(rx, ry, rz)), s);
  const pe = (k, i, m) => partes[k].m.setMatrixAt(i, m), esc = new V3;
  // urubus em círculos sobre a cava
  const asa = new THREE.BufferGeometry; asa.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, .3, 0, 0, -.35, 1.1, .1, -.05, 1.1, .1, -.05, 0, 0, -.35, .9, .05, -.4, 1.1, .1, -.05, .9, .05, -.4, 1.9, 0, -.45], 3));
  const preto = new THREE.MeshBasicMaterial({ color: 0x1c1613, side: THREE.DoubleSide }), aves = [0, 1, 2, 3, 4].map(i => { const g = new THREE.Group, c = new THREE.Mesh(new THREE.ConeGeometry(.16, 1.2, 5).rotateX(PI / 2), preto), a = new THREE.Mesh(asa, preto), b = new THREE.Mesh(asa, preto); b.scale.x = -1; g.add(c, a, b); cena.add(g); return { g, a, b, r: 13 + i * 4, h: 27 + i * 2.6, v: .16 - i * .012, o: i * 1.7 } });
  // vagonete sobre o trilho
  let grito = 0, alerta = 0;
  return {
    zs, get alerta() { return alerta },
    passo(dt, t, ativo, dentro) {
      alerta = 0; grito -= dt;
      for (const z of zs) {
        const dx = P.x - z.x, dz = P.z - z.z, d = Math.hypot(dx, dz), longe = Math.hypot(z.x - z.casa[0], z.z - z.casa[2]);
        const persegue = ativo && d < (z.segue ? 13 : 8.5) && Math.abs(P.y - z.y) < 1.8 && longe < 17; if (persegue && !z.segue) { if (grito < 0) { som.gemido([z.x, z.y + 1.5, z.z], 1); grito = 1.2 } } z.segue = persegue;
        let quer = 0, rumo = z.yaw;
        if (persegue) { rumo = Math.atan2(dx, dz); quer = d > 1.15 ? 1.25 : 0; alerta = Math.max(alerta, lim((2.6 - d) / 1.5, 0, 1)) }
        else if (z.pausa > 0) { z.pausa -= dt; rumo = z.yaw + Math.sin(t * .4 + z.i) * dt * .6 }
        else { if (!z.alvo) { const a = R(6.28), r = R(z.raio); z.alvo = [z.casa[0] + Math.sin(a) * r, z.casa[2] + Math.cos(a) * r] } const x = z.alvo[0] - z.x, y = z.alvo[1] - z.z; rumo = Math.atan2(x, y); quer = .5; if (Math.hypot(x, y) < .4) { z.alvo = null; z.pausa = R(1, 6) } }
        const dif = Math.atan2(Math.sin(rumo - z.yaw), Math.cos(rumo - z.yaw)); z.yaw += lim(dif, -dt * 2.2, dt * 2.2); z.vel += (quer * (Math.abs(dif) > 1.3 ? .3 : 1) - z.vel) * Math.min(1, dt * 3);
        const v = z.vel * (.75 + .35 * Math.sin(z.fase * 2)) * dt, ax = z.x, az = z.z;
        if (v > 1e-4) { andar(z, Math.sin(z.yaw) * v, Math.cos(z.yaw) * v, false); for (const o of zs) if (o !== z && Math.abs(o.y - z.y) < 2) { const ux = z.x - o.x, uz = z.z - o.z, l = Math.hypot(ux, uz); if (l < .75 && l > .01) { z.x += ux / l * (.75 - l) * .5; z.z += uz / l * (.75 - l) * .5 } } colidir(z, .3); const g = piso(z.x, z.z, z.y)[0]; z.y += (g - z.y) * Math.min(1, dt * 8); if (Math.hypot(z.x - ax, z.z - az) < v * .3) { if ((z.preso += dt) > 1 && !persegue) { z.alvo = null; z.pausa = R(.5, 2); z.preso = 0; z.yaw += R(1.5, 3) } } else z.preso = 0 }
        z.fase += z.vel * dt * 3.4; z.braco += ((persegue ? 1 : 0) - z.braco) * Math.min(1, dt * 2.5); if ((z.geme -= dt) < 0) { z.geme = R(7, 20); if (d < 26) som.gemido([z.x, z.y + 1.5, z.z], persegue ? .9 : .5) }
        const f = z.fase, i = z.i, ta = calmo ? 0 : t, passoA = Math.min(1, z.vel * 1.6) * .5, cai = Math.sin(f) * .09 + .05 * Math.sin(ta * .9 + i), agarra = z.braco * (d < 1.8 ? Math.sin(ta * 9) * .16 : 0);
        raiz.compose(p.set(z.x, z.y + (.9 - Math.abs(Math.sin(f)) * .035) * z.esc, z.z), q.setFromEuler(e.set(0, z.yaw, cai * .6)), esc.setScalar(z.esc));
        corpo.multiplyMatrices(raiz, T(0, 0, 0, .12 + z.braco * .16, Math.sin(f) * .1, cai)); pe('corpo', i, corpo);
        B.multiplyMatrices(corpo, T(0, .72, .07, -.05 + .1 * Math.sin(ta * .7 + i * 2), .25 * Math.sin(ta * .5 + i), .32 * Math.sin(i * 2.3) + .1 * Math.sin(f))); pe('cabeca', i, B); pe('cabelo', i, z.cap ? zero : B); pe('capacete', i, z.cap ? B : zero);
        for (const s of [0, 1]) { const l = s ? 1 : -1; B.multiplyMatrices(corpo, T(l * .27, .54, .04, -.25 - z.braco * (1.15 + l * .12) + Math.sin(f + (s ? 0 : PI)) * .22 + agarra * l, 0, l * (.1 - z.braco * .08))); pe('braco', i * 2 + s, B); B.multiplyMatrices(raiz, T(l * .1, 0, 0, Math.sin(f + (s ? PI : 0)) * passoA * (s ? z.manco : 1), 0, l * .03)); pe('perna', i * 2 + s, B) }
        luzEm(z, piso(z.x, z.z, z.y)[1] === 'pedra', z.luz); for (const k in partes) { const o = partes[k]; for (let j = 0; j < o.c; j++) o.luz.array.set(z.luz, (i * o.c + j) * 3) }
      }
      for (const k in partes) { partes[k].m.instanceMatrix.needsUpdate = true; partes[k].luz.needsUpdate = true }
      const ta = calmo ? 0 : t; for (const a of aves) { const w = ta * a.v + a.o; a.g.visible = !dentro; a.g.position.set(Math.sin(w) * a.r, a.h + Math.sin(ta * .3 + a.o) * 1.5, Math.cos(w) * a.r - 6); a.g.rotation.set(0, w + PI / 2, -.25, 'YXZ'); const b = Math.max(0, Math.sin(ta * .5 + a.o * 3)) ** 6 * Math.sin(ta * 9) * .5 + .12; a.a.rotation.z = b; a.b.rotation.z = -b }
    }
  }
}
