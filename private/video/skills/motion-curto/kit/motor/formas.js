// ============================================================================
// Formas: peças para uma coisa virar a outra sem corte. Todas são função pura; quem anima é o trilho.
// ============================================================================
// contorno("M12 2 …", { tam: 600, n: 240 }): qualquer caminho de SVG (ícone, logo, silhueta) em n pontos iguais, centrado em (0, 0). Use um desenho de um traço só.
function contorno(d, { tam = 600, n = 240 } = {}) {
  const p = document.createElementNS("http://www.w3.org/2000/svg", "path"); p.setAttribute("d", d); const L = p.getTotalLength(), P = Array.from({ length: n }, (_, i) => { const q = p.getPointAtLength(L * i / n); return [q.x, q.y]; });
  const xs = P.map((q) => q[0]), ys = P.map((q) => q[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys), k = tam / Math.max(x1 - x0, y1 - y0); return P.map(([x, y]) => [(x - (x0 + x1) / 2) * k, (y - (y0 + y1) / 2) * k]);
}
const circulo = (r, n = 240) => Array.from({ length: n }, (_, i) => [r * Math.sin(i / n * TAU), -r * Math.cos(i / n * TAU)]);
const caixa = (w, h, r = 40, n = 240) => { r = Math.min(r, w / 2, h / 2); const a = w / 2, b = h / 2, P = contornoBruto(`M0 ${-b}H${a - r}A${r} ${r} 0 0 1 ${a} ${-b + r}V${b - r}A${r} ${r} 0 0 1 ${a - r} ${b}H${-a + r}A${r} ${r} 0 0 1 ${-a} ${b - r}V${-b + r}A${r} ${r} 0 0 1 ${-a + r} ${-b}Z`, n); return P; };
function contornoBruto(d, n) { const p = document.createElementNS("http://www.w3.org/2000/svg", "path"); p.setAttribute("d", d); const L = p.getTotalLength(); return Array.from({ length: n }, (_, i) => { const q = p.getPointAtLength(L * i / n); return [q.x, q.y]; }); }
const area2 = (P) => P.reduce((s, [x, y], i) => { const [a, b] = P[(i + 1) % P.length]; return s + x * b - a * y; }, 0);
// casa(A, B): devolve B no mesmo sentido de A e começando no ponto mais próximo. Sem isso, a forma torce no meio do caminho. Chame uma vez só, fora do desenho.
function casa(A, B) { if (area2(A) * area2(B) < 0) B = [...B].reverse(); const n = A.length; let m = 0, menor = Infinity; for (let k = 0; k < n; k += 2) { let s = 0; for (let i = 0; i < n; i += 6) { const q = B[(i + k) % n]; s += (A[i][0] - q[0]) ** 2 + (A[i][1] - q[1]) ** 2; } if (s < menor) { menor = s; m = k; } } return A.map((_, i) => B[(i + m) % n]); }
// vira(A, B, u, { escorre: .3, de: -90 }): o contorno no meio do caminho. escorre = quanto uma ponta sai antes da outra (0 = tudo junto); de = de que lado começa, em graus
function vira(A, B, u, { escorre = .25, de = -90 } = {}) { const c = Math.cos(de * RAD), s = Math.sin(de * RAD), R = Math.max(1, ...A.map((p) => Math.hypot(...p))); return A.map(([x, y], i) => { const at = (1 - (x * c + y * s) / R) / 2 * escorre, w = suave(clamp((u - at) / (1 - escorre))), q = B[i]; return [lerp(x, q[0], w), lerp(y, q[1], w)]; }); }
const gira = (P, graus, k = 1) => { const a = Math.cos(graus * RAD) * k, b = Math.sin(graus * RAD) * k; return P.map(([x, y]) => [x * a - y * b, x * b + y * a]); };   // o mesmo contorno, girado e no tamanho k
function pinta(c, P) { c.beginPath(); P.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.closePath(); c.fill(); }
// anel(i, n, b, { passo, raio, y }): uma fila reta (b = 0) que entorta até fechar um círculo (b = 1). Devolve { x, y, g } de cada item; g = ângulo em radianos
function anel(i, n, b, { passo = 14, raio = 350, y = 0 } = {}) { const k = i - n / 2; if (b < 4e-4) return { x: k * passo, y, g: 0 }; const s = lerp(passo, TAU * raio / n, b ** 3), ro = n * s / (TAU * b), g = k / n * TAU * b; return { x: Math.sin(g) * ro, y: lerp(y, -raio, b) + ro - Math.cos(g) * ro, g }; }

// Recortes: para trocar de fundo, de estilo ou de cena. Uso: c.save(); RECORTE.faixas(c, u); desenha a cena nova; c.restore(). u vai de 0 a 1 (use viaja). Nunca repita o mesmo num vídeo.
const RECORTE = {
  circulo(c, u, x = 540, y = 800) { bola(c, x, y, 2300 * u + .01); c.clip(); },                                                                             // abre de um ponto: passe o lugar de onde a cena nova nasce
  faixas(c, u, n = 12) { c.beginPath(); const w = W / n; for (let i = 0; i < n; i++) { const v = suave((u * 1.4 - i / n * .4)); c.rect(i * w, i % 2 ? H * (1 - v) : 0, w + .5, H * v); } c.clip(); },   // cortina de tiras, umas descem e outras sobem
  lamina(c, u, incl = 840) { const x = lerp(-incl - 60, W + 60, u); c.beginPath(); c.moveTo(-2000, -10); c.lineTo(x + incl, -10); c.lineTo(x, H + 10); c.lineTo(-2000, H + 10); c.closePath(); c.clip(); },   // corte em diagonal
  porta(c, u) { c.beginPath(); c.rect(540 - 540 * u, 0, 1080 * u, H); c.clip(); },                                                                            // abre do meio para os lados
  setor(c, u, x = 540, y = 800, de = 0) { c.beginPath(); c.moveTo(x, y); c.arc(x, y, 2300, (de - 90) * RAD, (de - 90 + 360 * u) * RAD); c.closePath(); c.clip(); },                     // varre como um ponteiro
  forma(c, P, k, x = 540, y = 800) { c.beginPath(); P.forEach(([a, b], i) => (i ? c.lineTo(x + a * k, y + b * k) : c.moveTo(x + a * k, y + b * k))); c.closePath(); c.clip(); },            // a própria forma cresce até virar a tela (k grande)
};
const conta = (t, quando, dur, de, ate) => { const u = clamp((t - quando) / dur); return lerp(de, ate, 1 - (1 - u) ** 4); };                                  // número que corre e freia; escreva com fixo: 1 para não tremer

// Fotos, prints e vídeos da pessoa. Em prepara: FOTO.x = await carrega("assets/x.png")
const carrega = (src) => new Promise((ok, nao) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => nao(new Error("não achei a imagem " + src)); i.src = src; });
function foto(c, img, x, y, w, h, { r = 44, zoom = 1, dx = 0, dy = 0, a = 1 } = {}) { const k = Math.max(w / img.width, h / img.height) * zoom, iw = img.width * k, ih = img.height * k; c.save(); c.globalAlpha *= a; pilula(c, x, y, w, h, r); c.clip(); c.imageSmoothingQuality = "high"; c.drawImage(img, x - iw / 2 + dx * (iw - w) / 2, y - ih / 2 + dy * (ih - h) / 2, iw, ih); c.restore(); }
// Celular chapado com um print em pé. h = altura na tela
function celular(c, img, x, y, h, { cor = "#0B0B0C", sombra = .28, a = 1 } = {}) { const w = h * .486, b = h * .0115, r = h * .075; c.save(); c.globalAlpha *= a; if (sombra) { c.shadowColor = `rgba(0,0,0,${sombra})`; c.shadowBlur = h * .07; c.shadowOffsetY = h * .035; } c.fillStyle = cor; pilula(c, x, y, w, h, r); c.fill(); c.shadowColor = "transparent"; c.strokeStyle = "rgba(255,255,255,.16)"; c.lineWidth = 1.5; c.stroke(); foto(c, img, x, y, w - b * 2, h - b * 2, { r: r - b, dy: -1 }); c.fillStyle = "#000"; pilula(c, x, y - h / 2 + h * .035, w * .28, h * .031); c.fill(); c.restore(); }
// Dedo que toca: dedo(c, t, quando, x, y). Aperta no segundo `quando`
function dedo(c, t, quando, x, y, { de = [230, 320], claro = 1 } = {}) { const v = t - quando + .46; if (v < 0 || v > 1) return; const u = mola(v, .52), s = lerp(1.25, 1, u) - .16 * mola(t - quando, .14) + .2 * mola(t - quando - .16, .4); c.save(); c.translate(lerp(x + de[0], x, u), lerp(y + de[1], y, u)); c.scale(s, s); c.globalAlpha *= faz(v, 0, .2) * (1 - faz(t, quando + .16, quando + .42)); c.fillStyle = claro ? "rgba(20,20,22,.16)" : "rgba(255,255,255,.24)"; bola(c, 0, 0, 46); c.fill(); c.strokeStyle = "rgba(255,255,255,.75)"; c.lineWidth = 2.5; bola(c, 0, 0, 45); c.stroke(); c.restore(); }
