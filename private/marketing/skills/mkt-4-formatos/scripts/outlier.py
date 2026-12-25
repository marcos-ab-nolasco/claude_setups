"""Outlier = views / mediana dos posts anteriores da mesma conta. Só lê o CSV e imprime.

python3 -I outlier.py posts.csv [--janela 20] [--minimo 2] [--anteriores 5]

Colunas: conta, data (AAAA-MM-DD), views (só dígitos). Outras colunas (rede, link, formato) aparecem na saída.
Com a coluna rede, a mesma conta em redes diferentes é medida separada.
"""
import argparse
import csv
import statistics
import sys
from collections import defaultdict
from datetime import date

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("arquivo")
ap.add_argument("--janela", type=int, default=20)
ap.add_argument("--minimo", type=float, default=2)
ap.add_argument("--anteriores", type=int, default=5, help="posts anteriores exigidos para medir")
a = ap.parse_args()

contas = defaultdict(list)
with open(a.arquivo, newline="", encoding="utf-8-sig") as f:
    leitor = csv.DictReader(f)
    falta = {"conta", "data", "views"} - set(leitor.fieldnames or [])
    if falta:
        sys.exit("faltam colunas: " + ", ".join(sorted(falta)))
    for n, linha in enumerate(leitor, 2):
        try:
            if not linha["views"].strip().isdigit():
                raise ValueError("views deve ter só dígitos")
            linha["_v"], linha["_d"] = int(linha["views"]), date.fromisoformat(linha["data"].strip())
        except (ValueError, AttributeError) as erro:
            sys.exit(f"linha {n}: {erro}")
        contas[(linha.get("rede") or "", linha["conta"].strip())].append(linha)

achados, curtas = [], []
for (rede, conta), posts in sorted(contas.items()):
    posts.sort(key=lambda p: p["_d"])
    print(f"{rede} {conta}: {len(posts)} posts, mediana {statistics.median(p['_v'] for p in posts):.0f}".strip())
    if len(posts) <= a.anteriores:
        curtas.append(conta)
    for i, p in enumerate(posts):
        base = [x["_v"] for x in posts[max(0, i - a.janela):i]]
        if len(base) >= a.anteriores and (mediana := statistics.median(base)) > 0 and p["_v"] / mediana >= a.minimo:
            achados.append((p["_v"] / mediana, mediana, len(base), p))

print(f"\nOutliers a partir de {a.minimo:g}x:")
for razao, mediana, n, p in sorted(achados, key=lambda x: -x[0]):
    extra = " | ".join(f"{k}={v}" for k, v in p.items() if k and not k.startswith("_") and k not in ("conta", "data", "views") and v)
    print(f"{razao:6.1f}x  {p['conta']}  {p['data']}  {p['_v']} views (mediana {mediana:.0f}, base {n})  {extra}")
if not achados:
    print("nenhum")
if curtas:
    print("\nSem histórico para medir: " + ", ".join(curtas))
