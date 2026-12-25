// ============================================================================
// NUVEM DE FORMAS: um enxame só, do começo ao fim, que vira uma forma depois da outra.
//   const nv = Nuvem(90000);
//   nv.desenha(D, { de: formaA, para: formaB, u: 0..1, poseDe, posePara, ... })
// pose = { x, y, z (px, a partir do centro do quadro), esc, rx, ry, rz (radianos), rolo (giro do rolo) }
// ============================================================================
const DIST = 2600 * UN;                                              // distância da câmera: menor = perspectiva mais forte
const giro3 = (rx = 0, ry = 0, rz = 0) => { const a = Math.cos(rx), b = Math.sin(rx), c = Math.cos(ry), d = Math.sin(ry), e = Math.cos(rz), f = Math.sin(rz);
  return [e * c - f * b * d, f * c + e * b * d, -a * d, -f * a, e * a, b, e * d + f * b * c, f * d - e * b * c, a * c]; };   // por colunas (rz * rx * ry)
function Nuvem(N = 90000) {
  const gl = G.gl, LT = 512, AT = Math.ceil(N / LT), cache = new Map();
  const id = new Float32Array(N * 4); const R = semente(20261217); for (let i = 0; i < N * 4; i++) id[i] = R();
  const V = G.nuvem(N, [[4, id]], `
layout(location=0) in vec4 h;
uniform sampler2D pa, na, pb, nb; uniform mat3 Ra, Rb; uniform vec4 Ta, Tb; uniform vec2 rolo; uniform vec4 eixo1, eixo2;
uniform float u, atraso, ordem, caos, giro, T, deriva, tam, foco, abert, ganho, quente; uniform vec3 luz, cor0, cor1; uniform vec2 ctr; uniform vec4 livre;
out float va; out vec3 vc; flat out float vs;
float io(float x){ x=clamp(x,0.,1.); return x*x*x*(x*(x*6.-15.)+10.); }
vec3 gira(vec3 p, float t, vec2 r, vec4 e1, vec4 e2){ if(t<1.5) return p; vec4 e=t<2.5?e1:e2; float a=t<2.5?r.x:r.y, c=cos(a), s=sin(a); vec2 d=p.xy-e.xy; return vec3(e.xy+vec2(c*d.x-s*d.y,s*d.x+c*d.y),p.z); }
// luz de um ponto com normal: some do lado de trás, difusa + contorno
float acende(vec3 n, vec3 q){ float k=dot(n,n); if(k<.01) return 1.; float f=smoothstep(-.04,.22,q.z); return f*(.16+1.15*max(0.,dot(q,luz))+.95*pow(1.-clamp(q.z,0.,1.),2.2)); }
void main(){
  ivec2 c=ivec2(gl_VertexID%${LT},gl_VertexID/${LT}); vec4 A=texelFetch(pa,c,0), B=texelFetch(pb,c,0), NA=texelFetch(na,c,0), NB=texelFetch(nb,c,0);
  vec3 a=Ra*(gira(A.xyz,NA.w,rolo,eixo1,eixo2)*Ta.w)+Ta.xyz, b=Rb*(gira(B.xyz,NB.w,rolo,eixo1,eixo2)*Tb.w)+Tb.xyz;
  // cada ponto sai na sua hora: parte sorteio, parte ordem no espaço (varre da esquerda para a direita)
  float o=mix(h.w,clamp(A.x/${fl(W)}+.5,0.,1.),ordem), e=io((u*(1.+atraso)-atraso*o)), s=sin(3.14159265*e);
  vec3 p=mix(a,b,e); vec2 d=b.xy-a.xy; p.xy+=vec2(-d.y,d.x)*s*giro*(.35+h.x); vec3 r=normalize(h.xyz-.5); p+=r*caos*s*(.25+h.y); p.xy+=vec2(sin(p.y*.006+T*1.7+h.x*3.),cos(p.x*.006-T*1.3+h.y*3.))*caos*.30*s;
  p+=vec3(sin(T*1.1+h.x*40.),cos(T*.9+h.y*40.),sin(T*.7+h.z*40.))*deriva;
  float k=${fl(DIST)}/(${fl(DIST)}-p.z); vec2 q=ctr+p.xy*k; if(p.z>${fl(DIST * .93)}) k=0.;
  float la=A.w*acende(NA.xyz,Ra*NA.xyz), lb=B.w*acende(NB.xyz,Rb*NB.xyz), br=mix(la,lb,e)*ganho*(1.+quente*s);
  float t=mix(NA.w,NB.w,step(.5,e)); vc=(t>.5&&t<1.5)?cor1:mix(cor0,vec3(1.,.90,.74),.45*h.x);
  // profundidade de campo: fora de foco o ponto cresce e a luz se espalha
  float z0=tam*(.75+.6*h.x*h.x)*k, co=abert*abs(p.z-foco)*k; vs=min(z0+co,160.); br*=(z0*z0)/(vs*vs)*(co>1.?1.25:1.);
  // janela livre: deixa a legenda respirar (x, y, meia largura, meia altura)
  if(livre.z>0.){ vec2 w=(q-livre.xy)/livre.zw; br*=1.-.82*exp(-pow(dot(w*w,w*w),1.)); }
  va=br; if(k<=0.||any(greaterThan(abs(q-vec2(${fl(MX)},${fl(MY)})),vec2(${fl(MX)},${fl(MY)})+vs))) va=0.;
  vs=max(vs,1.3); gl_PointSize=vs+1.; gl_Position=va<=0.?vec4(9.):vec4(q.x/${fl(MX)}-1.,1.-q.y/${fl(MY)},0.,1.); }`,
  `in float va; in vec3 vc; flat in float vs; out vec4 o; void main(){ vec2 p=(gl_PointCoord-.5)*(vs+1.); float r=vs*.5, a=clamp(r-length(p)+.5,0.,1.); o=vec4(vc*va*a,0.); }`);
  const sobe = (arr) => { if (cache.has(arr)) return cache.get(arr); const t = gl.createTexture(), d = new Float32Array(LT * AT * 4); d.set(arr.subarray(0, Math.min(arr.length, d.length))); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, LT, AT, 0, gl.RGBA, gl.FLOAT, d); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); cache.set(arr, { t }); return cache.get(arr); };
  const T4 = (p = {}) => [p.x || 0, p.y || 0, p.z || 0, p.esc === undefined ? 1 : p.esc], R3 = (p = {}) => giro3(p.rx, p.ry, p.rz);
  return { N, sobe, desenha(D, o) {
    const A = o.de, B = o.para || o.de, l = o.luz || [-.45, -.55, .70], m = Math.hypot(...l), pa = o.poseDe, pb = o.posePara || o.poseDe;
    D.pontos(V, { texs: [sobe(A.p), sobe(A.n), sobe(B.p), sobe(B.n)], pa: 0, na: 1, pb: 2, nb: 3, Ra: R3(pa), Rb: R3(pb), Ta: T4(pa), Tb: T4(pb), rolo: o.rolo || [0, 0], eixo1: o.eixo1 || [0, 0, 0, 0], eixo2: o.eixo2 || [0, 0, 0, 0],
      u: o.para ? o.u : 0, atraso: o.atraso === undefined ? .7 : o.atraso, ordem: o.ordem || 0, caos: (o.caos === undefined ? 160 : o.caos) * UN, giro: o.giro === undefined ? .18 : o.giro, T: o.T || 0, deriva: (o.deriva === undefined ? .9 : o.deriva) * UN, tam: (o.tam || 2.6) * UN,
      foco: o.foco || 0, abert: o.abertura || 0, ganho: o.ganho === undefined ? 1 : o.ganho, quente: o.quente || 0, luz: l.map((v) => v / m), cor0: o.cor || BR, cor1: o.destaque || COR, ctr: [MX, MY], livre: o.livre || [0, 0, 0, 0], qtd: o.qtd }); } };
}
// v1.0.0+58bd7c2c2a
