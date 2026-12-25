// Põe a mixagem no vídeo sem mexer na imagem: node ferramentas/junta.mjs video.mp4 saida/nome.wav saida/pronto.mp4
// --voz tira o áudio original para saida/voz.wav (para usar em "voz" na mixagem), sem juntar nada.
import { acha, argumentos, RAIZ } from "./comum.mjs"; import { spawnSync } from "node:child_process"; import fs from "node:fs"; import path from "node:path";
const a = argumentos(), [video, som, saida] = a._, roda = (x) => { const r = spawnSync(acha("ffmpeg"), ["-y", "-v", "error", ...x], { stdio: "inherit" }); if (r.status !== 0) process.exit(1); };
const v = video || (typeof a.voz === "string" ? a.voz : null); if (!v || !fs.existsSync(v)) { console.error("uso: node ferramentas/junta.mjs video.mp4 som.wav saida.mp4   |   node ferramentas/junta.mjs --voz video.mp4"); process.exit(1); }
if (a.voz) { const o = path.join(RAIZ, "saida", "voz.wav"); fs.mkdirSync(path.dirname(o), { recursive: true }); roda(["-i", v, "-vn", "-ac", "2", "-ar", "48000", o]); console.log("voz:", o); process.exit(0); }
if (!som || !saida) { console.error("faltou o som ou o nome do vídeo pronto"); process.exit(1); } if (path.resolve(v) === path.resolve(saida)) { console.error("dê outro nome ao vídeo pronto: o original não pode ser sobrescrito"); process.exit(1); }
fs.mkdirSync(path.dirname(path.resolve(saida)), { recursive: true }); roda(["-i", v, "-i", som, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", saida]); console.log("pronto:", path.resolve(saida));
// v1.0.0+9a96432d1b
