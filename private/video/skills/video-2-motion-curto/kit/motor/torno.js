// ============================================================================
// Objeto de torno em 3D (lata, frasco, copo...): um perfil girado, com luz de estúdio. WebGL puro, sem biblioteca.
// torno({ perfil: [[altura, raio], ...], alto, raio, rotulo: [de, ate] }) devolve desenha({ giro, tomba, corte, claro, pele, acento }) → canvas
// A projeção é a mesma de proj3(), então linhas do canvas 2D e objeto 3D se encaixam no pixel.
// ============================================================================
const LENTE = 2400;
// X para a direita, Y para quem olha, Z para cima. tomba: 0 = visto de cima, 90 = visto de lado
function proj3(X, Y, Z, tomba) { const s = Math.sin(tomba * RAD), k = Math.cos(tomba * RAD), prof = Z * k + Y * s, p = LENTE / (LENTE - prof); return [X * p, (Y * k - Z * s) * p, p, prof]; }

function torno({ perfil, alto, raio, rotulo = [.04, .95], larg = 700, altura = 1100, ss = 2 }) {
  const cv = document.createElement("canvas"); cv.width = larg * ss; cv.height = altura * ss; const g = cv.getContext("webgl2", { antialias: true, premultipliedAlpha: true, preserveDrawingBuffer: true }); if (!g) throw new Error("sem WebGL2");
  const vs = `#version 300 es
  layout(location=0) in vec4 aP; layout(location=1) in vec3 aN; uniform float uG,uT; uniform vec2 uTela; out vec3 vN,vP; out vec2 vUV;
  void main(){ float s=sin(uG),c=cos(uG); vec3 p=vec3(aP.x*c+aP.y*s,aP.y*c-aP.x*s,aP.z),n=vec3(aN.x*c+aN.y*s,aN.y*c-aN.x*s,aN.z); float S=sin(uT),K=cos(uT),prof=p.z*K+p.y*S,w=(${LENTE}.-prof)/${LENTE}.; vN=n; vP=p; vUV=vec2(aP.w,aP.z); gl_Position=vec4(p.x*2./uTela.x,-(p.y*K-p.z*S)*2./uTela.y,-prof/1400.*w,w); }`;
  const fs = `#version 300 es
  precision highp float; in vec3 vN,vP; in vec2 vUV; out vec4 o; uniform sampler2D uR; uniform float uCorte,uClaro,uT,uAlto,uRaio; uniform vec2 uRot; uniform vec3 uAc;
  float faixa(float x,float c,float l,float s){ return smoothstep(c-l-s,c-l+s,x)*(1.-smoothstep(c+l-s,c+l+s,x)); }
  // o estúdio: janela larga à esquerda, filete à direita, teto macio e um rebatedor atrás, que acende as bordas
  float estudio(vec3 d,float r){ float az=atan(d.x,d.y),el=asin(clamp(d.z,-1.,1.)),e=0.; e+=1.9*faixa(az,-1.02,.30,.07+r)*faixa(el,.08,.85,.16+r); e+=1.5*faixa(az,1.62,.075,.05+r)*faixa(el,.05,.9,.16+r); e+=.9*smoothstep(.5-r,1.15+r,el); e+=(1.-smoothstep(.10,.75+r,3.1416-abs(az)))*.95*faixa(el,.22,.62,.2+r); e+=mix(.035,.85,uClaro)*smoothstep(-1.2,.9,el); return e; }
  void main(){ if(vP.z>uCorte) discard; vec3 v=vec3(0.,sin(uT),cos(uT)),n=normalize(vN); if(dot(n,v)<0.) n=-n; float h=vP.z/uAlto+.5,ndv=max(0.,dot(n,v)),F=pow(1.-ndv,5.),tinta=smoothstep(uRot.x-.003,uRot.x+.003,h)*(1.-smoothstep(uRot.y-.003,uRot.y+.003,h)),rr=length(vP.xy)/uRaio;
    // tampa: escovado em círculos e o anel de abrir
    bool tampa=h>.965&&rr<.845; vec3 nm=n; if(tampa&&n.z>.9){ nm=normalize(n+vec3(vP.xy/uRaio,0.)*.10*sin(rr*150.)); }
    vec3 alb=texture(uR,vec2(vUV.x,(h-uRot.x)/(uRot.y-uRot.x))).rgb; alb=pow(alb,vec3(2.2));
    vec3 r=reflect(-v,n),rm=reflect(-v,nm); float key=smoothstep(-.42,1.02,dot(n,normalize(vec3(-.62,.80,.22)))),reb=smoothstep(-.1,1.1,dot(n,normalize(vec3(.97,.12,.2)))),teto=max(0.,n.z);
    vec3 pintado=alb*(mix(.035,.42,uClaro)+mix(1.28,.88,uClaro)*pow(key,1.25)+.10*reb+.22*teto)+(.035+.96*F)*estudio(r,.05)*mix(1.,.55,uClaro);
    vec3 metal=vec3(.90,.91,.93)*(estudio(rm,.16)*.95+.03); if(tampa){ vec2 q=vP.xy/uRaio; float c=cos(0.),an=length((q-vec2(0.,.17))/vec2(.17,.30)),fu=length((q-vec2(0.,.30))/vec2(.085,.115)); metal*=mix(1.,.62,smoothstep(1.02,.98,an)*smoothstep(.98,1.02,fu)); metal*=1.-.55*exp(-abs(an-1.)*26.)-.4*exp(-abs(rr-.80)*60.); }
    vec3 c=mix(metal,pintado,tinta); float ao=smoothstep(-.02,.10,h); c*=mix(.55,1.,ao);
    float fio=exp(-(uCorte-vP.z)/10.)*step(uCorte,uAlto*.5+2.); c+=vec3(1.)*fio*1.6+uAc*exp(-(uCorte-vP.z)/46.)*.28*step(uCorte,uAlto*.5+2.);
    c=1.-exp(-c*1.55); c=pow(clamp(c*1.06,0.,1.),vec3(1./2.2)); o=vec4(c,1.); }`;
  const sh = (tipo, src) => { const s = g.createShader(tipo); g.shaderSource(s, src); g.compileShader(s); if (!g.getShaderParameter(s, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(s)); return s; }, pr = g.createProgram(); g.attachShader(pr, sh(g.VERTEX_SHADER, vs)); g.attachShader(pr, sh(g.FRAGMENT_SHADER, fs)); g.linkProgram(pr); if (!g.getProgramParameter(pr, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(pr));
  // perfil → malha. Cantos repetidos no perfil (mesma altura e raio duas vezes) viram quina viva.
  const P = []; for (let i = 0; i + 1 < perfil.length; i++) { const p0 = perfil[Math.max(0, i - 1)], p1 = perfil[i], p2 = perfil[i + 1], p3 = perfil[Math.min(perfil.length - 1, i + 2)], n = 10; for (let k = 0; k < n + (i === perfil.length - 2 ? 1 : 0); k++) { const u = k / n, cr = (a, b, c, d) => .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3); P.push([(cr(p0[0], p1[0], p2[0], p3[0]) - .5) * alto, Math.max(0, cr(p0[1], p1[1], p2[1], p3[1])) * raio]); } }
  const V = [], N = [], I = [], na = 256; P.forEach(([z, r], i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)]; let nr = b[0] - a[0], nz = -(b[1] - a[1]); const l = Math.hypot(nr, nz) || 1; nr /= l; nz /= l; for (let k = 0; k <= na; k++) { const th = (k / na - .5) * TAU, s = Math.sin(th), c = Math.cos(th); V.push(r * s, r * c, z, k / na); N.push(nr * s, nr * c, nz); if (k < na && i < P.length - 1) { const q = i * (na + 1) + k; I.push(q, q + 1, q + na + 1, q + 1, q + na + 2, q + na + 1); } } });
  const buf = (d, loc, n) => { const b = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, b); g.bufferData(g.ARRAY_BUFFER, new Float32Array(d), g.STATIC_DRAW); g.enableVertexAttribArray(loc); g.vertexAttribPointer(loc, n, g.FLOAT, false, 0, 0); }; buf(V, 0, 4); buf(N, 1, 3); g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ELEMENT_ARRAY_BUFFER, new Uint32Array(I), g.STATIC_DRAW); g.enable(g.DEPTH_TEST);
  const U = (n) => g.getUniformLocation(pr, n), tex = new Map(), aniso = g.getExtension("EXT_texture_filter_anisotropic");
  const pega = (rot) => { if (tex.has(rot)) return tex.get(rot); const t = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, true); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, rot); g.generateMipmap(g.TEXTURE_2D); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR); if (aniso) g.texParameterf(g.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8); tex.set(rot, t); return t; };
  const f = ({ giro = 0, tomba = 79, corte = 1e4, claro = 0, pele, acento = "#FF3B30" }) => { g.viewport(0, 0, cv.width, cv.height); g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT); g.useProgram(pr); g.bindTexture(g.TEXTURE_2D, pega(pele)); const ac = [0, 2, 4].map((k) => (parseInt(acento.slice(1 + k, 3 + k), 16) / 255) ** 2.2);
    g.uniform1f(U("uG"), giro * RAD); g.uniform1f(U("uT"), tomba * RAD); g.uniform2f(U("uTela"), larg, altura); g.uniform1f(U("uCorte"), corte); g.uniform1f(U("uClaro"), claro); g.uniform1f(U("uAlto"), alto); g.uniform1f(U("uRaio"), raio); g.uniform2f(U("uRot"), ...rotulo); g.uniform3f(U("uAc"), ...ac); g.drawElements(g.TRIANGLES, I.length, g.UNSIGNED_INT, 0); return cv; };
  f.larg = larg; f.altura = altura; f.perfil = P; return f;
}
