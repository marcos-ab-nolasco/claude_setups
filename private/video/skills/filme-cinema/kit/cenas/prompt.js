// ===================== cenaPrompt: o pedido digitado num campo, e o envio =====================
// cenaPrompt(a, b, { texto, de, ate, envia, y, tam }): digita entre `de` e `ate`, aperta enviar em `envia`.
// Depois do envio o campo recolhe. Para o texto virar poeira, comece uma cenaFormas em b com Formas.texto das mesmas linhas.
const PROMPT = { esp: -.018, peso: 500, margem: 64, entre: 1.34 };
function linhasPrompt(s, tam, max) { const L = [""]; for (const p of s.split(" ")) { const c = L[L.length - 1] ? L[L.length - 1] + " " + p : p; if (larg(c, tam, PROMPT.peso, PROMPT.esp) > max && L[L.length - 1]) L.push(p); else L[L.length - 1] = c; } return L; }
function cenaPrompt(a, b, o) {
  const tam = (o.tam || 58) * UN, cy = o.y === undefined ? MY : o.y, te = o.envia === undefined ? b - .35 : o.envia, t0 = o.de === undefined ? a + .45 : o.de, t1 = o.ate === undefined ? te - .35 : o.ate, m = PROMPT.margem * UN; let L, C, w, h;
  cena(a, b, { mudo: true, N: (t) => t < a + .5 || t > te - .05 ? 14 : 4, pos: (t) => ({ k: .30 + .9 * pulso(t, te, .10), lim: .35 }),
    prepara: async () => { const max = W * .80 - 2 * m; L = linhasPrompt(o.texto, tam, max); w = Math.max(...L.map((l) => larg(l, tam, PROMPT.peso, PROMPT.esp))) + 2 * m; h = L.length * tam * PROMPT.entre + m * 1.1 + 84 * UN;
      // tempos de cada letra: rajadas por palavra, com uma respirada curta entre elas
      C = []; const P = o.texto.split(" "); let t = 0; P.forEach((p, i) => { for (let k = 0; k <= p.length; k++) { C.push(t); t += k === p.length ? .035 + .10 * rnd(i, 3) + (/[.,]/.test(p.slice(-1)) ? .16 : 0) : .022 + .022 * rnd(i * 31 + k, 4); } }); const f = (t1 - t0) / t; C = C.map((c) => t0 + c * f); },
    faz(t, D) {
      const e = Z.expo(pr(t, a, a + .55)), s = Z.i3(pr(t, te + .02, b)), hx = lerp(40 * UN, w / 2, e) * (1 - .12 * s), hy = lerp(40 * UN, h / 2, Z.expo(pr(t, a + .10, a + .62))) * (1 - .30 * s), k = (1 - s) * Z.o2(pr(t, a, a + .18)), r = Math.min(hy, 62 * UN), ap = 1 - .18 * Math.exp(-Math.pow((t - te) / .045, 2));
      D.brilho(MX, cy, w * .8, .035 * k + .55 * pulso(t, te, .14), COR); D.f(MX, cy, hx, hy, { c: hex("#0E0E10"), r, a: .97 * k }); D.caixa(MX, cy, hx, hy, r, 1.6 * UN, .34 * k);
      const b0 = Z.o3(pr(t, a + .42, a + .70)), bx = MX + hx - 58 * UN, by = cy + hy - 58 * UN, on = t > t1 - .1 ? 1 : .22, z = b0 * ap * UN * (1 - s); if (b0 > 0) { D.ponto(bx, by, 34 * z, on, t >= te - .03 ? COR : BR); const c = on > .5 ? FUNDO : BR; D.linha(bx, by + 13 * z, bx, by - 13 * z, 3.4 * UN, 1, c); D.linha(bx, by - 13 * z, bx - 10 * z, by - 3 * z, 3.4 * UN, 1, c); D.linha(bx, by - 13 * z, bx + 10 * z, by - 3 * z, 3.4 * UN, 1, c); }
      return FUNDO; },
    ui(t) {
      const n = C.filter((c) => t >= c).length, x0 = MX - w / 2 + m, y0 = cy - h / 2 + m * .62 + tam * .62, some = t >= b - 1e-3 ? 0 : 1; let k = 0, cx = x0, cyy = y0;
      L.forEach((l, i) => { const q = clamp(n - k, 0, l.length), s = l.slice(0, q), y = y0 + i * tam * PROMPT.entre; k += l.length + 1; if (q > 0) { txt("pr" + i, s, { tam, peso: PROMPT.peso, esp: PROMPT.esp, x: x0, y, alinha: "left", a: some }); } if (n - (k - l.length - 1) >= 0) { cx = x0 + larg(s, tam, PROMPT.peso, PROMPT.esp); cyy = y; } });
      const digitando = t > t0 && t < t1, c = el("cursor", "width:3px;background:" + CFG.destaque), v = t > a + .4 && t < te && (digitando || Math.floor((t - t1) / .28) % 2 === 0); c.style.visibility = v ? "visible" : "hidden"; c.style.left = F(cx + 6 * UN) + "px"; c.style.top = F(cyy - tam * .56) + "px"; c.style.width = F(3.2 * UN) + "px"; c.style.height = F(tam * 1.14) + "px";
    } });
  // onde cada linha ficou: use em Formas.texto para a poeira nascer exatamente em cima do texto
  return () => ({ linhas: L, tam, x0: MX - w / 2 + m, y0: cy - h / 2 + m * .62 + tam * .62, entre: tam * PROMPT.entre });
}
// os pontos do prompt, no lugar exato do texto digitado
function formaPrompt(N, info, luz = 1) {
  const i = info(), V = Formas.raster(W, H, (x) => { x.font = `${PROMPT.peso} ${i.tam}px ${CFG.fonte}`; x.letterSpacing = PROMPT.esp * i.tam + "px"; x.textBaseline = "alphabetic"; i.linhas.forEach((l, k) => x.fillText(l, i.x0, i.y0 + k * i.entre + i.tam * .36)); }, Math.max(1.6, 2.1 * UN), { colmeia: false });
  return Formas.deVagas(N, V, { borrao: .3, luz });
}
