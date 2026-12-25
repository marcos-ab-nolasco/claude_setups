// ===================== cenaNoite: rastros de estrelas que viram anéis de frases (um túnel de prompts) =====================
// cenaNoite(a, b, { frases: [...], primeira: "...", vira: t, cx, cy, batidas: [t, ...] })
const NOITE = (() => {
  const NL = 40, HL = 4096 / NL;
  const CE = G.prog(G.FV, G.HASH + `in vec2 xy; out vec4 o; uniform sampler2D tp; uniform vec2 C; uniform float est, rotE, lenE, nasce, escE, nj, aura, T; uniform vec3 flu, gan; uniform vec2 gira; uniform vec4 leg; const float NL=40.;
vec2 camada(vec2 d, float q, float fl, int tipo, float rot){
  float r2=max(dot(d,d),1.), x=fl-.5*log(r2)/q; if(x<0.) return vec2(0.); float j=floor(x), fv=x-j; vec4 h=h41(j*7.+float(tipo)*57.+3.); vec2 dx=vec2(1.,0.), dy=vec2(0.,1.);
  float th=mod(atan(-d.x,d.y)+6.2831853,6.2831853), u=th/q, l, ux, a=1.; vec2 gx=vec2(d.x*dx.y-d.y*dx.x,-dot(d,dx))/(r2*q*NL), gy=vec2(d.x*dy.y-d.y*dy.x,-dot(d,dy))/(r2*q*NL);
  if(tipo==0){ float r=rot*(.35+.65*h.x)*(h.y>.5?1.:-1.); if(j<.5) r=rot*.10; l=j<6.5?j:7.+mod(j,7.); ux=(u+r/q-(3.14159265/q-20.)+(j<.5?0.:(h.z-.5)*10.))/40.; a=clamp(nj-j,0.,1.); if(ux<0.||ux>1.) return vec2(0.); }
  else { l=14.+floor(h.x*26.); ux=fract((u+rot*(.5+h.y)/q)/40.+h.z); }
  vec2 uv=vec2(ux,(l+fv)/NL); return vec2(textureGrad(tp,uv,gx,gy).a,clamp(textureLod(tp,uv,4.2).a*2.4,0.,1.))*a; }
void main(){ vec2 d=xy-C; float r=length(d); vec3 c=vec3(0.); float lg=1.-leg.z*exp(-pow(abs(xy.x-${fl(MX)})/leg.x,4.)-pow(abs(xy.y-${fl(MY)})/leg.y,4.));
  c+=vec3(.55,.66,1.)*aura*9000./(9000.+r*r)*.16;
  if(est>0.){ vec2 p=d/escE; float rr=length(p), th=atan(p.y,p.x); const float dr=11.; float ci=floor(rr/dr);
    for(int k=-1;k<=1;k++){ float i=ci+float(k); if(i<0.) continue; for(int j=0;j<3;j++){ vec4 h=h41(i*3.+float(j)+11.); float ri=(i+h.x)*dr; if(h.z*.8+ri/2600.>nasce) continue;
      float e=mod(h.y*6.2831853+rotE-th,6.2831853), L=lenE*(.35+.95*h.z)+2./ri, on=clamp((L-e)*ri*escE+.5,0.,1.), wd=mix(.9,2.5,h.w*h.w), aa=clamp(wd*.5+.5-abs(rr-ri)*escE,0.,1.), f=mix(1.,pow(1.-min(1.,e/L),1.2),.8), cab=exp(-pow(e*ri*escE/4.,2.));
      c+=mix(vec3(.78,.87,1.),vec3(1.,.93,.82),h.x)*on*aa*(f*(.12+.80*pow(h.w,2.))+cab*.6*h.w)*est; } } }
  float lon=smoothstep(60.,210.,r); vec3 S=vec3(0.); float lv=1.;
  if(gan.x>0.){ vec2 k=camada(d,.118,flu.x,0,gira.x); S+=vec3(.965,.955,.94)*gan.x*k.x; lv*=1.-.92*k.y; }
  if(gan.y>0.){ vec2 k=camada(d,.074,flu.y,1,gira.y); S+=vec3(.86,.91,1.)*gan.y*k.x*lv; lv*=1.-.70*k.y; }
  if(gan.z>0.){ vec2 k=camada(d,.046,flu.z,2,-.6*gira.y); S+=vec3(.80,.86,1.)*gan.z*k.x*lv; }
  o=vec4((c+S*lon)*lg,1.); }`);
  function textura(nome, primeira, frases) { const cv = document.createElement("canvas"); cv.width = cv.height = 4096; const x = cv.getContext("2d"); x.fillStyle = "#fff"; x.textBaseline = "middle";
    const por = (s, cx, l, tam, a = 1) => { x.font = `500 ${tam}px ${CFG.fonte}`; x.letterSpacing = -.018 * tam + "px"; x.globalAlpha = a; x.fillText(s, cx, (l + .5) * HL + 3); return x.measureText(s).width; };
    x.font = `500 64px ${CFG.fonte}`; const w0 = x.measureText(primeira).width; por(primeira, 2000 - w0 / 2, 0, 64); let n = 0;
    for (let l = 1; l < 14; l++) { let cx = 60 + 620 * rnd(l, 41), k = 0; while (cx < 3700) { const s = frases[n++ % frases.length]; x.font = `500 64px ${CFG.fonte}`; const w = x.measureText(s).width; if (cx + w > 4040) break; por(s, cx, l, 64); cx += w + 170 + 330 * rnd(l * 17 + k, 42); k++; } }
    for (let l = 14; l < NL; l++) { let cx = 0, k = 0; while (cx < 4096) { const s = frases[Math.floor(rnd(l * 97 + k, 43) * frases.length)]; cx += por(s, cx, l, 74, .55 + .45 * rnd(l * 31 + k, 44)) + 64; k++; } }
    G.setTela(nome, cv); }
  return { CE, textura };
})();
let nNoite = 0;
function cenaNoite(a, b, o) {
  const id = "noite" + nNoite++, tv = o.vira === undefined ? a + (b - a) * .4 : o.vira, C = [o.cx === undefined ? MX : o.cx, o.cy === undefined ? MY : o.cy], bt = o.batidas || [tv, tv + BATIDA * 2, tv + BATIDA * 3], LR = Math.log(120 * UN), emp = (t, t0, v, d = .42) => v * Z.expo(pr(t, t0, t0 + d)), livre = o.livre || [0, 0];
  const flu = (t) => { const x = LR + emp(t, bt[0], 1.7, .5) + .10 * pr(t, bt[0] + .2, bt[1]) + emp(t, bt[1], .62) + emp(t, bt[2], .42) + .55 * Math.max(0, t - bt[1]), y = LR + emp(t, bt[1] - .06, 2.55, .6) + emp(t, bt[2], .40) + .42 * Math.max(0, t - bt[1]), z = LR + emp(t, bt[2] - .08, 2.75, .6) + .30 * Math.max(0, t - bt[2]); return [x / .118, y / .074, z / .046]; };
  cena(a, b, { sombra: 1, prepara: async () => NOITE.textura(id, o.primeira || o.frases[0], o.frases), N: (t) => bt.some((x) => t > x - .05 && t < x + .2) ? 28 : 10, pos: (t) => ({ k: .34 + .32 * Math.max(...bt.map((x) => pulso(t, x, .12))), ...(o.pos ? o.pos(t) : {}) }),
    faz(t, D) { const ac = t - a, u = pr(t, a, tv), p = Math.max(...bt.map((x) => pulso(t, x, .1)));
      D.tela(NOITE.CE, { tp: 0, C, T: t, aura: .8 + 1.4 * p, est: 1.15 * Z.o2(pr(t, a, a + .35)) * (1 - Z.o2(pr(t, bt[0], bt[0] + .24))), rotE: -1.2 + .30 * ac + .75 * ac * ac, lenE: .012 + 1.1 * Math.pow(u, 1.5), nasce: .04 + 1.5 * Z.o2(pr(t, a, a + .8)), escE: UN * (1 + .12 * u) * Math.exp(.9 * Z.o3(pr(t, bt[0], bt[0] + .4))),
        nj: t < bt[0] ? 0 : t < bt[1] ? 1 + (t - bt[0] - .3) / .058 : 99, flu: flu(t), gan: [.95 * pr(t, bt[0], bt[0] + .08), .30 * pr(t, bt[1] - .06, bt[1] + .10), .15 * pr(t, bt[2] - .08, bt[2] + .12)], gira: [.34 * (t - bt[0]), .22 * (t - bt[1])], leg: [livre[0] || 1, livre[1] || 1, livre[0] ? .86 : 0, 0] }, { tex: [G.telas[id]] });
      return PRETO; }, ui: o.ui });
}
