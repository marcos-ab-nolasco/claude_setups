// Abre o filme no seu navegador, em tempo real: node ferramentas/ver.mjs --filme exemplo [--pagina caminho.html] [--formato 16x9] [--porta 4321]
// Espaço = pausa · setas = um quadro · no endereço, #t=4.2 abre parado em 4,2 s
import { serve, argumentos, RAIZ } from "./comum.mjs"; import { spawn } from "node:child_process"; import path from "node:path";
const a = argumentos(), s = await serve(+(a.porta || 4321)), u = `http://127.0.0.1:${s.address().port}/${a.pagina ? path.relative(RAIZ, path.resolve(RAIZ, a.pagina)).split(path.sep).join("/") + "?" : "index.html?filme=" + (a.filme || "exemplo")}${a.formato ? "&formato=" + a.formato : ""}`; console.log(u, "\n(Ctrl+C para fechar)");
if (!a.semabrir) spawn(...(process.platform === "darwin" ? ["open", [u]] : process.platform === "win32" ? ["cmd", ["/c", "start", "", u]] : ["xdg-open", [u]]), { stdio: "ignore", detached: true }).on("error", () => {});
