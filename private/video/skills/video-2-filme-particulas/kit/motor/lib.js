// ============================================================================
// Utilidades. Regra de ouro: tudo é função do tempo `t`. Nada de Math.random(),
// relógio, estado acumulado ou animação CSS: o render pula para qualquer quadro.
// ============================================================================
const CFG = Object.assign({ largura: 1080, altura: 1920, fps: 30, fundo: "#060607", texto: "#F5F3EF", destaque: "#FF3B2F", fonte: "Inter", mono: "JetBrains Mono", bpm: 120, batida0: 0 }, window.FILME || {});
const $ = (id) => document.getElementById(id);
const TAU = Math.PI * 2, RAD = Math.PI / 180;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, u) => a + (b - a) * u;
const pr = (t, a, b) => clamp((t - a) / (b - a));                       // progresso 0..1 entre dois tempos
const F = (v, d = 2) => v.toFixed(d);
const milhar = (v) => String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, ".");

// Curvas. Chegar = saída (o2, o3, expo). Viajar = entrada e saída (io2, io3). Seguir = lin.
const Z = {
  lin: (u) => clamp(u),
  i2: (u) => Math.pow(clamp(u), 2), i3: (u) => Math.pow(clamp(u), 3),
  o2: (u) => 1 - Math.pow(1 - clamp(u), 2), o3: (u) => 1 - Math.pow(1 - clamp(u), 3), o4: (u) => 1 - Math.pow(1 - clamp(u), 4),
  io2: (u) => { u = clamp(u); return u < .5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2; },
  io3: (u) => { u = clamp(u); return u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; },
  expo: (u) => { u = clamp(u); return u >= 1 ? 1 : 1 - Math.pow(2, -10 * u); },
};
// aleatório fixo: o mesmo índice dá sempre o mesmo valor
const rnd = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7 + 1.7) * 43758.5453; return x - Math.floor(x); };
const semente = (n) => () => { n = (n + 0x6D2B79F5) | 0; let z = Math.imul(n ^ (n >>> 15), 1 | n); z = (z + Math.imul(z ^ (z >>> 7), 61 | z)) ^ z; return ((z ^ (z >>> 14)) >>> 0) / 4294967296; };

// Música: compasso(n) devolve o segundo em que começa o compasso n (4/4). pulso() é a pancada que apaga sozinha.
const BATIDA = 60 / CFG.bpm;
const compasso = (n) => CFG.batida0 + n * 4 * BATIDA;
const pulso = (t, t0, d = .12) => t < t0 ? 0 : Math.exp(-(t - t0) / d);

// quadros-chave: [[t, valor, curva], ...]
function kf(ks, t) {
  const n = ks.length; if (t <= ks[0][0]) return ks[0][1]; if (t >= ks[n - 1][0]) return ks[n - 1][1];
  let i = 0; while (i < n - 2 && ks[i + 1][0] <= t) i++;
  return lerp(ks[i][1], ks[i + 1][1], Z[ks[i + 1][2] || "io2"](pr(t, ks[i][0], ks[i + 1][0])));
}
// curva que passa por todos os pontos sem passar deles (cúbica monotônica): boa para gráfico e câmera medida
function mcr(ks, x) {
  const n = ks.length; if (x <= ks[0][0]) return ks[0][1]; if (x >= ks[n - 1][0]) return ks[n - 1][1];
  let i = 0; while (i < n - 2 && ks[i + 1][0] <= x) i++;
  const inc = (j) => (ks[j + 1][1] - ks[j][1]) / (ks[j + 1][0] - ks[j][0]);
  const tan = (j) => { if (j === 0) return inc(0); if (j === n - 1) return inc(n - 2); const a = inc(j - 1), b = inc(j); if (a * b <= 0) return 0;
    const h0 = ks[j][0] - ks[j - 1][0], h1 = ks[j + 1][0] - ks[j][0]; return 3 * (h0 + h1) / ((2 * h1 + h0) / a + (h1 + 2 * h0) / b); };
  const h = ks[i + 1][0] - ks[i][0], u = (x - ks[i][0]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * ks[i][1] + (u3 - 2 * u2 + u) * h * tan(i) + (-2 * u3 + 3 * u2) * ks[i + 1][1] + (u3 - u2) * h * tan(i + 1);
}

// lista de cenas: cena(início, fim, { faz, ui, pos, N, prepara, clipes }) — ver references/motor.md
const CENAS = [];
const cena = (a, b, o) => CENAS.push({ a, b, ...o });
