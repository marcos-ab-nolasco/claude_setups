// ============================================================================
// "Ponto": um ponto e sessenta linhas. Nada entra e nada sai de cena: tudo vira a próxima coisa.
//   ponto → botão (estica) → gráfico (fatia) → relógio (entorta) → disco (o ponteiro varre) → relevo (tomba e sobe) → lata (empilha) → todos (afasta)
// Cada passagem é de um tipo. Nenhuma se repete.
// Leia como referência de acabamento: os tempos da tabela T casam com as horas marcadas no roteiro.txt. Para um vídeo seu, comece pelo modelo.
// ============================================================================
const T = { estica: 2.40, aperta: 3.58, fatia: 3.84, dobra: 5.52, noite: 6.52, varre: 7.58, tomba: 9.56, empilha: 11.48, pele: 12.08, afasta: 13.74, b: 15.62, c: 16.05, d: 16.45, junta: 17.22, fim: 18.5 };
const TONS = {
  dia: { fundo: "#F5F5F3", borda: "#E9E9E6", tinta: "#131314", ponto: "#FF3B30", sobre: "#FFFFFF", fonte: "Fina", peso: 330, entre: -.022, traco: 1, claro: 1, lata: ["#FBFBFA", "#131314", "#FF2A1F"] },
  noite: { fundo: "#0B0B0C", borda: "#050506", tinta: "#F3F3F1", ponto: "#FF3B30", sobre: "#FFFFFF", fonte: "Fina", peso: 330, entre: -.022, traco: 1, claro: 0, lata: ["#F6F6F4", "#131314", "#FF2A1F"] },
  serifa: { fundo: "#ECE4D4", borda: "#E2D8C4", tinta: "#23392C", ponto: "#C8912B", sobre: "#23392C", fonte: "Serifa", peso: 400, entre: -.012, tam: 1.12, traco: 1.15, claro: 1, lata: ["#23392C", "#ECE4D4", "#C8912B"] },
  larga: { fundo: "#D9F24B", borda: "#CBE63A", tinta: "#151A0A", ponto: "#FF4FA0", sobre: "#151A0A", fonte: "Grotesca", peso: 300, entre: -.035, tam: 1.02, traco: 2.4, claro: 1, reto: 1, lata: ["#151A0A", "#D9F24B", "#FF4FA0"] },
};
const CX = 540, CY = 800, N = 60, K = 52, RELOGIO = 352;                              // centro do objeto, linhas, a linha que vira ponteiro, raio do mostrador
const fi = (i) => (i - 30) * 6;                                                       // ângulo do traço i no mostrador (0 = meio-dia)

// --------------------------------------------------------------- o que cada linha é em cada estado
const VAL = Array.from({ length: N }, (_, i) => { const q = i / (N - 1); return 34 + 356 * Math.pow(q, 1.55) * (i > K ? .86 - (i - K) * .012 : 1) + 46 * (ruido(i * .31, 4.2) + .5 * ruido(i * .83, 9.1)) * (.35 + q); }); VAL[K] = 446;
const tique = (i) => (i % 5 ? 20 : 44);
const ANG = (() => { const v = 2.1, d = T.varre - T.noite; return (t) => { const u = faz(t, T.noite, T.varre); return fi(K) + 6 * viaja(t, 6.1, 6.5) + 354 * Math.pow(u, v) + Math.max(0, t - T.varre) * 354 * v / d; }; })();   // ponteiro: acelera varrendo o dia para a noite e segue girando
const VELP = 354 * 2.1 / (T.varre - T.noite), ATRASO = Array.from({ length: N }, (_, i) => T.varre + (((fi(i) - fi(K) - .01) % 360 + 360) % 360) / VELP), ORD = (() => { const r = ATRASO.map((v, i) => [v, i]).sort((a, b) => b[0] - a[0]), o = []; r.forEach(([, i], k) => (o[i] = k)); return o; })(), DE = ORD.map((_, o) => ORD.indexOf(o));   // a ordem em que o ponteiro arrasta cada traço decide o sulco dele
const SULCO = (o) => lerp(124, 366, o / (N - 1));
const GIRO = (() => { const passo = 1 / 240, n = Math.ceil((T.fim + 1) / passo), a = new Float32Array(n + 1), vel = trilho([[0, 0], [T.varre, VELP, .05], [T.varre + .35, 96, 1.0], [T.tomba, 15, 1.1]]); for (let i = 0; i < n; i++) a[i + 1] = a[i] + vel(i * passo) * passo; return (t) => { const k = clamp(t / passo, 0, n - 1), i = Math.floor(k); return lerp(a[i], a[i + 1], k - i); }; })();   // graus que o disco já girou (velocidade somada)
// Relevo: 60 curvas de nível de uma montanha calculada de verdade. altura(x, y) é o terreno; para cada direção, anda do pé ao cume e anota onde cada nível é cruzado.
const LUZ = 236, M = 300, NIVEL = (() => {
  const altura = (x, y) => { const r = Math.hypot(x * 1.06, y), a = suave(r / 150), cr = (f, k) => 1 - Math.abs(ruido(x / f + k, y / f + 2.7 * k, k)) * 2.2; return 1.02 - Math.pow(r / 392, .90) + a * (.135 * (cr(205, 1.31) - .45) + .060 * (cr(96, 2.17) - .45)) + .014 * ruido(x / 24, y / 24, 3); };
  const R = Array.from({ length: N }, () => new Float32Array(M + 1)), RM = 470; for (let m = 0; m < M; m++) { const c = Math.cos(m / M * TAU), k = Math.sin(m / M * TAU); let o = N - 1, r = RM; for (; o >= 0; o--) { const z = 1 - o / (N - 1) * .985; while (r > 2 && altura(c * r, k * r) < z) r -= .8; R[o][m] = Math.max(r, 2 + o * .9); } }
  const G = [1, 4, 7, 4, 1].map((v) => v / 17); return R.map((l) => { const n = new Float32Array(M + 1); for (let m = 0; m <= M; m++) for (let j = -2; j <= 2; j++) n[m] += l[(m + j + M) % M] * G[j + 2]; return n; });
})();
const ALTO_M = 455, zMonte = (o) => ALTO_M * (1 - o / (N - 1));
const LATA = { alto: 700, raio: 152, rotulo: [.040, .949], perfil: [[0, 0], [0, .66], [0, .70], [.003, .745], [.012, .775], [.024, .80], [.042, .872], [.060, .938], [.078, .980], [.096, .997], [.115, 1], [.5, 1], [.855, 1], [.874, .996], [.892, .982], [.910, .957], [.928, .925], [.945, .893], [.958, .870], [.966, .862], [.973, .866], [.982, .886], [.991, .896], [.998, .886], [1, .872], [.994, .858], [.975, .846], [.969, .835], [.969, .5], [.969, 0]] };
let lata; const zLata = (o) => LATA.alto * (.5 - o / (N - 1)), rLata = (z) => { const h = z / LATA.alto + .5, p = LATA.perfil.slice(2, 25); for (let i = 0; i + 1 < p.length; i++) if (h <= p[i + 1][0]) return LATA.raio * lerp(p[i][1], p[i + 1][1], faz(h, p[i][0], p[i + 1][0])); return LATA.raio * .872; };

// --------------------------------------------------------------- movimentos principais
const D_PONTO = 40, zoomPonto = trilhoLog([[0, 5200], [-.16, D_PONTO, 1.62]]);          // abre colado no ponto e recua
const foge = (z) => (z - D_PONTO) / (5200 - D_PONTO);                                  // quanto o ponto está fora do centro, conforme o zoom
const volta = (t) => faz(t, 17.72, T.fim);                                              // no fim, mergulha no ponto: o último quadro é o primeiro
const BT = { w: trilho([[0, D_PONTO], [2.18, 33, .3], [T.estica, 436, .62, .17]]), h: trilho([[0, D_PONTO], [2.18, 33, .3], [T.estica + .03, 126, .56, .2]]), s: trilho([[0, 1], [T.aperta, .925, .16], [T.aperta + .15, 1, .5, .3]]) };
const passoB = (b) => lerp(13.1, TAU * RELOGIO / 60, b ** 3), curta = (b) => 1 - (1 - b) ** 1.7;   // ao entortar, o anel nasce pequeno e as barras encolhem cedo: nada sai da tela
const dobra = (t) => viaja(t, T.dobra, T.dobra + 1.0), TOMBA = trilho([[0, 0], [T.tomba, 62, 1.15], [T.empilha, 79.5, 1.1]]);
const SOBE = trilho([[0, 0], [T.tomba + .05, 168, 1.1], [T.empilha + .1, 0, 1.0]]), CORTE = (t) => lerp(-LATA.alto / 2 - 4, LATA.alto / 2 + 60, suave(faz(t, T.pele, T.pele + .95)));
const GLATA = trilho([[0, -42], [T.pele - .1, 0, 1.5], [12.9, 26, 5]]), AFASTA = (t) => viaja(t, T.afasta, T.afasta + 1.25);
const CEL = { dx: 850, dy: 815 }, ZOOM_FIM = .445, SOBE_Q = -66;
const camera = (t) => { const u = AFASTA(t), z = Math.exp(lerp(0, Math.log(ZOOM_FIM), u)) * (1 + .035 * viaja(t, 4.6, 5.6) - .035 * viaja(t, 5.5, 6.6) + .05 * viaja(t, 8.4, 9.8) - .05 * viaja(t, 9.8, 11) + .045 * viaja(t, 10.2, 11.6) - .045 * viaja(t, 11.5, 12.6) + .05 * viaja(t, 12.4, 13.9) * (1 - u)); return { x: -CEL.dx / 2 * u, y: -CEL.dy * u, z, g: 0 }; };

// --------------------------------------------------------------- desenho
function traco(c, xs, cor, larg, cap = "round") { c.strokeStyle = cor; c.lineWidth = larg; c.lineCap = cap; c.beginPath(); c.moveTo(xs[0], xs[1]); for (let i = 2; i < xs.length; i += 2) c.lineTo(xs[i], xs[i + 1]); c.stroke(); }

// As 60 linhas enquanto são retas ou arcos: fatia do botão → barra → traço do relógio → sulco
function linhasPlanas(c, t, tom, o = {}) {
  const b = o.b ?? dobra(t), esp = (o.esp || 1) * tom.traco, cap = tom.reto ? "butt" : "round", s = passoB(b), topo = lerp(190, -RELOGIO, b), vivo = o.vivo;
  for (let i = 0; i < N; i++) {
    if (o.so && !o.so(i)) continue; const st = T.fatia + Math.abs(i - 32) / 30 * .20, u = vivo ? 1 : mola(t - st, .72, .13), v = t - ATRASO[i], L = lerp(VAL[i] * (1 + .05 * Math.sin(t * 2.6 - i * .22)) , tique(i), curta(b)), cor = u >= .999 ? tom.tinta : mistura(tom.ponto, tom.tinta, vivo ? 1 : viaja(t, st + .02, st + .34)), lg = Math.min(vivo && b < .5 ? 18 : 99, lerp(436 / 60 + .9, lerp(5, i % 5 ? 2.6 : 4, b), vivo ? 1 : viaja(t, st, st + .4)) * (u < .5 && !vivo ? 1 : esp));
    if (i === K && b > 0 && !vivo) continue;                                          // a linha K vira o ponteiro (desenhada à parte)
    if (!vivo && v > 0) {                                                             // varrida pelo ponteiro: o traço encolhe, corre em volta e fecha o sulco
      const ro = lerp(RELOGIO + 20 - L / 2, SULCO(ORD[i]), suave(v / .62)), len = L * (1 - suave(v / .20)), al = 360 * suave((v - .03) / .64), hd = fi(i) + 96 * v + (VELP - 96) * .30 * (1 - Math.exp(-v / .30)); sulco(c, t, tom, i, ro, len, hd, al, v, esp); continue;
    }
    if (!vivo && u < .12) { const me = (x) => (Math.abs(x) > 155 ? Math.sqrt(Math.max(0, 63 ** 2 - (Math.min(218, Math.abs(x)) - 155) ** 2)) : 63), x0 = (i - 29.5) * 436 / 60, dx = lerp(0, (i - 30) * s + 6.5 - x0, u), xa = x0 - 3.95, xb = x0 + 3.95, q = suave(u / .12), mA = lerp(me(xa), me(x0), q), mB = lerp(me(xb), me(x0), q), y1 = (m) => lerp(m, topo, u), y0 = (m) => lerp(-m, topo - L, u); c.fillStyle = cor; c.beginPath(); c.moveTo(xa + dx, y0(mA)); c.lineTo(xb + dx, y0(mB)); c.lineTo(xb + dx, y1(mB)); c.lineTo(xa + dx, y1(mA)); c.fill(); continue; }
    if (b < .0004) { const x0 = (i - 29.5) * 436 / 60, meia = Math.abs(x0) > 436 / 2 - 63 ? Math.sqrt(Math.max(0, 63 ** 2 - (Math.abs(x0) - 155) ** 2)) : 63, x = lerp(x0, (i - 30) * s + 6.5, u), y1 = lerp(meia, topo, u), y0 = lerp(-meia, topo - L, u); c.strokeStyle = cor; c.lineWidth = lg; c.lineCap = u < .06 ? "butt" : cap; c.beginPath(); c.moveTo(x, y1); c.lineTo(x, y0); c.stroke(); continue; }
    const ro = 60 * s / (TAU * b), a = fi(i) * RAD * b, sx = Math.sin(a), cy = -Math.cos(a), yc = topo + ro, r0 = ro + lerp(0, 20 - tique(i), b), x6 = 6.5 * (1 - b); c.strokeStyle = cor; c.lineWidth = lg; c.lineCap = cap; c.beginPath(); c.moveTo(sx * r0 + x6, yc + cy * r0); c.lineTo(sx * (r0 + L) + x6, yc + cy * (r0 + L)); c.stroke();
  }
}
const luzDisco = (a, t) => { const k = (g, l) => Math.exp(-(((((a - g) % 360 + 540) % 360 - 180) / l) ** 2)); const m = 4 * deriva(t, 1, 5); return .17 + .78 * (k(-38 + m, 19) + k(142 + m, 19)) + .30 * (k(-8 + m, 10) + k(172 + m, 10)) + .16 * k(64 - m, 14) + .16 * k(244 - m, 14); };
// desenha uma linha com brilho que muda ao longo dela (junta os trechos de mesmo brilho, para não abrir emenda)
function fioDeLuz(c, P, n, brilho, cor, larg, a = 1, cap = "butt") { const F = 26, g = new Array(F + 1); let ant = -1; for (let m = 0; m < n; m++) { const k = Math.round(clamp(brilho(m)) * F), p = (g[k] ??= new Path2D()); if (ant !== k) p.moveTo(P[m * 2], P[m * 2 + 1]); p.lineTo(P[m * 2 + 2], P[m * 2 + 3]); ant = k; } c.lineWidth = larg; c.lineCap = cap; c.lineJoin = "round"; for (let k = 1; k <= F; k++) if (g[k]) { c.strokeStyle = alfa(cor, k / F * a); c.stroke(g[k]); } }
const onda = (r, t) => { const b = t - 8, u = ((b % .5) + .5) % .5 / .5; return b < 0 ? 0 : 5.5 * (1 - u) * Math.exp(-(((r - lerp(90, 430, 1 - (1 - u) ** 2)) / 46) ** 2)); };
function sulco(c, t, tom, i, ro, len, hd, al, v, esp) {
  const n = Math.max(2, Math.ceil(al / 2.5)), forma = viaja(v, .06, .5), P = new Float32Array((n + 1) * 2); for (let k = 0; k <= n; k++) { const s = k / n, a = (hd - al * (1 - s)) * RAD, r = ro + (s - .5) * len + onda(ro, t) * forma; P[k * 2] = Math.sin(a) * r; P[k * 2 + 1] = -Math.cos(a) * r; }
  fioDeLuz(c, P, n, (k) => lerp(1, luzDisco(hd - al * (1 - (k + .5) / n), t), forma), tom.tinta, lerp(i % 5 ? 2.6 : 4, 1.5, forma) * esp, 1, forma > .5 ? "butt" : "round");
}

// As 60 linhas como anéis no espaço: sulco → curva de nível → anel da lata. De baixo para cima, cada anel tapa o que está atrás.
function aneis(c, t, tom, o = {}) {
  const tb = o.tomba ?? TOMBA(t), g = o.giro ?? GIRO(t) * .55, dy = o.sobe ?? SOBE(t), esp = (o.esp || 1) * tom.traco, pula = o.pula || 1;
  for (let q = N - 1; q >= 0; q -= pula) {
    const uT = o.uT ?? mola(t - (T.tomba + .04 + .007 * q), 1.0, .10), uC = o.uC ?? mola(t - (T.empilha + .0065 * (N - 1 - q)), .86, .07), zl = zLata(q), z = lerp(zMonte(q) * uT, zl, uC), rl = rLata(zl), rs = SULCO(q), nv = NIVEL[q]; if (o.corte !== undefined && uC > .97 && z < o.corte) continue;
    const P = new Float32Array((M + 1) * 2); for (let m = 0; m <= M; m++) { const a = (m / M * 360 + g) * RAD, r = lerp(lerp(rs, nv[m], uT), rl, uC) + onda(rs, t) * (1 - clamp(uT * 2)), p = proj3(Math.sin(a) * r, -Math.cos(a) * r, z, tb); P[m * 2] = p[0]; P[m * 2 + 1] = p[1] + dy; }
    if (o.cheio !== 0) { c.beginPath(); c.moveTo(P[0], P[1]); for (let m = 1; m <= M; m++) c.lineTo(P[m * 2], P[m * 2 + 1]); c.closePath(); const w = 470, mi = clamp(uT) * (1 - clamp(uC)), gr = c.createLinearGradient(-w * .8, dy - w * .5, w * .6, dy + w * .35), k = 1 - q / (N - 1); gr.addColorStop(0, mistura(tom.fundo, tom.tinta, mi * (.07 + .13 * k))); gr.addColorStop(1, mistura(tom.fundo, tom.tinta, mi * .012)); c.fillStyle = gr; c.globalAlpha = 1; c.fill(); }
    // a luz vem de um lado: cada trecho brilha conforme a encosta olha para ela
    const mist = clamp(uT) * (1 - clamp(uC)); fioDeLuz(c, P, M, (m) => { const a = m / M * 360 + g, m1 = (m + 1) % M, m0 = (m + M - 1) % M, dr = (nv[m1] - nv[m0]) / (TAU * 2 / M) / nv[m], an = a - Math.atan(dr) / RAD * mist, face = Math.max(0, Math.cos((an - LUZ) * RAD)), borda = Math.exp(-(((((a + 360) % 360) - 270) / 16) ** 2)) + Math.exp(-(((((a + 360) % 360) - 90) / 16) ** 2)); return lerp(lerp(luzDisco(a, t), .17 + .83 * Math.pow(face, 1.5), clamp(uT)), .24 + .62 * borda + (Math.cos(a * RAD) < 0 ? .14 : -.04), clamp(uC)); }, tom.tinta, lerp(1.5, 1.4, clamp(uT)) * esp, o.a ?? 1);
  }
}
const cume = (t, o = {}) => { const tb = o.tomba ?? TOMBA(t), uT = o.uT ?? mola(t - (T.tomba + .04), 1.0, .10), dy = o.sobe ?? SOBE(t); return (z) => { const p = proj3(0, 0, ALTO_M * uT + z, tb); return [p[0], p[1] + dy]; }; };

function desenhaLata(c, t, tom, { corte = 1e4, giro = GLATA(t), tomba = TOMBA(t), sombra = 1 } = {}) {
  const cv = lata({ giro, tomba, corte, claro: tom.claro, pele: peles.get(tom), acento: tom.ponto }), w = lata.larg, h = lata.altura, pe = proj3(0, 0, -LATA.alto / 2, tomba)[1];
  if (tom.claro) { c.save(); c.globalAlpha = .34 * sombra; c.filter = "blur(26px)"; c.fillStyle = mistura(tom.fundo, tom.tinta, .62); c.beginPath(); c.ellipse(34, pe + 12, LATA.raio * 1.02, 30, 0, 0, TAU); c.fill(); c.restore(); }
  else { const r = (desenhaLata.chao ??= Object.assign(document.createElement("canvas"), { width: w, height: 240 })), k = r.getContext("2d"); k.globalCompositeOperation = "copy"; k.filter = "blur(4px)"; k.setTransform(1, 0, 0, -1, 0, 0); k.drawImage(cv, 0, -h / 2 - pe - 14, w, h); k.setTransform(1, 0, 0, 1, 0, 0); k.filter = "none"; k.globalCompositeOperation = "destination-in"; const g = k.createLinearGradient(0, 0, 0, 190); g.addColorStop(0, "rgba(0,0,0,.26)"); g.addColorStop(.4, "rgba(0,0,0,.07)"); g.addColorStop(1, "rgba(0,0,0,0)"); k.fillStyle = g; k.fillRect(0, 0, w, 240); c.save(); c.globalAlpha *= sombra; c.drawImage(r, -w / 2, pe + 2); c.restore(); }
  c.drawImage(cv, -w / 2, -h / 2, w, h);
}
const peles = new Map();
function rotulo(tom) { const [f, ti, p] = tom.lata, cv = document.createElement("canvas"), k = 2.6, w = TAU * LATA.raio, h = LATA.alto * (LATA.rotulo[1] - LATA.rotulo[0]); cv.width = Math.round(w * k); cv.height = Math.round(h * k); const c = cv.getContext("2d"); c.scale(cv.width / w, cv.height / h); c.fillStyle = f; c.fillRect(0, 0, w, h); for (const x of [w / 2, 0, w]) { c.fillStyle = p; bola(c, x, h * .40, 54); c.fill(); escreve(c, "ponto", x, h * .40 + 118, { tam: 44 * (tom.tam || 1), peso: tom.peso, fonte: tom.fonte, entre: tom.entre, cor: ti }); escreve(c, "água com gás", x, h - 62, { tam: 17 * (tom.tam || 1), peso: tom.fonte === "Fina" ? 420 : tom.peso, fonte: tom.fonte, entre: 0, cor: alfa(ti, .75) }); escreve(c, "350 ml", x, h - 38, { tam: 17 * (tom.tam || 1), peso: tom.fonte === "Fina" ? 420 : tom.peso, fonte: tom.fonte, entre: 0, cor: alfa(ti, .75) }); } return cv; }

// --------------------------------------------------------------- as formas sozinhas, para o quadro final (todas vivas ao mesmo tempo)
const FORMAS = {
  botao(c, t, tom, e) { const s = 1 - .05 * Math.exp(-(((t - 14.2) % 1.1 + 1.1) % 1.1) * 6); c.save(); c.scale(1.35 * s, 1.35 * s); c.fillStyle = tom.ponto; pilula(c, 0, 0, 436, 126, tom.reto ? 22 : 63); c.fill(); escreve(c, "Começar", 0, 15, { tam: 43 * (tom.tam || 1), peso: tom.fonte === "Fina" ? 430 : tom.peso, fonte: tom.fonte, entre: tom.entre, cor: tom.sobre }); c.restore(); return [0, 0, 60]; },
  grafico(c, t, tom, e) { c.save(); c.scale(.80, .80); c.translate(0, 40); const L = VAL[K] * (1 + .05 * Math.sin(t * 2.6 - K * .22)); linhasPlanas(c, t, tom, { b: 0, vivo: 1, esp: e * 1.5, so: (i) => i % 2 === 0 && i !== K }); const x = (K - 30) * 13.1 + 6.5; traco(c, [x, 190, x, 190 - L], tom.ponto, 8 * e * tom.traco ** .5, tom.reto ? "butt" : "round"); c.fillStyle = tom.ponto; bola(c, x, 190 - L, 25); c.fill(); c.restore(); return [x * .8, (230 - L) * .8, 20]; },
  relogio(c, t, tom, e) { c.save(); c.scale(.86, .86); linhasPlanas(c, t, tom, { b: 1, vivo: 1, esp: e * 1.25 }); ponteiros(c, t, tom, 1, e * 1.1); const a = t * 52 * RAD; traco(c, [-Math.sin(a) * 60, Math.cos(a) * 60, Math.sin(a) * 318, -Math.cos(a) * 318], tom.ponto, 5 * e, tom.reto ? "butt" : "round"); c.fillStyle = tom.ponto; bola(c, 0, 0, 24); c.fill(); c.restore(); return [0, 0, 20]; },
  disco(c, t, tom, e) { c.save(); c.scale(.96, .96); aneis(c, t, tom, { uT: 0, uC: 0, tomba: 0, sobe: 0, giro: GIRO(t), pula: 3, esp: e * 1.15 }); c.fillStyle = tom.ponto; bola(c, 0, 0, 104); c.fill(); selo(c, t, tom, 1); c.restore(); return [0, 0, 100]; },
  relevo(c, t, tom, e) { c.save(); c.scale(.80, .80); aneis(c, t, tom, { uT: 1, uC: 0, tomba: 62, sobe: 190, giro: t * 14, pula: 3, esp: e * 1.1 }); const f = cume(t, { uT: 1, tomba: 62, sobe: 190 }), [x0, y0] = f(0), [x1, y1] = f(96); traco(c, [x0, y0, x1, y1], tom.tinta, 2.5 * e); c.fillStyle = tom.ponto; bola(c, x1, y1, 26); c.fill(); c.restore(); return [x1 * .80, y1 * .80, 22]; },
};
function ponteiros(c, t, tom, u, e = 1) { const cap = tom.reto ? "butt" : "round", h = 304 + 60 * viaja(t, 6.3, 7.8) + t * 2, m = 54 + 720 * viaja(t, 6.2, 8.0) + t * 9; for (const [a, r, l] of [[h, 168, 10], [m, 262, 6]]) { const k = a * RAD; traco(c, [0, 0, Math.sin(k) * r * u, -Math.cos(k) * r * u], tom.tinta, l * e, cap); } }
function selo(c, t, tom, a) { c.save(); c.rotate(GIRO(t) * RAD); escreve(c, "lado A", 0, -52, { tam: 23, peso: 480, cor: tom.sobre, entre: .01, a }); c.globalAlpha *= a; traco(c, [-26, 58, 26, 58], alfa(tom.sobre, .75), 2); c.restore(); c.fillStyle = tom.fundo; c.save(); c.globalAlpha *= a; bola(c, 0, 0, 8); c.fill(); c.restore(); }

// --------------------------------------------------------------- legenda: o começo fica e desliza; só o nome troca, cada vez de um jeito
const Y_LEG = 1346, TAM = 60;
const NOMES = [["botão", 2.78, 4.02, "abre"], ["gráfico", 4.24, 5.86, "cresce"], ["relógio", 6.10, 7.94, "roda"], ["música", 8.20, 9.82, "onda"], ["lugar", 10.04, 11.82, "cai"], ["produto", 12.02, 13.72, "luz"]];
function legenda(c, t, tom) {
  const o = { tam: TAM, peso: tom.peso, fonte: tom.fonte, entre: tom.entre, alinha: "esq" }, w = (s) => mede(s, o).w * TAM, esp = TAM * .25, apaga = (a) => alfa(tom.tinta, a);
  if (t < 2.6) { let x = 540 - w("Toda ideia começa num ponto") / 2; const fora = t - 2.12; for (const p of VOZ.p.filter((p) => p.l === 0)) { const v = t - p.s + .05, u = mola(v, .6); escreve(c, p.t, x, Y_LEG, { ...o, cor: tom.tinta, letra: (i) => ({ a: faz(v - i * .014, 0, .2) * (1 - faz(fora - i * .01, 0, .2)), y: .18 * (1 - u) - .25 * suave(fora / .3), b: 8 * (1 - suave((v - i * .014) / .3)) + 8 * suave(fora / .26) }) }); x += w(p.t) + esp; } }
  if (t > 2.1 && t < 14.2) {
    const k1 = 1 - viaja(t, 3.98, 4.34), ka = viaja(t, 7.98, 8.22) - viaja(t, 9.78, 10.02), larg = LARG_NOME ??= trilho([[0, w(NOMES[0][0])], ...NOMES.slice(1).map(([n, s], j) => [s - .16, w(n), .5])]), wv = w("Ele vira") + esp, sai = t - 13.62;
    let x = 540 - (wv * k1 + w("um") + w("a") * ka + esp + larg(t)) / 2; const pal = (txt, x, s) => escreve(c, txt, x, Y_LEG, { ...o, cor: apaga(.46), letra: (i) => ({ a: faz(t - s - i * .015, 0, .2) * (1 - faz(sai - i * .012, 0, .2)), y: .16 * (1 - mola(t - s, .55)), b: 7 * (1 - suave((t - s) / .28)) + 8 * suave(sai / .24) }) });
    if (k1 > .003) { c.save(); c.globalAlpha *= suave((k1 - .35) / .65); let q = x - wv * (1 - k1); for (const [p, s] of [["Ele", 2.20], ["vira", 2.46]]) { pal(p, q, s); q += w(p) + esp; } c.restore(); } x += wv * k1; pal("um", x, 2.66); x += w("um"); if (ka > .003) escreve(c, "a", x, Y_LEG, { ...o, cor: apaga(.46 * ka) }); x += w("a") * ka + esp;
    for (const [n, s, e, modo] of NOMES) { if (t < s - .02 || t > e + .3) continue; const f = t - e + .02; escreve(c, n, x, Y_LEG, { ...o, cor: tom.tinta, letra: (i, q) => { const l = ENTRA[modo](i, q, t - s, { cor: tom.tinta, acento: tom.ponto }); return { ...l, a: (l.a ?? 1) * (1 - faz(f - i * .012, 0, .16)), b: (l.b || 0) + 7 * suave(f / .2), y: (l.y || 0) - .12 * suave(f / .25) }; } }); }
  }
  // "Tudo num movimento só": uma linha contínua que vem da direita e vai assentando
  const tam = TAM * (tom.tam || 1), q = { ...o, tam };
  if (t > 13.8 && t < 15.62) { const tot = w("Tudo num movimento só"), f = t - 15.38; let x = 540 - tot / 2, k = 0; for (const p of VOZ.p.filter((p) => p.l === 7)) { const s = p.s - .06, txt = p.t; escreve(c, txt, x, Y_LEG, { ...q, cor: tom.tinta, letra: (i) => { const v = t - s - i * .012, u = 1 - Math.exp(-v * 7.5); return { x: v > 0 ? 1.9 * (1 - u) : 9, a: faz(v, 0, .22) * (1 - faz(f - (k + i) * .008, 0, .16)), b: 10 * (1 - suave(v / .36)), y: -.14 * suave(f / .2) }; } }); x += w(txt) + esp; k += txt.length; } }
  if (t >= 15.48) { const frase = "no estilo da sua marca", m = mede(frase, q), sai = t - 17.42; escreve(c, frase, 540, Y_LEG, { ...q, alinha: "meio", cor: tom.tinta, letra: (i) => { const v = t - 15.50 - i * .022; return { a: faz(v, 0, .18) * (1 - faz(sai - i * .012, 0, .22)), b: (t < 16 ? 8 * (1 - suave(v / .3)) : 0) + 8 * suave((sai - i * .012) / .24) }; } }); }
}
let LARG_NOME;

// --------------------------------------------------------------- uma cena inteira, num tom
function cena(c, t, tom) {
  const g = c.createRadialGradient(CX, CY - 60, 80, CX, CY, 1250); g.addColorStop(0, tom.fundo); g.addColorStop(1, tom.borda); c.fillStyle = g; c.fillRect(0, 0, W, H);
  const cam = camera(t), u = AFASTA(t); c.save(); c.translate(CX, CY + SOBE_Q * u * (1 - volta(t))); c.scale(cam.z, cam.z); c.translate(-cam.x, -cam.y);
  if (u > 0) return quadro(c, t, tom, cam), c.restore(), legenda(c, t, tom);

  if (t < T.fatia) {                                                                  // ponto → botão
    const z = zoomPonto(t), k = foge(z), w = t < 2 ? z : BT.w(t), h = t < 2 ? z : BT.h(t), s = BT.s(t), gota = faz(t, 1.30, 2.5); if (gota > 0 && gota < 1) { c.strokeStyle = alfa(tom.tinta, .30 * (1 - gota) ** 1.6); c.lineWidth = 1.6; bola(c, 0, 0, 20 + 330 * (1 - (1 - gota) ** 3)); c.stroke(); }
    c.save(); c.translate(-1900 * k, 1640 * k); c.scale(s, s); if (t > T.estica) { c.shadowColor = alfa(tom.ponto, .34 * mola(t - T.estica, .7) * lerp(1, .35, 1 - (s - .925) / .075) * (1 - viaja(t, T.aperta + .02, T.fatia))); c.shadowBlur = 58 * s; c.shadowOffsetY = 24 * s; } c.fillStyle = tom.ponto; if (t < 2) bola(c, 0, 0, w / 2); else pilula(c, 0, 0, w, h); c.fill(); c.shadowColor = "transparent";
    if (t > T.estica) { c.save(); pilula(c, 0, 0, w, h); c.clip(); const v = t - T.estica - .20; escreve(c, "Começar", 0, 15, { tam: 43, peso: 430, entre: -.012, cor: tom.sobre, letra: (i, n) => ({ a: faz(v - Math.abs(i - 3) * .03, 0, .22), b: 7 * (1 - suave((v - Math.abs(i - 3) * .03) / .3)), x: (i - 3) * -.10 * (1 - mola(v, .6)) }) }); const br = faz(t, T.aperta + .02, T.fatia); if (br > 0 && br < 1) { c.fillStyle = `rgba(255,255,255,${.24 * (1 - br) ** 1.5})`; bola(c, 26, 14, 20 + 300 * suave(br)); c.fill(); } c.restore(); } c.restore();
  }
  const nitido = t - T.fatia;
  if (t >= T.fatia && t < T.tomba + .0001) {
    const s = t < 4.9 ? BT.s(t) : 1; c.save(); c.scale(s, s); linhasPlanas(c, t, tom); c.restore(); numero(c, t, tom);
    if (nitido < .24) escreve(c, "Começar", 0, 15, { tam: 43, peso: 430, entre: -.012, cor: tom.sobre, letra: (i) => ({ a: 1 - faz(nitido - Math.abs(i - 3) * .012, 0, .16), x: (i - 3) * .12 * suave(nitido / .24), b: 6 * faz(nitido, 0, .2) }) });
    // a barra mais alta entorta junto, entra até o centro e vira o ponteiro
    const b = dobra(t); if (t > T.dobra - .0001 && t < T.varre + .75) { const s = passoB(b), ro = 60 * s / (TAU * Math.max(b, 1e-4)), an = b < 1 ? fi(K) * b : ANG(t), k = an * RAD, topo = lerp(190, -RELOGIO, b), yc = topo + ro, r0 = ro, r1 = r0 + VAL[K] * (1 - curta(b)) * (1 + .05 * Math.sin(t * 2.6 - K * .22)) - 30 * b, dentro = viaja(t, 6.02, 6.62), so = 1 - viaja(t, T.varre + .12, T.varre + .62), sx = Math.sin(k), sy = -Math.cos(k), ri = lerp(r0, -58, dentro); if (b < 1e-3) { const x = (K - 30) * 13.1 + 6.5; traco(c, [x, 190, x, 190 - VAL[K] * (1 + .05 * Math.sin(t * 2.6 - K * .22))], tom.ponto, 5); } else { if (t > 6.2) ponteiros(c, t, tom, mola(t - 6.2, .8) * (1 - viaja(t, T.varre + .05, T.varre + .42))); if (b >= 1 || t > 6.3) { const aT = fi(K) * RAD, a = viaja(t, 6.3, 6.6); if (t < ATRASO[K]) traco(c, [Math.sin(aT) * (RELOGIO + 0), -Math.cos(aT) * (RELOGIO + 0), Math.sin(aT) * (RELOGIO + 20), -Math.cos(aT) * (RELOGIO + 20)], alfa(tom.tinta, a), 2.6); } traco(c, [sx * ri * so + 6.5 * (1 - b), yc + sy * ri * so, sx * r1 * so + 6.5 * (1 - b), yc + sy * r1 * so], tom.ponto, lerp(5, 4.4, b)); } }
    if (t > ATRASO[K] - .0001) { const v = t - ATRASO[K]; sulco(c, t, tom, K, SULCO(0), 0, ANG(ATRASO[K]) + 96 * v + (VELP - 96) * .30 * (1 - Math.exp(-v / .30)), 360 * suave(v / .66), Math.max(.6, v), 1); }
    pontoPlano(c, t, tom);
  }
  if (t > T.tomba) {
    const corte = t > T.pele ? CORTE(t) : undefined; if (corte !== undefined) desenhaLata(c, t, tom, { corte, sombra: viaja(t, T.pele, T.pele + .7) }); if (corte === undefined || corte < LATA.alto / 2 + 20) aneis(c, t, tom, { corte, cheio: t > T.pele ? 0 : 1 });
    pontoSolto(c, t, tom);
  }
  c.restore(); if (t > T.aperta - .5 && t < T.fatia + .4) toque(c, t); if (t < 1.1) { const z = zoomPonto(t), k = foge(z); c.save(); c.beginPath(); c.rect(0, 0, W, H); c.arc(CX - 1900 * k, CY + 1640 * k, z / 2, 0, TAU); c.clip("evenodd"); legenda(c, t, tom); c.restore(); } else legenda(c, t, tom);
}
// o ponto: em cima da barra mais alta → no centro do relógio → selo do disco
function pontoPlano(c, t, tom) {
  const b = dobra(t), nasce = mola(t - T.fatia - .34, .6, .2), L = VAL[K] * (1 + .05 * Math.sin(t * 2.6 - K * .22)), u = mola(t - T.fatia - Math.abs(K - 32) / 30 * .2, .72, .13); let x, y; if (b < .0004) { x = lerp((K - 29.5) * 436 / 60, (K - 30) * 13.1 + 6.5, u); y = lerp(-50, 190 - L, u); } else { const s = passoB(b), ro = 60 * s / (TAU * b), a = fi(K) * RAD * b, r = lerp(ro + L * (1 - curta(b)) - 30 * b, 0, viaja(t, 5.98, 6.62)), yc = lerp(190, -RELOGIO, b) + ro; x = Math.sin(a) * r + 6.5 * (1 - b); y = yc - Math.cos(a) * r; }
  const d = lerp(0, 30, nasce) - 6 * viaja(t, 6.0, 6.6) + 184 * mola(t - T.varre - .34, .95, .12); c.fillStyle = tom.ponto; bola(c, x, y, d / 2); c.fill(); if (t > 8.1) selo(c, t, tom, viaja(t, 8.15, 8.5));
}
// o ponto: selo → alfinete no cume → marca na lata
function pontoSolto(c, t, tom) {
  const f = cume(t), pula = mola(t - 10.0, .62, .32), alt = 112 * pula * (1 - viaja(t, T.empilha - .05, T.empilha + .45)), [x0, y0] = f(0), [x1, y1] = f(alt), d = trilho([[0, 208], [T.tomba - .02, 34, .7], [T.empilha + .12, 108, .95, .06]])(t), v = viaja(t, T.empilha + .02, T.empilha + .92), g = GLATA(t) * RAD, zc = LATA.alto * (LATA.rotulo[1] - .40 * (LATA.rotulo[1] - LATA.rotulo[0]) - .5), p = proj3(Math.sin(g) * LATA.raio, Math.cos(g) * LATA.raio, zc, TOMBA(t)), x = lerp(x1, p[0], v) + 60 * Math.sin(v * Math.PI), y = lerp(y1, p[1] + SOBE(t), v), some = 1 - viaja(t, 12.56, 12.72);
  if (alt > 4 && v < .5) traco(c, [x0, y0, x1, y1], alfa(tom.tinta, .9 * (1 - v * 2)), 2); if (some > .003) { c.save(); c.globalAlpha *= some; c.fillStyle = tom.ponto; c.beginPath(); c.ellipse(x, y, d / 2 * lerp(1, Math.cos(g), v), d / 2, 0, 0, TAU); c.fill(); const a = 1 - viaja(t, T.tomba - .02, T.tomba + .3); if (a > .01) { c.save(); c.translate(x, y); c.scale(d / 208, d / 208); selo(c, t, tom, a); c.restore(); } c.restore(); }
  const s = t - 10.22, e = t - T.empilha + .02; if (s > 0 && e < .3) escreve(c, "você está aqui", x1 + 40, y1 + 11, { tam: 33, peso: 360, entre: -.01, alinha: "esq", cor: tom.tinta, letra: (i) => ({ a: faz(s - i * .022, 0, .2) * (1 - faz(e, 0, .18)), x: -.5 * (1 - mola(s - i * .022, .5)), b: 6 * (1 - suave((s - i * .022) / .26)) + 6 * suave(e / .2) }) });
}
function numero(c, t, tom) { const s = t - 4.40, e = t - T.dobra - .02; if (s < 0 || e > .3) return; const v = Math.round(248 * (1 - Math.exp(-s * 4.2)) / (1 - Math.exp(-1.15 * 4.2))), txt = "+" + Math.min(248, v) + "%", o = { tam: 112, peso: 230, entre: -.045, alinha: "esq", fixo: 1, cor: tom.tinta }; escreve(c, txt, -392, -212, { ...o, letra: (i) => ({ a: faz(s - i * .03, 0, .25) * (1 - faz(e - i * .02, 0, .18)), b: 10 * (1 - suave((s - i * .03) / .34)) + 9 * suave(e / .22), y: .1 * (1 - mola(s, .6)) - .2 * suave(e / .3) }) }); escreve(c, "vendas no mês", -387, -158, { tam: 30, peso: 370, entre: -.008, alinha: "esq", cor: alfa(tom.tinta, .5), letra: (i) => ({ a: faz(s - .12 - i * .012, 0, .22) * (1 - faz(e, 0, .18)), b: 6 * suave(e / .2) }) }); }
function toque(c, t) { const v = t - (T.aperta - .46), u = mola(v, .52), x = lerp(250, 26, u), y = lerp(330, 14, u) , s = lerp(1.25, 1, u) - .16 * mola(t - T.aperta, .14) + .2 * mola(t - T.aperta - .16, .4), a = faz(v, 0, .2) * (1 - faz(t, T.aperta + .16, T.aperta + .42)); c.save(); c.translate(CX + x, CY + y); c.scale(s, s); c.globalAlpha = a; c.fillStyle = "rgba(20,20,22,.16)"; bola(c, 0, 0, 46); c.fill(); c.strokeStyle = "rgba(255,255,255,.75)"; c.lineWidth = 2.5; bola(c, 0, 0, 45); c.stroke(); c.restore(); }

// o quadro final: a câmera recua e mostra que tudo estava vivo o tempo todo. No fim, cada forma volta para o seu ponto, e os pontos viram um só.
function quadro(c, t, tom, cam) {
  const e = Math.pow(1 / cam.z, .62), pts = []; ["botao", "grafico", "relogio", "disco", "relevo", "lata"].forEach((n, k) => {
    const longe = lerp(1.62, 1, AFASTA(t)), x = (k % 2 - 1) * CEL.dx * longe, y = (Math.floor(k / 2) - 2) * CEL.dy * longe, st = T.junta + [.16, .04, .10, 0, .20, .12][k], enc = viaja(t, st, st + .42), vai = viaja(t, st + .22, st + .62); let ali;
    if (enc < 1) { const p = ANCORA[n](t, tom), q = 1 - enc; c.save(); c.translate(x + p[0] * (1 - q), y + p[1] * (1 - q)); c.scale(q, q); c.globalAlpha = 1; if (n === "lata") { const el = lerp(1, .97, AFASTA(t)); c.scale(el, el); desenhaLata(c, t, tom, { giro: GLATA(t) + 34 * viaja(t, 14.6, 17.2), tomba: 79.5 }); } else FORMAS[n](c, t, tom, e); c.restore(); ali = p; } else ali = ANCORA[n](t, tom);
    if (enc > .5) { const cx = lerp(x + ali[0], cam.x, vai) + Math.sin(vai * Math.PI) * 170 * (k % 2 ? 1 : -1), cy = lerp(y + ali[1], cam.y, vai); pts.push([cx, cy, lerp(30, 24, vai) / cam.z * suave((enc - .5) * 2), vai]); } });
  const chegou = pts.reduce((s, p) => s + p[3], 0) / 6; for (const p of pts) { if (p[3] > .995) continue; c.fillStyle = tom.ponto; bola(c, p[0], p[1], p[2] / 2 * (1 - .4 * p[3])); c.fill(); }
  if (chegou > 0) { const v = volta(t), z = Math.exp(lerp(Math.log(D_PONTO * Math.sqrt(chegou)), Math.log(zoomPonto(0)), v ** 2.4)), k = Math.max(0, foge(z)); c.fillStyle = tom.ponto; bola(c, cam.x + (-1900 * k) / cam.z, cam.y + 1640 * k / cam.z, z / 2 / cam.z); c.fill(); }
}
const ANCORA = { botao: () => [0, 0], grafico: (t) => [((K - 30) * 13.1 + 6.5) * .8, (230 - VAL[K] * (1 + .05 * Math.sin(t * 2.6 - K * .22))) * .8], relogio: () => [0, 0], disco: () => [0, 0], relevo: (t) => { const p = cume(t, { uT: 1, tomba: 62, sobe: 190 })(96); return [p[0] * .80, p[1] * .80]; }, lata: (t) => { const g = (GLATA(t) + 34 * viaja(t, 14.6, 17.2)) * RAD, p = proj3(Math.sin(g) * LATA.raio, Math.cos(g) * LATA.raio, LATA.alto * (LATA.rotulo[1] - .40 * (LATA.rotulo[1] - LATA.rotulo[0]) - .5), 79.5); return [p[0] * .97, p[1] * .97]; } };

// --------------------------------------------------------------- troca de tom: cada uma com um recorte diferente
function setor(c, a0, a1) { c.beginPath(); c.moveTo(CX, CY); c.arc(CX, CY, 2200, (a0 - 90) * RAD, (a1 - 90) * RAD); c.closePath(); c.clip(); }
function desenha(t, c) {
  const dentro = (f, tom) => { c.save(); f(); cena(c, t, tom); c.restore(); };
  if (t < T.noite) cena(c, t, TONS.dia);
  else if (t < T.varre) { cena(c, t, TONS.dia); dentro(() => setor(c, fi(K) + 6, ANG(t)), TONS.noite); }                             // o ponteiro leva o dia embora
  else if (t < T.b) cena(c, t, TONS.noite);
  else if (t < T.c) { const u = viaja(t, T.b, T.b + .46); if (u < 1) cena(c, t, TONS.noite); dentro(() => { const p = ANCORA.lata(t), cam = camera(t); bola(c, CX + (p[0] - cam.x) * cam.z, CY + SOBE_Q + (p[1] - cam.y) * cam.z, 2150 * u + .01); c.clip(); }, TONS.serifa); }   // abre do ponto da lata
  else if (t < T.d) { cena(c, t, TONS.serifa); dentro(() => { c.beginPath(); for (let i = 0; i < 12; i++) { const u = viaja(t, T.c + i * .014, T.c + i * .014 + .34); c.rect(i * 90, i % 2 ? H * (1 - u) : 0, 90.5, H * u); } c.clip(); }, TONS.larga); }   // cortina de faixas, ida e volta
  else { const u = viaja(t, T.d, T.d + .46); if (u < 1) cena(c, t, TONS.larga); dentro(() => { const x = lerp(-900, W + 60, u); c.beginPath(); c.moveTo(-1000, -10); c.lineTo(x + 840, -10); c.lineTo(x, H + 10); c.lineTo(-1000, H + 10); c.closePath(); c.clip(); }, TONS.dia); }   // lâmina em diagonal, e volta ao começo
}
// na abertura o ponto cobre meia tela: a frase inverte de cor exatamente na borda dele
const desenhaAbertura = (t, c) => { desenha(t, c); if (t < 1.1) { const z = zoomPonto(t), k = foge(z); c.save(); bola(c, CX - 1900 * k, CY + 1640 * k, z / 2); c.clip(); legenda(c, t, { ...TONS.dia, tinta: "#FFFFFF", ponto: "#FFFFFF" }); c.restore(); } };

// --------------------------------------------------------------- som: cada efeito nasce de um movimento, com o mesmo relógio da imagem
const cadaHora = Array.from({ length: 12 }, (_, i) => ({ t: T.noite + (T.varre - T.noite) * Math.pow((12 + 30 * i) / 354, 1 / 2.1), som: "tick", db: -4.5 + i * .13, pan: .6 * Math.sin((150 + 30 * i) * RAD), vel: i % 3 === 1 ? .8 : 1 }));   // o ponteiro cruza uma hora
const SOM = {
  trilha: { bpm: 120, acordes: [[0, "Fmaj9"], [2, "Em7"], [4, "Am9"], [6, "G6"], [8, "Fmaj9"], [10, "Em7"], [12, "Am9"], [14, "Fmaj9"], [16, "G6"], [17.25, "Cmaj9"]], partes: [[0, "respira"], [4, "sobe"], [6, "tique"], [8, "batida"], [9.75, "abafa"], [12, "sobe"], [14, "cheia"], [17.25, "solta"]] },
  musica: { db: -9, abaixa: 5, some: .35 },
  efeitos: [
    { t: .34, som: "whoosh_longo", db: -7, vel: .9 }, { t: 1.44, som: "pop", db: -7, vel: .8 }, { t: T.estica + .10, som: "swish", db: -11, vel: .8 },                                   // recua, assenta, estica
    { t: T.aperta + .01, som: "clique", db: -3 }, { t: T.aperta + .17, som: "clique", db: -8, vel: 1.3 },                                                                                    // o dedo aperta e solta
    ...Array.from({ length: 6 }, (_, i) => ({ t: T.fatia + .06 + i * .045, som: "tick", db: -7, pan: (.15 + i * .1) * (i % 2 ? 1 : -1), vel: .9 + i * .09 })), { t: T.fatia + 1, som: "pop", db: -10, pan: .4, vel: 1.2 },
    { t: T.dobra + .46, som: "whoosh_curto", db: -9, vel: .8 }, ...cadaHora, { t: T.varre + .28, som: "whoosh_curto", db: -6, vel: 1.15 }, { t: T.varre + .42, som: "impacto", db: -5, vel: .9 },   // entorta; o ponteiro passa; a batida entra
    { t: T.tomba + .39, som: "whoosh_longo", db: -7, vel: .75 }, { t: T.tomba + .58, som: "pop_grave", db: -5 },                                                                             // tomba e o alfinete finca
    ...Array.from({ length: 13 }, (_, i) => ({ t: T.empilha + .18 + i * .052, som: "tick", db: -9 + i * .25, pan: i % 2 ? .25 : -.25, vel: .75 + i * .07 })), { t: T.pele + .54, som: "swish", db: -8, vel: .7 }, { t: T.pele + .94, som: "ding", db: -16, vel: 1.4 },
    { t: T.afasta + .42, som: "whoosh_longo", db: -5, vel: .85 }, { t: T.b + .08, som: "swish", db: -6, pan: .3 }, { t: T.c + .07, som: "whoosh_curto", db: -6, pan: -.2, vel: 1.3 }, { t: T.d + .07, som: "swish", db: -5, pan: .2, vel: 1.2 },
    ...[.44, .48, .54, .57, .60, .64].map((d, i) => ({ t: T.junta + d, som: "pop", db: -8 + i * .5, pan: (.35 - i * .058) * (i % 2 ? 1 : -1), vel: .85 + i * .11 })), { t: T.fim - .16, som: "whoosh_curto", db: -6, vel: .7 },
  ],
};
const FILME = { duracao: T.fim, fps: 60, fontes: ["340 60px Fina", "230 60px Fina", "430 60px Fina", "400 60px Serifa", "300 60px Grotesca"], prepara: async () => { lata = torno(LATA); for (const tom of Object.values(TONS)) peles.set(tom, rotulo(tom)); }, desenha: desenhaAbertura, som: SOM };
