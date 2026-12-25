"""Acha os posts que passaram do normal de cada perfil.

Uso:
    python3 -I acima_do_normal.py posts.csv [--vezes 2] [--janela 20]

O CSV precisa das colunas: perfil, data, visualizacoes. Colunas extras
(link, formato, gancho, rede) aparecem no resultado se existirem.

Normal do perfil = mediana das visualizações dos últimos N posts (padrão 20),
sem contar o próprio post. Passou do normal = mais de X vezes esse valor
(padrão 2). Sem dependências e sem chamar nenhuma API.
"""
import argparse
import csv
import statistics
import sys
from collections import defaultdict


def numero(valor):
    texto = str(valor or '').strip().lower().replace(' ', '')
    multiplicador = 1
    if texto.endswith('mil'):
        multiplicador, texto = 1000, texto[:-3]
    elif texto.endswith('k'):
        multiplicador, texto = 1000, texto[:-1]
    elif texto.endswith('mi') or texto.endswith('m'):
        multiplicador, texto = 1_000_000, texto.rstrip('mi')
    texto = texto.replace('.', '').replace(',', '.') if multiplicador == 1 else texto.replace(',', '.')
    try:
        return float(texto) * multiplicador
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser(description='Posts que passaram do normal de cada perfil')
    ap.add_argument('arquivo')
    ap.add_argument('--vezes', type=float, default=2.0)
    ap.add_argument('--janela', type=int, default=20)
    a = ap.parse_args()

    with open(a.arquivo, newline='', encoding='utf-8-sig') as f:
        linhas = list(csv.DictReader(f))
    faltando = {'perfil', 'data', 'visualizacoes'} - set(linhas[0].keys() if linhas else [])
    if faltando:
        sys.exit(f'Faltam colunas no CSV: {", ".join(sorted(faltando))}')

    por_perfil = defaultdict(list)
    ignoradas = 0
    for linha in linhas:
        v = numero(linha.get('visualizacoes'))
        if v is None:
            ignoradas += 1
            continue
        linha['_v'] = v
        por_perfil[linha['perfil'].strip()].append(linha)

    vencedores = []
    resumo = []
    for perfil, posts in por_perfil.items():
        posts.sort(key=lambda p: p['data'])
        for i, post in enumerate(posts):
            anteriores = [p['_v'] for p in posts[max(0, i - a.janela):i]]
            outros = anteriores if len(anteriores) >= 5 else [p['_v'] for p in posts if p is not post][-a.janela:]
            if len(outros) < 3:
                continue
            normal = statistics.median(outros)
            post['_normal'] = normal
            if normal > 0 and post['_v'] > a.vezes * normal:
                vencedores.append((post['_v'] / normal, perfil, post))
        todos = [p['_v'] for p in posts][-a.janela:]
        resumo.append((perfil, len(posts), statistics.median(todos) if todos else 0))

    print('NORMAL DE CADA PERFIL (mediana dos últimos posts)')
    for perfil, n, mediana in sorted(resumo):
        print(f'  {perfil}: {mediana:,.0f} visualizações em {n} posts'.replace(',', '.'))

    print(f'\nPASSARAM DE {a.vezes:g}x O NORMAL: {len(vencedores)}')
    for vezes, perfil, post in sorted(vencedores, key=lambda x: -x[0]):
        extras = ' · '.join(f'{c}: {post[c]}' for c in ('rede', 'formato', 'gancho', 'link') if post.get(c))
        print(f'  {vezes:.1f}x · {perfil} · {post["data"]} · {post["_v"]:,.0f}'.replace(',', '.') + (f' · {extras}' if extras else ''))
    if ignoradas:
        print(f'\n{ignoradas} linha(s) sem número de visualizações foram ignoradas.')
    if len(vencedores) == 0:
        print('  Nenhum ainda. Siga postando em volume e teste outros ganchos.')


if __name__ == '__main__':
    main()
