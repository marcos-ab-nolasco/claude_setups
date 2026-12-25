// ============================================================================
// Letras: cada palavra nasce junto com a voz, e cada frase pode nascer de um jeito diferente.
// Uma entrada é uma função (i, n, v) → { x, y, a, s, sy, b, g, cor }: i = letra, n = quantas, v = segundos desde que a palavra começou.
// ============================================================================
const ENTRA = {
  foco: (i, n, v) => { const u = v - i * .014; return { a: faz(u, 0, .20), b: 8 * (1 - suave(u / .30)), y: .18 * (1 - mola(v, .6)) }; },                    // sai do desfoque
  abre: (i, n, v) => { const m = (n - 1) / 2; return { x: -(i - m) * .42 * (1 - mola(v, .62)), a: faz(v, .02, .26), b: 9 * (1 - suave(v / .34)) }; },       // as letras estavam juntas e se afastam
  cresce: (i, n, v) => { const u = mola(v - i * .035, .5, .12); return { sy: Math.max(.001, u), y: .34 * (1 - u), a: faz(v - i * .035, 0, .12) }; },         // sobe do chão, letra por letra
  roda: (i, n, v) => { const u = mola(v - i * .04, .62, .08); return { g: -96 * (1 - u), y: .30 * (1 - u), a: faz(v - i * .04, 0, .18) }; },                // cada letra gira até ficar em pé
  onda: (i, n, v) => ({ y: .34 * Math.sin(v * 10 - i * .85) * Math.exp(-v * 2.6), a: faz(v - i * .03, 0, .16) }),                                             // passa uma onda
  cai: (i, n, v) => { const u = mola(v - i * .045, .55, .26); return { y: -.95 * (1 - u), a: faz(v - i * .045, 0, .10) }; },                                  // cai e assenta
  desliza: (i, n, v) => { const u = v - i * .012; return { x: u > 0 ? 1.9 * Math.exp(-u * 7.5) : 9, a: faz(u, 0, .22), b: 10 * (1 - suave(u / .36)) }; },      // vem da direita e freia
  luz: (i, n, v, o) => { const u = v / .62 * 1.5 - i / n; return { a: faz(u, 0, .25), b: 7 * (1 - suave(u / .5)), cor: mistura(o.acento || o.cor, o.cor, suave((u - .12) / .62)) }; },   // uma luz da cor da marca passa e deixa a palavra
};
// frase(c, t, 2, { entra: "abre" }): escreve a linha 2 da narração, palavra por palavra, na hora da voz, e some quando a próxima chega.
// forte: ["palavra"] deixa as outras apagadas. ate: hora de sair (padrão: pouco antes da próxima linha). Quebra sozinha em duas linhas.
function frase(c, t, l, o = {}) {
  const { x = 540, y = 1346, tam = 60, larg = 850, entra = "foco", forte, fonte = "Fina", peso = 330, entre = -.022, cor = "#131314", linha = 1.22 } = o, ps = VOZ.p.filter((p) => p.l === l); if (!ps.length) return;
  const prox = VOZ.p.find((p) => p.l === l + 1), fim = o.ate ?? (prox ? prox.s - .16 : Infinity); if (t < ps[0].s - .06 || t > fim + .5) return; const est = { fonte, peso, entre }, esp = tam * .25, lar = ps.map((p) => mede(p.t, est).w * tam);
  const filas = [[]]; let soma = 0; const total = lar.reduce((s, w) => s + w + esp, -esp), teto = total > larg ? Math.max(total / Math.ceil(total / larg) * 1.12, Math.max(...lar)) : larg; ps.forEach((p, i) => { if (soma && soma + lar[i] > teto) { filas.push([]); soma = 0; } filas.at(-1).push(i); soma += lar[i] + esp; });
  const F = ENTRA[entra] || ENTRA.foco; let k = 0; filas.forEach((f, j) => { let q = x - f.reduce((s, i) => s + lar[i] + esp, -esp) / 2; const yy = y + (j - (filas.length - 1) / 2) * tam * linha; for (const i of f) { const p = ps[i], v = t - p.s + .05, k0 = k, acesa = !forte || forte.some((w) => simples(w) === simples(p.t)), tom = acesa ? cor : alfa(cor, .46);
    if (v > 0) escreve(c, p.t, q, yy, { ...est, tam, alinha: "esq", cor: tom, letra: (n, m) => { const e = F(n, m, v, { ...o, cor }), s = t - fim - (k0 + n) * .008; if (!acesa) delete e.cor; return { ...e, a: (e.a ?? 1) * (1 - faz(s, 0, .18)), b: (e.b || 0) + 8 * suave(s / .22), y: (e.y || 0) - .14 * suave(s / .25) }; } }); q += lar[i] + esp; k += [...p.t].length; } });
}
// id 10c6e7a7fd
