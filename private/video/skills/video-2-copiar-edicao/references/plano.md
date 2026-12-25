# plano.json — o formato que o montar.py lê

Caminhos podem ser relativos à pasta do plano. Tempos em segundos. Tamanhos de texto em px **de uma tela de 1920 de altura** (o montador escala).

```json
{
  "saida": {"arquivo": "final.mp4", "largura": 1080, "altura": 1920, "fps": 30, "crf": 17},

  "clipes": [
    {"arquivo": "bruto.mov", "ini": 0.00, "fim": 1.40,
     "zoom": 1.0,                 // número fixo, [início, fim] ou [[t, z], [t, z]...] (t relativo ao clipe)
     "curva": "suave",            // suave | linear | entra | sai
     "foco": [0.5, 0.42],         // ponto do quadro original que fica no centro (0–1). Pode ser [[t, x, y], ...]
     "enquadrar": "cobrir",       // cobrir (corta e preenche) | conter_desfocado (inteiro + fundo desfocado) | conter_cor
     "posicao": [0.5, 0.5], "raio": 0, "cor_fundo": "#000000",   // só pros modos conter_*
     "tremor": 0,                 // câmera na mão artificial (px de amplitude, 6–20)
     "girar": 0,                  // 90 = vídeo horizontal "deitado" no vertical (o topo vai pra direita; enche 9:16 sem cortar) · 270 = pro outro lado · 180
     "vel": 1.0,                  // 2.0 = acelera 2× (áudio junto)
     "entrada": "corte",          // corte | flash | whip_esq | whip_dir | whip_cima | whip_baixo | zoom | glitch | escuro
     "volume_db": 0, "mudo": false, "sem_legenda": false,
     "cor": {"exposicao": 0.2}    // ajuste só deste clipe (soma ao global)
    }
  ],

  "cor": {
    "casar_com": "ref_analise/analise.json",  // leva a cor de cada clipe pra cor da referência (só planos de câmera)
                                               // OU o vídeo da ref + "trecho": [3.3, 5.1] → casa só com esse trecho (o melhor: um trecho só de rosto)
    "forca": 0.7,                 // 0 = não casa, 1 = cópia total. 0.5–0.8 costuma ser o certo
    "lut": null,                  // .cube aplicada antes (ex.: D-Log → Rec709)
    "exposicao": 0, "contraste": 1.0, "saturacao": 1.0, "temperatura": 0, "tinta": 0, "preto": 0, "branco": 100
  },

  "estilos": {
    "legenda": {
      "fonte": "Montserrat", "peso": 800, "tamanho": 84, "cor": "#ffffff",
      "contorno": "#000000", "contorno_px": 6,
      "sombra": "#000000b0", "sombra_desfoque": 12, "sombra_off": [0, 5],
      "caixa": null, "caixa_modo": "bloco", "caixa_raio": 18, "caixa_pad": [26, 14],
      "caixa_palavra": null,      // cor da caixinha atrás da palavra falada (estilo karaokê com caixa)
      "maiusculas": false, "destaque_cor": "#ffd400", "espaco_letras": 0,
      "x": 0.5, "y": 0.68, "largura_max": 0.84, "entrelinha": 1.08, "alinhar": "centro"
    },
    "titulo": {"fonte": "Anton", "tamanho": 150, "cor": "#ffffff", "maiusculas": true, "y": 0.22}
  },

  "legenda": {
    "estilo": "legenda",
    "anim": "pop",                // pop | frase | acumula | karaoke | sobe | desfoque
    "agrupar": {"max_palavras": 2, "max_chars": 16, "quebra_pausa": 0.35, "segurar": 0.5},
    "antecipar": 0.0,             // >0 = legenda entra antes da fala (refs costumam ter 0 a 0,1)
    "destacar": ["dinheiro", "IA"],
    "correcoes": {"mar ola": "Marola"},   // conserta palavras que o Whisper errou
    "palavras": null,             // opcional: lista manual [{texto, ini, fim, destaque}] no tempo final
    "ocultar": [[1.3, 3.2]],      // trechos sem legenda (ex.: enquanto um print cobre a tela)
    "limpar": null                // null mantém a pontuação ("where,"); padrão tira vírgula/ponto do fim
  },

  "camadas": [
    {"tipo": "texto", "texto": "Humano × IA", "ini": 0, "fim": 2.4, "estilo": "titulo",
     "anim": "pop", "saida": "fade", "destacar": ["IA"], "estilo_extra": {"y": 0.2}},
     // anim: pop | fade | sobe | desfoque | maquina | palavra
    {"tipo": "imagem", "arquivo": "print.png", "ini": 3, "fim": 6, "x": 0.5, "y": 0.35,
     "largura": 0.7, "raio": 30, "sombra": true, "anim": "pop", "saida": "fade", "deriva": 0.03, "rotacao": 0, "z": 2},
     // anim: pop | sobe | fade | nenhuma · saida: fade | nenhuma · x/y aceitam [[t, v], ...] (movimento)
     // "cobrir": true → preenche a tela (fundo: papel, cor, foto)
     // "janela": 0.9 + "rolar": [0, 0.75] → print alto rolando dentro de uma janela (gravação de tela de celular)
     // "borda": {"cor": "#1b1b1b", "px": 12} → moldura de celular
     // troca seca de miniaturas = várias imagens com tempos emendados, anim/saida "nenhuma"
     // "fps": 15 → anima em degraus (stop motion); vale pra imagem, texto e seta
     // "anim": "abre_v" + "dur_entrada": 0.3 → abre de uma linha fina (moldura/janela abrindo)
     // "tracejado": {"cor": "#2a2a2a", "px": 4, "folga": 20, "traco": 13, "raio": 34} → moldura tracejada em volta
     // "aberracao": 3 → franja RGB nas bordas · "cliques": [0.6, 0.9] → afundadinha de clique (use com assets/cursor_mao.png)
    {"tipo": "seta", "ini": 0, "fim": 1.3, "centro": [0.62, 0.76], "raio": [0.1, 0.035], "de": 160, "ate": 372,
     "px": 5, "cor": "#ffffff", "desenho": 0.15, "fps": 15, "ponta": true},
     // seta em arco que se desenha contornando um objeto e aponta pro texto
    {"tipo": "texto", "texto": "Seu Nome", "anim": "palavra", "tempos": [0.1, 0.27], "estilo": "nome"},
     // palavra por palavra nos tempos dados; estilo com "ancora": "esquerda" → x é onde o texto começa
  ],

  "flashes": [{"t": 5.27, "dur": 0.10, "forca": 0.85, "cor": "#ffffff"}],   // clarão por cima de tudo (camadas inclusive)
  "acabamento": {"vinheta": 0.25, "grao": 0.015, "desfoque_bordas": 0, "difusao": 0},
  // difusao 0,3–0,6: brilho suave nas luzes e menos nitidez digital (filtro tipo Pro-Mist) — refs "cor de filme" com imagem macia

  "audio": {
    "lufs": -14,
    "musica": {"arquivo": "musica.mp3", "ini": 12.0, "abaixo_da_voz": 18, "duck_db": 0, "fade_in": 0, "fade_out": 1.5},
    // "abaixo_da_voz": o montador acerta o ganho sozinho (use o número da ficha). "db" fixo só se não houver voz.
    "sfx_auto": {"whip_esq": "whoosh_curto", "flash": "flash", "todo_corte": null, "db": -14},
    "sfx": [{"arquivo": "pop", "t": 0.0, "db": -12}, {"arquivo": "impacto", "t": 4.2}]
  }
}
```

## Regras que evitam erro
- **Legenda automática**: rode `preparar.py` no bruto antes. O montador pega as palavras de cada clipe e põe no tempo certo, mesmo com cortes e `vel`.
- **Efeitos do kit**: use só o nome (`"whoosh_curto"`); o pico do whoosh/riser cai exatamente no tempo pedido. Arquivos próprios: caminho completo.
- **Zoom em jump cut**: alterne enquadramentos (ex.: 1.0 → 1.15 → 1.0) — dois planos seguidos com o mesmo zoom parecem um soluço.
- `foco` y ≈ 0.40–0.45 em rosto vertical deixa o olho no terço de cima.
- Fonte: nome do arquivo em `fontes/` (sem extensão), nome de fonte instalada, ou caminho do `.ttf`. `peso` só funciona em fonte variável (`-VF`).
- `--quadros "0.5,3,10"` antes de renderizar tudo; `--previa` (metade da resolução) pra mostrar ao usuário; render final sem flags.

<!-- build 9af5617742 -->
