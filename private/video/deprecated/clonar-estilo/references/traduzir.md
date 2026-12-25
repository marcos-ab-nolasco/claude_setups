# Da análise ao plano: como transformar números em decisões

A análise mede. Quem decide é você, olhando os números **e** as imagens. Esta é a tabela de tradução.

## 1. Primeiro, classifique a referência
Olhe `folha_planos.jpg` e `gancho.jpg` e diga em uma frase o formato. Quase toda referência é uma destas (ou uma mistura):

| Formato | Sinais na análise | O que o montador faz |
|---|---|---|
| **Fala com cortes** (talking head) | fala > 180 ppm, muitos jump cuts, `parte_camera` alta | clipes = trechos de fala, zoom alternado, legenda |
| **Fala + motion/gráfico** | `parte_camera` 0,3–0,6, muitos "títulos" | clipes de fala + `camadas` (imagens/textos) por cima ou dividindo a tela (`enquadrar: conter_cor`, `posicao`) |
| **Narração sobre b-roll** (storytelling) | fala presente, rosto pouco, cortes 20–60/min | clipes de b-roll mudos + `audio.sfx`/narração como clipe `mudo:false` de outro arquivo |
| **Montagem na batida** | cortes na batida ≫ "por acaso", sem fala | um clipe por batida (`batidas` no analise.json), música alta |
| **Motion puro** | `parte_camera` < 0,15 | este montador não faz motion — entregue a ficha (ritmo, fonte, cor, som) e avise o usuário |

Diga ao usuário qual é. Se o material bruto dele não serve pro formato (ex.: referência é b-roll de viagem e ele mandou só fala), avise antes de montar.

## 2. Ritmo
- **Cortes/min e plano mediano** → quantos clipes e de que tamanho. Em fala, o corte nasce das pausas: `preparar.py --pausa X` com X ≈ `pausa_mediana_s` da ref + 0,1 (ref sem respiro: 0,15–0,2; ref calma: 0,4–0,6).
- **Ritmo por trecho** (0–3 s, 3–10 s…): a maioria das refs corta mais rápido no gancho. Copie a curva, não a média.
- **Jump cuts com escala** (1.15, 0.87…) → `zoom` alternado nos clipes vizinhos com essa razão. Sem escala (1.00) → corte seco no mesmo enquadramento.
- **Zoom dentro do plano** (`zoom in 5%`, velocidade %/s) → `zoom: [1.0, 1.05]` com a duração do clipe. Sempre lento (1–4 %/s) a não ser que a ref tenha punch.
- **câmera na mão** → `tremor: 8–14`.
- **Flashes** → `entrada: "flash"` nesses pontos de virada (e `sfx_auto.flash`).

## 3. Legenda
| Análise | Plano |
|---|---|
| palavras por vez 1 | `max_palavras: 1`, anim `pop` |
| 2–3 | `max_palavras: 3`, `max_chars` 14–18 |
| 4+ / frase | `max_palavras: 6`, anim `frase` ou `sobe` |
| acumula palavra por palavra > 30% | anim `acumula` |
| palavra destacada (cor) | `destaque_cor` + `destacar` com as palavras-chave do roteiro (1 a cada 2–3 grupos, nunca todas) |
| caixa > 50% | `caixa` com a cor do `fundo_caixa`; caixa só na palavra falada → `caixa_palavra` + anim `karaoke` |
| contorno escuro | `contorno` + `contorno_px` 4–8 |
| sem contorno/caixa | `sombra` suave (o texto precisa ler em cima de qualquer fundo) |
| altura da letra (px em 1920) | `tamanho` ≈ altura × 1,35 (a altura medida é da caixa da palavra, não do corpo da fonte) |
| centro_y | posição **relativa ao rosto**, não o número cru: se na ref a legenda fica logo abaixo do queixo e o rosto do usuário está mais baixo no quadro, desça junto (nunca em cima da boca). Vertical: entre 0,15 e 0,78 |
| legenda só nos planos de rosto | `ocultar` nos trechos de print/insert |
| maiúsculas > 70% | `maiusculas: true` |
| atraso vs fala ≈ 0,2 s | é o atraso normal do OCR a 8 quadros/s — use `antecipar: 0` |

**Fonte:** abra `textos.jpg` ao lado de `fontes/amostras.jpg` e escolha a mais parecida (peso, largura, serifa, arredondamento). Diga ao usuário qual escolheu e por quê. Fontes famosas das refs e o par livre mais próximo:
- The Bold Font / Montserrat Black (legenda grossa, uma palavra por vez) → **Montserrat 800–900**
- Proxima Nova / Gilroy → **Outfit 700** ou **Manrope 800**
- SF Pro / Helvetica → **Inter 600–800**
- Komika Axis / estilo quadrinho → **Bangers** ou **Luckiest Guy**
- Bebas / condensada alta → **Bebas Neue**, **Anton**, **Oswald**
- Serifada elegante (vlog cinematográfico) → **Instrument Serif**, **Playfair Display**, **DM Serif Display**
- Máquina de escrever → **Courier Prime**, **Special Elite**
- Manuscrita → **Shadows Into Light**, **Permanent Marker**, **Yellowtail**

## 4. Cor
- **Melhor caminho:** `casar_com` = o vídeo da ref + `trecho` de 1,5–3 s só de rosto/câmera (ache na `folha_planos.jpg`). O número "câmera" da análise inteira se contamina com fotos/miniaturas dos prints, e o grão medido pode vir de papel/textura gráfica — meça grão no trecho de rosto também.
- O "meio" (L50) nunca vai bater se os cenários forem diferentes (parede branca × estúdio escuro): case preto, branco, temperatura e pele, e confira lado a lado (bruto | resultado | ref) num quadro de rosto.
- `forca` 0,6–0,7 é o ponto seguro; 0,8+ deixa pele laranja quando a ref é quente.
- Ref de pôr do sol e bruto de meio-dia: casar a cor inteira deixa o céu creme. Aí é melhor uma `lut` própria que esquente só as luzes e a pele e mantenha o azul.
- `parte_camera` < 0,15 → não case; ajuste à mão pelos números (contraste, temperatura).
- **Vinheta**: só copie se a ref for de câmera (em motion o número não significa nada). 0,7–0,8 = leve (`vinheta: 0.2`), < 0,6 = forte (`0.4`).
- **Grão** > 4 → `grao: 0.02–0.04`. Barras pretas → saída em proporção com barra (ou `conter_cor`).
- Bruto em perfil log (D-Log, S-Log): primeiro a `lut` de conversão, depois casar.

## 5. Som
- `lufs` da ref → `audio.lufs` (Reels/TikTok: −14; YouTube: −14 a −16).
- Música `X dB abaixo da voz` → `musica.abaixo_da_voz: X` (o montador calcula o ganho nas trilhas limpas) e `duck_db` = ducking medido (0–2 dB ou "?" = música constante: `duck_db: 0`).
- ⚠️ A medida de música do **comparar** usa o Demucs e erra com faixas que têm voz sampleada (hip-hop, vocal chops): se ela andar ao contrário do ajuste, confie no número que o montador imprime e diga isso ao usuário.
- Música presente mas o usuário não mandou faixa → **pergunte** (não invente música; muita gente põe a música depois, pelo próprio aplicativo).
- **Cortes na batida** bem acima do "por acaso" → monte os cortes nas `batidas` da música do usuário (meça com `analisar.py musica.mp3 --sem-texto`).
- **Efeitos por corte**: 0–10% → quase nenhum; 30–60% → whoosh/pop em metade dos cortes; > 60% → em todo corte (`todo_corte`). Tipos: whoosh → `whoosh_curto`, impacto → `impacto`, clique/pop → `pop`/`clique`, tonal → `ding`. Os tipos medidos são aproximados: se der, ouça a ref.

## 6. Estrutura
- **Gancho**: o que está no quadro 0 da ref (texto grande? rosto já falando? b-roll?) define a abertura. Reproduza a *forma* com o conteúdo do usuário (ex.: ref abre com título em caixa no topo → `camada` texto 0–2,5 s com o tema do vídeo dele).
- **Final**: se a ref fecha com CTA ("comment X"), pergunte ao usuário qual CTA ele quer — nunca copie o texto da ref.
- **Nunca copie**: marca d'água, @ de outra pessoa, logo do app, conteúdo/roteiro. Clona-se a edição, não a obra.

<!-- build e8f8a182c2 -->
