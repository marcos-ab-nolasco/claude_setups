// ============================================================================
// FORMAS: qualquer coisa vira uma lista de pontos.
// Uma forma = { p: Float32Array(N*4) [x, y, z, brilho], n: Float32Array(N*4) [nx, ny, nz, tipo] }
//   x para a direita, y para BAIXO, z para quem olha; tudo em px, com o centro da forma em (0, 0, 0)
//   normal (0,0,0) = ponto sem luz (texto, anel, linha). tipo: 0 = cor do texto, 1 = cor de destaque,
//   2 = gira junto com o rolo 1, 3 = gira junto com o rolo 2 (só no objeto "filmadora")
// O mesmo N para todas: por isso uma forma consegue virar a outra.
// ============================================================================
const Formas = (() => {
  const nova = (N) => ({ p: new Float32Array(N * 4), n: new Float32Array(N * 4) });
  const gauss = (R) => Math.sqrt(-2 * Math.log(Math.max(1e-6, R()))) * Math.cos(6.2831853 * R());
  // distribui N pontos entre "vagas" [x, y, z, brilho, nx, ny, nz, tipo], todas com a mesma luz total
  function deVagas(N, V, { borrao = .7, luz = 1, sem = 11 } = {}) {
    const R = semente(sem), f = nova(N), n = V.length; if (!n) return f; const k = luz * n / N;
    for (let i = 0; i < N; i++) { const v = V[i % n], j = i * 4; f.p[j] = v[0] + gauss(R) * borrao; f.p[j + 1] = v[1] + gauss(R) * borrao; f.p[j + 2] = (v[2] || 0) + gauss(R) * borrao; f.p[j + 3] = (v[3] === undefined ? 1 : v[3]) * k;
      f.n[j] = v[4] || 0; f.n[j + 1] = v[5] || 0; f.n[j + 2] = v[6] || 0; f.n[j + 3] = v[7] || 0; }
    return f;
  }
  // desenha num canvas e devolve os pontos acesos de uma grade (é como os drones se arrumam no céu)
  function raster(larg, alt, desenha, passo, { colmeia = true, limite = .5 } = {}) {
    const c = document.createElement("canvas"); c.width = Math.ceil(larg); c.height = Math.ceil(alt); const x = c.getContext("2d", { willReadFrequently: true }); x.fillStyle = x.strokeStyle = "#fff"; desenha(x, c);
    const d = x.getImageData(0, 0, c.width, c.height).data, V = []; let l = 0;
    for (let y = passo / 2; y < c.height; y += passo * (colmeia ? .866 : 1), l++) for (let k = passo / 2 + (colmeia && l % 2 ? passo / 2 : 0); k < c.width; k += passo) { const a = d[(Math.floor(y) * c.width + Math.floor(k)) * 4 + 3] / 255; if (a > limite) V.push([k - c.width / 2, y - c.height / 2, 0, 1]); }
    return V;
  }
  // texto(N, "LUZ", { tam, peso, larg (máx), passo, linhas: ["uma", "duas"], entrelinha, esp })
  function texto(N, s, o = {}) {
    const linhas = o.linhas || String(s).split("\n"), peso = o.peso || 700, esp = o.esp || 0, fonte = o.fonte || CFG.fonte; let tam = o.tam || 300 * UN;
    const m = document.createElement("canvas").getContext("2d"), mede = () => { m.font = `${peso} ${tam}px ${fonte}`; m.letterSpacing = esp * tam + "px"; return Math.max(...linhas.map((l) => m.measureText(l).width)); };
    let w = mede(); if (o.larg && w > o.larg) { tam *= o.larg / w; w = mede(); } const el_ = tam * (o.entrelinha || 1.02), h = el_ * (linhas.length - 1) + tam * 1.3, passo = o.passo || Math.max(4.5 * UN, tam * .034);
    const V = raster(w + tam * .3, h, (x, c) => { x.font = m.font; x.letterSpacing = m.letterSpacing; x.textAlign = "center"; x.textBaseline = "alphabetic"; linhas.forEach((l, i) => x.fillText(l, c.width / 2 + esp * tam / 2, tam * 1.0 + i * el_)); }, passo, o);
    const f = deVagas(N, V, { borrao: o.borrao === undefined ? .55 * UN : o.borrao, luz: o.luz || 1, sem: o.sem || 7 }); f.vagas = V.length; f.tam = tam; f.larg = w; return f;
  }
  // anel(N, { raio, grossura })  solto = quanto pó sobra em volta
  function anel(N, { raio = 450 * UN, grossura = 27 * UN, solto = .14, luz = 1, sem = 3 } = {}) {
    const R = semente(sem), f = nova(N); for (let i = 0; i < N; i++) { const a = R() * TAU, g = gauss(R) * (R() < solto ? grossura * 3.4 : grossura), r = raio + g + 5 * UN * Math.sin(3 * a) + 5 * UN * Math.sin(5 * a + 2), j = i * 4; f.p[j] = r * Math.cos(a); f.p[j + 1] = r * Math.sin(a); f.p[j + 2] = gauss(R) * grossura; f.p[j + 3] = luz * (.16 + .46 * R() * R()); }
    return f;
  }
  // curva(N, [v0, v1, ...], { w, h }): gráfico com a área feita de pó. Devolve também f.y(x) para desenhar a linha por cima
  function curva(N, vals, { w = W, h = H * .62, luz = 1, sem = 5 } = {}) {
    const mn = Math.min(...vals), mx = Math.max(...vals), ks = vals.map((v, i) => [-w / 2 + w * i / (vals.length - 1), h / 2 - h * (v - mn) / Math.max(1e-6, mx - mn)]), y = (x) => mcr(ks, x), R = semente(sem), f = nova(N), chao = h / 2 + 340 * UN;
    for (let i = 0; i < N; i++) { const x = -w / 2 + w * R(), u = Math.pow(R(), 2.2), t = y(x), j = i * 4; f.p[j] = x; f.p[j + 1] = t + u * (chao - t) + gauss(R) * 2.2 * UN * (1 - u); f.p[j + 3] = luz * lerp(.85, .055, Math.pow(u, .42)) * lerp(.35, 1, Math.pow(R(), 2)); }
    f.y = y; f.w = w; f.h = h; return f;
  }
  const esfera = ([la, lo]) => [Math.cos(la * RAD) * Math.sin(lo * RAD), -Math.sin(la * RAD), Math.cos(la * RAD) * Math.cos(lo * RAD)];
  // globo(N, terra, { raio }): terra = [lat, lon, lat, lon, ...] só de pontos em terra firme
  function globo(N, terra, { raio = 400 * UN, luz = 1, sem = 9, rota = [] } = {}) {
    const V = []; for (let i = 0; i < terra.length; i += 2) { const [x, y, z] = esfera([terra[i], terra[i + 1]]); V.push([x * raio, y * raio, z * raio, 1, x, y, z, 0]); }
    // a rota: arco que sobe do chão entre dois lugares, em cor de destaque
    for (let k = 0; k + 1 < rota.length; k++) { const a = esfera(rota[k]), b = esfera(rota[k + 1]), w = Math.acos(clamp(a[0] * b[0] + a[1] * b[1] + a[2] * b[2], -1, 1)), m = 900; for (let i = 0; i <= m; i++) { const s = i / m, k0 = Math.sin((1 - s) * w) / Math.sin(w), k1 = Math.sin(s * w) / Math.sin(w), al = raio * (1 + .20 * Math.sin(Math.PI * s)), v = [0, 1, 2].map((q) => a[q] * k0 + b[q] * k1); V.push([v[0] * al, v[1] * al, v[2] * al, 2.6, v[0], v[1], v[2], 1]); } }
    return deVagas(N, V, { borrao: 1.1 * UN, luz, sem });
  }
  // poeira(N, { raio }): nuvem solta, boa para o começo e para os intervalos
  function poeira(N, { raio = 900 * UN, luz = .5, sem = 13, oca = 0 } = {}) { const R = semente(sem), f = nova(N); for (let i = 0; i < N; i++) { const z = 2 * R() - 1, a = R() * TAU, r = raio * Math.pow(oca + (1 - oca) * R(), .5), q = Math.sqrt(1 - z * z), j = i * 4; f.p[j] = r * q * Math.cos(a); f.p[j + 1] = r * z; f.p[j + 2] = r * q * Math.sin(a); f.p[j + 3] = luz * (.1 + .5 * R() * R()); } return f; }
  // linha(N, { w }): um fio de luz (horizonte)
  function linha(N, { w = W * 1.2, luz = .5, sem = 17, alto = 2 } = {}) { const R = semente(sem), f = nova(N); for (let i = 0; i < N; i++) { const j = i * 4, x = gauss(R) * .27; f.p[j] = x * w; f.p[j + 1] = gauss(R) * alto * UN; f.p[j + 2] = gauss(R) * 200 * UN; f.p[j + 3] = luz * (.1 + R() * R()) * Math.exp(-Math.abs(x) * 2); } return f; }
  // ponto(N): tudo num ponto só
  function ponto(N, { luz = .05, raio = 5 } = {}) { const R = semente(21), f = nova(N); for (let i = 0; i < N; i++) { const j = i * 4; f.p[j] = gauss(R) * raio * UN; f.p[j + 1] = gauss(R) * raio * UN; f.p[j + 2] = gauss(R) * raio * UN; f.p[j + 3] = luz * R(); } return f; }
  // imagem(N, img, { larg }): logo ou foto com fundo transparente
  function imagem(N, img, { larg = W * .5, passo, luz = 1 } = {}) { const k = larg / img.width, V = raster(larg, img.height * k, (x, c) => x.drawImage(img, 0, 0, c.width, c.height), passo || Math.max(3.5 * UN, larg / 190)); return deVagas(N, V, { borrao: .5 * UN, luz }); }
  // svg(N, "M0 0 L...", { w, h, larg }): logo em caminho vetorial
  function svg(N, d, { w, h, larg = W * .5, passo, luz = 1 } = {}) { const k = larg / w, V = raster(larg, h * k, (x) => { x.scale(k, k); x.fill(new Path2D(d), "evenodd"); }, passo || Math.max(3.5 * UN, larg / 190)); return deVagas(N, V, { borrao: .5 * UN, luz }); }
  // objeto(N, dados, { esc }): modelo 3D amostrado por ferramentas/pontos3d.mjs -> [x, y, z, brilho, nx, ny, nz, tipo, ...]
  function objeto(N, d, { esc = 1, luz = 1 } = {}) { const V = []; for (let i = 0; i < d.length; i += 8) V.push([d[i] * esc, d[i + 1] * esc, d[i + 2] * esc, d[i + 3], d[i + 4], d[i + 5], d[i + 6], d[i + 7]]); return deVagas(N, V, { borrao: .35 * UN, luz }); }
  return { texto, anel, curva, globo, poeira, linha, ponto, imagem, svg, objeto, deVagas, raster, esfera };
})();
