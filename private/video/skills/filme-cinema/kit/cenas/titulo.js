// ===================== cenaTitulo: o nome fecha o espaçamento sobre uma luz que nasce do rodapé =====================
// cenaTitulo(a, b, { nome, linha2, tam, cor })
const LUZ_CHAO = G.prog(G.FV, G.HASH + `in vec2 xy; out vec4 o; uniform float k, T; uniform vec3 cor; void main(){ vec2 p=(xy-vec2(${fl(MX)},${fl(H)}*1.02))/vec2(${fl(W)}*.62,${fl(H)}*.30); float r=length(p); vec3 c=cor*exp(-r*r*2.6)*.55*k+vec3(1.,.93,.86)*exp(-r*r*14.)*.55*k; o=vec4(c*(.96+.04*sin(T*1.7)),1.); }`);
function cenaTitulo(a, b, o) {
  const tam = (o.tam || 150) * UN, cor = o.cor ? hex(o.cor) : COR;
  cena(a, b, { mudo: true, N: 4, pos: () => ({ k: .30, lim: .2 }), faz(t, D) { D.tela(LUZ_CHAO, { k: Z.o2(pr(t, a, a + 1.1)), T: t, cor }); if (o.frente) o.frente(t, D); return FUNDO; },
    ui(t) { const u = pr(t, a, a + .85), e = Z.o3(u), y = MY - (o.linha2 ? 40 * UN : 0); for (const [k, at, al] of [["f2", .07, .16], ["f1", .035, .34], ["", 0, 1]]) { const q = Z.o3(pr(t - at, a, a + .85)); if (k && u >= 1) continue; txt("tit" + k, o.nome, { tam, peso: o.peso || 600, esp: lerp(.55, -.035, q), y, a: al * Z.o2(pr(t, a, a + .4)), b: 10 * (1 - e), s: lerp(1.12, 1, e) + .006 * (t - a), larg: W * .86 }); }
      if (o.linha2) { const d = Z.o3(pr(t, a + .75, a + 1.15)); txt("tit2", o.linha2, { tam: 46 * UN, peso: 500, y: y + tam * .5 + 62 * UN, a: .74 * d, b: 8 * (1 - d) }); } } });
}
