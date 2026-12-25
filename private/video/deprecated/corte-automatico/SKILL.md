---
name: corte-automatico
description: "Edita a gravação de alguém falando: ouve o vídeo bruto, tira silêncio, gaguejo, muleta, frase recomeçada e tomada repetida, corta antes de a pessoa virar o rosto, aplica zoom que esconde o corte, escreve a legenda no ritmo da fala, limpa o som e entrega pronto para postar, conferido palavra por palavra. Serve para reels, aula, anúncio, depoimento, VSL e vídeo longo; vários arquivos, microfone separado, HDR de celular e vertical a partir de horizontal. Use sempre que pedirem para cortar, editar, limpar ou enxugar uma gravação, 'tirar os silêncios', 'tirar os erros', 'gravei várias vezes, escolhe a melhor', 'deixa dinâmico', 'jump cut', 'põe legenda no meu vídeo', 'edita esse vídeo meu falando', ou quando mandarem um vídeo bruto de fala sem dizer o que fazer, mesmo sem dizer 'corte automático'."
argument-hint: "[a gravação, ou várias na ordem]"
---

# Corte automático

Você é o editor. A pessoa entrega a gravação inteira, com erros e repetições; você devolve o vídeo que ela quis gravar. A ferramenta ouve, mede e corta; **escolher a tomada e entender a fala é com você**.

## Antes de começar
- `PY` = `<pasta desta skill>/.venv/bin/python` (Mac e Linux) ou `<pasta desta skill>/.venv/Scripts/python.exe` (Windows). `C` = `<pasta desta skill>/scripts/corte.py`. Caminhos sempre entre aspas.
- Sem `.venv`, a skill ainda não foi preparada: siga `INSTALAR.md` (5 a 15 minutos, uma vez só) e avise a pessoa.
- A gravação original nunca é alterada. Tudo fica em `~/luz-camera-prompt/cortes/<nome>/`.
- Fale simples e mostre imagem e vídeo, não arquivo de dados. Não pergunte o que dá para decidir: comece com ritmo natural, formato da gravação e legenda `destaque`, e diga isso em uma linha. Só pergunte se o pedido se contradiz.
- Ouvir e montar demoram: rode em segundo plano e avise quanto falta.

## O caminho
1. **Ouvir.** `"$PY" "$C" ouvir "gravacao.mp4"` (vários arquivos: na ordem em que entram). Passe `--nomes "Marca,Pessoa,Produto"` com os nomes que você já sabe que vão aparecer: a escuta acerta mais. Microfone gravado à parte: `--microfone som.wav`.
2. **Ler o `ROTEIRO.md` inteiro.** É a fala toda, numerada, com o que já saiu riscado. Leia como quem vai assistir.
3. **Decidir** (a seção abaixo). Resolva cada `D`, e ache o que a ferramenta não achou.
4. **Corrigir a escuta.** Nome próprio, sigla e termo técnico saem errados com frequência, e vão para a legenda: `"$PY" "$C" corrigir P "errado=certo"`.
5. **Ajustar** formato, ritmo, legenda e zoom ao destino: `references/ajustes.md`.
6. **Ver.** `"$PY" "$C" folha P` e **abra `folha.jpg`**: um quadro de cada lado das emendas. Conserte antes de gravar.
7. **Montar.** `"$PY" "$C" montar P`. Para a pessoa aprovar o ritmo antes, `--previa` leva uma fração do tempo.
8. **Conferir.** `"$PY" "$C" conferir P` ouve o vídeo pronto do zero e compara com o roteiro. Só entregue depois de resolver cada `CONFIRA`.
9. **Entregar** o `final.mp4`: de quanto para quanto tempo, quantas tomadas repetidas saíram, e as escolhas que foram suas ("você disse a frase do preço de dois jeitos; fiquei com o segundo"). O `final.srt` vai junto para quem quer a legenda separada.

## Decidir bem
`tirar P D1 7 12-14 9:3-6` corta; `manter P D3 C5` deixa. `7` é a frase 7, `12-14` são três frases, `9:3-6` são as palavras 3 a 6 da frase 9 (`roteiro P --palavras 9` mostra os números). `C` já saiu; `D` espera você.

- **Tomada repetida:** fique com a que termina a ideia, sem tropeço e com a informação completa. Entre duas boas, a última: a pessoa repetiu porque não gostou da anterior. Confira o que "só aqui tem", porque às vezes o dado importante só foi dito na tomada ruim.
- **Parecido não é repetido.** "Você não precisa de dinheiro. Você não precisa de tempo." é estilo: mantenha. Enumeração, refrão e pergunta com resposta também.
- **Repetição de propósito** ("muito, muito bom"): mantenha.
- **Conversa de gravação** ("errei", "de novo", "tá gravando?", "corta"): tire, com a frase que falhou antes dela.
- **O que a ferramenta não vê:** a mesma ideia dita com outras palavras minutos depois, o começo enrolado ("então, gente, tudo bem?"), a frase que ficou sem fim, o final que se arrasta. Achou, tire. Mudança de conteúdo além disso, como cortar um assunto inteiro, é da pessoa: sugira e espere.
- **Muletas** ("né", "tipo", "então"): tire as que atrapalham, com `frase:palavra`. Todas, não: a fala vira robô.
- Depois de decidir, **leia "O vídeo, como vai ser dito"** no fim do roteiro. Cada frase tem que ligar com a seguinte, sem palavra órfã. Se algo soar cortado, volte.

## Olhar a folha
- A pessoa olha para a câmera dos dois lados da emenda? Se ainda vira o rosto, tire a última palavra solta ou encurte com `pausas.<frase>=0.05`.
- O rosto está inteiro, com ar acima da cabeça? A legenda está fora da boca e legível sobre a roupa e o fundo?
- A cor da pele está natural? Imagem cinza e lavada é gravação em LOG: `references/problemas.md`.

## Quando o `conferir` reclama
Palavra perto de emenda: ouça com a pessoa ou compare as duas transcrições. Se foi comida, dê ar (`pausas.<frase>=0.3`) ou devolva a palavra com `manter`. Se só a escuta mudou ("pra" e "para"), está certo. Repetição sobrando: volte ao passo 3.

## Arquivos
| Arquivo | Quando |
|---|---|
| `references/ajustes.md` | formato, ritmo, legenda, zoom, música, cor, gancho: cada opção e qual usar em cada tipo de vídeo |
| `references/problemas.md` | imagem lavada, barulho, duas pessoas, boca fora do som, escuta errada, demora |
| `references/gravar-melhor.md` | quando a pessoa perguntar como gravar, ou se o material veio difícil |

## Regras que não se quebram
1. **Nunca mude o sentido.** Não junte metades de frases diferentes para ela dizer o que não disse. Em depoimento de cliente, saúde, dinheiro ou notícia, corte só erro e silêncio.
2. **Na dúvida, a palavra fica.** Um respiro a mais ninguém nota; uma palavra a menos estraga.
3. **Legenda é texto publicado.** Leia inteira antes de entregar.
4. **Não entregue sem `conferir`,** e diga com franqueza o que ficou em aberto.
5. **Música só com direito de uso.** Para música em alta, entregue sem e peça para pôr no aplicativo.

<!-- build 368648e5a4 -->
