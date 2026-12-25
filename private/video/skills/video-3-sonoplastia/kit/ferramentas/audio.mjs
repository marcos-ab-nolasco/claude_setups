// Áudio em números: ler, escrever, medir. 48 kHz, estéreo, em dois Float32Array [esquerda, direita].
import { acha } from "./comum.mjs"; import { spawnSync } from "node:child_process"; import fs from "node:fs";
export const FA = 48000;
export function le(arq, { mono = false, taxa = FA } = {}) {
  if (!fs.existsSync(arq)) throw new Error("não existe: " + arq);
  const r = spawnSync(acha("ffmpeg"), ["-v", "error", "-i", arq, "-vn", "-f", "f32le", "-ac", mono ? "1" : "2", "-ar", String(taxa), "-"], { maxBuffer: 1 << 30 }); if (r.status !== 0) throw new Error("ffmpeg não leu " + arq + ": " + r.stderr);
  const b = r.stdout, f = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + (b.length & ~3))); if (mono) return [f];
  const n = f.length >> 1, E = new Float32Array(n), D = new Float32Array(n); for (let i = 0; i < n; i++) { E[i] = f[2 * i]; D[i] = f[2 * i + 1]; } return [E, D];
}
export function grava(arq, [E, D]) { const n = E.length, b = Buffer.alloc(44 + n * 8); b.write("RIFF", 0); b.writeUInt32LE(36 + n * 8, 4); b.write("WAVEfmt ", 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(3, 20); b.writeUInt16LE(2, 22); b.writeUInt32LE(FA, 24); b.writeUInt32LE(FA * 8, 28); b.writeUInt16LE(8, 32); b.writeUInt16LE(32, 34); b.write("data", 36); b.writeUInt32LE(n * 8, 40); for (let i = 0; i < n; i++) { b.writeFloatLE(E[i], 44 + i * 8); b.writeFloatLE(D[i], 48 + i * 8); } fs.writeFileSync(arq, b); }
export const db = (x) => 20 * Math.log10(Math.max(1e-9, x)), amp = (d) => Math.pow(10, d / 20);
// força (RMS) de um trecho, e a da janela mais forte do som inteiro
export function rms([E, D = E], a = 0, b = E.length) { a = Math.max(0, a | 0); b = Math.min(E.length, b | 0); if (b <= a) return 0; let s = 0; for (let i = a; i < b; i++) s += (E[i] * E[i] + D[i] * D[i]) / 2; return Math.sqrt(s / (b - a)); }
export function maisForte(x, jan = .05) { const w = Math.round(jan * FA), p = w >> 1; let m = 0, em = 0; for (let i = 0; i + w <= Math.max(w, x[0].length); i += p) { const r = rms(x, i, i + w); if (r > m) { m = r; em = i; } } return { rms: m, t: em / FA }; }
// volume final medido como as redes medem (LUFS) e pico real
export function mede(arq) { const r = spawnSync(acha("ffmpeg"), ["-hide_banner", "-nostats", "-i", arq, "-af", "ebur128=peak=true", "-f", "null", "-"], { encoding: "utf8", maxBuffer: 1 << 28 }).stderr, fim = r.slice(r.lastIndexOf("Summary")), n = (k) => +(fim.match(new RegExp(k + ":\\s*(-?[\\d.]+)")) || [])[1]; return { lufs: n("I"), faixa: n("LRA"), pico: n("Peak") }; }
// filtro simples de 2 polos: tipo "alta" (tira o grave) ou "baixa" (tira o agudo)
export function filtro(x, tipo, f0, q = .707) { const w = 2 * Math.PI * f0 / FA, c = Math.cos(w), al = Math.sin(w) / (2 * q), s = tipo === "alta" ? 1 : -1, b0 = (1 + s * c) / 2, b1 = -s * (1 + s * c), b2 = b0, a0 = 1 + al, a1 = -2 * c, a2 = 1 - al; return x.map((v) => { const o = new Float32Array(v.length); let x1 = 0, x2 = 0, y1 = 0, y2 = 0; for (let i = 0; i < v.length; i++) { const y = (b0 * v[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2) / a0; x2 = x1; x1 = v[i]; y2 = y1; y1 = y; o[i] = y; } return o; }); }
// Grave puro some no alto-falante do celular. Aqui o próprio grave ganha harmônicos de 160 a 1600 Hz, e o ouvido "completa" o resto.
export function reforcaGrave(x) { const f = maisForte(x).rms, alta = maisForte(filtro(filtro(x, "alta", 300), "alta", 300)).rms; if (db(f) - db(alta) < 9) return { x, mudou: false }; const pk = Math.max(...x.map((v) => { let m = 0; for (const a of v) m = Math.max(m, Math.abs(a)); return m; })) || 1, h = filtro(filtro(x.map((v) => v.map((a) => { const u = a / pk * 5; return Math.tanh(u + .35 * u * u) - .3 * Math.tanh(u * 3); })), "alta", 160), "baixa", 1600), g = f * .45 / Math.max(1e-6, maisForte(h).rms); return { x: x.map((v, c) => v.map((a, i) => a + h[c][i] * g)), mudou: true }; }
