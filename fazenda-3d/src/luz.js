// Material único do mapa. A luz foi calculada no Blender e gravada em 3 canais:
// R = sol ou lua e céu, G = lampiões e janelas, B = fogo. Aqui só damos cor e tremulação a cada canal.
import * as THREE from 'three';
export const U = {
  tex: { value: null }, luz: { value: null }, luzChao: { value: null }, chao: { value: null }, ext: { value: 34 }, tempo: { value: 0 }, rajada: { value: .3 },
  cLua: { value: new THREE.Color(1.25, 1.62, 2.0) }, cLamp: { value: new THREE.Color(3.1, 2.25, 1.35) }, cFogo: { value: new THREE.Color(5.2, 2.3, .85) },
  nevoa: { value: new THREE.Color(0x22333f) }, dens: { value: .02 }, expo: { value: 1 }, fundo: { value: new THREE.Vector3() }, vidro: { value: new THREE.Vector4() }, molha: { value: 0 }, energia: { value: 1 }, mao: { value: new THREE.Vector4(0, 0, 0, 0) }, farol: { value: 0 }, farolP: { value: new THREE.Vector3() }, farolD: { value: new THREE.Vector3(1, 0, 0) }, olho: { value: new THREE.Vector3() }
};
const VS = `precision highp float;precision highp sampler2D;
in vec3 position;in vec3 normal;in vec2 uv;
#ifdef ASSADA
in vec2 uv1;
#endif
in vec4 color;
#ifdef INST
in mat4 instanceMatrix;
#endif
#ifdef LUZI
in vec3 iCor,iLuz;
#endif
uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform float tempo,rajada,ext;uniform vec3 olho;
out vec3 vI;out vec2 vUv,vL;out vec4 vC;out vec3 vN,vP;out float vH;
void main(){vec4 p=vec4(position,1.);vec3 n=normal;vL=vec2(0.);vH=position.y;
#ifdef INST
 mat4 im=modelMatrix*instanceMatrix;vec3 raiz=im[3].xyz;p=im*p;n=mat3(im)*n;vL=(raiz.xz+ext)/(2.*ext);
 float h=max(0.,p.y-raiz.y);
 #ifdef VENTO
 float f=tempo*VENTO_V-raiz.x*.35-raiz.z*.2;float s=(sin(f)*.6+sin(f*2.3+raiz.z)*.3+.45)*(.25+rajada*1.1)*VENTO*h*h;
 p.x+=s;p.z+=s*.45+sin(f*3.1+position.y*4.)*.12*VENTO*h*rajada;
 #endif
#else
 p=modelMatrix*p;n=mat3(modelMatrix)*n;
 #ifdef ASSADA
 vL=uv1;
 #endif
#endif
 vUv=uv;vC=color;vI=vec3(0.);
#ifdef LUZI
 vI=iLuz;if(abs(color.a*255.-5.)<.5)vC.rgb*=iCor;
#endif
 vN=normalize(n);vP=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`;
const FS = `precision highp float;precision highp sampler2D;precision mediump sampler2DArray;
in vec3 vI;in vec2 vUv,vL;in vec4 vC;in vec3 vN,vP;in float vH;out vec4 cor;
uniform sampler2DArray tex;uniform sampler2D luz,luzChao,chao;uniform vec3 cLua,cLamp,cFogo,nevoa,fixa,olho,farolP,farolD;uniform float dens,tempo,farol,expo,energia;uniform vec4 mao,vidro;uniform vec3 fundo;uniform float molha;
void main(){float cam=floor(vC.a*255.+.5);float trem=1.+.035*sin(tempo*7.+vP.x)+.03*sin(tempo*13.7+vP.z*2.);float ftrem=1.+.09*sin(tempo*9.)+.07*sin(tempo*17.3)+.05*sin(tempo*31.);
 vec3 c;
 if(cam>14.5){c=vC.rgb*(.95+.05*trem);
  // vidraças: a azulada mostra o céu lá fora; a amarela, acesa à noite, vira vidro de dia
  if(vC.b>vC.r&&vC.b<.45&&vC.b>.1)c=mix(c,vidro.rgb,vidro.w);else if(abs(vC.r-1.)+abs(vC.g-.7804)+abs(vC.b-.3529)<.012)c=mix(c,vidro.rgb*.5,vidro.w*.85);}
 else if(cam>13.5)c=vC.rgb*mix(vec3(.16,.17,.18),vec3(.97+.03*trem),energia);
 else{vec3 alb=vC.rgb,l;
 #ifdef CHAO
  #ifdef CAVA
   // paredões: rocha projetada de lado; pisos: pintura do chão vista de cima
   vec3 aN=abs(vN);vec2 lado=(aN.x>aN.z?vP.zy:vP.xy)/3.2;float plano=smoothstep(.74,.9,vN.y);
   alb=mix(vC.rgb*texture(tex,vec3(lado,12.)).rgb*1.08,texture(chao,vL).rgb*1.08*texture(tex,vec3(vP.xz*.4,0.)).rgb,plano);
  #else
  alb=texture(chao,vec2(vL.x,vL.y)).rgb*vC.rgb*1.1*texture(tex,vec3(vP.xz*.55,0.)).rgb;
  #endif
  l=texture(luzChao,vL).rgb;
 #else
  alb*=texture(tex,vec3(vUv,cam)).rgb;
  #ifdef ASSADA
   l=texture(luz,vL).rgb;
  #else
   #ifdef LUZI
    l=vI;l.r*=.6+.4*max(vN.y,0.)+.35*max(dot(vN,normalize(vec3(.62,.6,.5))),0.);l.gb*=.8+.2*vN.y;
   #elif defined(INST)
    l=texture(luzChao,clamp(vL,0.01,.99)).rgb;l=vec3(max(l.r,.36)*(.62+.38*max(vN.y,0.)+.3*max(dot(vN,normalize(vec3(-.55,.6,-.42))),0.)),l.gb);
   #else
    l=fixa*(.7+.3*vN.y);
   #endif
  #endif
 #endif
  l*=l;l*=4.;// gravada em raiz quadrada, máximo 4
  float fora=smoothstep(.03,.3,l.r);
  #if defined(CHAO)||defined(INST)
   alb*=1.-.3*molha*fora;
  #endif
  vec3 L=fundo*(.72+.28*vN.y)+cLua*l.r+cLamp*l.g*trem+cFogo*l.b*ftrem;
  vec3 d=mao.xyz-vP;float q=dot(d,d);L+=vec3(1.1,.8,.5)*mao.w*(.35+.65*max(dot(vN,d)/sqrt(q+.01),0.))/(1.+q*.35);
  if(farol>0.){vec3 e=vP-farolP;float r=length(e);e/=r;float s=smoothstep(.82,.97,dot(e,farolD));L+=vec3(1.2,1.05,.75)*farol*s*(.25+.75*max(-dot(vN,e),0.))*9./(6.+r*r*.5);}
  L*=expo;L=L/(1.+.3*L);c=alb*pow(L,vec3(.4545));
  #ifdef CHAO
   if(molha>0.){vec3 v=normalize(olho-vP);float p=sin(vP.x*1.1+sin(vP.z*.8)*1.6)*sin(vP.z*1.3+sin(vP.x*.7)*1.4),f=pow(1.-max(v.y,0.),3.);c=mix(c,nevoa*1.25,molha*fora*smoothstep(.8,.97,vN.y)*(.1+.6*smoothstep(.35,.6,p))*(.12+.88*f));}
  #endif
 }
 float z=length(vP-olho)*dens;c=mix(nevoa,c,exp(-z*z));cor=vec4(c,1.);}`;
export function material(def = {}, extra = {}) {
  return new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VS, fragmentShader: FS, defines: def, uniforms: { ...U, fixa: { value: new THREE.Vector3(.5, .3, 0) }, ...extra }, side: def.INST ? THREE.DoubleSide : THREE.FrontSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 })
}
