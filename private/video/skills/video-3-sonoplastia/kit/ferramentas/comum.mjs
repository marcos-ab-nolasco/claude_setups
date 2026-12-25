// Peças comuns: achar ffmpeg e Chrome em Mac, Windows e Linux, servir a pasta e abrir o filme no navegador.
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import os from "node:os";
import { once } from "node:events"; import { spawnSync } from "node:child_process"; import { fileURLToPath } from "node:url"; import { createRequire } from "node:module";

export const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const win = process.platform === "win32", mac = process.platform === "darwin";
const existe = (f) => { try { return fs.statSync(f).isFile(); } catch { return false; } };

const lista = (d) => { try { return fs.readdirSync(d); } catch { return []; } }, junta = (...p) => p.some((x) => !x) ? [] : [path.join(...p)];
const daMaquina = (nomes, locais) => [...locais, ...String(process.env.PATH || "").split(path.delimiter).map((d) => d.replace(/^"|"$/g, ""))].filter(Boolean).flatMap((d) => nomes.map((n) => path.join(d, n + (win ? ".exe" : "")))).find(existe);

// O ffmpeg que o instalador do pack baixou vale primeiro: ele só baixa quando o do computador falta ou não tem tudo que os kits usam.
function doPack(nome) {
  const P = [path.join(os.homedir(), "luz-camera-prompt")]; for (let d = RAIZ; ; d = path.dirname(d)) { P.push(d); if (path.dirname(d) === d) break; }
  const exe = nome + (win ? ".exe" : ""); return P.map((d) => path.join(d, "node_modules")).flatMap((m) => nome === "ffmpeg" ? [path.join(m, "ffmpeg-static", exe)] : lista(path.join(m, "@ffprobe-installer")).map((x) => path.join(m, "@ffprobe-installer", x, exe))).find(existe);
}
// No Windows, o winget guarda cada programa numa pasta própria, que às vezes não entra no PATH
const doWinget = () => [...junta(process.env.LOCALAPPDATA, "Microsoft", "WinGet"), ...junta(process.env.PROGRAMFILES, "WinGet")].flatMap((g) => [path.join(g, "Links"), ...lista(path.join(g, "Packages")).filter((n) => /ffmpeg/i.test(n)).flatMap((n) => lista(path.join(g, "Packages", n)).map((v) => path.join(g, "Packages", n, v, "bin")))]);

export function acha(nome) {                                           // "ffmpeg" ou "ffprobe"
  const f = process.env[nome.toUpperCase()] || doPack(nome) || daMaquina([nome], mac ? ["/opt/homebrew/bin", "/usr/local/bin"] : win ? ["C:\\ffmpeg\\bin", path.join(os.homedir(), "scoop", "shims"), path.join(process.env.ChocolateyInstall || "C:\\ProgramData\\chocolatey", "bin"), ...doWinget()] : ["/usr/bin", "/usr/local/bin", "/snap/bin"]);
  if (f) return f; throw new Error(`Não achei o ${nome}. Rode de novo o instalador do pack (node instalar.mjs), que baixa um só para ele, ou instale com: ${mac ? "brew install ffmpeg" : win ? "winget install Gyan.FFmpeg" : "sudo apt install ffmpeg"}.`);
}

export function achaChrome() {
  if (process.env.CHROME) return process.env.CHROME;
  const casa = os.homedir(), f = win ? [process.env.PROGRAMFILES, process.env["PROGRAMFILES(X86)"], process.env.LOCALAPPDATA].filter(Boolean).flatMap((d) => ["Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe", "BraveSoftware/Brave-Browser/Application/brave.exe"].map((x) => path.join(d, x))).find(existe)
    : mac ? ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", path.join(casa, "Applications/Google Chrome.app/Contents/MacOS/Google Chrome"), "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge", "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"].find(existe)
    : daMaquina(["google-chrome-stable", "google-chrome", "chromium", "chromium-browser", "microsoft-edge-stable", "microsoft-edge", "brave-browser"], ["/usr/bin", "/usr/local/bin", "/snap/bin", "/opt/google/chrome"]);
  if (f) return f; throw new Error("Não achei o Chrome. Instale o Google Chrome ou aponte a variável CHROME para o executável.");
}

// Pasta temporária e faxina próprias: as do Node falham em algumas versões no Windows quando o nome do usuário tem acento.
let conta = 0; export const pastaTemp = (nome) => { const d = path.join(os.tmpdir(), `${nome}-${process.pid}-${Date.now().toString(36)}${conta++}`); fs.mkdirSync(d, { recursive: true }); return d; };
export function apaga(p) { for (let k = 0; ; k++) try { let s; try { s = fs.lstatSync(p); } catch { return; } if (s.isDirectory()) { for (const x of fs.readdirSync(p)) apaga(path.join(p, x)); fs.rmdirSync(p); } else fs.unlinkSync(p); return; } catch (e) { if (k > 7) return; try { fs.chmodSync(p, 0o700); } catch {} Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 120); } }   // o antivírus segura o arquivo por um instante: espera e tenta de novo

const TIPO = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml", ".ttf": "font/ttf", ".otf": "font/otf", ".woff2": "font/woff2", ".mp4": "video/mp4", ".webp": "image/webp", ".css": "text/css; charset=utf-8", ".wav": "audio/wav", ".mp3": "audio/mpeg", ".woff": "font/woff" };
export async function serve(porta = 0) {
  const s = http.createServer((req, res) => {
    const f = path.join(RAIZ, decodeURIComponent(new URL(req.url, "http://x").pathname));
    if (!f.startsWith(RAIZ + path.sep) || !existe(f)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { "content-type": TIPO[path.extname(f)] || "application/octet-stream", "cache-control": "no-store" }); fs.createReadStream(f).pipe(res);
  }).listen(porta, "127.0.0.1"); await once(s, "listening"); return s;
}

// Argumentos no formato --nome valor (ou --nome sozinho = true); o resto vai em _
// O PowerShell separa 1,2.5,4 em três argumentos: os pedaços de uma lista são juntados de volta.
const pedaco = (x) => /^(-?\d+(\.\d+)?|\d+x\d+)$/.test(x || "");
export function argumentos(lista = process.argv.slice(2)) { const a = { _: [] }; for (let i = 0; i < lista.length; i++) { const x = lista[i]; if (x.startsWith("--")) { let v = lista[i + 1]; if (v === undefined || v.startsWith("--")) a[x.slice(2)] = true; else { i++; while (pedaco(v.split(",").pop()) && pedaco(lista[i + 1])) v += "," + lista[++i]; a[x.slice(2)] = v; } } else a._.push(x); } return a; }

// Abre o navegador pela placa de vídeo. Cada sistema tem as suas portas de entrada; sem placa nenhuma, o desenho sai pelo processador: igual, só demora mais.
async function navegador(pup) {
  const exe = achaChrome(), portas = process.env.ANGLE ? [process.env.ANGLE] : [...(mac ? ["metal"] : win ? ["d3d11"] : ["gl-egl", "gl", "vulkan"]), "swiftshader"]; let erro, reserva;
  const tenta = async (porta, serve) => {
    const perfil = pastaTemp("navegador"); let b; const fecha = async () => { await b?.close().catch(() => {}); apaga(perfil); };
    try {
      b = await pup.launch({ executablePath: exe, userDataDir: perfil, headless: /headless-shell/.test(exe) ? "shell" : true, protocolTimeout: 900000, defaultViewport: { width: 1080, height: 1920, deviceScaleFactor: 1 },
        args: ["--use-gl=angle", `--use-angle=${porta}`, ...(porta === "swiftshader" ? ["--enable-unsafe-swiftshader"] : []), "--ignore-gpu-blocklist", "--enable-gpu-rasterization", "--hide-scrollbars", "--force-color-profile=srgb", "--mute-audio", "--disable-background-timer-throttling", ...(win || mac ? [] : ["--disable-dev-shm-usage"]), ...(process.getuid?.() === 0 ? ["--no-sandbox"] : [])] });
      const p = await b.newPage(), quem = await p.evaluate(() => { const g = document.createElement("canvas").getContext("webgl2"), x = g && g.getExtension("WEBGL_debug_renderer_info"); return g ? String(x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : "sim") : ""; });
      if (serve(quem)) { process.env.ANGLE = porta; return { b, p, fecha }; } if (quem) reserva ??= porta;
    } catch (e) { erro = e; }
    await fecha();
  };
  for (const porta of portas) { const n = await tenta(porta, (quem) => process.env.ANGLE || (quem && !/swiftshader|llvmpipe|softpipe|basic render|warp/i.test(quem))); if (n) return n; }
  if (reserva) { console.error("Sem placa de vídeo à vista: vou desenhar pelo processador. O vídeo sai igual, só demora mais."); const n = await tenta(reserva, Boolean); if (n) return n; }
  throw erro || new Error("O Chrome abriu, mas sem WebGL2. Atualize o Chrome e o programa da placa de vídeo e tente de novo.");
}

// pagina = um .html dentro do kit; sem ela, abre index.html?filme=<nome>. Contrato da página: window.__pronto (promessa), window.__filme e window.__render(t).
export async function abre({ filme = "exemplo", formato, pagina, extra = {} } = {}) {
  let pup; try { pup = (await import("puppeteer-core")).default; } catch { throw new Error("Falta instalar: rode `npm install` dentro da pasta do kit (ou trabalhe dentro de ~/luz-camera-prompt, onde o instalador já deixou pronto)."); }
  const rota = pagina ? path.relative(RAIZ, path.resolve(RAIZ, pagina)).split(path.sep).join("/") : "index.html";
  if (!existe(pagina ? path.join(RAIZ, rota) : path.join(RAIZ, "filmes", filme + ".js"))) throw new Error(pagina ? `Não existe ${rota} dentro do kit` : `Não existe filmes/${filme}.js`);
  const srv = await serve(), { p, fecha: sai } = await navegador(pup), erros = [];
  p.on("pageerror", (e) => erros.push(String(e.stack || e).slice(0, 1500))); p.on("console", (m) => { if (m.type() === "error" && !/404/.test(m.text())) erros.push(m.text().slice(0, 500)); });
  const fecha = async () => { await sai(); srv.close(); };
  await p.goto(`http://127.0.0.1:${srv.address().port}/${rota}?render=1${Object.entries(extra).filter(([, v]) => v !== undefined).map(([k, v]) => "&" + k + "=" + encodeURIComponent(v)).join("")}${pagina ? "" : "&filme=" + encodeURIComponent(filme)}${formato ? "&formato=" + formato : ""}`, { waitUntil: "load" });
  const info = await p.evaluate(async () => { if (!window.__pronto) return null; const ok = await Promise.race([window.__pronto.then(() => 1), new Promise((r) => setTimeout(r, 90000, 0))]); if (!ok) throw new Error("a página passou de 90 s carregando: confira imagens, vídeos e fontes"); return window.__filme; }).catch((e) => { erros.push(String(e).slice(0, 1500)); return null; });
  if (!info) { await fecha(); throw new Error("O filme não abriu:\n" + (erros.join("\n") || "sem detalhe")); }
  await p.setViewport({ width: info.largura, height: info.altura, deviceScaleFactor: 1 });
  return { p, info, erros, fecha };
}
