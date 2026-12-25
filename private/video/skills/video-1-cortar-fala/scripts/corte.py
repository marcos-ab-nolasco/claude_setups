#!/usr/bin/env python3
"""Corte automático: da gravação falada ao vídeo pronto.

  ouvir VIDEO [VIDEO...]        escuta, acha erros e rostos, escreve o ROTEIRO.md
        --pasta P  --idioma pt  --nomes "Nome,Marca"  --microfone som.wav
  roteiro P                     reescreve o ROTEIRO.md com as decisões de agora (--palavras 12 numera as palavras da frase)
  tirar P 7 12-14 9:3-6 D2      tira frases, palavras ou dúvidas resolvidas
  manter P D3 C5 8              mantém
  ajustar P chave=valor ...     ritmo=rapido formato=9:16 legenda.estilo=caixa zoom.12=fechado pausas.9=0.8 gancho=14
  corrigir P "errado=certo"     conserta o texto da legenda (ou 12:3=Palavra)
  folha P [--t 1,4.5]           quadros do vídeo pronto, antes de gravar
  montar P [--previa] [--limpo] grava o vídeo (--previa: rápido; --limpo: só os cortes, sem legenda e sem zoom)
  conferir P [video]            ouve o vídeo pronto e compara com o roteiro
  checar                        confere a instalação
P é a pasta do projeto, que o `ouvir` cria e mostra."""
import argparse
import copy
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import plano  # noqa: E402
from comum import CASA, FFMPEG, SR, Erro, audio_bruto, diz, ff, grava, info, le, tc  # noqa: E402


class Conta:
    def __init__(self, nome):
        self.nome, self.t, self.v = nome, time.time(), -1

    def __call__(self, f):
        p = int(f * 10) * 10
        if p != self.v:
            self.v = p
            g = time.time() - self.t
            diz(f"  {self.nome}: {p}%" + (f", faltam uns {g / f * (1 - f):.0f} s" if 0.05 < f < 0.95 and g > 5 else ""))


def abre(p):
    p = Path(p).expanduser().resolve()
    pj = le(p / "projeto.json")
    if not pj:
        raise Erro(f"{p} não é uma pasta de corte. Comece com: corte.py ouvir sua-gravacao.mp4")
    d = copy.deepcopy(plano.PADRAO)
    for k, v in (le(p / "decisoes.json", {}) or {}).items():
        d[k] = {**d[k], **v} if isinstance(d.get(k), dict) and isinstance(v, dict) else v
    for k in ("tirar", "manter"):
        d[k] = [str(x) for x in d[k]]
    return p, pj, d


def sons(p, pj):
    import som
    return [som.le_wav(p / f["som"]) for f in pj["fontes"]]


# ---------------------------------------------------------------- ouvir
def ouvir(a):
    import erros
    import fala
    import rosto
    import som
    vs = [Path(v).expanduser().resolve() for v in a.videos]
    infs = [info(v) for v in vs]
    p = Path(a.pasta).expanduser() if a.pasta else CASA / "cortes" / (re.sub(r"[^\w-]+", "-", vs[0].stem).strip("-") or "corte")
    p.mkdir(parents=True, exist_ok=True)
    p = p.resolve()
    if a.microfone and len(a.microfone) != len(vs):
        raise Erro("mande um --microfone para cada vídeo, na mesma ordem")
    total = sum(i["duracao"] for i in infs)
    diz(f"Pasta: {p}\nGravação: {len(vs)} arquivo(s), {tc(total)}")
    nomes = [x.strip() for x in (a.nomes or "").split(",") if x.strip()]
    ws, fontes, sobras, idioma = [], [], [], a.idioma
    for k, (v, i) in enumerate(zip(vs, infs)):
        diz(f"\n{v.name}: {i['video']['largura']}x{i['video']['altura']}, {i['video']['fps']:g} quadros/s" + (", HDR" if i["video"]["hdr"] else ""))
        if a.microfone:
            m = Path(a.microfone[k]).expanduser().resolve()
            mic = audio_bruto(m, None, 1)[:, 0]
            if i["audios"]:
                y, atraso, deriva = som.casa_microfone(mic, som.escolhe(v, i)[0])
                diz(f"  microfone casado: começa {abs(atraso):.2f} s {'depois' if atraso > 0 else 'antes'} da câmera" + (f", relógio corrigido em {deriva * 1000:.0f} ms" if abs(deriva) > 0.02 else ""))
            else:
                y = mic
                diz("  a câmera não gravou som: usei o microfone a partir do mesmo zero. Confira a boca na prévia.")
        else:
            y, qual = som.escolhe(v, i)
            if qual != "única":
                diz(f"  som escolhido: {qual}")
        som.grava_wav(p / f"som_{k}.wav", y)
        from scipy.signal import resample_poly
        idioma, ps, sobra, _, vol = fala.palavras(resample_poly(y, 1, 3).astype(np.float32), idioma, nomes, Conta("ouvindo"))
        for w in ps:
            w["f"] = k
        rs, img = rosto.procura(v, i["video"], i["duracao"])
        diz(f"  {len(ps)} palavras; rosto em {img.get('com_rosto', 0):.0%} da gravação" + (", mais de uma pessoa" if img.get("varios", 0) > 0.3 else ""))
        ws += ps
        sobras += [{"f": k, "ini": x, "fim": z} for x, z in sobra]
        fontes.append({"arquivo": str(v), "som": f"som_{k}.wav", "video": i["video"], "video_dur": i["duracao"], "rosto": rs, "imagem": img,
                       "ruido": float(np.percentile(vol, 8)) if len(vol) else None, "nivel": float(np.percentile(vol, 92)) if len(vol) else None})
    if not ws:
        raise Erro("não achei fala nesta gravação")
    sug = erros.sugere(ws, idioma)
    n = {"certo": 0, "duvida": 0}
    for s in sug:
        n[s["certeza"]] += 1
        s["id"] = ("C" if s["certeza"] == "certo" else "D") + str(n[s["certeza"]])
    (p / "_viradas.json").unlink(missing_ok=True)
    if (p / "projeto.json").exists():        # escutar de novo muda os números: as decisões antigas não valem mais
        if (p / "decisoes.json").exists():
            shutil.move(str(p / "decisoes.json"), str(p / "decisoes-antigas.json"))
            diz("  já havia decisões aqui: guardei em decisoes-antigas.json, porque os números das frases mudaram")
    grava(p / "projeto.json", {"versao": 1, "idioma": idioma, "nomes": nomes, "fontes": fontes, "frases": plano.refaz_frases(ws), "sugestoes": sug, "sem_palavra": sobras, "palavras": ws})
    d = copy.deepcopy(plano.PADRAO)
    marca = le(CASA / "marca.json", {}) or {}
    if marca.get("cores", {}).get("destaque"):
        d["legenda"]["cor_realce"] = marca["cores"]["destaque"]
    grava(p / "decisoes.json", d)
    escreve_roteiro(p)


# ---------------------------------------------------------------- roteiro
def texto_frase(pj, n, sai, num=False):
    a, b = pj["frases"][n - 1]
    r, dentro = [], False
    for k in range(a, b):
        w, f = pj["palavras"][k], k in sai
        if f and not dentro:
            r.append("~~")
        if not f and dentro:
            r[-1] += "~~"
        t = (f"[{k - a + 1}]" if num else "") + w["t"] + ("(?)" if w["conf"] < 0.35 else "")
        r.append(t)
        dentro = f
    if dentro:
        r[-1] += "~~"
    return " ".join(r).replace("~~ ", "~~", 1) if r and r[0] == "~~" else re.sub(r"(^| )~~ (?=\S)", r"\1~~", " ".join(r))


def qualidade(pj, a, b):
    ws = pj["palavras"][a:b]
    d = ws[-1]["fim"] - ws[0]["ini"]
    buracos = sum(1 for x, y in zip(ws, ws[1:]) if y["f"] == x["f"] and y["ini"] - x["fim"] > 0.35)
    return f"{d:.1f} s, {len(ws) / max(d, 0.1):.1f} palavras/s, {buracos} pausa(s) no meio"


def escreve_roteiro(p, mostra=True):
    p, pj, d = abre(p)
    pl = plano.compoe(pj, d)
    ws, fr = pj["palavras"], pj["frases"]
    bruto, pronto = sum(f["video_dur"] for f in pj["fontes"]), pl["n"] / pl["fps"]
    L = [f"# Roteiro do corte", "", f"Gravação {tc(bruto)} → vídeo {tc(pronto)} (ritmo {d['ritmo']}, {pl['W']}x{pl['H']}). Idioma: {pj['idioma']}.", ""]
    av = []
    for i, f in enumerate(pj["fontes"]):
        im, nome = f["imagem"], Path(f["arquivo"]).name
        if im.get("com_rosto", 0) < 0.3:
            av.append(f"{nome}: quase não há rosto. O zoom usa o centro da imagem; confira a folha, ou `ajustar zoom.modo=nenhum`.")
        if im.get("varios", 0) > 0.3:
            av.append(f"{nome}: há mais de uma pessoa. O enquadramento segue a maior; em formato vertical, confira a folha.")
        if im.get("parece_log"):
            av.append(f"{nome}: imagem lavada, parece gravada em LOG. Peça a LUT da câmera (`cor.lut=arquivo.cube`) ou use `cor.contraste=1.25 cor.saturacao=1.3`.")
        if im.get("escuro"):
            av.append(f"{nome}: imagem escura. `cor.exposicao=0.5` clareia um pouco.")
        if f["ruido"] is not None and f["nivel"] - f["ruido"] < 16:
            av.append(f"{nome}: muito barulho de fundo ({f['nivel'] - f['ruido']:.0f} dB entre voz e ruído). Os cortes ficam menos precisos: ouça a prévia.")
    if np.mean([w["conf"] for w in ws]) < 0.6:
        av.append(f"A escuta teve pouca certeza (idioma entendido: {pj['idioma']}). Se o idioma estiver errado, rode `ouvir` de novo com `--idioma`; se estiver certo, há barulho ou outra voz por cima.")
    if av:
        L += ["## Atenção", *[f"- {x}" for x in av], ""]
    if pl["abertas"]:
        L += ["## Decida antes de montar", "Nada daqui foi cortado. `tirar P D1` corta o trecho; `manter P D1` deixa.", ""]
        for s in pl["abertas"]:
            t = lambda a, b: " ".join(w["t"] for w in ws[a:b])
            L.append(f"- **{s['id']}** frase {pl['da'][s['a']]}, {tc(ws[s['a']]['ini'])}, {s['tipo']}: “{t(s['a'], s['b'])}” ({s['motivo']}; {qualidade(pj, s['a'], s['b'])})")
            if s.get("volta") is not None:
                b = min(len(ws), s["volta"] + max(6, int((s["b"] - s["a"]) * 1.2)))
                L.append(f"  - depois vem, na frase {pl['da'][s['volta']]}: “{t(s['volta'], b)}…” ({qualidade(pj, s['volta'], b)})")
        L.append("")
    L += ["## Frases", "~~Riscado~~ fica de fora. `(?)` = a escuta não teve certeza da palavra.", ""]
    porque = {}
    for s in pj["sugestoes"]:
        porque.setdefault(pl["da"][s["a"]], []).append(s)
    f0 = None
    for n, (a, b) in enumerate(fr, 1):
        if ws[a]["f"] != f0:
            f0 = ws[a]["f"]
            if len(pj["fontes"]) > 1:
                L.append(f"\n**{Path(pj['fontes'][f0]['arquivo']).name}**\n")
        c = [f"{s['id']} {s['tipo']}" for s in porque.get(n, []) if s["certeza"] == "certo" and set(range(s["a"], s["b"])) & pl["fora"]]
        L.append(f"{n}. `{tc(ws[a]['ini'])}` {texto_frase(pj, n, pl['fora'])}" + (f"  ← {', '.join(c)}" if c else ""))
    so = [x for x in pj["sem_palavra"] if x["fim"] - x["ini"] > 0.5]
    if so:
        L += ["", "## Sons sem palavra (já saem quando caem numa pausa cortada)", ", ".join(f"{tc(x['ini'])} ({x['fim'] - x['ini']:.1f} s)" for x in so)]
    L += ["", "## O vídeo, como vai ser dito", "", *paragrafos(pl)]
    (p / "ROTEIRO.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    if mostra:
        diz(f"\nRoteiro: {p / 'ROTEIRO.md'}\n{tc(bruto)} → {tc(pronto)}; {len([s for s in pj['sugestoes'] if s['certeza'] == 'certo'])} erro(s) certos, {len(pl['abertas'])} dúvida(s) para decidir")
    return pl


def paragrafos(pl):
    r, at = [], None
    for x in pl["ps"]:
        if x["frase"] != at:
            r.append([])
            at = x["frase"]
        r[-1].append(x["t"])
    return [" ".join(x) for x in r]


# ---------------------------------------------------------------- decisões
def decide(p, campo, itens):
    p, pj, d = abre(p)
    outro = "manter" if campo == "tirar" else "tirar"
    for t in itens:
        t = t.upper() if t[:1] in "dcDC" else t
        plano.alvo(pj, t)
        d[outro] = [x for x in d[outro] if x != t]
        if t not in d[campo]:
            d[campo].append(t)
        # tirar e manter sobre o mesmo pedaço: vale o último
        for x in [x for x in d[outro] if plano.alvo(pj, x) <= plano.alvo(pj, t)]:
            d[outro].remove(x)
    grava(p / "decisoes.json", d)
    escreve_roteiro(p)


def valor(v):
    if v.lower() in ("true", "sim"):
        return True
    if v.lower() in ("false", "nao", "não"):
        return False
    try:
        return int(v) if re.fullmatch(r"-?\d+", v) else float(v)
    except ValueError:
        return v


def ajustar(p, itens):
    import legenda
    p, pj, d = abre(p)
    for t in itens:
        if "=" not in t:
            raise Erro(f"“{t}”: escreva chave=valor, como ritmo=rapido")
        k, v = t.split("=", 1)
        k = {"zoom": "zoom.modo", "legenda": "legenda.estilo", "musica": "som.musica", "lut": "cor.lut"}.get(k.strip(), k.strip()).split(".", 1)
        if k[0] not in {*plano.PADRAO, "fps"}:
            raise Erro(f"não conheço “{k[0]}”. Existem: {', '.join(x for x in plano.PADRAO if x not in ('tirar', 'manter', 'corrigir'))}, fps")
        v = v.strip()
        if (len(k) == 2) != isinstance(plano.PADRAO.get(k[0]), dict):
            raise Erro(f"“{t}”: " + (f"falta dizer qual, como {k[0]}.estilo=..." if len(k) == 1 else f"{k[0]} não tem partes"))
        if len(k) == 2:
            if v == "":
                d[k[0]].pop(k[1], None)
            elif k[1] == "destacar":
                d[k[0]][k[1]] = [x.strip() for x in v.split(",") if x.strip()]
            elif k[1] in ("cor", "cor_realce", "fonte", "lut", "musica", "estilo", "modo"):
                if k[1] in ("lut", "musica"):
                    v = str(Path(v).expanduser().resolve())
                    if not Path(v).is_file():
                        raise Erro(f"não achei {v}")
                if k[1] == "fonte" and v.lower() not in legenda.FONTES:
                    v = str(Path(v).expanduser().resolve())
                d[k[0]][k[1]] = v
            else:
                d[k[0]][k[1]] = valor(v)
        else:
            d[k[0]] = v if k[0] != "fps" else float(v)
    plano.compoe(pj, d)                         # recusa antes de gravar se algo estiver errado
    o = legenda.opcoes(d, {})
    if o:
        legenda.fonte(o["fonte"], o["peso"], 40), legenda.rgb(o["cor"]), legenda.rgb(o["cor_realce"])
    grava(p / "decisoes.json", d)
    escreve_roteiro(p)


def corrigir(p, itens):
    p, pj, d = abre(p)
    for t in itens:
        if "=" not in t:
            raise Erro(f"“{t}”: escreva errado=certo")
        a, b = t.split("=", 1)
        if re.fullmatch(r"\d+:\d+", a.strip()):
            plano.alvo(pj, a)
        d["corrigir"][a.strip()] = b.strip()
    grava(p / "decisoes.json", d)
    escreve_roteiro(p)


# ---------------------------------------------------------------- imagem
def prepara(p, previa=1.0, limpo=False):
    import legenda
    import rosto
    p, pj, d = abre(p)
    for f in pj["fontes"]:
        if not Path(f["arquivo"]).is_file():
            raise Erro(f"a gravação saiu do lugar: {f['arquivo']}. Devolva para lá, ou rode `ouvir` de novo.")
    if limpo:
        d["zoom"] = {"modo": "nenhum"}
    guarda = le(p / "_viradas.json", {}) or {}
    tinha = len(guarda)
    olhar = d["zoom"].get("olhar", True)
    pl = plano.compoe(pj, d, previa, (lambda cru: rosto.apara(cru, pj, guarda)) if olhar else None)
    if len(guarda) != tinha:
        grava(p / "_viradas.json", guarda)
    if pl["aparados"]:
        diz(f"{pl['aparados']} corte(s) encurtados porque a cabeça já estava virando")
    rosto.enquadra(pl["segs"], pj["fontes"], pl["W"], pl["H"])
    o = legenda.opcoes(d, le(CASA / "marca.json", {}) or {})
    bl = legenda.divide(pl["ps"], o or {**legenda.ESTILOS["limpa"]})
    pintor = None
    if o and not limpo:
        pintor = legenda.Pintor(o, pl["W"], pl["H"], legenda.altura_boa(o, pl["W"], pl["H"], rosto.rosto_na_saida(pl["segs"], pj["fontes"])), o.get("destacar") or ())
    return p, pj, d, pl, bl, pintor


def folha(p, tempos=None):
    import filme
    from PIL import Image, ImageDraw
    import legenda
    p, pj, d, pl, bl, pintor = prepara(p)
    if tempos:
        qs = [("", min(pl["n"] - 1, max(0, round(t * pl["fps"])))) for t in tempos]
    else:               # o primeiro, o último, e os dois lados das emendas que mais importam
        cortes = [s for s in pl["segs"][1:]]
        if len(cortes) > 9:
            cortes = [cortes[round(k * (len(cortes) - 1) / 8)] for k in range(9)]
        qs = [("início", 0)] + [x for s in cortes for x in (("antes", s["q0"] - 1), ("depois", min(pl["n"] - 1, s["q0"] + max(3, min(s["n"] // 2, round(pl["fps"] * 0.6))))))] + [("fim", pl["n"] - 1)]
    k = (300 if pl["H"] > pl["W"] else 460) / pl["W"]
    w, h = round(pl["W"] * k), round(pl["H"] * k)
    col = min(len(qs), 5 if pl["H"] > pl["W"] else 4)
    im = Image.new("RGB", (col * (w + 8) + 8, -(-len(qs) // col) * (h + 34) + 8), (18, 18, 20))
    dr, fo = ImageDraw.Draw(im), legenda.fonte("Inter", 600, 17)
    for i, (nome, n) in enumerate(qs):
        x, y = 8 + i % col * (w + 8), 8 + i // col * (h + 34)
        im.paste(Image.fromarray(filme.um_quadro(pl, pj["fontes"], pintor, bl, n, p, d["cor"])).resize((w, h), Image.LANCZOS), (x, y))
        dr.text((x + 2, y + h + 4), f"{tc(n / pl['fps'])} {nome}", font=fo, fill=(235, 235, 235))
    im.save(p / "folha.jpg", quality=88)
    diz(f"{p / 'folha.jpg'}\n{len(qs)} quadros; vídeo de {tc(pl['n'] / pl['fps'])} com {len(pl['segs'])} planos" + (f"; legenda em {pintor.y:.0%} da altura" if pintor else ""))


def montar(p, previa=False, limpo=False, mesmo=False, saida=None):
    import filme
    import legenda
    import som
    p, pj, d, pl, bl, pintor = prepara(p, 0.5 if previa else 1.0, limpo)
    if pl["abertas"] and not previa and not mesmo:
        raise Erro(f"faltam {len(pl['abertas'])} decisão(ões): {', '.join(s['id'] for s in pl['abertas'])}. Leia o ROTEIRO.md e use `tirar` ou `manter` em cada uma.")
    nome = "previa" if previa else "limpo" if limpo else "final"
    fim = Path(saida).expanduser().resolve() if saida else p / f"{nome}.mp4"
    if any(fim == Path(f["arquivo"]) for f in pj["fontes"]):
        raise Erro("esse é o nome da gravação original: escolha outro")
    dur = pl["n"] / pl["fps"]
    o = d["som"]
    diz(f"Som: {len(pl['segs'])} planos, {tc(dur)}")
    x = som.emenda(pl["segs"], sons(p, pj), pj["palavras"], pl["fps"], pl["n"])
    som.grava_wav(p / "_cru.wav", x)
    ru = max((f["ruido"] for f in pj["fontes"] if f["ruido"] is not None), default=None)
    m = som.trata(p / "_cru.wav", p / "_som.wav", o, ru, None if limpo else o.get("musica"), dur)
    t = time.time()
    filme.renderiza(pl, pj["fontes"], pintor, bl, p / "_imagem.mp4", p, d["cor"], previa, Conta("imagem"))
    tmp = fim.with_name("_" + fim.stem + ".tmp.mp4")
    ff("-i", p / "_imagem.mp4", "-i", p / "_som.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{dur:.4f}", "-movflags", "+faststart", tmp)
    tmp.replace(fim)
    fim.with_suffix(".srt").write_text(legenda.srt(bl), encoding="utf-8")
    for f in ("_cru.wav", "_som.wav", "_imagem.mp4"):
        (p / f).unlink(missing_ok=True)
    grava(p / f"_{nome}.json", {"arquivo": str(fim), "palavras": [pj["palavras"][w["k"]]["t"] for w in pl["ps"]] if not d["corrigir"] else
                                [pj["palavras"][k]["t"] for s in pl["segs"] for k in s["ps"]],
                                "tempos": [round(pj["palavras"][k]["ini"] - s["ini"] + s["q0"] / pl["fps"], 2) for s in pl["segs"] for k in s["ps"]],
                                "cortes": [round(s["q0"] / pl["fps"], 3) for s in pl["segs"][1:]], "n": pl["n"], "fps": pl["fps"], "lufs": float(o.get("lufs", -14)), "ritmo": d["ritmo"],
                                "pausas": d["pausas"], "idioma": pj["idioma"], "nomes": pj["nomes"], "corrigir": d["corrigir"]})
    diz(f"\n{fim}\n{tc(dur)}, {pl['W']}x{pl['H']}, {fim.stat().st_size / 1e6:.1f} MB, volume {m['lufs']:.1f} LUFS, pico {m['pico']:.1f} dB; imagem em {time.time() - t:.0f} s"
        f"\nLegenda separada: {fim.with_suffix('.srt').name}" + ("\nFalta conferir: corte.py conferir" if not previa else ""))


# ---------------------------------------------------------------- conferir
def conferir(p, video=None):
    """Ouve o vídeo pronto como se nunca o tivesse visto e compara com o que deveria ter sido dito."""
    from difflib import SequenceMatcher
    from scipy.signal import resample_poly
    import erros
    import fala
    import som
    p, pj, d = abre(p)
    nome = Path(video).stem if video else "final"
    r = le(p / f"_{nome}.json") or le(p / "_final.json")
    if not r:
        raise Erro("ainda não há vídeo final: rode montar")
    v = Path(video).expanduser().resolve() if video else Path(r["arquivo"])
    i = info(v)
    y = audio_bruto(v, None, 1)[:, 0]
    ok, ruim = [], []
    poe = lambda c, bom, mal: (ok if c else ruim).append(bom if c else mal)
    esp = r["n"] / r["fps"]
    poe(abs(i["duracao"] - esp) < 0.12 and abs(len(y) / SR - esp) < 0.12, f"imagem e som com a mesma duração ({tc(esp)})", f"durações diferentes: vídeo {i['duracao']:.2f} s, som {len(y) / SR:.2f} s, esperado {esp:.2f} s")
    m = som.mede(v)
    poe(abs(m["input_i"] - r["lufs"]) < 1 and m["input_tp"] < -0.5, f"volume {m['input_i']:.1f} LUFS, pico {m['input_tp']:.1f} dB", f"volume {m['input_i']:.1f} LUFS e pico {m['input_tp']:.1f} dB (alvo {r['lufs']:g} e abaixo de -0,5)")
    t = ff("-i", v, "-an", "-vf", "blackdetect=d=0.08:pix_th=0.06", "-f", "null", "-")
    pretos = re.findall(r"black_start:([\d.]+)", t)
    poe(not pretos, "nenhum quadro preto", f"tela preta em {', '.join(pretos[:5])} s")
    _, ws, _, _, vol = fala.palavras(resample_poly(y, 1, 3).astype(np.float32), r["idioma"], r["nomes"], Conta("ouvindo o resultado"))
    A, B = [erros.simples(x) for x in r["palavras"]], [erros.simples(w["t"]) for w in ws]
    falta, perto = [], lambda t: min((abs(t - c) for c in r["cortes"]), default=99) < 0.45
    iguais = 0
    for op, a, b, x, z in SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op == "equal":
            iguais += b - a
        elif "".join(A[a:b]) != "".join(B[x:z]) and not (b - a == z - x and all(erros.igual(q, w) for q, w in zip(A[a:b], B[x:z]))):
            if b > a:
                falta.append((r["tempos"][a], " ".join(r["palavras"][a:b]), " ".join(w["t"] for w in ws[x:z])))
        else:
            iguais += b - a
    troca = {erros.simples(a): erros.simples(b) for a, b in r.get("corrigir", {}).items()}     # a escuta errou igual nas duas vezes
    falta = [f for f in falta if erros.simples(f[2]) not in (troca.get(erros.simples(f[1])), *[a for a, b in troca.items() if b == erros.simples(f[1])])]
    no_corte = [f for f in falta if perto(f[0])]
    poe(not no_corte, f"{iguais / max(1, len(A)):.0%} das palavras ouvidas de novo, nenhuma diferença perto de emenda",
        "palavra diferente perto de uma emenda (pode ter sido comida; ouça): " + "; ".join(f"{tc(a)} era “{b}”, ouvi “{c or 'nada'}”" for a, b, c in no_corte[:12]))
    for w in ws:
        w["f"] = 0
    rep = [s for s in erros.sugere(ws, r["idioma"]) if s["tipo"] in ("gaguejo", "recomeço", "tomada repetida", "muleta")]
    rep_auto = [s for s in rep if s["certeza"] == "certo"]
    poe(not rep_auto, "nenhuma repetição nem muleta sobrando", "ainda se ouve: " + "; ".join(f"{tc(ws[s['a']]['ini'])} “{' '.join(w['t'] for w in ws[s['a']:s['b']])}”" for s in rep_auto[:10]))
    lim = plano.RITMOS[r["ritmo"]][0] + 0.25
    mudo = [(a["fim"], b["ini"] - a["fim"]) for a, b in zip(ws, ws[1:]) if b["ini"] - a["fim"] > max(lim, 0.35, *[float(x) + 0.2 for x in r["pausas"].values()])]
    poe(not mudo, f"nenhuma pausa acima de {lim:.2f} s", "pausa comprida: " + ", ".join(f"{tc(a)} ({b:.1f} s)" for a, b in mudo[:8]))
    if ws:
        poe(ws[0]["ini"] < 0.45, f"a fala começa em {ws[0]['ini']:.2f} s", f"a fala só começa em {ws[0]['ini']:.2f} s: o começo está vazio")
    outras = [f for f in falta if f not in no_corte]
    diz("\n" + "\n".join([f"ok      {x}" for x in ok] + [f"CONFIRA {x}" for x in ruim]))
    if outras:
        diz("nota    a escuta variou fora das emendas (costuma ser só a transcrição): " + "; ".join(f"{tc(a)} “{b}”/“{c}”" for a, b, c in outras[:8]))
    return 1 if ruim else 0


def checar():
    import cv2
    import fala
    from PIL import Image  # noqa: F401
    import rosto
    import legenda
    import tempfile
    t = subprocess.run([FFMPEG, "-hide_banner", "-filters"], capture_output=True, text=True, errors="replace").stdout
    falta = [x for x in ("lut3d", "afftdn", "loudnorm", "alimiter", "sidechaincompress", "acompressor", "blackdetect", "showinfo", "fps") if not re.search(rf"\b{x}\b", t)]
    if falta:
        raise Erro("o ffmpeg desta instalação não tem: " + ", ".join(falta))
    rosto._det(320, 320).detect(np.zeros((320, 320, 3), np.uint8))
    fala.voz(np.zeros(16000, np.float32))
    for f in legenda.FONTES:
        legenda.fonte(f, 700, 40).getlength("ação")
    with tempfile.TemporaryDirectory(prefix="corte ção ") as d:
        ff("-f", "lavfi", "-i", "color=c=gray:s=64x64:r=30:d=0.2", "-c:v", "libx264", Path(d) / "prova ã.mp4")
        info(Path(d) / "prova ã.mp4")
    diz(f"ok: ffmpeg, OpenCV {cv2.__version__}, voz, rosto, fontes; transcrição por {'placa Apple' if fala.motor() == 'mlx' else 'processador ou placa NVIDIA'}")


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "ajuda"):
        diz(__doc__)
        return 0
    ap = argparse.ArgumentParser(prog="corte.py")
    sp = ap.add_subparsers(dest="cmd", required=True)
    o = sp.add_parser("ouvir"); o.add_argument("videos", nargs="+"); o.add_argument("--pasta"); o.add_argument("--idioma"); o.add_argument("--nomes"); o.add_argument("--microfone", nargs="+")
    r = sp.add_parser("roteiro"); r.add_argument("pasta"); r.add_argument("--palavras", type=int, nargs="+")
    for c in ("tirar", "manter", "ajustar", "corrigir"):
        x = sp.add_parser(c); x.add_argument("pasta"); x.add_argument("itens", nargs="+")
    f = sp.add_parser("folha"); f.add_argument("pasta"); f.add_argument("--t", nargs="+")
    m = sp.add_parser("montar"); m.add_argument("pasta"); m.add_argument("--previa", action="store_true"); m.add_argument("--limpo", action="store_true"); m.add_argument("--mesmo-assim", action="store_true"); m.add_argument("--saida")
    c = sp.add_parser("conferir"); c.add_argument("pasta"); c.add_argument("video", nargs="?")
    sp.add_parser("checar")
    a = ap.parse_args()
    if a.cmd == "ouvir":
        ouvir(a)
    elif a.cmd == "roteiro":
        if a.palavras:
            p, pj, d = abre(a.pasta)
            pl = plano.compoe(pj, d)
            for n in a.palavras:
                plano.alvo(pj, str(n))
                diz(f"{n}. {texto_frase(pj, n, pl['fora'], True)}")
        else:
            escreve_roteiro(a.pasta)
    elif a.cmd in ("tirar", "manter"):
        decide(a.pasta, a.cmd, [y for x in a.itens for y in re.split(r"[,\s]+", x) if y])
    elif a.cmd == "ajustar":
        ajustar(a.pasta, a.itens)
    elif a.cmd == "corrigir":
        corrigir(a.pasta, a.itens)
    elif a.cmd == "folha":
        folha(a.pasta, [float(y) for x in a.t for y in re.split(r"[,\s]+", x) if y] if a.t else None)
    elif a.cmd == "montar":
        montar(a.pasta, a.previa, a.limpo, a.mesmo_assim, a.saida)
    elif a.cmd == "conferir":
        return conferir(a.pasta, a.video)
    else:
        checar()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Erro as e:
        sys.exit(f"\nParou: {e}")
    except KeyboardInterrupt:
        sys.exit("\nInterrompido.")
# rev 3e9d11d342
