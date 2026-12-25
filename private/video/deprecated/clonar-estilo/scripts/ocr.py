"""Leitor de texto na tela (OCR) — funciona no Mac e no Windows.

Mac: usa o leitor nativo da Apple (bin/ocr, compilado pelo instalador) — o mais preciso.
Windows/Linux (ou se o nativo faltar): usa o RapidOCR (pip, roda offline).
Forçar um: variável de ambiente CLONAR_OCR=apple | rapid

Saída igual nos dois: lista por quadro de {"arquivo", "itens": [{"texto", "conf", "caixa": [x, y, w, h], "palavras": [...]}]}
com caixas normalizadas (0–1), origem no canto superior esquerdo.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

from comum import SKILL

APPLE_BIN = SKILL / "bin" / "ocr"


def motor():
    pedido = os.environ.get("CLONAR_OCR", "").lower()
    if pedido != "rapid" and sys.platform == "darwin" and APPLE_BIN.exists():
        return "apple"
    try:
        import rapidocr_onnxruntime  # noqa: F401
        return "rapid"
    except ImportError:
        return "apple" if APPLE_BIN.exists() else None


def ler_pasta(pasta):
    """OCR de todos os .jpg/.png da pasta (ordem alfabética). Retorna lista de dicts por quadro."""
    m = motor()
    if m is None:
        return None
    if m == "apple":
        out = subprocess.run([str(APPLE_BIN), str(pasta)], capture_output=True, text=True, encoding="utf-8").stdout
        res = []
        for linha in out.splitlines():
            try:
                res.append(json.loads(linha))
            except Exception:
                pass
        return res
    return _rapid(pasta)


_ENGINE = None


def _rapid(pasta):
    global _ENGINE
    from rapidocr_onnxruntime import RapidOCR
    from PIL import Image
    if _ENGINE is None:
        _ENGINE = RapidOCR()
    res = []
    for arq in sorted(Path(pasta).iterdir()):
        if arq.suffix.lower() not in (".jpg", ".png"):
            continue
        W, H = Image.open(arq).size
        r, _ = _ENGINE(str(arq))
        itens = []
        for caixa, texto, conf in r or []:
            xs = [p[0] for p in caixa]
            ys = [p[1] for p in caixa]
            x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
            cx = [x0 / W, y0 / H, (x1 - x0) / W, (y1 - y0) / H]
            # caixa de cada palavra: divide a linha proporcional ao número de letras
            palavras, pos = [], 0
            total = max(1, len(texto))
            for p in texto.split():
                i = texto.find(p, pos)
                a, b = i / total, (i + len(p)) / total
                palavras.append({"texto": p, "caixa": [cx[0] + cx[2] * a, cx[1], cx[2] * (b - a), cx[3]]})
                pos = i + len(p)
            itens.append({"texto": texto, "conf": float(conf), "caixa": cx, "palavras": palavras})
        res.append({"arquivo": arq.name, "itens": itens})
    return res
