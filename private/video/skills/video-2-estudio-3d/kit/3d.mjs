#!/usr/bin/env node
// SPDX-License-Identifier: GPL-3.0-or-later
// Um comando para tudo: node 3d.mjs <ação> <filme, modelo ou arquivo> [--opção valor]. Sem nada, mostra a ajuda.
import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { spawn, spawnSync } from "node:child_process"; import { fileURLToPath } from "node:url";
const AQUI = path.dirname(fileURLToPath(import.meta.url)), win = process.platform === "win32", mac = process.platform === "darwin", existe = (f) => { try { return fs.statSync(f).isFile(); } catch { return false; } };
const AJUDA = `node 3d.mjs <ação> <nome> [opções]

  checa                          acha o Blender, a placa de vídeo e o ffmpeg
  novo garrafa                   cria o modelo e o filme, prontos para mudar   --de modelos/tenis.glb (se o 3D já existe)
  fotos garrafa                  folha de quadros        --n 12 | --t 0,1.5,3   --formato 9x16   --barro   --nitido   --largura 480
  voltas lente                   quatro lados, de cima e de três quartos, numa folha   --barro
  compara garrafa --foto f.jpg   foto | modelo | os dois juntos   --t 0
  gira lente                     volta que emenda, em mp4   --seg 6   --estudio preto|branco|janela|noite
  render garrafa                 o filme final, com som   --formato 16x9,9x16   --rapido   --escala 75   --transparente   --fundo mesa.mp4   --musica trilha.mp3
  som garrafa                    só o som do filme
  importa arquivo.glb            arruma um 3D de fora e guarda em modelos/   --tam 120 (maior medida em mm)   --faces 60000   --gira 90,0,0
  exporta lente --para web       web (glb) | ar (usdz) | jogo (fbx) | impressao (stl) | blend
  confere saida/garrafa.mp4      tamanho, quadros, volume, tela preta, imagem parada

  lente também pode ser um arquivo (.glb .fbx .obj .stl .usdz .ply). O render recomeça de onde parou: se cair a luz, rode de novo.`;
const pedaco = (x) => /^(-?\d+(\.\d+)?|\d+x\d+)$/.test(x || "");                                      // o PowerShell separa 0,1.5,3 em três: junta de volta
const a = { _: [] }; { const L = process.argv.slice(2); for (let i = 0; i < L.length; i++) if (L[i].startsWith("--")) { const v = L[i + 1]; if (v === undefined || v.startsWith("--")) a[L[i].slice(2)] = true; else { const k = L[i].slice(2); let x = v; i++; while (pedaco(x.split(",").pop()) && pedaco(L[i + 1])) x += "," + L[++i]; a[k] = x; } } else a._.push(L[i]); }
const morre = (m) => { console.error("\n" + m); process.exit(1); };
function apaga(p) { for (let k = 0; ; k++) try { let s; try { s = fs.lstatSync(p); } catch { return; } if (s.isDirectory()) { for (const x of fs.readdirSync(p)) apaga(path.join(p, x)); fs.rmdirSync(p); } else fs.unlinkSync(p); return; } catch { if (k > 7) return; Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 120); } }   // a do Node falha em algumas versões no Windows quando o nome do usuário tem acento

const lista = (d) => { try { return fs.readdirSync(d); } catch { return []; } }, junta = (...p) => p.some((x) => !x) ? [] : [path.join(...p)], exe = (n) => n + (win ? ".exe" : ""), CASA = os.homedir();
const noPath = (nome, locais) => [...locais, ...String(process.env.PATH || "").split(path.delimiter).map((d) => d.replace(/^"|"$/g, ""))].filter(Boolean).map((d) => path.join(d, exe(nome))).find(existe);
// no Windows, o winget guarda cada programa numa pasta própria, que às vezes não entra no PATH
const doWinget = () => [...junta(process.env.LOCALAPPDATA, "Microsoft", "WinGet"), ...junta(process.env.PROGRAMFILES, "WinGet")].flatMap((g) => [path.join(g, "Links"), ...lista(path.join(g, "Packages")).filter((n) => /ffmpeg/i.test(n)).flatMap((n) => lista(path.join(g, "Packages", n)).map((v) => path.join(g, "Packages", n, v, "bin")))]);
// o que o instalador do pack baixou vale primeiro: ele só baixa quando o ffmpeg do computador falta ou não tem tudo
function doPack(nome) {
  const P = [path.join(CASA, "luz-camera-prompt")]; for (let d = AQUI; ; d = path.dirname(d)) { P.push(d); if (path.dirname(d) === d) break; }
  return P.map((d) => path.join(d, "node_modules")).flatMap((m) => nome === "ffmpeg" ? [path.join(m, "ffmpeg-static", exe(nome))] : lista(path.join(m, "@ffprobe-installer")).map((x) => path.join(m, "@ffprobe-installer", x, exe(nome)))).find(existe);
}
function acha(nome) {
  return process.env[nome.toUpperCase()] || doPack(nome) || noPath(nome, mac ? ["/opt/homebrew/bin", "/usr/local/bin"] : win ? ["C:\\ffmpeg\\bin", path.join(CASA, "scoop", "shims"), path.join(process.env.ChocolateyInstall || "C:\\ProgramData\\chocolatey", "bin"), ...doWinget()] : ["/usr/bin", "/usr/local/bin", "/snap/bin"])
    || morre(`Não achei o ${nome}. Rode de novo o instalador do pack (node instalar.mjs), que baixa um só para ele, ou instale com: ${mac ? "brew install ffmpeg" : win ? "winget install Gyan.FFmpeg" : "sudo apt install ffmpeg"}`);
}
const versao = (n) => parseFloat((n.match(/\d+(\.\d+)?/) || ["0"])[0]), novas = (d, filtro) => lista(d).filter((n) => filtro.test(n)).sort((x, y) => versao(y) - versao(x)).map((n) => path.join(d, n, exe("blender")));
export function achaBlender() {
  if (process.env.BLENDER) return existe(process.env.BLENDER) ? process.env.BLENDER : null;
  const P = mac ? ["/Applications/Blender.app/Contents/MacOS/Blender", path.join(CASA, "Applications/Blender.app/Contents/MacOS/Blender")]
    : win ? [...[process.env.PROGRAMFILES, process.env["PROGRAMFILES(X86)"], ...junta(process.env.LOCALAPPDATA, "Programs")].filter(Boolean).flatMap((d) => novas(path.join(d, "Blender Foundation"), /blender/i)), ...junta(process.env["PROGRAMFILES(X86)"], "Steam", "steamapps", "common", "Blender", "blender.exe")]
    : ["/snap/bin/blender", ...[CASA, path.join(CASA, "Downloads"), path.join(CASA, "Applications"), "/opt"].flatMap((d) => novas(d, /^blender[-_]?\d/i)), "/opt/blender/blender"];
  return P.find(existe) || noPath("blender", win || mac ? [] : ["/usr/bin", "/usr/local/bin"]) || null;
}
const B = () => achaBlender() || morre(`Falta o Blender (grátis, uns 400 MB). Instale com:\n  ${mac ? "brew install --cask blender" : win ? "winget install BlenderFoundation.Blender" : "sudo snap install blender --classic"}\nou baixe em blender.org. Já tem em outro lugar? Aponte a variável BLENDER para o executável.`);

// chama o Blender e traduz o que ele diz ("@ ..." são os nossos avisos; o resto só aparece se der erro)
function blender(acao, nome, op = {}, ouve = () => {}) {
  const args = ["-b", "--factory-startup", "--python-exit-code", "3", "-P", path.join(AQUI, "roda.py"), "--", acao, nome]; for (const [k, v] of Object.entries(op)) if (v !== undefined && v !== false) { args.push("--" + k); if (v !== true) args.push(String(v)); }
  return new Promise((fim) => { const p = spawn(B(), args, { cwd: AQUI }), linhas = []; let resto = ""; const le = (d) => { resto += d; const L = resto.split(/\r?\n/); resto = L.pop(); for (const l of L) if (l.startsWith("@ ")) ouve(l.slice(2)); else { linhas.push(l); if (linhas.length > 400) linhas.shift(); } }; p.stdout.on("data", le); p.stderr.on("data", le); p.on("close", (cod, sinal) => { if (resto) linhas.push(resto); const i = linhas.findIndex((l) => /^Traceback/.test(l)), util = linhas.filter((l) => l.trim() && !/Saved:|^Blender |quit$|^Read /.test(l)); fim({ cod: sinal ? -1 : cod, erro: (i >= 0 ? linhas.slice(i) : util.slice(-12)).filter((l) => l.trim()).join("\n") }); }); });
}
const diz = (l) => console.log("  " + l.replace(/^(\S+) /, (m, x) => ({ folha: "folha: ", salvo: "pronto: ", placa: "placa de vídeo: ", montou: "cena montada em ", medidas: "medidas: ", antes: "chegou com ", exame: "exame: ", depois: "ficou com ", aviso: "aviso: ", modelo: "modelo: ", blender: "Blender " }[x] ?? m)));
const daPlaca = (e) => /\b(CUDA|OptiX|HIPRT|HIP|oneAPI|SYCL|Metal|GPU) (error|exception|kernels?|context|device|queue|library|runtime|binary|driver|pipeline|execution)\b|OPTIX_ERROR_|Failed to (create|load|compile|build|execute|launch|initiali[sz]e)\b.{0,60}\b(CUDA|OptiX|HIPRT|HIP|oneAPI|Metal|GPU|kernels?)\b/.test(e || ""), noProcessador = (por) => { if (process.env.BLENDER_CPU) return false; process.env.BLENDER_CPU = "1"; console.log(`  ${por}: sigo pelo processador, mais devagar e com o mesmo resultado`); return true; };
const cheia = (e) => /Insufficient Memory|out of memory|OutOfMemory|OUT_OF_MEMORY/i.test(e || ""), explica = (e) => cheia(e) ? "A placa de vídeo ficou sem memória. Feche o que estiver pesado (outro Blender, jogo, editor de vídeo) e rode de novo.\nSe continuar, use --rapido, ou BLENDER_CPU=1 para trocar a placa pelo processador (mais lento)." : e;
async function simples(acao, nome, op, so) { let r; for (let k = 0; k < 4; k++) { r = await blender(acao, nome, op, (l) => { if (!so || so.test(l)) diz(l); }); if (r.cod === 0) return; if (daPlaca(r.erro) && noProcessador("a placa de vídeo não aceitou este trabalho")) continue; if (r.cod === 3 || /Error|Não existe/.test(r.erro)) break; if (k < 1) console.log("  o Blender caiu; tento de novo"); else noProcessador("o Blender caiu de novo com a placa de vídeo"); } morre(explica(r.erro) || "O Blender parou sem dizer o motivo."); }
const tempo = (s) => s < 90 ? Math.round(s) + " s" : s < 5400 ? Math.round(s / 60) + " min" : (s / 3600).toFixed(1).replace(".", ",") + " h";

async function quadros(acao, nome, pasta, op) {
  let total = 0, fps = 60, dur = 0, ult = 0, media = 0, antes = -1; const conta = () => { try { return fs.readdirSync(pasta).filter((f) => /^\d{5}\.png$/.test(f)).length; } catch { return 0; } };
  for (let k = 0; k < 60; k++) {
    const r = await blender(acao, nome, { ...op, saida: pasta }, (l) => { const p = l.split(" "); if (p[0] === "filme") { total = +p[1]; fps = +p[2]; dur = +p[3]; } else if (p[0] === "quadro") { const s = +p[3]; media = media ? media * .9 + s * .1 : s; if (Date.now() - ult > 15000 || p[1] === p[2]) { ult = Date.now(); console.log(`  ${p[1]} de ${p[2]} quadros, ${s.toFixed(1)} s cada, faltam uns ${tempo((p[2] - p[1]) * media)}`); } } else diz(l); });
    if (r.cod === 0) return { total, fps, dur }; if (daPlaca(r.erro) && noProcessador("a placa de vídeo não aceitou este trabalho")) continue; if (r.cod === 3 && !cheia(r.erro)) morre(r.erro); const n = conta(); if (n === antes) { if (noProcessador(`o Blender caiu duas vezes no quadro ${n} com a placa de vídeo`)) { antes = -1; continue; } morre(`O Blender caiu duas vezes no mesmo quadro (${n}).\n${explica(r.erro)}`); } antes = n; console.log(`  o Blender caiu com ${n} quadros prontos; retomo dali`);
  }
  morre("O Blender caiu vezes demais. Rode de novo com BLENDER_CPU=1 para usar só o processador.");
}
const ff = (args) => { const r = spawnSync(acha("ffmpeg"), ["-y", "-hide_banner", "-loglevel", "error", ...args], { encoding: "utf8", maxBuffer: 1 << 28 }); if (r.status !== 0) morre("ffmpeg: " + r.stderr.slice(-900)); };
const COR = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"];
function volume(arq) { const r = spawnSync(acha("ffmpeg"), ["-hide_banner", "-nostats", "-i", arq, "-af", "ebur128=peak=true", "-f", "null", "-"], { encoding: "utf8", maxBuffer: 1 << 28 }).stderr, f = r.slice(r.lastIndexOf("Summary")); return { lufs: +(f.match(/I:\s+(-?[\d.]+)/) || [])[1], pico: +(f.match(/Peak:\s+(-?[\d.]+)/) || [])[1] }; }
async function som(nome, dur, saida) {
  let S = null; const r = await blender("sons", nome, {}, (l) => { if (l.startsWith("som ")) S = JSON.parse(l.slice(4)); }); if (r.cod) morre(r.erro); if (!S || !S.efeitos) return null; const { gera } = await import("./som.mjs"), bruto = saida + ".bruto.wav", seg = dur || S.dur; gera(S.efeitos, seg, bruto);
  if (a.musica) { const m = path.resolve(a.musica), x = bruto + ".musica.wav", de = +(a.musica_de || 0); if (!existe(m)) morre("não achei a música: " + m); const g = volume(bruto).lufs + +(a.musica_db ?? 3) - volume(m).lufs; ff(["-i", bruto, "-ss", String(de), "-i", m, "-filter_complex", `[1:a]volume=${g.toFixed(2)}dB,afade=t=out:st=${Math.max(0, seg - 1.2)}:d=1.2[m];[0:a][m]amix=inputs=2:duration=first:normalize=0`, "-ar", "48000", "-c:a", "pcm_f32le", x]); fs.renameSync(x, bruto); }
  let g = -14 - volume(bruto).lufs, teto = .84, v; for (let k = 0; k < 5; k++) { ff(["-i", bruto, "-af", `volume=${g.toFixed(2)}dB,alimiter=limit=${teto}:attack=4:release=90:level=false:latency=1`, "-ar", "48000", "-c:a", "pcm_s24le", saida]); v = volume(saida); if (v.pico > -1) teto *= .9; else if (v.lufs < -14.4) g += Math.min(2.5, -14 - v.lufs); else break; } apaga(bruto); console.log(`  som: ${v.lufs} LUFS, pico ${v.pico} dB`); return saida;
}
const TAM = { "16x9": [1920, 1080], "9x16": [1080, 1920], "1x1": [1080, 1080], "4x5": [1080, 1350] }, SAI = path.join(AQUI, "saida");

async function render(nome) {
  for (const fo of String(a.formato || "16x9").split(",")) {
    if (!TAM[fo]) morre("--formato: " + Object.keys(TAM).join(", ")); const [W, H] = TAM[fo], esc = +(a.escala || (a.rapido ? 50 : 100)), t = !!(a.transparente || a.fundo), chave = `${nome}-${fo}${esc < 100 ? "-" + esc : ""}${t ? "-recorte" : ""}`, pasta = path.join(SAI, "quadros", chave); if (a.zera) apaga(pasta); fs.mkdirSync(pasta, { recursive: true }); console.log(`${nome} em ${fo} (${W}x${H})`);
    const i = await quadros("quadros", nome, pasta, { formato: fo, escala: esc, rapido: a.rapido, transparente: t, amostras: a.amostras, fps: a.fps }), wav = await som(nome, i.dur, path.join(SAI, nome + ".wav")), seq = ["-framerate", String(i.fps), "-i", path.join(pasta, "%05d.png")], escala = esc < 100 ? `scale=${W}:${H}:flags=lanczos,unsharp=5:5:.35:5:5:0,` : "", audio = wav ? ["-c:a", "aac", "-b:a", "320k", "-shortest"] : [];
    if (a.transparente) { const f = path.join(SAI, `${nome}-${fo}.mov`); ff([...seq, "-vf", escala + "format=yuva444p10le", "-c:v", "prores_ks", "-profile:v", "4444", "-vendor", "apl0", f]); console.log("pronto: " + f + " (com fundo transparente, para o seu editor)"); const g = path.join(SAI, `${nome}-${fo}.webm`); ff([...seq, "-vf", escala + "format=yuva420p", "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "24", "-row-mt", "1", g]); console.log("pronto: " + g + " (com fundo transparente, para site)"); continue; }
    const f = path.join(SAI, `${nome}-${fo}${a.rapido ? "-rapido" : ""}.mp4`), x264 = ["-c:v", "libx264", "-preset", "slow", "-crf", a.rapido ? "20" : "14", "-pix_fmt", "yuv420p", ...COR, "-movflags", "+faststart"];
    if (a.fundo) { const foto = /\.(jpe?g|png|webp)$/i.test(a.fundo), fundo = path.resolve(a.fundo); if (!existe(fundo)) morre("não achei o fundo: " + fundo); ff([...(foto ? ["-loop", "1", "-framerate", String(i.fps)] : ["-stream_loop", "-1"]), "-i", fundo, ...seq, ...(wav ? ["-i", wav] : []), "-filter_complex", `[0:v]scale=${W}:${H}:force_original_aspect_ratio=increase:flags=lanczos,crop=${W}:${H},fps=${i.fps},format=gbrp[b];[1:v]${escala}format=gbrap[p];[b][p]overlay=format=gbrp:shortest=1,noise=alls=${a.grao ?? 4}:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]`, "-map", "[v]", ...(wav ? ["-map", "2:a"] : []), "-t", String(i.dur), ...x264, ...audio, f]); }
    else ff([...seq, ...(wav ? ["-i", wav] : []), "-vf", `${escala}scale=out_color_matrix=bt709:out_range=tv,format=yuv420p`, ...x264, ...audio, f]);
    console.log("pronto: " + f); confere(f, i.dur);
  }
}
async function gira(nome) {
  const fo = a.formato || "16x9", base = path.basename(nome).replace(/\.\w+$/, ""), [W, H] = TAM[fo] || morre("--formato: " + Object.keys(TAM).join(", ")), esc = +(a.escala || (a.rapido ? 50 : 100)), pasta = path.join(SAI, "quadros", `${base}-gira-${fo}-${a.estudio || "preto"}-${esc}`); if (a.zera) apaga(pasta); fs.mkdirSync(pasta, { recursive: true });
  const op = Object.fromEntries(["seg", "fps", "estudio", "tam", "el", "az", "gira", "amostras", "rapido", "transparente"].filter((k) => a[k] !== undefined).map((k) => [k, a[k]])), i = await quadros("gira", existe(nome) ? path.resolve(nome) : nome, pasta, { ...op, formato: fo, escala: esc }), f = path.join(SAI, `${base}-gira-${fo}.mp4`);
  ff(["-framerate", String(i.fps), "-i", path.join(pasta, "%05d.png"), "-vf", `${esc < 100 ? `scale=${W}:${H}:flags=lanczos,` : ""}scale=out_color_matrix=bt709:out_range=tv,format=yuv420p`, "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", ...COR, "-movflags", "+faststart", f]); console.log("pronto: " + f + " (o fim emenda no começo)");
}
function confere(arq, dur) {
  const p = JSON.parse(spawnSync(acha("ffprobe"), ["-v", "error", "-show_streams", "-show_format", "-of", "json", arq], { encoding: "utf8" }).stdout || "{}"), v = (p.streams || []).find((s) => s.codec_type === "video"), au = (p.streams || []).find((s) => s.codec_type === "audio"); if (!v) morre("não consegui ler " + arq); const d = +p.format.duration, e = [];
  const r = spawnSync(acha("ffmpeg"), ["-hide_banner", "-nostats", "-i", arq, "-vf", "blackdetect=d=.2:pix_th=.02:pic_th=.999,freezedetect=n=.0006:d=.5", "-an", "-f", "null", "-"], { encoding: "utf8", maxBuffer: 1 << 28 }).stderr;
  for (const m of r.matchAll(/black_start:([\d.]+) black_end:([\d.]+)/g)) if (+m[1] > .05 && +m[2] < d - .15) e.push(`tela preta de ${(+m[1]).toFixed(1)} a ${(+m[2]).toFixed(1)} s`); for (const m of r.matchAll(/freeze_start: ([\d.]+)/g)) e.push(`imagem parada a partir de ${(+m[1]).toFixed(1)} s`); if (dur && Math.abs(d - dur) > .1) e.push(`duração ${d.toFixed(2)} s, esperado ${dur}`);
  let s = "sem som"; if (au) { const x = volume(arq); s = `${x.lufs} LUFS, pico ${x.pico} dB`; if (x.pico > -.5) e.push("som estourando"); if (x.lufs < -20) e.push("som baixo demais"); } console.log(`  ${v.width}x${v.height}, ${Math.round(eval(v.avg_frame_rate))} quadros por segundo, ${d.toFixed(2)} s, ${(p.format.size / 1e6).toFixed(1)} MB, ${s}`); console.log(e.length ? "  olhe: " + e.join("; ") : "  conferido: tudo certo"); return !e.length;
}

const [acao, nome] = a._, pede = () => nome || morre("Diga o nome. Exemplo: node 3d.mjs " + acao + " exemplo"), arq = (n) => (existe(n) ? path.resolve(n) : n), resto = () => Object.fromEntries(Object.entries(a).filter(([k]) => k !== "_").map(([k, v]) => [k, ["saida", "foto"].includes(k) && typeof v === "string" ? path.resolve(v) : v]));
if (!acao || acao === "ajuda") console.log(AJUDA);
else if (acao === "onde") { const b = achaBlender(); if (!b) process.exit(1); console.log(b); }                      // o instalador do pack pergunta
else if (acao === "checa") { console.log("Blender: " + B()); await simples("checa", "x", {}); console.log("  ffmpeg: " + acha("ffmpeg")); }
else if (acao === "novo") {
  const id = pede().normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "").replace(/^(\d)/, "p$1") || morre("Use letras e números no nome."), f = path.join(AQUI, "filmes", id + ".py"), m = path.join(AQUI, "modelos", id + ".py"), modelo = (x) => fs.readFileSync(path.join(AQUI, x, "_novo.py"), "utf8"); if (existe(f)) morre("já existe " + f);
  if (!existe(m)) { let s = modelo("modelos"); if (a.de) { const de = path.resolve(a.de); if (!existe(de)) morre("não achei " + de); const dest = path.join(AQUI, "modelos", path.basename(de)); if (dest !== de) fs.copyFileSync(de, dest); s = modelo("modelos").split("\n")[0] + `\n"""${id}: modelo que veio pronto de fora (${path.basename(de)}). TAM é a maior medida real do produto, em mm."""\nfrom types import SimpleNamespace\nfrom estudio import *\n\nTAM = ${+(a.tam || 200)}.\nGIRA = (${String(a.gira || "0,0,0").split(",").map(Number).join(", ")})          # se ele nascer deitado ou de costas: graus em X, Y, Z\nALT, ESCALA_RAIO = TAM, TAM / 2                     # acerte depois da primeira foto: altura e raio da bola que envolve o produto\n\n\ndef faz(pai=None):\n    P = grupo('${id}', pai); p = SimpleNamespace(g=P); p.corpo = importa(os.path.join(AQUI, 'modelos', '${path.basename(de)}'), TAM, P, gira=GIRA)\n    return p\n`; } fs.writeFileSync(m, s.replaceAll("PRODUTO", id).replaceAll("ROTULO", nome.replace(/[-_]+/g, " ").replace(/['\\]/g, ""))); }
  fs.writeFileSync(f, modelo("filmes").replaceAll("PRODUTO", id)); console.log(`criei ${path.relative(AQUI, m)} (as peças) e ${path.relative(AQUI, f)} (o filme).\nVeja com: node 3d.mjs fotos ${id}`);
}
else if (acao === "fotos") { const o = resto(), n = pede(); o.saida ||= path.join(SAI, `${n}-${a.formato || "16x9"}.jpg`); fs.mkdirSync(path.dirname(o.saida), { recursive: true }); await simples("fotos", n, o, /^(placa|montou|folha)/); }
else if (acao === "voltas" || acao === "compara" || acao === "exporta" || acao === "importa") { if (acao === "compara" && !a.foto) morre("Falta a foto: --foto caminho.jpg"); await simples(acao, arq(pede()), resto()); }
else if (acao === "gira") await gira(pede());
else if (acao === "render") { await render(pede()); }
else if (acao === "som") { const f = await som(pede(), 0, path.join(SAI, nome + ".wav")); console.log(f ? "pronto: " + f : "Este filme não tem SOM."); }
else if (acao === "confere") process.exit(confere(path.resolve(pede())) ? 0 : 1);
else morre(`Não conheço "${acao}".\n\n${AJUDA}`);
