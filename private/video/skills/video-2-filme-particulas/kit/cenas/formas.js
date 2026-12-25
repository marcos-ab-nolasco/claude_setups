// ===================== cenaFormas: o enxame passa de uma forma para a outra, sem corte =====================
// passos: [{ t, forma: () => Formas.x(...), pose: (t) => ({ x, y, z, esc, rx, ry, rz }), dur, atraso, ordem, caos, giro }, ...]
//   o passo 0 já está montado quando a cena começa; cada passo seguinte COMEÇA a se formar em `t` e termina em t + dur.
// Cada passo também aceita ganho e tam próprios (brilho e tamanho do ponto naquela forma).
// Opções da cena (número ou função de t): ganho, tam, abertura, foco, deriva, rolo, livre, quente, luz, cor, destaque
//   agua: { linha, cidade, luz, brilho } liga céu, cidade e reflexo · fundo(t, D) e frente(t, D) desenham atrás e na frente · ui(t) escreve texto
const ENXAME = { nv: null, N: CFG.pontos || 90000 };
function cenaFormas(a, b, o) {
  const V = (k, t, p) => val(o[k], t, p); let pronto = false;
  const par = (t) => { let i = 0; o.passos.forEach((p, k) => { if (k && t >= p.t) i = k; }); return i; };
  cena(a, b, { mudo: o.mudo, sombra: o.sombra, clipes: o.clipes,
    prepara: async () => { if (!ENXAME.nv) ENXAME.nv = Nuvem(ENXAME.N); for (const p of o.passos) { p.f = typeof p.forma === "function" ? p.forma(ENXAME.N) : p.forma; ENXAME.nv.sobe(p.f.p); ENXAME.nv.sobe(p.f.n); } pronto = true; },
    // em movimento: 24 subquadros. Parado: 6
    N: o.N || ((t) => { const i = par(t), p = o.passos[i]; return i && t < p.t + (p.dur || 1) ? 24 : 6; }),
    pos: o.pos || ((t) => { const i = par(t), p = o.passos[i], d = p.dur || 1; return { k: .42 + .34 * (i ? pulso(t, p.t + d * .82, .22) : 0), lim: .18 }; }),
    faz(t, D, q, T0) {
      const i = par(T0), p = o.passos[i], ant = o.passos[Math.max(0, i - 1)], u = i ? pr(t, p.t, p.t + (p.dur || 1)) : 0, pose = (s) => typeof s.pose === "function" ? s.pose(t) : (s.pose || {}), ag = val(o.agua, t, null);
      if (ag) ceu(D, t, ag); if (o.fundo) o.fundo(t, D, q);
      ENXAME.nv.desenha(D, { de: i ? ant.f : p.f, para: i ? p.f : null, u, poseDe: pose(i ? ant : p), posePara: pose(p), T: t, atraso: p.atraso, ordem: p.ordem, caos: p.caos, giro: p.giro,
        ganho: V("ganho", t, 1) * (p.ganho === undefined ? 1 : lerp(i ? (ant.ganho === undefined ? 1 : ant.ganho) : p.ganho, p.ganho, u)), tam: (() => { const g = V("tam", t, 2.6), x = (k) => k.tam === undefined ? g : k.tam; return i ? lerp(x(ant), x(p), u) : x(p); })(), abertura: V("abertura", t, 0), foco: V("foco", t, 0), deriva: V("deriva", t, .9), quente: V("quente", t, .5),
        rolo: V("rolo", t, [0, 0]), eixo1: (o.eixos || [])[0], eixo2: (o.eixos || [])[1], luz: V("luz", t, undefined), cor: V("cor", t, undefined), destaque: V("destaque", t, undefined), livre: V("livre", t, undefined) });
      if (o.frente) o.frente(t, D, q); if (ag) agua(D, t, ag);
      return ag ? PRETO : val(o.cor_fundo, t, FUNDO);
    }, ui: o.ui });
}
