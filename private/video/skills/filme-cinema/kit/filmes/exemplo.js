// ============================================================================
// Filme de exemplo: "Luz, câmera, prompt". 26 s, 120 BPM (um compasso = 2 s).
// Uma tomada só: o pedido digitado vira pó, o pó vira câmera, número, curva, mundo e drones.
// ============================================================================
const PEDIDO = "faz um filme sobre o que a gente está construindo";

// 1 · o pedido
const info = cenaPrompt(0, 3.0, { texto: PEDIDO, de: .50, ate: 2.35, envia: 2.72, tam: 62 });

// 2 · o pó vira uma câmera, e a câmera vira número, anel, gráfico e mundo
const CAM = Objetos.filmadora();
const ROTA = [[-23.55, -46.63], [38.72, -9.14]];                        // São Paulo -> Lisboa, [lat, lon]
cenaFormas(3.0, 15.0, {
  passos: [
    { forma: (N) => formaPrompt(N, info, .9) },
    { t: 3.0, dur: 1.7, atraso: .55, caos: 300, giro: .30, forma: (N) => Formas.objeto(N, CAM, { esc: 1.18 * UN }), pose: (t) => ({ x: -46 * UN, y: -60 * UN, ry: kf([[3, -1.1], [5.2, -.42, "o3"], [7.0, .30, "io2"]], t), rx: .10, esc: kf([[3, .86], [5.4, 1, "o3"], [7.0, 1.08, "lin"]], t) }) },
    { t: 7.0, dur: 1.15, atraso: .6, caos: 220, giro: .4, ganho: 3.4, tam: 3.0, forma: (N) => Formas.texto(N, "150.000", { tam: 300 * UN, peso: 600, larg: W * .84, esp: -.03 }), pose: (t) => ({ esc: .94 + .05 * (t - 7), ry: .10 * Math.sin((t - 8) * 1.2), z: 40 * UN * (t - 7) }) },
    { t: 9.0, dur: .95, atraso: .5, caos: 120, giro: .9, forma: (N) => Formas.curva(N, [4, 6, 5, 9, 8, 14, 13, 22, 30, 46], { w: W * 1.04, h: H * .42 }), pose: { y: 40 * UN } },
    { t: 11.0, dur: 1.2, atraso: .55, caos: 160, giro: .5, forma: (N) => Formas.globo(N, TERRA, { raio: 430 * UN, rota: ROTA }), pose: (t) => ({ ry: (56 - 12 * (t - 11)) * RAD, rx: -.10, esc: kf([[11, .9], [13.4, 1, "o3"], [15, 1.12, "i2"]], t) }) },
  ],
  eixos: CAM.eixos, rolo: (t) => [-1.9 * t, -1.6 * t], ganho: (t) => kf([[3, .9], [4.6, .62], [7, .62], [8, .85], [9, .8], [10, .7], [11, .7], [12.2, .8]], t),
  abertura: (t) => kf([[3, 0], [3.8, .035], [5.2, .012], [7, .012], [8, 0]], t), tam: 2.5,
  ui(t) { const d = Z.o3(pr(t, 8.1, 8.5)) * (1 - Z.i2(pr(t, 8.85, 9.0))); txt("legN", "pontos de luz", { tam: 54 * UN, y: MY + 190 * UN, a: .8 * d, b: 8 * (1 - d) }); },
});

// 3 · a noite: as estrelas correm e viram as frases de quem está criando
cenaNoite(15.0, 18.0, { vira: 16.0, batidas: [16, 17, 17.5], primeira: "faz um filme épico pra mim", frases: ["mais rápido nessa parte", "a luz tem que respirar", "agora com a música", "deixa mais bonito", "troca a fonte", "isso!", "segura esse plano", "corta na batida", "faz de novo", "sem cara de template", "mais um segundo", "ficou lindo", "agora em 16:9", "chuva de estrelas", "câmera entrando", "perfeito"] });

// 4 · o show: cada ponto é um drone, e a água devolve a luz
const LIN = H * .70, ag = (t) => ({ linha: LIN, cidade: pr(t, 18, 19.6), luz: .8, brilho: .8 * pr(t, 18.6, 19.6), cy: H * .33 });
cenaFormas(18.0, 24.0, {
  passos: [
    { forma: (N) => Formas.linha(N, { w: W * 1.3, luz: .4 }), pose: { y: LIN - MY - 30 * UN } },
    { t: 18.1, dur: 1.5, atraso: .7, ordem: .45, caos: 90, giro: .12, forma: (N) => Formas.texto(N, "LUZ", { tam: 440 * UN, peso: 700, larg: W * .78 }), pose: { y: H * .34 - MY, z: 0 } },
    { t: 20.0, dur: 1.1, atraso: .7, ordem: .35, caos: 110, giro: .2, forma: (N) => Formas.texto(N, "CÂMERA", { tam: 300 * UN, peso: 700, larg: W * .86 }), pose: { y: H * .34 - MY } },
    { t: 22.0, dur: 1.1, atraso: .7, ordem: .35, caos: 110, giro: .2, forma: (N) => Formas.texto(N, "PROMPT", { tam: 300 * UN, peso: 700, larg: W * .86 }), pose: { y: H * .34 - MY } },
  ], agua: ag, ganho: (t) => kf([[18, .9], [19.5, 4.2, "i2"], [24, 4.2]], t), tam: (t) => kf([[18, 2.4], [19.5, 4.3]], t), deriva: 1.4, pos: (t) => ({ k: .62, lim: .22 }),
});

// 5 · assinatura
cenaTitulo(24.0, 26.0, { nome: "Luz, câmera, prompt", linha2: "feito em código, quadro a quadro", tam: 104 });
