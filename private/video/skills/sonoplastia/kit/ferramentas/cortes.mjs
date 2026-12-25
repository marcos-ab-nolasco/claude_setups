// Assiste ao vídeo e diz onde o som tem que acontecer: node ferramentas/cortes.mjs video.mp4 [--escreve nome.som.json] [--folha saida/eventos.jpg] [--max 14]
// Acha cortes secos, clarões, movimentos rápidos (com começo, pico e pouso) e as paradas, e calcula o andamento de música que encaixa neles.
// --escreve deixa pronto um rascunho de mixagem. --folha mostra antes, durante e depois de cada acontecimento, para você ver a causa de cada som.
import { acha, apaga, argumentos, pastaTemp } from "./comum.mjs"; import { spawnSync } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
const L = 96, A = 96, N = L * A;
export function assiste(arq) {
  const i = JSON.parse(spawnSync(acha("ffprobe"), ["-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate,width,height:format=duration", "-of", "json", arq], { encoding: "utf8" }).stdout || "{}"); if (!i.streams?.length) throw new Error("não consegui abrir o vídeo: " + arq);
  const [p, q] = i.streams[0].r_frame_rate.split("/").map(Number), fps = Math.min(30, p / q || 30), dur = +i.format.duration;
  const r = spawnSync(acha("ffmpeg"), ["-v", "error", "-i", arq, "-an", "-vf", `fps=${fps},scale=${L}:${A}:flags=area,format=gray`, "-f", "rawvideo", "-"], { maxBuffer: 1 << 30 }); if (r.status !== 0) throw new Error(String(r.stderr).slice(0, 600));
  const b = r.stdout, n = Math.floor(b.length / N), luz = new Float32Array(n), dif = new Float32Array(n), forma = new Float32Array(n);
  for (let k = 0; k < n; k++) { let s = 0; for (let j = 0; j < N; j++) s += b[k * N + j]; luz[k] = s / N; if (!k) continue; let d = 0, f = 0; const dl = luz[k] - luz[k - 1]; for (let j = 0; j < N; j++) { const x = b[k * N + j] - b[(k - 1) * N + j]; d += Math.abs(x); f += Math.abs(x - dl); } dif[k] = d / N; forma[k] = f / N; }   // forma = o que mudou sem contar a luz geral
  return { fps, dur, n, luz, dif, forma };
}
const mediana = (v) => { const s = [...v].sort((a, b) => a - b); return s.length ? s[s.length >> 1] : 0; };
export function eventos({ fps, dur, n, luz, dif, forma }) {
  const ev = [], base = mediana(forma) || .2, jan = (v, a, b) => v.slice(Math.max(0, a), Math.min(n, b));
  // corte seco: um quadro muito diferente de todos os vizinhos
  for (let k = 1; k < n; k++) { const viz = [...jan(forma, k - 4, k), ...jan(forma, k + 1, k + 5)], m = Math.max(mediana(viz), .5); if (forma[k] > 7 && forma[k] / m > 3.2 && forma[k] >= Math.max(...viz)) ev.push({ t: k / fps, tipo: "corte", forca: Math.min(1, forma[k] / 45) }); }
  const perto = (t, d, tipo) => ev.some((e) => Math.abs(e.t - t) < d && (!tipo || e.tipo === tipo));
  // clarão: a luz geral sobe e desce em menos de 1,2 s
  const s3 = Array.from(luz, (_, k) => { const j = jan(luz, k - 1, k + 2); return j.reduce((a, b) => a + b, 0) / j.length; }); for (let k = 2; k < n - 2; k++) { if (s3[k] < s3[k - 1] || s3[k] < s3[k + 1]) continue; const w = Math.round(.6 * fps), antes = Math.min(...s3.slice(Math.max(0, k - w), k)), depois = Math.min(...s3.slice(k + 1, Math.min(n, k + w))), alto = s3[k] - Math.max(antes, depois); if (alto > 26 && !perto(k / fps, .4, "clarao")) ev.push({ t: k / fps, tipo: "clarao", forca: Math.min(1, alto / 110) }); }
  // movimento: trecho em que a imagem corre; interessa o pico (onde o whoosh passa) e o pouso (onde algo encaixa)
  const sv = Array.from(forma, (_, k) => { const j = jan(forma, k - 2, k + 3).filter((_, q) => !ev.some((e) => e.tipo === "corte" && Math.abs(e.t * fps - (Math.max(0, k - 2) + q)) < 1)); return j.length ? j.reduce((a, b) => a + b, 0) / j.length : 0; }), lim = Math.max(1.6, base * 2.6);
  for (let k = 1; k < n; k++) { if (sv[k] < lim) continue; let a = k, b = k, m = k; while (b + 1 < n && sv[b + 1] > lim * .55) { b++; if (sv[b] > sv[m]) m = b; } while (a > 0 && sv[a - 1] > lim * .55) a--; const d = (b - a) / fps; if (d > .12) ev.push({ t: m / fps, tipo: "movimento", de: a / fps, ate: b / fps, forca: Math.min(1, sv[m] / 16) }); k = b + 1; }
  // plano contínuo (nenhum corte, clarão ou arrancada): valem os picos de movimento do próprio plano, os mais altos primeiro, sem dois grudados
  if (!ev.length) { const p = []; for (let k = 2; k < n - 2; k++) if (sv[k] > .5 && sv[k] >= Math.max(...jan(sv, k - 8, k + 9)) && sv[k] > base * 1.25) p.push(k); for (const k of p.sort((a, b) => sv[b] - sv[a])) { if (ev.length >= 8 || perto(k / fps, 1)) continue; let a = k, b = k; const meio = (sv[k] + base) / 2; while (a > 0 && sv[a - 1] > meio) a--; while (b + 1 < n && sv[b + 1] > meio) b++; ev.push({ t: k / fps, tipo: "movimento", de: a / fps, ate: b / fps, forca: Math.min(1, sv[k] / 16) }); } }
  // começo de algo depois de uma parada: quase nada mexia e de repente mexe
  const parado = []; let ini = -1; for (let k = 1; k < n; k++) { if (forma[k] < .12) { if (ini < 0) ini = k; } else { if (ini >= 0 && (k - ini) / fps > .5) parado.push([ini / fps, k / fps]); ini = -1; } } if (ini >= 0 && (n - ini) / fps > .5) parado.push([ini / fps, dur]);
  return { eventos: ev.sort((x, y) => x.t - y.t), parado };
}
// andamento que encaixa no vídeo: procura o BPM e o começo em que os acontecimentos mais fortes caem na batida, e o mais forte no tempo 1
export function ritmo(ev, dur) {
  const P = ev.map((e) => e.tipo === "movimento" ? { t: e.ate - e.de > .5 ? e.ate : e.t, f: e.forca * .45 } : { t: e.t, f: .35 + e.forca });   // corte e clarão têm hora exata; movimento, só aproximada
  if (!P.length) return { bpm: 118, de: 0, compassos: Math.ceil(dur / (240 / 118)), viradas: [1, 2], acerto: 0 };
  let m = { p: -1 }; for (let bpm = 96; bpm <= 134; bpm += .5) { const T = 60 / bpm; for (let o = 0; o < T; o += .01) { let p = 0; for (const e of P) { const d = (((e.t - o) % T) + T) % T; p += e.f * Math.exp(-((Math.min(d, T - d) / .06) ** 2)); } p *= Math.exp(-.5 * ((bpm - 118) / 16) ** 2); if (p > m.p + 1e-6) m = { p, bpm, o }; } }
  const T = 60 / m.bpm, C = 4 * T, forte = [...P].sort((a, b) => b.f - a.f)[0], k = Math.round((forte.t - m.o) / T); let ini = m.o + (((k % 4) + 4) % 4) * T; while (ini > 1e-6) ini -= C; const de = -ini, nb = Math.ceil((dur + de) / C), mais = (a, b, f) => { const c = P.filter((e) => e.t >= dur * a && e.t < dur * b).sort((x, y) => y.f - x.f)[0]; return Math.min(nb - 2, Math.max(1, Math.round(((c ? c.t : dur * f) + de) / C))); };
  const v1 = mais(.12, .5, .3), v2 = Math.max(v1 + 1, mais(.5, .92, .66)), soma = P.reduce((a, e) => a + e.f, 0); return { bpm: m.bpm, de: +de.toFixed(3), compassos: nb, viradas: [v1, Math.min(nb - 1, v2)], acerto: m.p / soma };
}
// rascunho de mixagem: um som por acontecimento, do mais forte para o mais fraco, sem dois grudados. É ponto de partida: olhe cada instante e troque.
export function rascunho(v, { eventos: ev }, max = 14, r = null) {
  const som = (e) => e.tipo === "corte" ? { som: e.forca > .6 ? "impacto" : "pop_grave", db: e.forca > .6 ? -4 : -7 } : e.tipo === "clarao" ? { som: "flash", db: e.forca > .5 ? -4 : -7 } : e.ate - e.de > .9 ? { som: "whoosh_longo", db: -6 } : e.forca > .4 ? { som: "whoosh_curto", db: -6 } : { som: "swish", db: -9 };
  const peso = { corte: 1.15, clarao: 1.1, movimento: .9 }, esc = []; for (const e of [...ev].sort((a, b) => b.forca * peso[b.tipo] - a.forca * peso[a.tipo])) { if (esc.length >= max) break; if (esc.every((x) => Math.abs(x.t - e.t) > .28)) esc.push(e); }
  return { duracao: +v.dur.toFixed(2), lufs: -14, musica: { arquivo: "saida/trilha.wav", de: r ? r.de : 0, db: 0, some: Math.min(1.2, v.dur / 8) }, efeitos: esc.sort((a, b) => a.t - b.t).map((e) => ({ t: +e.t.toFixed(2), ...som(e), _porque: e.tipo + (e.de !== undefined ? ` de ${e.de.toFixed(2)} a ${e.ate.toFixed(2)} s` : "") })) };
}
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const a = argumentos(), f = a._[0]; if (!f || !fs.existsSync(f)) { console.error("uso: node ferramentas/cortes.mjs video.mp4 [--escreve nome.som.json]"); process.exit(1); }
  const v = assiste(f), r = eventos(v), nome = { corte: "corte seco", clarao: "clarão", movimento: "movimento" };
  console.log(`${f}: ${v.dur.toFixed(2)} s a ${v.fps.toFixed(0)} quadros/s\n`); for (const e of r.eventos) console.log(`${e.t.toFixed(2).padStart(7)} s  ${nome[e.tipo].padEnd(11)} força ${(e.forca * 100).toFixed(0).padStart(3)}%` + (e.de !== undefined ? `   de ${e.de.toFixed(2)} a ${e.ate.toFixed(2)} s` : "")); if (!r.eventos.length) console.log("nada se destaca: é um plano calmo. Use uma trilha e uma camada de ambiente, e ponha som só onde você vir uma causa."); if (r.parado.length) console.log("\nparado em: " + r.parado.map(([x, y]) => `${x.toFixed(2)} a ${y.toFixed(2)} s`).join(", "));
  const m = ritmo(r.eventos, v.dur); console.log(`\nandamento que encaixa: ${m.bpm} bpm (${(m.acerto * 100).toFixed(0)}% da força dos acontecimentos cai na batida)\ntrilha: node ferramentas/trilha.mjs saida/trilha.wav --bpm ${m.bpm} --compassos ${m.compassos} --viradas ${m.viradas.join(",")}`);
  if (a.folha) { const d = pastaTemp("som"), ts = r.eventos.slice(0, 18).flatMap((e) => e.de !== undefined ? [e.de, e.t, e.ate] : [e.t - .1, e.t, e.t + .12]).map((t) => Math.min(v.dur - .05, Math.max(0, t))); if (!ts.length) for (let i = 0; i < 12; i++) ts.push((i + .5) * v.dur / 12); ts.forEach((t, i) => spawnSync(acha("ffmpeg"), ["-y", "-v", "error", "-ss", t.toFixed(3), "-i", f, "-frames:v", "1", "-vf", "scale=240:240:force_original_aspect_ratio=decrease,pad=240:240:(ow-iw)/2:(oh-ih)/2:color=0x222222", path.join(d, String(i).padStart(3, "0") + ".png")])); const out = path.resolve(String(a.folha)); fs.mkdirSync(path.dirname(out), { recursive: true });
    spawnSync(acha("ffmpeg"), ["-y", "-v", "error", "-i", path.join(d, "%03d.png"), "-vf", `tile=6x${Math.ceil(ts.length / 6)}:padding=4:color=0x555555`, "-frames:v", "1", "-update", "1", "-q:v", "3", out]); apaga(d); console.log(`folha: ${out}  (${r.eventos.length ? "três quadros por acontecimento, na ordem da lista: antes, durante, depois" : "o vídeo inteiro, em 12 quadros"})`); }
  if (a.escreve) { fs.writeFileSync(String(a.escreve), JSON.stringify(rascunho(v, r, +(a.max || 14), m), null, 2) + "\n"); console.log("\nrascunho: " + a.escreve + "  (confira cada som com a imagem; apague o que não tiver causa na tela)"); }
}
// ref 8cb5b69f05
