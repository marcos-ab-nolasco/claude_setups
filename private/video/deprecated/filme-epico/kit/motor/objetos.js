// ============================================================================
// OBJETOS feitos só de código, para virar nuvem de pontos. Cada objeto é uma lista de peças simples.
// Saída: [x, y, z, brilho, nx, ny, nz, tipo, ...] (y para baixo, z para quem olha)
// Tem o seu modelo em GLB, OBJ ou STL? Use: node ferramentas/pontos3d.mjs modelo.glb dados/meu.json
// ============================================================================
const Objetos = (() => {
  function Oficina(sem = 5) {
    const R = semente(sem), P = [], S = [];                            // pontos e sólidos (para tirar o que fica por dentro)
    const põe = (x, y, z, nx, ny, nz, b = 1, t = 0) => P.push(x, y, z, b, nx, ny, nz, t);
    const eixo = { x: (u, v, w) => [w, u, v], y: (u, v, w) => [u, w, v], z: (u, v, w) => [u, v, w] };   // (no plano, no plano, ao longo do eixo)
    const o = {
      // caixa de centro (cx, cy, cz) e meias-medidas (hx, hy, hz), com as quinas acesas
      caixa([cx, cy, cz], [hx, hy, hz], { d = 1, b = 1, t = 0, quina = 1 } = {}) {
        S.push((x, y, z) => Math.abs(x - cx) < hx - .6 && Math.abs(y - cy) < hy - .6 && Math.abs(z - cz) < hz - .6);
        const faces = [[hy * hz, (u, v, s) => [s * hx, u * hy, v * hz, s, 0, 0]], [hx * hz, (u, v, s) => [u * hx, s * hy, v * hz, 0, s, 0]], [hx * hy, (u, v, s) => [u * hx, v * hy, s * hz, 0, 0, s]]];
        for (const [a, f] of faces) for (const s of [-1, 1]) { const n = Math.round(a * 4 * .011 * d); for (let i = 0; i < n; i++) { const p = f(2 * R() - 1, 2 * R() - 1, s); põe(cx + p[0], cy + p[1], cz + p[2], p[3], p[4], p[5], b * .62, t); } }
        const q = Math.SQRT1_2; for (const sa of [-1, 1]) for (const sb of [-1, 1]) for (const [L, f] of [[hx, (u) => [u * hx, sa * hy, sb * hz, 0, sa * q, sb * q]], [hy, (u) => [sa * hx, u * hy, sb * hz, sa * q, 0, sb * q]], [hz, (u) => [sa * hx, sb * hy, u * hz, sa * q, sb * q, 0]]]) { const n = Math.round(L * 2 * .34 * quina); for (let i = 0; i < n; i++) { const p = f(2 * i / n - 1 + R() / n); põe(cx + p[0], cy + p[1], cz + p[2], p[3], p[4], p[5], b * 1.9, t); } }
        return o;
      },
      // cilindro ou cone: eixo "x", "y" ou "z"; r0 no começo, r1 no fim; comprimento h
      cilindro([cx, cy, cz], e, r0, h, { r1 = r0, d = 1, b = 1, t = 0, tampas = [1, 1], aros = [1, 1], aneis = 0 } = {}) {
        const E = eixo[e], bota = (u, v, w, nu, nv, nw, br) => { const a = E(u, v, w), n = E(nu, nv, nw); põe(cx + a[0], cy + a[1], cz + a[2], n[0], n[1], n[2], br * b, t); };
        S.push((x, y, z) => { const q = [x - cx, y - cy, z - cz], w = e === "x" ? q[0] : e === "y" ? q[1] : q[2], a = e === "x" ? [q[1], q[2]] : e === "y" ? [q[0], q[2]] : [q[0], q[1]], k = (w + h / 2) / h; return k > .004 && k < .996 && Math.hypot(a[0], a[1]) < lerp(r0, r1, k) - .6; });
        const n = Math.round(TAU * (r0 + r1) / 2 * h * .011 * d); for (let i = 0; i < n; i++) { const a = R() * TAU, k = R(), r = lerp(r0, r1, k); bota(r * Math.cos(a), r * Math.sin(a), (k - .5) * h, Math.cos(a), Math.sin(a), (r0 - r1) / h, .62); }
        [[-1, r0], [1, r1]].forEach(([s, r], j) => { if (tampas[j]) { const m = Math.round(Math.PI * r * r * .011 * d); for (let i = 0; i < m; i++) { const a = R() * TAU, q = r * Math.sqrt(R()); bota(q * Math.cos(a), q * Math.sin(a), s * h / 2, 0, 0, s, .55); } }
          if (aros[j]) { const m = Math.round(TAU * r * .5); for (let i = 0; i < m; i++) { const a = i / m * TAU; bota(r * Math.cos(a), r * Math.sin(a), s * h / 2, Math.cos(a) * .7, Math.sin(a) * .7, s * .7, 2.0); } } });
        for (let k = 1; k <= aneis; k++) { const u = k / (aneis + 1), r = lerp(r0, r1, u), m = Math.round(TAU * r * .30); for (let i = 0; i < m; i++) { const a = i / m * TAU; bota(r * Math.cos(a), r * Math.sin(a), (u - .5) * h, Math.cos(a), Math.sin(a), 0, 1.25); } }
        return o;
      },
      // circunferência solta no plano do eixo
      aro([cx, cy, cz], e, r, { b = 1.6, t = 0, n = Math.round(TAU * r * .5), s = 1, de = 0, ate = TAU } = {}) { const E = eixo[e]; for (let i = 0; i < n; i++) { const a = de + (ate - de) * i / n, q = E(r * Math.cos(a), r * Math.sin(a), 0), m = E(0, 0, s); põe(cx + q[0], cy + q[1], cz + q[2], m[0], m[1], m[2], b, t); } return o; },
      // rolo de filme: duas abas furadas, o filme no meio. t = 2 ou 3 faz girar
      rolo([cx, cy, cz], r, h, { t = 2, furos = 5, b = 1 } = {}) {
        S.push((x, y, z) => Math.abs(z - cz) < h / 2 - 1 && Math.hypot(x - cx, y - cy) < r * .86);
        const rf = r * .235, df = r * .56, fura = (x, y) => { if (Math.hypot(x, y) < r * .10) return true; for (let k = 0; k < furos; k++) { const a = k / furos * TAU; if (Math.hypot(x - df * Math.cos(a), y - df * Math.sin(a)) < rf) return true; } return false; };
        for (const s of [-1, 1]) { const z = cz + s * h / 2, n = Math.round(Math.PI * r * r * .013); for (let i = 0; i < n; i++) { const a = R() * TAU, q = r * Math.sqrt(R()), x = q * Math.cos(a), y = q * Math.sin(a); if (!fura(x, y)) põe(cx + x, cy + y, z, 0, 0, s, b * .6, t); }
          const arco = (x0, y0, q, br) => { const m = Math.round(TAU * q * .55); for (let i = 0; i < m; i++) { const a = i / m * TAU; põe(cx + x0 + q * Math.cos(a), cy + y0 + q * Math.sin(a), z, Math.cos(a) * .45, Math.sin(a) * .45, s * .89, b * br, t); } };
          arco(0, 0, r, 2.1); arco(0, 0, r * .95, .9); arco(0, 0, r * .10, 1.7); for (let k = 0; k < furos; k++) { const a = k / furos * TAU; arco(df * Math.cos(a), df * Math.sin(a), rf, 1.7); } }
        const m = Math.round(TAU * r * .86 * h * .02); for (let i = 0; i < m; i++) { const a = R() * TAU; põe(cx + r * .86 * Math.cos(a), cy + r * .86 * Math.sin(a), cz + (R() - .5) * h, Math.cos(a), Math.sin(a), 0, b * .5, t); }
        return o;
      },
      haste(a, c, r, { b = 1, t = 0 } = {}) { const L = Math.hypot(c[0] - a[0], c[1] - a[1], c[2] - a[2]), w = [0, 1, 2].map((k) => (c[k] - a[k]) / L), u = Math.abs(w[1]) < .9 ? [w[2], 0, -w[0]] : [1, 0, 0], lu = Math.hypot(...u), U_ = u.map((k) => k / lu), v = [w[1] * U_[2] - w[2] * U_[1], w[2] * U_[0] - w[0] * U_[2], w[0] * U_[1] - w[1] * U_[0]];
        const n = Math.round(L * r * .16); for (let i = 0; i < n; i++) { const k = R(), g = R() * TAU, N_ = [0, 1, 2].map((q) => U_[q] * Math.cos(g) + v[q] * Math.sin(g)); põe(a[0] + w[0] * k * L + N_[0] * r, a[1] + w[1] * k * L + N_[1] * r, a[2] + w[2] * k * L + N_[2] * r, N_[0], N_[1], N_[2], b, t); } return o; },
      ponto(x, y, z, b, t = 0, n = 60, r = 3) { for (let i = 0; i < n; i++) { const a = R() * TAU, q = 2 * R() - 1, k = Math.sqrt(1 - q * q); põe(x + r * k * Math.cos(a), y + r * k * Math.sin(a), z + r * q, 0, 0, 0, b, t); } return o; },
      // tira os pontos que ficaram dentro de outra peça
      pronto() { const Q = []; for (let i = 0; i < P.length; i += 8) { let d = false; for (const f of S) if (f(P[i], P[i + 1], P[i + 2])) { d = true; break; } if (!d) for (let k = 0; k < 8; k++) Q.push(P[i + k]); } return Q; },
    };
    return o;
  }
  // filmadora de cinema, com dois rolos que giram (eixos em filmadora.eixos)
  function filmadora({ tripe = true } = {}) {
    const o = Oficina(5), r1 = [-108, -232, 0], r2 = [112, -262, 0];
    o.caixa([0, 0, 0], [176, 118, 74], { d: 1.15 }).caixa([-20, -126, 0], [120, 14, 44], { b: .9 });
    o.rolo(r1, 122, 42, { t: 2 }).rolo(r2, 138, 42, { t: 3 }).cilindro([r1[0], r1[1], 0], "z", 15, 66, { b: 1.1 }).cilindro([r2[0], r2[1], 0], "z", 17, 66, { b: 1.1 });
    o.cilindro([206, -6, 0], "x", 70, 62, { aneis: 2 }).cilindro([272, -6, 0], "x", 58, 74, { aneis: 6, tampas: [0, 0] }).cilindro([318, -6, 0], "x", 66, 22, { tampas: [0, 0], b: 1.25 });
    o.aro([316, -6, 0], "x", 50, { b: 1.3 }).aro([300, -6, 0], "x", 34, { b: 1.1 }).aro([290, -6, 0], "x", 18, { b: 1.4 });
    // para-sol
    const a = [[332, 62, 50], [410, 104, 82]], C = a.map(([x, h, p]) => [[x, -6 - h, -p], [x, -6 - h, p], [x, -6 + h, p], [x, -6 + h, -p]]); for (let k = 0; k < 4; k++) { o.haste(C[0][k], C[1][k], 1.6, { b: 3.2 }); for (const q of [0, 1]) o.haste(C[q][k], C[q][(k + 1) % 4], 1.6, { b: 3.2 }); }
    o.cilindro([-214, -34, 22], "x", 22, 84, { b: .95 }).cilindro([-266, -34, 22], "x", 22, 30, { r1: 30, b: 1.1 });
    // lado de quem olha: porta, botões, manivela
    o.aro([-46, 4, 75], "z", 78, { b: 1.5 }).aro([-46, 4, 75], "z", 70, { b: .7 }).cilindro([-46, 4, 80], "z", 16, 14, { b: 1.2 }).cilindro([92, 62, 82], "z", 19, 18, { b: 1.1 }).cilindro([92, -62, 80], "z", 12, 12, { b: 1.1 }).haste([-46, 4, 90], [-4, 52, 94], 3.4, { b: 1.5 }).cilindro([-4, 52, 104], "z", 8, 26, { b: 1.4 });
    o.caixa([100, 0, 76], [34, 15, 3], { b: 1.1 }).ponto(146, -92, 78, 5.5, 1, 170, 6);
    o.caixa([0, 134, 0], [86, 16, 52], { b: .9 });
    if (tripe) { o.cilindro([0, 168, 0], "y", 40, 52, { r1: 30, b: .9 }); for (const [x, z] of [[-210, 92], [214, 78], [6, -190]]) { o.haste([x * .12, 196, z * .12], [x, 560, z], 7.5, { b: .85 }).haste([x * .06, 196, z * .12], [x * .94, 560, z], 4, { b: .6 }); } o.haste([-118, 408, 50], [120, 408, 42], 3, { b: .7 }); }
    const d = o.pronto(); d.eixos = [[r1[0], r1[1], 0, 0], [r2[0], r2[1], 0, 0]]; return d;
  }
  // celular com uma tela de app genérica
  function celular() {
    const o = Oficina(8), w = 150, h = 312, r = 46, z = 13; const cont = (k) => { let a = k * 4, i = Math.floor(a), f = a - i; const q = [[w - r, -h + r, -Math.PI / 2], [w - r, h - r, 0], [-w + r, h - r, Math.PI / 2], [-w + r, -h + r, Math.PI]][i]; const L = i % 2 ? 2 * (w - r) : 2 * (h - r), arc = r * Math.PI / 2, t = f * (L + arc); if (t < arc) { const an = q[2] + t / r; return [q[0] + r * Math.cos(an), q[1] + r * Math.sin(an), Math.cos(an), Math.sin(an)]; } const an = q[2] + Math.PI / 2, d = t - arc; return [q[0] + r * Math.cos(an) - d * Math.sin(an) * 1, q[1] + r * Math.sin(an) + d * Math.cos(an), Math.cos(an), Math.sin(an)]; };
    const P = []; for (let i = 0; i < 5200; i++) { const [x, y, nx, ny] = cont((i + .5) / 5200), k = (i % 7) / 6 * 2 - 1; P.push(x, y, k * z, Math.abs(k) > .9 ? 2.2 : .7, nx * .8, ny * .8, Math.sign(k) * .6, 0); }
    const R = semente(4), barra = (x0, y0, x1, y1, b, t = 0) => { const n = Math.round((x1 - x0) * (y1 - y0) * .085); for (let i = 0; i < n; i++) P.push(lerp(x0, x1, R()), lerp(y0, y1, R()), z + 1, b, 0, 0, 1, t); };
    barra(-42, -286, 42, -262, 1.1); barra(-118, -226, 20, -206, 1.2); barra(-118, -190, 92, -178, .45); for (let k = 0; k < 7; k++) { const a = [70, 112, 88, 150, 128, 176, 206][k]; barra(-118 + k * 35, 40 - a, -118 + k * 35 + 22, 40, k === 6 ? 1.5 : .7, k === 6 ? 1 : 0); } barra(-118, 72, 118, 74, .7); for (let k = 0; k < 3; k++) { barra(-118, 100 + k * 46, -88, 130 + k * 46, .8); barra(-72, 106 + k * 46, 60 - k * 22, 114 + k * 46, .9); barra(-72, 121 + k * 46, 20 - k * 12, 126 + k * 46, .4); } barra(-50, 286, 50, 291, 1.4);
    return o.pronto().concat(P);
  }
  return { Oficina, filmadora, celular };
})();
