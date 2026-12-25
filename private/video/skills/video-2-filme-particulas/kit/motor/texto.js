// ===================== texto nítido por cima do canvas, e a legenda palavra por palavra =====================
const med = document.createElement("canvas").getContext("2d");
// largura de um texto em px
const larg = (s, tam, peso = 500, esp = -.022, fonte = CFG.fonte) => { med.font = `${peso} ${tam}px ${fonte}`; med.letterSpacing = `${esp * tam}px`; return med.measureText(s).width; };
const els = {};
function el(id, css = "") { if (!els[id]) { const e = document.createElement("div"); e.className = "c"; e.style.cssText += css; $("ui").appendChild(e); els[id] = e; } return els[id]; }
// txt("id", "texto", { x, y, tam, peso, a (opacidade), b (desfoque), s (escala), esp, cor, num, sombra, fonte, larg (máx), alinha })
function txt(id, s, o = {}) {
  const e = el(id), a = o.a === undefined ? 1 : o.a; if (a <= .003) return e;
  let tam = o.tam || 92 * UN; const peso = o.peso || 500, esp = o.esp === undefined ? -.022 : o.esp;
  if (o.larg) { const w = larg(s, tam, peso, esp, o.fonte); if (w > o.larg) tam *= o.larg / w; }
  if (e.textContent !== s) e.textContent = s; const st = e.style;
  st.visibility = "visible"; st.width = W + "px"; st.fontSize = F(tam) + "px"; st.fontWeight = peso; st.letterSpacing = F(esp * tam) + "px"; st.fontFamily = o.fonte || CFG.fonte;
  st.textAlign = o.alinha || "center"; st.top = F((o.y === undefined ? MY : o.y) - tam * .5) + "px"; st.left = F((o.x === undefined ? MX : o.x) - (o.alinha === "left" ? 0 : MX)) + "px";
  st.opacity = F(a, 3); st.filter = o.b > .15 ? `blur(${F(o.b)}px)` : "none"; st.transform = o.s && o.s !== 1 ? `scale(${F(o.s, 4)})` : "none"; st.color = o.cor || CFG.texto;
  st.fontVariantNumeric = o.num ? "tabular-nums" : "normal"; st.textShadow = o.sombra ? `0 0 ${F(tam * .5)}px rgba(0,0,0,${F(.55 * o.sombra)}), 0 0 ${F(tam * .12)}px rgba(0,0,0,${F(.4 * o.sombra)})` : "none";
  return e;
}
// Legenda: window.LEGENDA = [["palavra", entra, { ate, y, tam }], ...]. Uma ou duas palavras por vez, no centro.
// Entra saindo do desfoque em ~0,19 s e nunca fica parada: cresce 1% enquanto está na tela.
const LEG = (window.LEGENDA || []).map(([s, t, o]) => ({ s, t: t - .034, ...(o || {}) }));
LEG.forEach((l, i) => { l.fim = l.ate || (LEG[i + 1] ? LEG[i + 1].t : 1e9); });
let SOMBRA = 1;
function legenda(t) {
  let i = -1; for (let k = 0; k < LEG.length; k++) if (t >= LEG[k].t - 1e-4) i = k; else break;
  if (i < 0) return; const l = LEG[i]; if (t >= l.fim - 1e-4) return;
  const vida = l.fim - l.t, d = Math.min(.19, vida * .62), u = pr(t, l.t - .02, l.t + d), e = Z.o3(u), fecha = l.ate ? Z.i2(pr(t, l.fim - .07, l.fim)) : 0;
  txt("legenda", l.s, { tam: (l.tam || 92) * UN, y: l.y, larg: W * .787, a: clamp(.25 + u * 2.2) * (1 - fecha), b: 13 * (1 - e) + 8 * fecha, s: lerp(1.045, 1, e) + .012 * (t - l.t) / Math.max(.3, vida), sombra: SOMBRA });
}
// v1.0.0+fe70594af6
