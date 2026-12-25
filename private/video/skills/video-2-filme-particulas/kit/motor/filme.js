// ===================== roda o filme: window.__render(t) desenha o quadro do segundo t =====================
CENAS.sort((p, q) => p.a - q.a);
const DURA = CFG.duracao || (CENAS.length ? CENAS[CENAS.length - 1].b : 1), OBT = (CFG.obturador || .5) / CFG.fps;   // obturador de 180 graus
window.__filme = { largura: W, altura: H, fps: CFG.fps, duracao: DURA, cenas: CENAS.map((c) => [c.a, c.b]) };
window.__pronto = (async () => {
  await Promise.all([300, 400, 500, 600, 700].map((p) => document.fonts.load(`${p} 100px ${CFG.fonte}`, "Aã0$")).concat(document.fonts.load(`400 30px ${CFG.mono}`)));
  for (const c of CENAS) if (c.prepara) await c.prepara();
})();
const val = (v, t, padrao) => v === undefined ? padrao : typeof v === "function" ? v(t) : v;
window.__render = async (t) => {
  await window.__pronto; const c = CENAS.find((k) => t >= k.a - 1e-5 && t < k.b - 1e-5) || CENAS[CENAS.length - 1], q = {};
  if (c.clipes) for (const [id, k, nome] of c.clipes(t)) q[nome || id] = await G.quadro(id, Math.round(k));
  if (c.pre) c.pre(t);
  // N subquadros por quadro: 1 = parado, 8 = movimento comum, 20 a 30 = movimento rápido (é o motion blur de verdade)
  G.frame(t, (ts) => c.faz(clamp(ts, c.a, c.b - 1e-4), D, q, t), val(c.N, t, 1), OBT, val(c.pos, t, {}));
  for (const k in els) els[k].style.visibility = "hidden";
  SOMBRA = val(c.sombra, t, 1); if (c.ui) c.ui(t); if (!val(c.mudo, t, false)) legenda(t);
};
// aberto no navegador (sem o render): toca em tempo real. Setas = 1 quadro, espaço = pausa, #t=4.2 = parado em 4,2 s
if (!navigator.webdriver) (async () => {
  const cabe = () => { const k = Math.min(innerWidth / W, innerHeight / H); $("q").style.cssText += `transform:scale(${k});transform-origin:0 0;position:absolute;left:${(innerWidth - W * k) / 2}px;top:${(innerHeight - H * k) / 2}px`; }; cabe(); addEventListener("resize", cabe);
  let t = 0, toca = true, ant = performance.now(); const h = location.hash.match(/t=([\d.]+)/); if (h) { t = +h[1]; toca = false; }
  addEventListener("keydown", (e) => { if (e.key === " ") toca = !toca; if (e.key === "ArrowRight") { toca = false; t = Math.min(DURA - 1e-3, t + 1 / CFG.fps); } if (e.key === "ArrowLeft") { toca = false; t = Math.max(0, t - 1 / CFG.fps); } });
  for (;;) { const ag = performance.now(); if (toca) t = (t + Math.min(.1, (ag - ant) / 1000)) % DURA; ant = ag; await window.__render(t); await new Promise(requestAnimationFrame); }
})();
