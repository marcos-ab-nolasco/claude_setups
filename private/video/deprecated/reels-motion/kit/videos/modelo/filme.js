// ============================================================================
// Modelo de partida: um cartão do feed para na sua frente, acende, vira um play e toma a tela.
// Troque a ideia, o objeto e as passagens. Copie só o jeito: um objeto que nunca sai de cena, tempos tirados da voz, uma passagem diferente de cada vez.
// ============================================================================
const TOM = { fundo: "#F6F5F2", tinta: "#141416", acento: "#2F6BFF", cartao: "#E6E4DE", sobre: "#FFFFFF" }, CX = 540, CY = 780;

// 1. Quando. Tudo nasce da fala: mudou a narração, o filme inteiro se acerta sozinho.
const T = { para: fala(0, "parou"), mexe: fala(1, "mexeu"), vira: fala(2, "virou"), toma: fala(3, "nenhum"), fim: fimDaFala(3) + 1.3 };

// 2. O que cada coisa é. Formas que viram uma a outra têm o mesmo número de pontos: casa() acerta o começo, para não torcer no caminho.
const PASSO = 560, CARTAO = caixa(470, 640, 52), PLAY = casa(CARTAO, contorno("M6 3.2 Q4 2 4 4.4 V19.6 Q4 22 6 20.8 L19.4 13.2 Q21.4 12 19.4 10.8 Z", { tam: 520 }));

// 3. Como se move. Cada trilho é [quando, valor, duração, quique]; as mudanças se somam, então a velocidade nunca zera no meio.
const rola = trilho([[0, PASSO * 9], [-.35, 0, T.para + .75]]);                       // o feed já vem correndo no quadro 0 e freia na palavra "parou"
const some = trilho([[0, 0], [T.mexe - .1, 760, 1.1]]);                               // os vizinhos saem de perto
const acende = (t) => viaja(t, T.mexe - .05, T.mexe + .6);
const giro = trilho([[0, 0], [T.mexe, -5, .5, .3], [T.mexe + .5, 0, .8, .2], [T.toma, 10, 1.4]]);
const tam = trilho([[0, 1], [T.para, 1.04, .8], [T.mexe, 1.1, .6, .25], [T.vira, .86, .8, .1], [T.vira + .6, .92, 1.6]]);
const camera = trilho([[0, 1], [T.para, 1.05, 2.5], [T.vira, .99, 1.2], [T.vira + .9, 1.04, 2]]);

function cena(c, t, tom) {
  c.fillStyle = tom.fundo; c.fillRect(0, 0, W, H); c.save(); c.translate(CX, CY); c.scale(camera(t), camera(t));
  for (let i = -2; i <= 9; i++) {                                                     // o feed
    const x = i * -PASSO + rola(t) - Math.sign(i) * some(t); if (!i || Math.abs(x) > 900) continue;
    c.fillStyle = tom.cartao; pilula(c, x, 0, 470, 640, 52); c.fill(); c.fillStyle = alfa(tom.tinta, .08); pilula(c, x - 110, 236, 170, 14); c.fill(); pilula(c, x - 70, 268, 250, 14); c.fill();
  }
  c.save(); c.translate(rola(t), 0); c.rotate((giro(t) + .8 * deriva(t)) * RAD); c.scale(tam(t), tam(t));   // o cartão escolhido, que nunca sai de cena
  const P = vira(CARTAO, PLAY, faz(t, T.vira - .08, T.vira + .72), { escorre: .3, de: 180 }); c.fillStyle = tom.cartao; pinta(c, P);
  const u = acende(t); if (u > 0) { c.save(); RECORTE.forma(c, P, 1, 0, 0); c.fillStyle = tom.acento; bola(c, -120, 250, 720 * u); c.fill(); c.restore(); }
  c.restore(); c.restore();
}

function desenha(t, c) {
  cena(c, t, TOM); const cor = TOM.tinta;
  frase(c, t, 0, { cor, entra: "desliza", forte: ["parou"] }); frase(c, t, 1, { cor, entra: "abre" }); frase(c, t, 2, { cor, entra: "cai" });
  const u = viaja(t, T.toma - .1, T.toma + .85); if (u <= 0) return;                  // a própria forma cresce até virar o fundo
  const P = gira(PLAY, giro(t) + .8 * deriva(t)), k = tam(t) * camera(t);            // começa do tamanho e do ângulo em que ela está: sem isso, dá um salto
  c.save(); RECORTE.forma(c, P, k * Math.exp(Math.log(15) * u ** 1.5), CX, CY); c.fillStyle = TOM.acento; c.fillRect(0, 0, W, H);
  c.save(); RECORTE.forma(c, P, 1.1 + 1.5 * mola(t - T.toma - .3, 2.6) + .12 * (t - T.toma), CX, CY); c.fillStyle = alfa(TOM.sobre, .08 * u); c.fillRect(0, 0, W, H); c.restore();   // um eco da forma segue crescendo: no fim também nada para
  frase(c, t, 3, { y: 900, cor: TOM.sobre, entra: "foco" }); c.restore();
}

// 4. Como soa. Um som para cada movimento que se vê, nos mesmos tempos.
const som = {
  trilha: { bpm: 112, acordes: [[0, "Am9"], [T.mexe, "Fmaj9"], [T.vira, "Cmaj9"], [T.toma, "G6"]], partes: [[0, "tique"], [T.mexe, "batida"], [T.toma, "cheia"], [T.fim - 1, "solta"]] },
  efeitos: [{ t: T.para - .25, som: "swish", db: -9 }, { t: T.mexe, som: "pop_grave", db: -5 }, { t: T.vira + .15, som: "whoosh_curto", db: -7 }, { t: T.toma + .35, som: "whoosh_longo", db: -5 }, { t: T.toma + .8, som: "impacto", db: -6 }],
};

const FILME = { duracao: T.fim, fps: 60, fontes: ["330 60px Fina"], desenha, som };
