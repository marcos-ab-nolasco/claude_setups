// ============================================================================
// Base: tempo, movimento, cor, ruído e texto. Regra de ouro: tudo é função do tempo `t`.
// Nada de relógio, Math.random(), transição CSS ou valor guardado do quadro anterior: o render pula para qualquer quadro.
// ============================================================================
const Q = new URLSearchParams(location.search), W = 1080, H = 1920, TAU = Math.PI * 2, RAD = Math.PI / 180;
const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), lerp = (a, b, u) => a + (b - a) * u;
const faz = (t, a, b) => clamp((t - a) / (b - a));                                   // 0 a 1 entre dois tempos, em linha reta
const suave = (u) => (u = clamp(u), u * u * u * (u * (u * 6 - 15) + 10));             // sai devagar e chega devagar, sem tranco nenhum
const viaja = (t, a, b) => suave(faz(t, a, b));

// Resposta de uma mola a uma mudança: 0 → 1 a partir de t = 0. `resp` = segundos até chegar; `quique` 0 = liso, .15 = vivo, .3 = brincalhão.
function mola(t, resp = .6, quique = 0) {
  if (t <= 0) return 0; const w = TAU / resp, z = 1 - clamp(quique, 0, .95); if (z >= .999) return 1 - (1 + w * t) * Math.exp(-w * t);
  const wd = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + z * w / wd * Math.sin(wd * t));
}
// O coração do motor. trilho([[0, 10], [1.2, 40, .8], [1.6, 0, .6, .12]]) devolve uma função de t.
// Cada chave é [quando, valor, duração, quique] (ou "viaja" no lugar do quique: parte e chega macio).
// As mudanças se SOMAM: se a próxima começa antes de a anterior terminar, a velocidade continua. É isso que faz o movimento nunca parar.
function trilho(ks) {
  const passo = (t, [t0, , d = .7, c = 0]) => (c === "viaja" ? suave((t - t0) / d) : c === "reto" ? clamp((t - t0) / d) : mola(t - t0, d, c));
  return (t) => { let v = ks[0][1]; for (let k = 1; k < ks.length; k++) { if (t <= ks[k][0]) continue; v += (ks[k][1] - ks[k - 1][1]) * passo(t, ks[k]); } return v; };
}
const trilhoLog = (ks) => { const f = trilho(ks.map(([t, v, ...r]) => [t, Math.log(v), ...r])); return (t) => Math.exp(f(t)); };   // para zoom: a velocidade parece constante
const deriva = (t, s = 0, per = 7) => (Math.sin(t * TAU / per + s * 2.1) + .6 * Math.sin(t * TAU / (per * .618) + s * 5.3)) / 1.6;   // balanço lento, para nada ficar congelado

// Ruído com semente: igual em todo quadro e em todo computador
const rnd = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7 + 1.7) * 43758.5453; return x - Math.floor(x); };
const GR = Array.from({ length: 512 }, (_, i) => { const a = rnd(i, 1) * TAU, z = rnd(i, 2) * 2 - 1, r = Math.sqrt(1 - z * z); return [r * Math.cos(a), r * Math.sin(a), z]; });
const PM = (() => { const p = Array.from({ length: 256 }, (_, i) => i); for (let i = 255; i > 0; i--) { const j = Math.floor(rnd(i, 3) * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } return [...p, ...p]; })();
function ruido(x, y = 0, z = 0) {                                                     // -1 a 1, macio
  const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), fx = x - X, fy = y - Y, fz = z - Z, u = suave(fx), v = suave(fy), w = suave(fz);
  const g = (i, j, k) => { const q = GR[PM[PM[PM[(X + i) & 255] + ((Y + j) & 255)] + ((Z + k) & 255)]]; return q[0] * (fx - i) + q[1] * (fy - j) + q[2] * (fz - k); };
  return 1.5 * lerp(lerp(lerp(g(0, 0, 0), g(1, 0, 0), u), lerp(g(0, 1, 0), g(1, 1, 0), u), v), lerp(lerp(g(0, 0, 1), g(1, 0, 1), u), lerp(g(0, 1, 1), g(1, 1, 1), u), v), w);
}

// Cor: a mistura passa por OKLab, para o meio do caminho nunca ficar sujo
const lin = (c) => (c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4), srgb = (c) => (c <= .0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - .055), LABS = new Map();
const lab = (h) => { if (LABS.has(h)) return LABS.get(h); const x = h.replace("#", ""), [r, g, b] = [0, 2, 4].map((k) => lin(parseInt(x.slice(k, k + 2), 16) / 255)), l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b), v = [.2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s]; LABS.set(h, v); return v; };
const rgb = ([L, a, b]) => { const l = (L + .3963377774 * a + .2158037573 * b) ** 3, m = (L - .1055613458 * a - .0638541728 * b) ** 3, s = (L - .0894841775 * a - 1.291485548 * b) ** 3; return [4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s].map((c) => Math.round(255 * clamp(srgb(Math.max(0, c))))); };
const mistura = (a, b, u) => { const p = lab(a), q = lab(b); return "#" + rgb(p.map((v, k) => lerp(v, q[k], clamp(u)))).map((v) => v.toString(16).padStart(2, "0")).join(""); };
const alfa = (h, a) => { const x = h.replace("#", ""); return `rgba(${[0, 2, 4].map((k) => parseInt(x.slice(k, k + 2), 16)).join(",")},${clamp(a).toFixed(4)})`; };

// ---------------------------------------------------------------- texto no canvas, letra por letra
const MED = new Map();
// onde cada letra começa, em "em" (já com o ajuste entre pares e o espaçamento pedido)
function mede(txt, { fonte = "Fina", peso = 340, entre = -.02, estilo = "", fixo = 0 } = {}) {
  const k = [txt, fonte, peso, entre, estilo, fixo].join("|"); if (MED.has(k)) return MED.get(k);
  const c = mede.c ??= document.createElement("canvas").getContext("2d"); c.font = `${estilo} ${peso} 200px "${fonte}"`; c.fontKerning = "normal"; const L = [...txt], x = []; let pre = "";
  L.forEach((ch, i) => { x.push((c.measureText(pre + ch).width - c.measureText(ch).width) / 200 + i * entre); pre += ch; });
  if (fixo) { const w0 = c.measureText("0").width / 200; let q = 0; L.forEach((ch, i) => { const w = c.measureText(ch).width / 200, d = /\d/.test(ch) ? w0 : w; x[i] = q + (d - w) / 2; q += d + entre; }); const m = { L, x, w: q - entre, lw: L.map((ch) => c.measureText(ch).width / 200) }; MED.set(k, m); return m; }   // fixo: todo algarismo ocupa o mesmo espaço, e o contador não treme
  const m = { L, x, w: c.measureText(txt).width / 200 + (L.length - 1) * entre, lw: L.map((ch) => c.measureText(ch).width / 200) }; MED.set(k, m); return m;
}
// escreve(c, "texto", x, y, { tam, peso, cor, alinha: "esq" | "meio" | "dir", letra: (i, n) => ({ x, y, a, s, b, g }) })
// letra() devolve quanto cada letra sai do lugar, em "em" (x, y), opacidade a, escala s, desfoque b em px e giro g em graus.
function escreve(c, txt, x, y, o = {}) {
  const { tam = 56, cor = "#111111", alinha = "meio", letra, a = 1, fonte = "Fina", peso = 340, estilo = "" } = o, m = mede(txt, o), x0 = x - (alinha === "meio" ? m.w * tam / 2 : alinha === "dir" ? m.w * tam : 0); if (a <= .003) return m.w * tam;
  c.save(); c.font = `${estilo} ${peso} ${tam}px "${fonte}"`; c.textAlign = "left"; c.textBaseline = "alphabetic"; c.fontKerning = "normal"; c.textRendering = "geometricPrecision"; c.fillStyle = cor; const A = c.globalAlpha * a;
  m.L.forEach((ch, i) => { if (ch === " ") return; const e = letra ? letra(i, m.L.length) : null; if (e && e.a !== undefined && e.a <= .004) return; const px = x0 + (m.x[i] + (e?.x || 0)) * tam, py = y + (e?.y || 0) * tam; c.globalAlpha = A * clamp(e?.a ?? 1); if (e?.cor) c.fillStyle = e.cor; c.filter = e?.b > .25 ? `blur(${e.b.toFixed(2)}px)` : "none";
    const s = e?.s ?? 1, g = e?.g || 0, sy = e?.sy ?? 1; if (s !== 1 || g || sy !== 1) { const mx = m.lw[i] * tam / 2, my = -tam * .34; c.save(); c.translate(px + mx, py + my); c.rotate(g * RAD); c.scale(s, s * sy); c.fillText(ch, -mx, -my); c.restore(); } else c.fillText(ch, px, py); });
  c.restore(); return m.w * tam;
}
const pilula = (c, x, y, w, h, r = h / 2) => { c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, Math.min(r, w / 2, h / 2)); };
const bola = (c, x, y, r) => { c.beginPath(); c.arc(x, y, Math.max(0, r), 0, TAU); };

// ---------------------------------------------------------------- a voz manda no tempo
// fala(2, "gráfico") = segundo exato em que a palavra é dita na linha 2 do roteiro (as linhas contam do 0).
// Vale índice (0 = primeira, -1 = última), "palavra#2" (a segunda vez) e um atraso no fim: fala(2, "gráfico", -.1)
const simples = (s) => String(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
function fala(l, alvo = 0, atraso = 0) {
  if (!window.VOZ) throw new Error("Ainda não há narração: rode python3 reels.py narrar <nome>"); const ps = VOZ.p.filter((p) => p.l === l); if (!ps.length) throw new Error(`O roteiro não tem a linha ${l} (são ${VOZ.linhas.length}, contando do 0)`);
  if (typeof alvo === "number") return ps.at(alvo).s + atraso; const [w, n = 1] = String(alvo).split("#"), q = ps.filter((p) => simples(p.t) === simples(w))[n - 1]; if (!q) throw new Error(`A palavra "${alvo}" não está na linha ${l}: ${ps.map((p) => p.t).join(" ")}`); return q.s + atraso;
}
const fimDaFala = (l) => Math.max(...VOZ.p.filter((p) => p.l === l).map((p) => p.e));
// Vídeo sem narração, só com texto e música: no começo do filme.js, semVoz([[.3, "Toda ideia começa num ponto"], [2.4, "Ele vira um botão"]]). fala() e frase() passam a usar esses tempos.
const semVoz = (ls, passo = .16) => { window.VOZ = { linhas: ls.map(([s, t]) => ({ t, s, e: s + t.split(" ").length * passo })), p: ls.flatMap(([s, t], l) => t.split(" ").map((w, i) => ({ l, t: w, s: s + i * passo, e: s + (i + 1) * passo }))) }; };
// build acf134d697
