# Direção: o ciclo que tira a cara de falso

A qualidade vem de quantas vezes você olha os próprios quadros e de quão honesto é sobre eles. "O código parece certo" não é conferência: abra a imagem.

## 1. Brief, antes do código
Oito linhas. Preencha as lacunas com escolha sua e diga quais foram.

| Linha | O que tem |
|---|---|
| Ideia | uma frase com mudança: algo termina diferente de como começou |
| Herói | a única coisa que a pessoa deve lembrar, com o tamanho real |
| Formato | tamanho, duração, onde entram texto e botões do aplicativo |
| Câmera | lente ou altura, e um movimento com motivo |
| Luz e matéria | de onde vem a luz, o que fica escuro, 2 ou 3 superfícies com defeito |
| Movimento | o que empurra (peso, vento, mão), quando bate, quando descansa |
| Som | 3 a 6 sons e o instante de cada um |
| Reprova se | **3 defeitos visíveis** que fariam você refazer |

## 2. Bloco cinza
Formas simples, tamanho real, câmera e tempos **finais**, sem acabamento. Tire 6 quadros. Só avance quando:
- dá para entender a ideia só pelos seis;
- o herói é o maior ou o mais claro;
- o quadro 0 já serve de capa;
- nenhum par de vizinhos é igual. Se for, aquele tempo está desperdiçado: adiante o movimento ou encurte.

Mexer na câmera agora custa um minuto; depois, custa o filme.

## 3. As três coisas mais falsas
Luz primeiro, depois matéria, depois detalhe perto da câmera. A cada volta:
1. Tire os mesmos quadros e veja dois deles em tamanho real.
2. Escreva as três coisas mais falsas, da pior para a menor, com precisão: "a sombra da roda é cinza e flutua", não "melhorar o realismo".
3. Conserte **só a primeira**.
4. Ponha o mesmo quadro antes e depois lado a lado: `ffmpeg -nostdin -y -i antes.png -i depois.png -filter_complex hstack compara.png`. Não ficou melhor? Desfaça.

No mínimo três voltas. Pare quando quem assiste não saberia nomear as três que sobraram, ou quando duas voltas seguidas não mudam nada que se veja. Se puder, peça a um subagente novo que julgue a folha sem contar o que você mudou.

## 4. Provar
- **Mesmo instante, mesma imagem:** fotografe um `t` sozinho e depois na sequência. Se diferem, algum estado vaza de um quadro para o outro.
- **Loop:** o primeiro e o último quadro casam, e a velocidade também.
- **Contato:** o que está parado no chão não escorrega; peça não atravessa peça.
- **Tranco:** só onde existe uma pancada de propósito. Liste esses instantes.
- **Prazo:** cronometre 10 quadros e multiplique antes de prometer o tempo do render.

## 5. Pedido de ajuste
"Mais impacto" vira segundo e valor: "em 3,2 s a logo chega em 0,4 s em vez de 0,7 e passa 3% do lugar". Traduza, faça e mostre o antes e depois.
