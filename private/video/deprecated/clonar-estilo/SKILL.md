---
name: clonar-estilo
description: "Clona o estilo de edição de qualquer vídeo de referência e aplica no vídeo do usuário: mede a referência (ritmo de corte, jump cuts e zoom, movimento de câmera, legenda — fonte, cor, contorno, posição, quantas palavras, animação —, títulos, cor/LUT, vinheta, grão, música, BPM, cortes na batida, efeitos sonoros, loudness, estrutura do gancho e do final), escreve a ficha do estilo e monta o bruto do usuário igual, conferindo o resultado contra a referência com números. Use sempre que o usuário mandar um vídeo/link de referência e quiser 'editar igual', 'nesse estilo', 'copiar a edição', 'clonar o estilo', 'deixar parecido com esse', 'legenda igual a desse vídeo', 'mesma cor desse', ou quiser só entender/analisar como um vídeo foi editado — mesmo sem dizer 'clonar'."
---

# Clonar estilo

Você recebe **uma referência** (vídeo ou link) e **o material do usuário** e entrega o vídeo dele editado igual — com números provando que ficou igual. Três etapas: **medir → decidir → montar e conferir**.

Clona-se **a edição** (ritmo, legenda, cor, som, transições), nunca a obra: marca d'água, @, logo e texto/roteiro da referência não entram.

Todos os comandos usam o Python da skill e são iguais no Mac, no Windows e no Linux:
- `PY` = `<pasta desta skill>/.venv/bin/python` (Mac/Linux) ou `<pasta desta skill>/.venv/Scripts/python.exe` (Windows)
- `S` = `<pasta desta skill>/scripts`
Se `.venv` não existir, a skill ainda não foi instalada: siga `INSTALAR.md` (5–15 min na primeira vez; avise o usuário) e continue.
No Windows, use caminhos entre aspas e barras normais (`"D:/videos/referencia.mp4"`); arquivos com espaço no nome funcionam.

Fale com o usuário em linguagem simples (ele pode nunca ter editado nem programado): mostre imagens e vídeos, não JSON nem código. Antes do render final, mostre a folha de quadros ou a prévia.

## 0. Material
- Referência por link: `$PY -m yt_dlp -f "bv*+ba/b" -o "ref.%(ext)s" LINK` (Instagram/TikTok/YouTube). Guarde numa pasta do projeto, ex.: `referencias/<nome>/`. Se o link pedir login (Instagram privado), peça pro usuário baixar o vídeo e mandar o arquivo.
- Pasta de trabalho: se o usuário não tiver uma, crie `~/Movies/clonar-estilo/<nome-do-video>/` (Windows: `~/Videos/clonar-estilo/<nome>/`) e deixe ali referência, brutos, plano e saídas.
- Bruto do usuário: vídeo(s) de fala, b-roll, música. Se faltar algo que o formato da referência exige, pergunte antes de montar.
- Várias referências do mesmo criador: analise 2–3 e use o que se repete (um vídeo só pode ter exceções).

## 1. Medir a referência
```bash
$PY $S/analisar.py ref.mp4 --saida ref_analise
```
~30–90 s por minuto de vídeo no Mac com chip Apple; no Windows sem placa NVIDIA, ~7 min por minuto de vídeo (avise o usuário e rode em segundo plano). A montagem no Windows leva ~10× a duração do vídeo: use `--quadros` e `--previa` antes do final. Gera `RESUMO.md` (comece por ele), `analise.json`, e 4 imagens que você **precisa olhar**:
`folha_planos.jpg` (cada plano), `gancho.jpg` (0–3 s a 5 quadros/s), `textos.jpg` (recortes de legenda/título) e `linha_tempo.png` (cortes × batidas × fala × textos × efeitos).

Os números são medidos, mas têm limites — confira com os olhos:
- Motion em fundo liso pode virar "parado" (o fluxo óptico não acha textura). Movimentos de motion você descreve olhando.
- "Títulos" incluem qualquer texto lido na tela (prints, rótulos). A **legenda** é só o texto que repete a fala.
- Tipos de efeito sonoro são aproximados. Fonte é identificada por você, comparando `textos.jpg` com `fontes/amostras.jpg`.

### 1b. Estudar quadro a quadro (obrigatório)
```bash
$PY $S/estudar.py ref.mp4 --saida ref_analise              # cada corte e cada texto que entra, 30 quadros/s
$PY $S/estudar.py ref.mp4 --de 1.2 --ate 1.9 --saida ref_analise   # um trecho que você quer ver de perto
```
A média engana: o que faz parecer igual mora nos quadros. Abra **todas** as folhas `ref_analise/quadros/momento_*.jpg` e o `ESTUDO.md`, e anote por momento: o que entra, de onde, em quantos quadros, com que curva. Procure sempre:
- **Animação em degraus** (baixo fps): o ESTUDO.md mede ("~15 fps") → `"fps": 15` na camada.
- **Como cada elemento entra**: sobe de baixo? abre de uma linha (`abre_v`)? desenha (seta)? palavra por palavra (`anim: palavra` + `tempos`)? clarão antes (`flashes`)? papel vazio por alguns quadros?
- **Curva do zoom**: começa apertado e abre rápido (`zoom: [[0, 1.26], [0.6, 1.08], [2.1, 1.03]]`, `curva: sai`) é diferente de zoom linear.
- **Detalhes de acabamento**: franja RGB nas bordas (`aberracao`), moldura tracejada (`tracejado`), cursor clicando (`assets/cursor_mao.png` + `cliques`), seta contornando um objeto (`tipo: seta`).
- **Onde as coisas ficam em relação ao corpo** (seta em volta do objeto na mão, legenda abaixo do queixo), não a coordenada crua.

Depois de montar, compare **quadro a quadro** os mesmos momentos (ref | seu) num vídeo lado a lado — é o teste que o usuário faz com os olhos.

## 2. Decidir: escrever a ficha do estilo
Leia `references/traduzir.md` e escreva `ESTILO.md` na pasta da referência:
1. **Formato** em uma frase (fala com cortes / fala + motion / narração sobre b-roll / montagem na batida / motion puro).
2. **Regras numeradas** com o número medido e a decisão: "corta a cada ~1,1 s no gancho e ~3 s depois", "legenda 1 palavra, Montserrat 800, branca com sombra, y=0,66, pop", "cor: contraste alto, preto em 0, levemente quente → casar força 0,7", "música 16 dB abaixo da voz, sem ducking", "whoosh em ~30% dos cortes".
3. **O que não copiar** (marca d'água, CTA da ref, música com direitos se o usuário não quiser).

Mostre a ficha resumida ao usuário (5–8 linhas) antes de montar — é onde ele corrige ("a legenda é amarela, não branca").

Se a referência for **motion puro** (quase sem câmera: só animação/gráfico), diga ao usuário que esta skill clona edição de vídeo gravado; entregue a ficha com os números (ritmo, fontes, cores, som) e, se houver uma skill de motion instalada, use-a com essa ficha.

## 3. Preparar o bruto
```bash
$PY $S/preparar.py bruto.mov --pausa 0.25 --rascunho plano.json
```
Transcreve (palavra por palavra) e lista os trechos de fala já sem as pausas (`bruto.mov.trechos.txt`). `--pausa` vem da ficha (ref sem respiro 0,15–0,25; ref calma 0,4–0,6). Leia os trechos e **tire as tomadas repetidas e os tropeços** (quando ele fala a mesma frase duas vezes, fica a última, que costuma ser a boa). O Whisper erra nomes próprios: corrija com `legenda.correcoes`.
Bruto longo, com muitas tomadas? Corte antes com a `corte-automatico` (`montar P --limpo`) e use o `limpo.mp4` como bruto.

## 4. Montar
Escreva o `plano.json` (formato completo em `references/plano.md`): clipes com zoom/foco/entrada, `cor.casar_com` apontando pro `analise.json`, estilos de legenda/título da ficha, efeitos do kit (`sons/`, pelo nome) e loudness.
```bash
$PY $S/montar.py plano.json --quadros "0.3,2,6,12,20"   # folha de quadros (segundos) — confira antes de renderizar
$PY $S/montar.py plano.json --previa                     # metade da resolução, rápido
$PY $S/montar.py plano.json                              # final
```
Na folha de quadros, olhe: legenda legível e fora do rosto/boca; rosto bem enquadrado depois do zoom; pele com cor natural; título do gancho no quadro 0.

## 5. Conferir contra a referência
```bash
$PY $S/comparar.py ref_analise final.mp4 --rapido
```
Mede o resultado e imprime a tabela referência × resultado com ✓/⬆/⬇, mais `final_comparacao.jpg` (gancho da ref em cima, o seu embaixo). Para cada linha fora da faixa: corrija o plano **ou** explique por que é proposital (ex.: "sem música porque você coloca no app"). Só entregue depois disso, e diga ao usuário o que ficou igual e o que ficou diferente de propósito.

## Ajustes depois do feedback
Mude só o que o usuário apontou (o resto já foi aprovado). O render só refaz o necessário se você mexer só no plano; LUTs de cor ficam em cache (`.cache_montar/`).

## Arquivos
- `scripts/analisar.py` mede · `estudar.py` quadro a quadro · `preparar.py` transcreve e acha trechos · `montar.py` monta · `comparar.py` confere · `sfx.py` gera os efeitos · `cor.py`, `textos.py`, `comum.py` (motor) · `ocr.swift` (OCR do Mac).
- `fontes/` 39 fontes livres + `amostras.jpg` (o nome na folha é o que se escreve no plano) · `sons/` 14 efeitos próprios + `sons.json` (uso e pico de cada um) · `assets/` cursores (mão e seta).
- `references/traduzir.md` (número → decisão) · `references/plano.md` (formato do plano).

<!-- id 812a24d905 -->
