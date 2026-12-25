// ============================================================================
// Motor WebGL2 em luz linear: clipe (cor, vinheta, borda desfocada), formas finas, nuvens de pontos,
// telas cheias próprias, N subquadros (motion blur de verdade) e brilho (bloom). Tudo é função do tempo.
// API de desenho no objeto D (ponto, anel, linha, caixa, brilho, clipe, tela, pontos, copia, letra, img).
// Guia completo em references/motor.md
// ============================================================================
const W = CFG.largura, H = CFG.altura, MX = W / 2, MY = H / 2;
const UN = Math.min(W, H) / 1080;                                    // 1 no 1080x1920 e no 1920x1080: multiplique tamanhos por UN
const fl = (v) => Number.isInteger(v) ? v + "." : String(v);          // número no formato do GLSL
const lin = (c) => c <= .04045 ? c / 12.92 : Math.pow((c + .055) / 1.055, 2.4);
const hex = (h) => [1, 3, 5].map((i) => lin(parseInt(h.slice(i, i + 2), 16) / 255));
const BR = hex(CFG.texto), FUNDO = hex(CFG.fundo), COR = hex(CFG.destaque), PRETO = [0, 0, 0];
const G = (() => {
  const gl = $("gl").getContext("webgl2", { alpha: false, antialias: false, depth: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  if (!gl) throw new Error("Este navegador está sem WebGL2. Use o Chrome, com aceleração gráfica ligada.");
  for (const e of ["EXT_color_buffer_float", "EXT_color_buffer_half_float", "OES_texture_float_linear", "EXT_float_blend"]) gl.getExtension(e);
  const ANI = gl.getExtension("EXT_texture_filter_anisotropic");
  const sh = (ty, s) => { const o = gl.createShader(ty); gl.shaderSource(o, "#version 300 es\nprecision highp float;precision highp int;\n" + s); gl.compileShader(o);
    if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o) + "\n" + s.split("\n").map((l, i) => i + 3 + " " + l).join("\n")); return o; };
  const prog = (v, f) => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, v)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, f)); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i), nm = a.name.replace("[0]", ""); u[nm] = { l: gl.getUniformLocation(p, a.name), ty: a.type, n: a.size }; }
    return { p, u }; };
  const setU = (P, o) => { for (const k in o) { const u = P.u[k]; if (!u) continue; const v = o[k];
    if (u.ty === gl.FLOAT) u.n > 1 ? gl.uniform1fv(u.l, v) : gl.uniform1f(u.l, v); else if (u.ty === gl.FLOAT_VEC2) gl.uniform2fv(u.l, v); else if (u.ty === gl.FLOAT_VEC3) gl.uniform3fv(u.l, v);
    else if (u.ty === gl.FLOAT_VEC4) gl.uniform4fv(u.l, v); else if (u.ty === gl.FLOAT_MAT3) gl.uniformMatrix3fv(u.l, false, v); else gl.uniform1i(u.l, v); } };
  const qb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, qb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  const fvao = gl.createVertexArray(); gl.bindVertexArray(fvao); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const FV = `layout(location=0) in vec2 q; out vec2 xy; void main(){ xy = vec2(q.x*.5+.5, .5-q.y*.5)*vec2(${fl(W)},${fl(H)}); gl_Position=vec4(q,0.,1.); }`;
  const quad = () => { gl.bindVertexArray(fvao); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
  const HASH = `float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);} float h21(vec2 p){vec3 v=fract(vec3(p.xyx)*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
vec4 h41(float p){vec4 v=fract(vec4(p)*vec4(.1031,.1030,.0973,.1099));v+=dot(v,v.wzxy+33.33);return fract((v.xxyz+v.yzzw)*v.zywx);}\n`;

  // ------------------------------------------------------------------ clipe
  const GRADE = `vec3 grade(vec3 c){ if(lar>0.){ float mx=c.r, mn=min(c.g,c.b), sa=(mx-mn)/max(mx,1e-4); float w=step(c.g,mx)*step(c.b,mx)*smoothstep(.72,.97,sa)*smoothstep(.02,.12,mx)*(1.-smoothstep(.03,.14,(c.g-c.b)/max(mx,1e-4))); c.g+=w*lar*mx*.085; c.b*=1.-w*lar*.85; }
  c*=exp2(gr.x); c*=vec3(1.+.12*gr.w,1.,1.-.12*gr.w); vec3 p=pow(max(c,0.),vec3(1./2.2)); float l=dot(p,vec3(.2126,.7152,.0722));
  float s=l+gr.y*(smoothstep(0.,1.,l)-l); s=max(0.,(s-fx.z)/(1.-fx.z)); p=mix(vec3(l),p,gr.z)*(s/max(l,1e-3)); p=min(p,vec3(1.)); return pow(p,vec3(2.2)); }
`;
  const FT = prog(FV, HASH + `in vec2 xy; out vec4 o; uniform sampler2D tex, tm; uniform vec2 dim, foc, pos, sq; uniform float z, rot, a; uniform vec4 gr, fx, circ, esc; uniform float lar, circk, chao, teto, tetol, tetob, janr; uniform vec4 jan; uniform int mk; uniform vec3 tinta;
float S0(){ return max(${fl(W)}/dim.x, ${fl(H)}/dim.y)*z; }
vec2 uvof(vec2 p){ vec2 d=(p-pos)/sq; float c=cos(rot),s=sin(rot); d=vec2(c*d.x+s*d.y,-s*d.x+c*d.y); return foc+d/(S0()*dim); }
vec3 tx(vec2 p, float ld){ vec2 u=uvof(p); float ex=max(0.,teto-u.y); u.y=max(u.y,teto); float de=tetob>0.?tetol*smoothstep(teto+tetob,teto,u.y):0.; return textureLod(tex,u,max(max(ld,de),min(tetol,ex*260.))).rgb; }
${GRADE}void main(){
  vec2 uv=uvof(xy); vec3 t0=texture(tex,uv).rgb, c0=uv.y<teto+tetob?tx(xy,0.):t0; float al=a; vec2 e=step(vec2(0.),uv)*step(uv,vec2(1.)); if (sq.x<.999||sq.y<.999) al*=e.x*e.y;
  if (jan.z>0.){ float jr=min(janr,min(jan.z,jan.w)); vec2 jq=abs(xy-jan.xy)-jan.zw+jr; al*=clamp(.5-(min(max(jq.x,jq.y),0.)+length(max(jq,0.))-jr),0.,1.); }
  if (circ.z>=0.) al*=clamp(.5-(length((xy-circ.xy)/vec2(1.,circk))-circ.z)/max(1.,circ.w),0.,1.);
  if (mk>0){ float m= mk<3 ? texture(tm,xy/vec2(${fl(W)},${fl(H)})).a : smoothstep(.12,.88,texture(tm,uv).r); al*= (mk==1||mk==3)? m : 1.-m; if (mk==3) al*=step(0.,uv.y); }
  if (al<=0.){ o=vec4(0.); return; }
  float d=length((xy-vec2(${fl(MX)},${fl(MY)}))/vec2(${fl(MX)},${fl(MY)})), R=fx.y*smoothstep(.62,1.28,d)+fx.w; vec3 c=c0;
  if (R>.3){ c=vec3(0.); float ld=max(0.,log2(R*.42/S0())); for(int i=0;i<24;i++){ float k=(float(i)+.5)/24.; float an=float(i)*2.39996; c+=tx(xy+sqrt(k)*R*vec2(cos(an),sin(an)),ld); } c/=24.; c=mix(c0,c,smoothstep(.3,1.8,R)); }
  c=grade(c)*tinta; c*=1.-fx.x*pow(smoothstep(.35,1.42,d),1.4); c*=1.-esc.x*exp(-pow(abs(xy.x-${fl(MX)})/esc.z,2.6)-pow(abs(xy.y-esc.y)/esc.w,2.));
  c*=1.-chao*smoothstep(${fl(H * .615)},${fl(H * .969)},xy.y);
  o=vec4(c,1.)*al; }`);
  // ------------------------------------------------------------------ formas finas
  const ST = 24, MAXI = 60000;
  const SH = prog(`layout(location=0) in vec2 q; layout(location=1) in vec4 a0; layout(location=2) in vec4 a1; layout(location=3) in vec4 a2; layout(location=4) in vec4 a3; layout(location=5) in vec4 a4; layout(location=6) in vec4 a5;
out vec2 vp; flat out vec4 f0,f1,fc,fu,f4,f5;
void main(){ vec2 l=q*(a1.xy+a4.y+abs(a1.w)+1.5); vp=l; f0=a0; f1=a1; fc=a2; fu=a3; f4=a4; f5=a5; float c=cos(a0.z),s=sin(a0.z); vec2 p=vec2(l.x*c-l.y*s,l.x*s+l.y*c)+a0.xy;
  gl_Position=vec4(p.x/${fl(MX)}-1.,1.-p.y/${fl(MY)},0.,1.); }`, `in vec2 vp; flat in vec4 f0,f1,fc,fu,f4,f5; uniform sampler2D at; out vec4 o;
float rb(vec2 p, vec2 b, float r){ vec2 q=abs(p)-b+r; return min(max(q.x,q.y),0.)+length(max(q,0.))-r; }
void main(){ int m=int(f4.x+.5); float a=0., sw=f4.y, k=min(1.,sw), w=max(1.,sw); vec3 c=fc.rgb;
  if (m==0){ float d=rb(vp,f1.xy,min(f1.z,min(f1.x,f1.y))); a=f1.w>1.?1.-smoothstep(-f1.w,f1.w,d):clamp(.5-d,0.,1.); }
  else if (m==1){ float d=abs(rb(vp,f1.xy,min(f1.z,min(f1.x,f1.y))))-w*.5; a=clamp(.5-d,0.,1.)*k; }
  else if (m==2){ float r=length(vp), th=atan(vp.x,-vp.y); th=mod(th-f4.z,6.2831853); float d=abs(r-f1.x)-w*.5; float px=1./max(r,1.);       // arco: f4.z inicio, f4.w comprimento, f5.x cauda (0 = chapado)
    float on=clamp((f4.w-th)/px+.5,0.,1.); if (f4.w>=6.283) on=1.; a=clamp(.5-d,0.,1.)*k*on; if (f5.x>0.) a*=pow(clamp(th/max(f4.w,1e-3),0.,1.),f5.x); }
  else if (m==5){ float r=length(vp/f1.xy); const float k=.02; float g=max(0.,1.-r*r); a=k/(k+r*r)*g*g; }
  else { vec2 uv=mix(fu.xy,fu.zw,vp/(2.*f1.xy)+.5); if (any(greaterThan(abs(vp),f1.xy))) discard; vec4 t=texture(at,uv); if (m==3) a=t.a; else { a=t.a; c=t.rgb/max(t.a,1e-4)*fc.rgb; } }
  a*=fc.a; if (a<=0.0004) discard; o=vec4(c*a, f0.w>.5?0.:a); }`);
  const ivao = gl.createVertexArray(); gl.bindVertexArray(ivao); gl.bindBuffer(gl.ARRAY_BUFFER, qb); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const ib = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, ib); gl.bufferData(gl.ARRAY_BUFFER, MAXI * ST * 4, gl.DYNAMIC_DRAW);
  for (let i = 0; i < 6; i++) { gl.enableVertexAttribArray(i + 1); gl.vertexAttribDivisor(i + 1, 1); }
  const A = new Float32Array(MAXI * ST); let n = 0, ini = 0, cmds = [];
  // ------------------------------------------------------------------ alvos
  const alvo = (f, w, h, filt) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, f, w, h);
    for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, filt || gl.LINEAR); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE);
    const b = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, b); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error("fbo"); return { t, b, w, h }; };
  const Q = alvo(gl.RGBA16F, W, H), S = alvo(gl.RGBA16F, W, H), BL = []; for (let i = 1; i <= 6; i++) BL.push(alvo(gl.RGBA16F, Math.ceil(W / 2 ** i), Math.ceil(H / 2 ** i)));
  // cópia do que já foi desenhado no quadro (espelho d'água), com mipmaps
  const CO = { t: gl.createTexture(), w: W, h: H }; gl.bindTexture(gl.TEXTURE_2D, CO.t); gl.texStorage2D(gl.TEXTURE_2D, 8, gl.RGBA16F, W, H); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE);
  const CP = prog(FV, `in vec2 xy; out vec4 o; uniform sampler2D t; uniform float k; void main(){ o=vec4(texelFetch(t,ivec2(gl_FragCoord.xy),0).rgb*k,1.); }`);
  const DN = prog(FV, `in vec2 xy; out vec4 o; uniform sampler2D t; uniform vec2 px; uniform float lim;
void main(){ vec2 u=xy/vec2(${fl(W)},${fl(H)}); u.y=1.-u.y; vec3 c=texture(t,u).rgb*.25; for(int i=0;i<4;i++){ vec2 d=vec2(i%2,i/2)*2.-1.; c+=texture(t,u+d*px*.5).rgb*.125+texture(t,u+d*px*1.5).rgb*.0625; }
  if (lim>0.){ float l=max(c.r,max(c.g,c.b)); c*=max(0.,l-lim)/max(l,1e-4); } c=min(c,vec3(6.)); o=vec4(c,1.); }`);
  const UP = prog(FV, `in vec2 xy; out vec4 o; uniform sampler2D t; uniform vec2 px; uniform float k;
void main(){ vec2 u=xy/vec2(${fl(W)},${fl(H)}); u.y=1.-u.y; vec3 c=texture(t,u).rgb*4.; for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){ if(i==0&&j==0)continue; c+=texture(t,u+vec2(i,j)*px).rgb*((i==0||j==0)?2.:1.); } o=vec4(c/16.*k,1.); }`);
  const OU = prog(FV, HASH + `in vec2 xy; out vec4 o; uniform sampler2D t, b; uniform float kb, fim, cla, sem; uniform vec3 clac;
void main(){ vec3 c=texelFetch(t,ivec2(gl_FragCoord.xy),0).rgb; vec2 u=xy/vec2(${fl(W)},${fl(H)}); u.y=1.-u.y; c+=texture(b,u).rgb*kb; c=mix(c*(1.+3.*cla*(1.-cla)),clac,pow(cla,1.9))*fim;
  c=max(c,0.); vec3 hi=1.-exp(-(c-.8)/.2*1.)*1.; c=mix(c,.8+.2*hi,step(.8,c)); c=clamp(c,0.,1.); c=mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));
  float r=h21(gl_FragCoord.xy+sem*17.), r2=h21(gl_FragCoord.yx+sem*31.+7.); c+=(r+r2-1.)*1.15/255.; o=vec4(c,1.); }`);
  // ------------------------------------------------------------------ texturas
  const texImg = (src, mip = true, srgb = true, pre = false) => { const t = gl.createTexture(); sobe(t, src, mip, srgb, pre); return { t, w: src.width, h: src.height }; };
  function sobe(t, src, mip, srgb, pre) { gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, pre); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.texImage2D(gl.TEXTURE_2D, 0, srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, src); if (mip) gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.MIRRORED_REPEAT); if (mip && ANI) gl.texParameterf(gl.TEXTURE_2D, ANI.TEXTURE_MAX_ANISOTROPY_EXT, 4); }
  let atlas = null; const setAtlas = (cv) => { atlas = texImg(cv, true, true, true); };
  const masc = { t: gl.createTexture(), w: W, h: H }; const setMasc = (cv) => sobe(masc.t, cv, false, false, true);
  const telas = {}; const setTela = (k, cv) => { if (!telas[k]) telas[k] = { t: gl.createTexture() }; sobe(telas[k].t, cv, true, true, true); telas[k].w = cv.width; telas[k].h = cv.height; };
  const TL = prog(FV, `in vec2 xy; out vec4 o; uniform sampler2D tex; uniform vec4 r; uniform float a; uniform vec3 cor; void main(){ vec2 uv=(xy-r.xy)/r.zw; if(any(lessThan(uv,vec2(0.)))||any(greaterThan(uv,vec2(1.)))) discard; o=texture(tex,uv)*vec4(cor,1.)*a; }`);
  // quadros dos clipes: guarda os últimos
  const QD = new Map(); async function quadro(id, k) { const m = (window.QUADROS || {})[id]; if (!m) throw new Error(`clipe "${id}" não foi extraído (rode: node ferramentas/extrai.mjs)`); k = Math.max(0, Math.min(m.n - 1, k)); const ch = id + ":" + k; if (QD.has(ch)) { const v = QD.get(ch); QD.delete(ch); QD.set(ch, v); return v; }
    const r = await fetch(`quadros/${id}/${String(k).padStart(4, "0")}.jpg`); if (!r.ok) throw new Error("quadro " + ch); const bm = await createImageBitmap(await r.blob(), { colorSpaceConversion: "none", premultiplyAlpha: "none" });
    let t; if (QD.size >= 18) { const [k0, v0] = QD.entries().next().value; QD.delete(k0); t = v0.t; } else t = gl.createTexture(); sobe(t, bm, true, true, false); const v = { t, w: bm.width, h: bm.height }; bm.close(); QD.set(ch, v); return v; }
  // ------------------------------------------------------------------ lista de desenho
  const flush = () => { if (n > ini) { cmds.push({ k: 0, from: ini, to: n }); ini = n; } };
  const D = {
    // forma crua
    f(x, y, hx, hy, o = {}) { if (n >= MAXI) return; const i = n * ST, c = o.c || BR, uv = o.uv; A[i] = x; A[i + 1] = y; A[i + 2] = o.rot || 0; A[i + 3] = o.add ? 1 : 0; A[i + 4] = hx; A[i + 5] = hy; A[i + 6] = o.r === undefined ? 1e5 : o.r; A[i + 7] = o.soft || 0;
      A[i + 8] = c[0]; A[i + 9] = c[1]; A[i + 10] = c[2]; A[i + 11] = o.a === undefined ? 1 : o.a; A[i + 12] = uv ? uv[0] : 0; A[i + 13] = uv ? uv[1] : 0; A[i + 14] = uv ? uv[2] : 1; A[i + 15] = uv ? uv[3] : 1;
      A[i + 16] = o.m || 0; A[i + 17] = o.sw || 0; A[i + 18] = o.p0 || 0; A[i + 19] = o.p1 || 0; A[i + 20] = o.p2 || 0; A[i + 21] = 0; A[i + 22] = 0; A[i + 23] = 0; n++; },
    ponto(x, y, r, a = 1, c, add) { if (a > .002) this.f(x, y, r, r, { a, c, add }); },
    anel(x, y, r, sw, a = 1, c, o = {}) { if (a > .002) this.f(x, y, r, r, { m: 2, sw, a, c, p0: o.p0 || 0, p1: o.p1 === undefined ? 7 : o.p1, p2: o.cauda || 0, add: o.add }); },
    caixa(x, y, hx, hy, r, sw, a = 1, c, rot) { if (a > .002) this.f(x, y, hx, hy, { m: 1, r, sw, a, c, rot }); },
    linha(x0, y0, x1, y1, sw, a = 1, c, add) { const L = Math.hypot(x1 - x0, y1 - y0); if (a > .002 && L > .01) this.f((x0 + x1) / 2, (y0 + y1) / 2, L / 2 + sw / 2, Math.max(.5, sw / 2), { rot: Math.atan2(y1 - y0, x1 - x0), a: a * Math.min(1, sw), c, add }); },
    brilho(x, y, r, a = 1, c) { if (a > .002) this.f(x, y, r, r, { m: 5, a, c, add: 1 }); },
    sel(nome, x, y, h, a = 1, c, o = {}) { const s = SELOS[nome]; if (!s || a <= .002) return; this.f(x, y, h * s.w / s.h / 2, h / 2, { m: o.cor ? 4 : 3, uv: s.uv, a, c, rot: o.rot, add: o.add }); },
    clipe(q, o = {}) { flush(); cmds.push({ k: 1, q, o }); },
    tela(prg, u, o = {}) { flush(); cmds.push({ k: 2, prg, u, o }); },
    pontos(nuv, u) { flush(); cmds.push({ k: 3, nuv, u }); },
    copia() { flush(); cmds.push({ k: 5 }); },
    letra(nome, cx, cy, esc, a = 1, c = [1, 1, 1]) { const t = telas["tx_" + nome]; if (t && a > .002) this.img("tx_" + nome, cx - t.w * esc / 2, cy - t.h * esc / 2, t.w * esc, t.h * esc, a, c); },
    img(nome, x, y, w, h, a = 1, c = [1, 1, 1]) { flush(); cmds.push({ k: 4, nome, r: [x, y, w, h], a, c }); },
  };
  function roda(clear) {
    flush(); gl.bindFramebuffer(gl.FRAMEBUFFER, Q.b); gl.viewport(0, 0, W, H); gl.clearColor(clear[0], clear[1], clear[2], 1); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    if (n) { gl.bindBuffer(gl.ARRAY_BUFFER, ib); gl.bufferSubData(gl.ARRAY_BUFFER, 0, A, 0, n * ST); }
    for (const c of cmds) {
      if (c.k === 0) { gl.useProgram(SH.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, atlas ? atlas.t : null); gl.uniform1i(SH.u.at.l, 0); gl.bindVertexArray(ivao); gl.bindBuffer(gl.ARRAY_BUFFER, ib);
        for (let i = 0; i < 6; i++) gl.vertexAttribPointer(i + 1, 4, gl.FLOAT, false, ST * 4, (c.from * ST + i * 4) * 4); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, c.to - c.from); }
      else if (c.k === 1) { const o = c.o, q = c.q; if (!q) continue; gl.useProgram(FT.p); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, o.mt ? o.mt.t : masc.t); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, q.t);
        const z = o.z || 1, pos = o.pos || [MX, MY], S0 = Math.max(W / q.w, H / q.h) * z; let f = o.foc ? o.foc.slice() : [.5, .5];
        if (!o.livre) { const hx0 = pos[0] / (S0 * q.w), hx1 = (W - pos[0]) / (S0 * q.w), hy0 = pos[1] / (S0 * q.h), hy1 = (H - pos[1]) / (S0 * q.h); f[0] = Math.min(1 - hx1, Math.max(hx0, f[0])); f[1] = Math.min(1 - hy1, Math.max(hy0, f[1])); }
        setU(FT, { tex: 0, tm: 1, dim: [q.w, q.h], foc: f, pos, sq: o.sq || [1, 1], z, rot: o.rot || 0, a: o.a === undefined ? 1 : o.a, gr: [o.exp || 0, o.con || 0, o.sat === undefined ? 1 : o.sat, o.temp || 0], fx: [o.vig === undefined ? .5 : o.vig, o.borda === undefined ? 9 : o.borda, o.preto || 0, o.des || 0], circ: o.circ || [0, 0, -1, 1], circk: o.circk || 1, jan: o.jan || [0, 0, -1, 0], janr: o.janr || 0, lar: o.lar || 0, chao: o.chao || 0, teto: o.teto === undefined ? -1e6 : o.teto, tetol: o.tetol || 7, tetob: o.tetob || 0, esc: o.esc ? [o.esc, o.escy || MY, o.escx || 470, o.esch || 190] : [0, MY, 1, 1], mk: o.mk || 0, tinta: o.tinta || [1, 1, 1] }); quad(); }
      else if (c.k === 2) { gl.useProgram(c.prg.p); if (c.o.tex) c.o.tex.forEach((t, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t.t); }); gl.activeTexture(gl.TEXTURE0); setU(c.prg, c.u); if (c.o.add) gl.blendFunc(gl.ONE, gl.ONE); quad(); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); }
      else if (c.k === 3) { gl.useProgram(c.nuv.prg.p); gl.activeTexture(gl.TEXTURE0); if (c.u.q) gl.bindTexture(gl.TEXTURE_2D, c.u.q.t); if (c.u.texs) { c.u.texs.forEach((x, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x.t); }); gl.activeTexture(gl.TEXTURE0); } setU(c.nuv.prg, c.u); gl.bindVertexArray(c.nuv.vao); gl.drawArrays(gl.POINTS, 0, Math.min(c.nuv.n, c.u.qtd || c.nuv.n)); }
      else if (c.k === 5) { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, CO.t); gl.copyTexSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 0, 0, W, H); gl.generateMipmap(gl.TEXTURE_2D); }
      else if (c.k === 4) { const t = telas[c.nome]; if (!t) continue; gl.useProgram(TL.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.t); setU(TL, { tex: 0, r: c.r, a: c.a, cor: c.c }); quad(); }
    }
    n = 0; ini = 0; cmds = [];
  }
  // nuvem de pontos: attrs = [[tam, Float32Array], ...]; vertex shader próprio
  function nuvem(qtd, attrs, vs, fs) { const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
    attrs.forEach(([tam, arr], i) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, arr, gl.STATIC_DRAW); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, tam, gl.FLOAT, false, 0, 0); });
    return { vao, n: qtd, prg: prog(HASH + vs, fs || `in float va; in vec3 vc; flat in float vs; out vec4 o; void main(){ vec2 p=(gl_PointCoord*2.-1.)*(vs*.5+.5)/(vs*.5); float d=length(p); float a=clamp((1.-d)*vs*.5+.0,0.,1.); o=vec4(vc*va*a,0.); }`) }; }
  const uvm = (q, o = {}) => { const z = o.z || 1, pos = o.pos || [MX, MY], S0 = Math.max(W / q.w, H / q.h) * z, f = (o.foc || [.5, .5]).slice(); const hx0 = pos[0] / (S0 * q.w), hx1 = (W - pos[0]) / (S0 * q.w), hy0 = pos[1] / (S0 * q.h), hy1 = (H - pos[1]) / (S0 * q.h);
    if (!o.livre) { f[0] = Math.min(1 - hx1, Math.max(hx0, f[0])); f[1] = Math.min(1 - hy1, Math.max(hy0, f[1])); } const sx = 1 / (S0 * q.w), sy = 1 / (S0 * q.h); return [sx, sy, f[0] - pos[0] * sx, f[1] - pos[1] * sy]; };
  // texto grande como textura (para andar com motion blur)
  const textos = {}; const texto = (nome, s, px, peso = 500, fonte = CFG.fonte, esp = -.022, oco = 0) => { if (textos[nome]) return textos[nome]; const m = document.createElement("canvas").getContext("2d"); m.font = `${peso} ${px}px ${fonte}`; m.letterSpacing = esp * px + "px"; const b = m.measureText(s), pd = Math.ceil(px * .12);
    const cv = document.createElement("canvas"); cv.width = Math.ceil(b.actualBoundingBoxLeft + b.actualBoundingBoxRight + 2 * pd); cv.height = Math.ceil(b.actualBoundingBoxAscent + b.actualBoundingBoxDescent + 2 * pd); const c = cv.getContext("2d"); c.font = m.font; c.letterSpacing = m.letterSpacing; c.fillStyle = "#fff"; if (oco) { c.strokeStyle = "#fff"; c.lineJoin = "round"; c.lineWidth = oco * 2; c.strokeText(s, pd + b.actualBoundingBoxLeft, pd + b.actualBoundingBoxAscent); c.globalCompositeOperation = "destination-out"; c.fillText(s, pd + b.actualBoundingBoxLeft, pd + b.actualBoundingBoxAscent); } else c.fillText(s, pd + b.actualBoundingBoxLeft, pd + b.actualBoundingBoxAscent);
    setTela("tx_" + nome, cv); return textos[nome] = { w: cv.width, h: cv.height, px, bx: pd + b.actualBoundingBoxLeft, by: pd + b.actualBoundingBoxAscent }; };
  // desenho vetorial (caminho SVG) como textura
  const desenho = (nome, v, larg) => { if (textos[nome]) return textos[nome]; const k = larg / v.w, pd = 24, cv = document.createElement("canvas"); cv.width = Math.ceil(larg + 2 * pd); cv.height = Math.ceil(v.h * k + 2 * pd); const c = cv.getContext("2d"); c.translate(pd, pd); c.scale(k, k); c.fillStyle = "#fff"; c.fill(new Path2D(v.d), "evenodd");
    setTela("tx_" + nome, cv); return textos[nome] = { w: cv.width, h: cv.height, dw: larg, dh: v.h * k }; };
  // build(ts) monta o subquadro. pos = {k bloom, lim, fim, cla (clarão), clac}
  function frame(t, build, N, obt, pos) {
    gl.bindFramebuffer(gl.FRAMEBUFFER, S.b); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    for (let s = 0; s < N; s++) { const ts = N === 1 ? t : t + ((s + .5) / N - .5) * obt; const cl = build(Math.max(0, ts), D) || FUNDO; roda(cl);
      gl.bindFramebuffer(gl.FRAMEBUFFER, S.b); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.useProgram(CP.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, Q.t); setU(CP, { t: 0, k: 1 / N }); quad(); }
    gl.disable(gl.BLEND); let src = S; const kb = pos.k || 0;
    if (kb > 0) { gl.useProgram(DN.p); BL.forEach((b, i) => { gl.bindFramebuffer(gl.FRAMEBUFFER, b.b); gl.viewport(0, 0, b.w, b.h); gl.bindTexture(gl.TEXTURE_2D, src.t); setU(DN, { t: 0, px: [1 / src.w, 1 / src.h], lim: i === 0 ? (pos.lim || 0) : 0 }); quad(); src = b; });
      gl.useProgram(UP.p); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); for (let i = BL.length - 2; i >= 0; i--) { const b = BL[i], m = BL[i + 1]; gl.bindFramebuffer(gl.FRAMEBUFFER, b.b); gl.viewport(0, 0, b.w, b.h); gl.bindTexture(gl.TEXTURE_2D, m.t); setU(UP, { t: 0, px: [1 / m.w, 1 / m.h], k: .9 }); quad(); } gl.disable(gl.BLEND); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.useProgram(OU.p); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, BL[0].t); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, S.t);
    setU(OU, { t: 0, b: 1, kb: kb / 5, fim: pos.fim === undefined ? 1 : pos.fim, cla: pos.cla || 0, clac: pos.clac || [1, 1, 1], sem: Math.round(t * CFG.fps) % 64 }); quad(); gl.finish();
  }
  return { gl, prog, FV, HASH, GRADE, CO, D, frame, quadro, nuvem, setAtlas, setMasc, setTela, telas, texImg, uvm, texto, desenho };
})();
const D = G.D;
// ref b7d7712f46
