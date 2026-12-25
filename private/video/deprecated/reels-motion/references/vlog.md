# Vlog / YouTube longo: gravação e edição

Manual para vídeos com a pessoa falando e documentando (viagem, rotina, bastidores). Junta o que funciona em
documentário, cinema, roteiro, YouTube, som e cor.
Números com "≈" são regras práticas; quem manda é a retenção no YouTube Studio.

## Sumário
1. Princípios
2. Estrutura de história
3. Gravação (cobertura)
4. Cinematografia
5. Regras de corte
6. Imagem de apoio (b-roll)
7. Som e música
8. Cor
9. Texto e gráficos
10. Depois de publicar
11. Fluxo técnico com o Claude

## 1. Princípios
1. **Viva coisas que valem ser documentadas.** A pessoa assiste pelo que sente ou aprende.
2. **Emoção > história > ritmo** (Walter Murch).
3. **"Mas" e "então", nunca "e depois"** (Trey Parker e Matt Stone): cada momento liga ao próximo por
   conflito ou consequência. Se só cabe "e depois", a cena está fraca ou fora de lugar.
4. **Ritmo = informação nova**, não velocidade de corte (≈ algo novo a cada 10–15 s).
5. **Mostre, não explique.**
6. **Quantidade leva à qualidade** (o "taste gap" do Ira Glass): volume e prazo fixo.

## 2. Estrutura de história
- **Promessa → entrega**: título e miniatura prometem; os primeiros 30 s confirmam. Nada de "fala, pessoal".
- **Abertura teaser** de 15–40 s: gancho falado (a melhor frase) → montagem rápida na batida com 2–3
  falas soltas → plano limpo pro título.
- **Círculo de Dan Harmon**: lugar confortável → quer algo → vai pro desconhecido → se adapta →
  consegue → paga um preço → volta → mudou.
- Corrente de promessas ("à noite tem o evento"); reengajamentos ≈ 3 e ≈ 6 min; o melhor momento
  ≈ 2/3 do vídeo; **final seco** logo depois do clímax/lição.
- Começar a história num lugar e terminar em outro (Casey Neistat).

## 3. Gravação (cobertura)
**Método dos 5 planos** pra cada momento: mãos/o quê (detalhe) · rosto/quem (reação) · aberto/onde
(10 s parado) · por cima do ombro (o que a pessoa vê) · ângulo diferente. Segure cada plano ≥ 10 s.
- Começar aberto → aproximar → terminar num aberto calmo.
- Gravar reações (escondem cortes). Perdeu uma ação? Peça pra repetir e grave fechado.
- Gravar 10 s de som ambiente em cada lugar.

## 4. Cinematografia
- Aberto = contexto, médio = ação, fechado = emoção. Variar sempre.
- Terços pra natural; centro pra "fala comigo". Algo em primeiro plano dá profundidade.
- Luz de janela de lado; hora dourada e azul pra paisagem; contraluz pra reflexão.
- Câmera só se move com motivo; parada é escolha forte.
- 30p em todas as câmeras (rede de 60 Hz no Brasil); obturador ≈ 1/60; câmera lenta em 60/120p.
- Câmera em log (D-Log, S-Log, C-Log): aplique a LUT oficial pra Rec.709 primeiro; ela costuma escurecer
  rosto → levante sombras/meios-tons e baixe um pouco a saturação.

## 5. Regras de corte
- **Cortar as pausas dentro da fala**: pessoa olhando pra câmera sem falar = corta.
- **Corte sempre entre palavras** (tempos do Whisper), nunca em segundos redondos.
- **Nunca usar o momento em que a pessoa mexe na câmera** (começo/fim do clipe, chacoalhão, borrão,
  foco procurando). Meça tremor e foco antes de escolher o trecho.
- Montar primeiro a espinha (falas em ordem lógica); depois cobrir com imagens.
- Corte na ação, match cut, J-cut (som antes da imagem), L-cut (imagem muda, voz continua).
- Não colocar dois planos quase iguais seguidos.
- **Menos efeito**: corte seco na batida é a base; zoom de impacto/flash só nos 2–4 momentos mais
  fortes; aproximação lenta discreta (≤ 5%); cor sóbria. Zoom em todo corte, flash,
  tremor, separação de cor, faixas 2.39:1 e granulado, tudo junto, cansa e parece amador.

## 6. Imagem de apoio (b-roll)
Imagem de apoio explica a fala; não é clipe solto de 2 s para encher:
- **Nunca mostrar rosto** (de ninguém falando) por cima da fala: parece dublagem fora de sincronia.
- **Nunca repetir o mesmo plano** no vídeo.
- **Tem que mostrar o que está sendo falado** (a feira quando fala da feira).
- Nada escuro/borrado; ≈ 3 s cada; escolhido e conferido no quadro, nunca "por proximidade" automática.
- Falando pra câmera: cobrir ≈ 40–60% quando está explicando; deixar o rosto quando está emocionado
  ou engraçado.
- Fotos paradas ganham vida com leve movimento + som.

## 7. Som e música
- Voz sempre clara (≈ -16 LUFS no YouTube); música nunca por cima da fala (ducking automático).
- Ambiente de cada lugar sempre baixinho; b-roll com o som dele baixo.
- Música escolhida antes de montar, cortes no ritmo; uma faixa por bloco. Use biblioteca liberada pra
  monetizar (ex.: Biblioteca de áudio do YouTube Studio).
- Efeitos com moderação (riser antes de revelação, whoosh só em movimento rápido), só gravados.

## 8. Cor
Primeiro corrigir (branco, exposição, casar câmeras), depois estilizar. Proteja o tom de pele.
LUT é ponto de partida. Um look consistente vira identidade.

## 9. Texto e gráficos
- Texto só quando acrescenta: lugar/data, número importante, palavra-chave da abertura.
- Poucas fontes, sempre as mesmas. Legenda de lugar centralizada embaixo, limpa.
- Números contando estilo odômetro; cartões de informação curtos.

## 10. Depois de publicar
No YouTube Studio: % que fica aos 30 s (≥ 50% é bom), quedas bruscas (veja 30 s antes/depois), picos
(o que as pessoas repetem). Cada aprendizado vira regra no guia de estilo do canal.

## 11. Fluxo técnico com o Claude
1. Folhas de contato (um quadro a cada N s) de cada clipe + transcrição com Whisper (use os proxies
   de baixa resolução pra analisar, o arquivo original só no render).
2. Lista de cortes (EDL) num script, com os tempos das palavras.
3. Prévia em 1080p → feedback → ajustes → final em 4K. Cache por trecho pra cada ajuste refazer só o
   que mudou.
4. Se a pessoa prefere editar no Resolve/CapCut: entregue a lista de marcações (minuto + o que entra)
   em vez de queimar texto no vídeo.

<!-- build 8bbdd7555e -->
