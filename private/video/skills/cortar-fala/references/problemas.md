# Problemas

| O que aparece | O que é | O que fazer |
|---|---|---|
| Imagem cinza, lavada | gravada em LOG (D-Log, S-Log, C-Log, Apple Log) | peça a LUT oficial da câmera para Rec.709 e use `cor.lut=`. Sem ela: `cor.contraste=1.25 cor.saturacao=1.3`, e mostre um quadro |
| Frases em idioma estranho, muitos `(?)` | idioma errado, outra voz ou barulho | `ouvir` de novo com `--idioma pt` (ou `en`, `es`...). Isso renumera as frases e recomeça as decisões |
| Faltou um trecho que a pessoa diz que falou | a escuta pulou | veja "Sons sem palavra" no roteiro. `ouvir` de novo com `--nomes`. Se persistir, é volume: use o arquivo do microfone |
| Duas tomadas viraram uma só no texto | foram ditas sem nenhuma pausa | `roteiro P --palavras N` e tire as palavras da primeira |
| Corta no meio da palavra | vento, música ou eco junto da voz | dê ar: `pausas.N=0.35`, ou `ritmo=natural`. Em gravação com música de fundo o corte sempre se ouve: avise |
| O recorte segue a pessoa errada | duas ou mais em cena | em 9:16 só cabe uma: use `formato=original` ou `1:1`, ou divida a gravação por pessoa |
| Cabeça cortada no zoom | enquadramento já muito fechado | `zoom.forca=0.5` ou `zoom.N=aberto` |
| Boca fora do som | microfone separado sem som na câmera para casar | é preciso uma palma ou o som da câmera. Compare a prévia e peça o arquivo original |
| "não parece ser da mesma gravação" | o arquivo do microfone é de outro vídeo | confira os horários dos arquivos |
| "a gravação saiu do lugar" | o arquivo foi movido | devolva para a pasta, ou `ouvir` de novo |
| "não tem som" | a câmera gravou mudo | a skill corta pela fala: precisa do áudio, com `--microfone` |
| Demora | ouvir leva de um quinto da duração (Mac com chip Apple) até duas ou três vezes a duração (PC sem placa NVIDIA); montar, perto da duração do vídeo pronto num computador bom | rode em segundo plano e use `--previa`. Gravação de mais de uma hora: divida em partes |
| Espaço em disco | cada hora de gravação guarda uns 350 MB de som na pasta do projeto | apague a pasta do projeto depois de entregue |

Erro que não está aqui: rode `"$PY" "$C" checar`. Se falhar, refaça a preparação com `--refazer` (`INSTALAR.md`).

<!-- id d2ca7049b7 -->
