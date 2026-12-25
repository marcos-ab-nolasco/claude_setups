// OCR com o Vision do macOS (sem instalar nada).
// Uso: ocr <pasta com .jpg> > saida.jsonl
// Cada linha: {"arquivo": "...", "itens": [{"texto", "conf", "caixa": [x, y, w, h], "palavras": [{"texto", "caixa"}]}]}
// Caixas normalizadas (0–1) com origem no canto SUPERIOR esquerdo.
import Foundation
import Vision
import AppKit

func caixaTopo(_ r: CGRect) -> [Double] {
    return [Double(r.minX), Double(1.0 - r.maxY), Double(r.width), Double(r.height)]
}

let args = CommandLine.arguments
guard args.count >= 2 else {
    FileHandle.standardError.write("uso: ocr <pasta>\n".data(using: .utf8)!)
    exit(1)
}
let pasta = URL(fileURLWithPath: args[1])
let arquivos = (try? FileManager.default.contentsOfDirectory(atPath: pasta.path))?
    .filter { $0.hasSuffix(".jpg") || $0.hasSuffix(".png") }
    .sorted() ?? []

for nome in arquivos {
    let url = pasta.appendingPathComponent(nome)
    guard let img = NSImage(contentsOf: url),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    req.recognitionLanguages = ["pt-BR", "en-US", "es-ES"]
    req.minimumTextHeight = 0.012
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    try? handler.perform([req])
    var itens: [[String: Any]] = []
    for obs in req.results ?? [] {
        guard let cand = obs.topCandidates(1).first else { continue }
        let texto = cand.string
        var palavras: [[String: Any]] = []
        texto.enumerateSubstrings(in: texto.startIndex..<texto.endIndex, options: .byWords) { sub, rng, _, _ in
            guard let sub = sub else { return }
            if let b = try? cand.boundingBox(for: rng) {
                palavras.append(["texto": sub, "caixa": caixaTopo(b.boundingBox)])
            }
        }
        itens.append([
            "texto": texto,
            "conf": Double(cand.confidence),
            "caixa": caixaTopo(obs.boundingBox),
            "palavras": palavras,
        ])
    }
    let linha: [String: Any] = ["arquivo": nome, "itens": itens]
    if let d = try? JSONSerialization.data(withJSONObject: linha),
       let s = String(data: d, encoding: .utf8) {
        print(s)
    }
}
