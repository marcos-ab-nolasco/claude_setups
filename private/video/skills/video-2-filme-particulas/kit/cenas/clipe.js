// ===================== cenaClipe: a sua gravação, com cor, profundidade e zoom de cinema =====================
// Antes: node ferramentas/extrai.mjs meu.mov fala01 --de 12.4 --ate 18   (vira quadros/fala01/)
// cenaClipe(a, b, { id, q0 (1º quadro), vel, zoom: [1, 1.06], foco: [.5, .45], cor: { exp, con, sat, temp, vig }, entra: "clarao" | "escuro" })
function cenaClipe(a, b, o) {
  const c = { exp: 0, con: .14, sat: .96, vig: .30, ...(o.cor || {}) }, z = o.zoom || [1, 1.05];
  cena(a, b, { sombra: o.sombra === undefined ? 1 : o.sombra, mudo: o.mudo, N: o.N || 1, clipes: (t) => [[o.id, (o.q0 || 0) + (t - a) * 30 * (o.vel || 1), "x"]],
    pos: o.pos || ((t) => ({ k: .12, lim: .7, cla: o.entra === "clarao" ? .9 * pulso(t, a, .06) : 0, clac: BR, fim: o.entra === "escuro" ? Z.o2(pr(t, a, a + .4)) : 1 })),
    faz(t, D, q) { D.clipe(q.x, { z: lerp(z[0], z[1], o.curva ? Z[o.curva](pr(t, a, b)) : pr(t, a, b)), foc: o.foco || [.5, .46], esc: o.legenda === false ? 0 : .34, ...c }); if (o.frente) o.frente(t, D, q); return PRETO; }, ui: o.ui });
}
