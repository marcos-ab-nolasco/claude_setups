// Confere o vídeo pronto com números: node ferramentas/confere.mjs saida/filme.mp4
// Procura: trecho congelado, quadro preto, som baixo ou estourado, efeito que some no alto-falante do celular, arquivo pesado demais.
import { acha, argumentos } from "./comum.mjs"; import { le, rms, db, mede, FA } from "./audio.mjs"; import { spawnSync } from "node:child_process"; import fs from "node:fs";
const a = argumentos(), f = a._[0]; if (!f || !fs.existsSync(f)) { console.error("uso: node ferramentas/confere.mjs video.mp4"); process.exit(1); }
const i = JSON.parse(spawnSync(acha("ffprobe"), ["-v", "error", "-show_streams", "-show_format", "-of", "json", f], { encoding: "utf8" }).stdout), v = i.streams.find((s) => s.codec_type === "video"), s = i.streams.find((x) => x.codec_type === "audio"), dur = +i.format.duration, prob = [], bom = [];
const ok = (c, sim, nao) => (c ? bom : prob).push(c ? sim : nao), [p, q] = v.r_frame_rate.split("/").map(Number), fps = p / q, mb = i.format.size / 1e6;
bom.push(`${v.width}x${v.height}, ${fps.toFixed(2)} quadros/s, ${dur.toFixed(2)} s, ${mb.toFixed(0)} MB`); ok(v.pix_fmt === "yuv420p", "cor compatível com qualquer celular", `formato ${v.pix_fmt}: converta para yuv420p`); ok(mb < 500, "tamanho bom para subir", "arquivo grande demais: suba o --crf"); ok(Math.abs(+v.nb_frames / fps - dur) < .1 || !v.nb_frames, "imagem e duração batem", "a imagem acaba antes ou depois do som");
const r = spawnSync(acha("ffmpeg"), ["-hide_banner", "-nostats", "-i", f, "-vf", "freezedetect=n=-72dB:d=0.5,blackdetect=d=0.25:pix_th=0.03", "-an", "-f", "null", "-"], { encoding: "utf8", maxBuffer: 1 << 28 }).stderr;
const fi = [...r.matchAll(/freeze_start: ([\d.]+)/g)].map((m) => +m[1]), fd = [...r.matchAll(/freeze_duration: ([\d.]+)/g)].map((m) => +m[1]); ok(!fi.length, "nada congelado por mais de meio segundo", "congelado em: " + fi.map((t, k) => `${t.toFixed(2)} s (${(fd[k] || dur - t).toFixed(2)} s)`).join(", "));
const pr = [...r.matchAll(/black_start:([\d.]+) black_end:([\d.]+)/g)].map((m) => `${(+m[1]).toFixed(2)} a ${(+m[2]).toFixed(2)} s`); ok(!pr.length, "nenhum trecho preto", "quadro preto em: " + pr.join(", ") + " (é de propósito?)");
if (!s) prob.push("o vídeo está sem som"); else {
  const m = mede(f); ok(m.lufs > -17 && m.lufs < -12, `volume ${m.lufs} LUFS (as redes usam perto de -14)`, `volume ${m.lufs} LUFS: o ideal fica entre -16 e -13`); ok(m.pico <= -.5, `pico ${m.pico} dBTP`, `pico ${m.pico} dBTP: pode distorcer`);
  // celular simulado: quase nada abaixo de 300 Hz sai no alto-falante
  const tmp = f + ".cel.wav"; spawnSync(acha("ffmpeg"), ["-y", "-loglevel", "error", "-i", f, "-af", "highpass=f=300:poles=2,highpass=f=300:poles=2", tmp]); const x = le(f), y = le(tmp); fs.rmSync(tmp); const some = [];
  for (let t = 0; t + .5 < dur; t += .5) { const A = db(rms(x, t * FA, (t + .5) * FA)), B = db(rms(y, t * FA, (t + .5) * FA)); if (A > -30 && A - B > 14) some.push(t); } ok(some.length < 2, "o som sobrevive no alto-falante do celular", "quase só grave (some sem fone) em: " + some.slice(0, 8).map((t) => t.toFixed(1) + " s").join(", "));
}
console.log(bom.map((x) => "  ok   " + x).join("\n") + (prob.length ? "\n" + prob.map((x) => "  VER  " + x).join("\n") : "\n\nTudo certo.")); process.exit(prob.length ? 1 : 0);
