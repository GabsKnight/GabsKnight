// Hora do dia, névoa e chuva. A luz já vem assada em canais: mudar a hora é só mudar a cor de cada canal, sem recalcular sombras.
// A chuva inteira se move na placa de vídeo: dois desenhos, nenhum laço por gota.
import * as THREE from 'three';
import { U } from './luz.js';
const HORAS = ['dia', 'tarde', 'noite'];
export function criarClima({ C, D, cena, ren, nos, cava, relevo, toque, calmo, ajustes, brilhoT }) {
  const rgb = h => [(h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255], mis = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t), vez = (a, k) => a.map(v => v * k);
  const hora = () => ajustes.hora ?? C.hora, nevoa = () => ajustes.nevoa ?? C.comNevoa, chuva = () => ajustes.chuva ?? !!C.comChuva;
  function destino() {
    const h = C.horas[hora()], n = nevoa() ? 1 : 0, c = chuva() ? 1 : 0, cinza = a => { const m = a[0] * .3 + a[1] * .5 + a[2] * .2; return mis(a, [m * .82, m * .88, m * .94], .7 * c) };
    return {
      nevoa: cinza(rgb(h.nevoa)), baixo: cinza(rgb(h.baixo)), alto: mis(rgb(h.alto), cinza(rgb(h.baixo)), .85 * c), clarao: rgb(h.clarao), astro: rgb(h.astro), longe: vez(rgb(h.longe ?? h.nevoa), 1 - .2 * c),
      lua: vez(cinza(h.luzes[0]), 1 - .3 * c), lamp: h.luzes[1], fogo: h.luzes[2], fundo: vez(cinza(h.fundo), 1 - .1 * c), vidro: cinza(rgb(h.vidro ?? 0)), tom: vez(rgb(h.tom ?? 0xffffff), 1 - .15 * c), dir: h.dir,
      um: [h.forca * (1 - .85 * c), h.vidro ? 1 : 0, (h.estrelas ?? 0) * (1 - c), C.dens[n] * (1 + .35 * c), C.densAerea[n] * (1 + .3 * c), C.bruma.op * n, c, h.halo ?? 1, 1 - c]
    }
  }
  let A = destino(), B = A, parado = true;
  /* céu, astro, estrelas e chão distante */
  const u = k => ({ value: new THREE.Vector3(...A[k]) }), un = { baixo: u('baixo'), alto: u('alto'), clarao: u('clarao'), dir: u('dir'), longe: u('longe'), forca: { value: 0 } };
  const ceu = new THREE.Mesh(new THREE.IcosahedronGeometry(220, 3), new THREE.ShaderMaterial({ uniforms: un, side: THREE.BackSide, depthWrite: false, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 d;uniform vec3 baixo,alto,clarao,dir;uniform float forca;void main(){vec3 n=normalize(d);float b=${cava ? '1.' : 'clamp((n.y+.04)/.2,0.,1.)'};gl_FragColor=vec4(mix(mix(baixo,alto,clamp(n.y*1.7,0.,1.)),clarao,forca*pow(max(0.,dot(n,normalize(dir))),7.)*b)+fract(sin(dot(gl_FragCoord.xy,vec2(12.9,78.2)))*43758.5)/255.,1.);}` })); ceu.renderOrder = -2; cena.add(ceu);
  const astro = new THREE.Mesh(new THREE.IcosahedronGeometry(C.raioAstro, 1), new THREE.MeshBasicMaterial({ fog: false, transparent: true })); cena.add(astro);
  const pe = []; for (let i = 0; i < 420; i++) { const a = Math.random() * 6.283, y = .06 + Math.random() * .94, r = Math.sqrt(1 - y * y); pe.push(r * Math.cos(a) * 200, y * 200, r * Math.sin(a) * 200) }
  const estrelas = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pe, 3)), new THREE.PointsMaterial({ map: brilhoT, color: 0xdfe9f2, size: 2.6, transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending })); estrelas.renderOrder = -1; cena.add(estrelas);
  if (!cava) { // se desfaz na névoa
    const p = [], T_ = [], y = relevo ? -.03 : -.3, R = [D.extent, D.extent + 26, D.extent + 61, 210], T = [.12, .55, 1, 1];
    for (let i = 0; i < 3; i++) for (let s = 0; s < 4; s++) { const c = [1, 0, -1, 0][s], e = [0, 1, 0, -1][s], q = [[-R[i], R[i], T[i]], [R[i], R[i], T[i]], [R[i + 1], R[i + 1], T[i + 1]], [-R[i + 1], R[i + 1], T[i + 1]]]; for (const n of [0, 2, 1, 0, 3, 2]) { const [x, z, t] = q[n]; p.push(x * c - z * e, y, x * e + z * c); T_.push(t) } }
    const g = new THREE.BufferGeometry; g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('t', new THREE.Float32BufferAttribute(T_, 1));
    cena.add(new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { longe: un.longe, nevoa: U.nevoa, dens: U.dens, olho: U.olho }, vertexShader: 'attribute float t;varying float k;varying vec3 p;void main(){k=t;p=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fragmentShader: 'varying float k;varying vec3 p;uniform vec3 longe,nevoa,olho;uniform float dens;void main(){float z=length(p-olho)*dens;gl_FragColor=vec4(mix(nevoa,longe,(1.-k)*exp(-z*z)),1.);}' })))
  }
  /* chuva: criada só quando é ligada pela primeira vez */
  let gotas = null, respingos = null, topo = null, inten = 0; const desl = new THREE.Vector3, cor = { value: new THREE.Vector3 }, forcaC = { value: 0 }, tempo = { value: 0 }, CX = [26, 16, 26];
  function criarChuva() {
    // foto das alturas vista de cima, tirada uma vez: diz onde há telhado, para não chover dentro
    const N = 512, E = D.extent, mA = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: 'varying float y;void main(){vec4 p=modelMatrix*vec4(position,1.);y=p.y;gl_Position=projectionMatrix*viewMatrix*p;}', fragmentShader: 'varying float y;void main(){float h=clamp((y+4.)/84.,0.,.999)*255.;gl_FragColor=vec4(floor(h)/255.,fract(h),0.,1.);}' }), s = new THREE.Scene, c = new THREE.OrthographicCamera(-E, E, E, -E, 1, 200);
    topo = new THREE.WebGLRenderTarget(N, N, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false }); c.position.set(0, 100, 0); c.up.set(0, 0, -1); c.lookAt(0, 0, 0);
    for (const n of ['mapa', 'roof', 'chao', 'chao_teto', ...(D.assadas ?? [])]) if (nos[n]) { nos[n].updateWorldMatrix(true, false); const m = new THREE.Mesh(nos[n].geometry, mA); m.matrixAutoUpdate = false; m.matrix.copy(nos[n].matrixWorld); m.frustumCulled = false; s.add(m) }
    const antes = ren.getClearColor(new THREE.Color), alfa = ren.getClearAlpha(); ren.setClearColor(0, 1); ren.setRenderTarget(topo); ren.clear(); ren.render(s, c); ren.setRenderTarget(null); ren.setClearColor(antes, alfa); mA.dispose();
    const comum = { topo: { value: topo.texture }, ext: U.ext, olho: U.olho, desl: { value: desl }, cor, forca: forcaC, tempo }, ALT = 'uniform sampler2D topo;uniform float ext,tempo;uniform vec3 olho,desl;float alt(vec2 p){vec2 u=vec2(p.x+ext,ext-p.y)/(2.*ext);if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)return 0.;vec4 t=textureLod(topo,u,0.);return (floor(t.r*255.+.5)+t.g)/255.*84.-4.;}';
    const inst = (pos, n, k, vs, fs) => { const g = new THREE.InstancedBufferGeometry, a = new Float32Array(n * k); for (let i = 0; i < a.length; i++) a[i] = Math.random(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('sem', new THREE.InstancedBufferAttribute(a, k)); g.instanceCount = n; const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: comum, transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: vs, fragmentShader: fs })); m.frustumCulled = false; m.renderOrder = 3; cena.add(m); return m };
    gotas = inst([-1, 0, 0, 1, 0, 0, 0, 1, 0], toque ? 900 : 1700, 3, ALT + `attribute vec3 sem;varying float a;void main(){vec3 cx=vec3(${CX.map(v => v + '.').join()}),q=mod(sem*cx+desl-olho+cx*.5,cx)-cx*.5+olho;a=0.;
      if(q.y<alt(q.xz)){gl_Position=vec4(2.,2.,2.,1.);return;}
      vec3 v=vec3(.12,-1.,.05),d=q-olho;float r=length(d);vec3 l=normalize(cross(v,d+1e-3));a=smoothstep(.4,1.6,r)*(1.-smoothstep(9.,13.,r))*(1.-position.y);
      gl_Position=projectionMatrix*viewMatrix*vec4(q+l*position.x*(.005+.0011*r)-v*position.y*.62,1.);}`, 'varying float a;uniform vec3 cor;uniform float forca;void main(){gl_FragColor=vec4(cor,a*.62*forca);}');
    respingos = inst([-1, 0, -1, 1, 0, -1, 1, 0, 1, -1, 0, -1, 1, 0, 1, -1, 0, 1], toque ? 130 : 260, 4, ALT + `attribute vec4 sem;varying vec2 q;varying float f;void main(){float k=tempo*(1.4+sem.z)+sem.w*9.,c=floor(k);f=k-c;q=position.xz;vec2 b=fract(sem.xy+vec2(c*.618,c*.755))*18.,p=mod(b-olho.xz+9.,18.)-9.+olho.xz;float y=alt(p);
      gl_Position=projectionMatrix*viewMatrix*vec4(p.x+q.x*(.03+.13*f),y+.035,p.y+q.y*(.03+.13*f),1.);}`, 'varying vec2 q;varying float f;uniform vec3 cor;uniform float forca;void main(){float r=length(q);float a=smoothstep(.55,.8,r)*(1.-smoothstep(.85,1.,r));if(a<.02)discard;gl_FragColor=vec4(cor,a*(1.-f)*.6*forca);}')
  }
  const V = new THREE.Vector3; let raj = .3;
  function aplicar() {
    const [forca, vidroK, est, , , , , , sol] = A.um; for (const k of ['baixo', 'alto', 'clarao', 'dir', 'longe']) un[k].value.set(...A[k]); un.forca.value = forca;
    U.nevoa.value.setRGB(...A.nevoa); U.cLua.value.setRGB(...A.lua); U.cLamp.value.setRGB(...A.lamp); U.cFogo.value.setRGB(...A.fogo); U.fundo.value.set(...A.fundo); U.vidro.value.set(...A.vidro, vidroK); U.molha.value = A.um[6];
    astro.position.copy(V.set(...A.dir).normalize()).multiplyScalar(185); astro.material.color.setRGB(...A.astro); astro.material.opacity = sol; astro.visible = sol > .02; estrelas.material.opacity = est; estrelas.visible = est > .02;
    cor.value.set(...A.nevoa).multiplyScalar(1.15).addScalar(.13); inten = A.um[6]; forcaC.value = inten; if (inten > .01 && !gotas) criarChuva(); if (gotas) gotas.visible = respingos.visible = inten > .01
  }
  aplicar();
  return {
    HORAS, hora, nevoa, chuva,
    get luz() { return A }, get dens() { return A.um[3] }, get densAerea() { return A.um[4] }, get bruma() { return A.um[5] }, get halo() { return A.um[7] }, get tom() { return A.tom },
    mudar(ja) { B = destino(); parado = false; if (ja || calmo) { A = B; parado = true; aplicar() } },
    passo(dt, t) { // devolve true enquanto as cores estão mudando
      if (inten > .01) { tempo.value = t % 1000; const v = 15 * dt; desl.x = (desl.x + .12 * v) % CX[0]; desl.y = (desl.y - v) % CX[1]; desl.z = (desl.z + .05 * v) % CX[2] }
      if (parado) return false; const k = 1 - Math.exp(-dt * 2.6); let m = 0; const N = {}; for (const n in A) N[n] = A[n].map((v, i) => { const d = B[n][i] - v; m = Math.max(m, Math.abs(d) * (n === 'um' ? 12 : 1)); return v + d * k }); A = N; if (m < .004) { A = B; parado = true } aplicar(); return true
    },
    fechar() { topo?.dispose() }
  }
}
