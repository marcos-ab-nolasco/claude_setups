# Passagens: vinte jeitos de uma coisa virar outra

Uma passagem boa responde "**por que** isto virou aquilo?". A resposta está na imagem: a mesma forma, a mesma linha, o mesmo
lugar, a mesma direção. Escolha pela relação entre os dois estados, não pelo efeito. Num vídeo, **cada uma aparece uma vez**.

Procure o parentesco antes de escolher: o que o estado A tem que o B também tem? Um círculo, uma fileira, uma curva, um
volume, uma cor, um sentido de giro. É por aí que se atravessa.

| # | Passagem | Serve quando | Com o kit |
|---|---|---|---|
| 1 | **Estica** | os dois são formas simples (ponto → botão → barra) | trilhos de largura e altura, um 30 ms depois do outro |
| 2 | **Fatia** | um vira muitos (botão → gráfico, foto → tiras, título → lista) | desenhe A já em N fatias coladas; cada uma viaja para o seu lugar em B |
| 3 | **Entorta** | fileira vira roda (gráfico → relógio, linha do tempo → ciclo) | `anel(i, n, b)` |
| 4 | **Varre** | o tempo passa, antes e depois, dia e noite | `RECORTE.setor`, ou uma linha que cruza o quadro com outra cena atrás dela |
| 5 | **Arrasta** | algo passa e leva o resto junto | atraso de cada item = hora em que a linha o toca |
| 6 | **Tomba** | o plano ganha relevo (mapa → montanha, disco → cidade) | `proj3(x, y, z, tomba)` com `tomba` de 0 a 62 |
| 7 | **Empilha** | camadas viram volume (curvas → lata, folhas → livro) | anéis ou lâminas que sobem de baixo para cima, 6 ms entre elas |
| 8 | **Escorre** | duas silhuetas (ícone → ícone, logo → objeto) | `vira(A, casa(A, B), u, { escorre, de })` |
| 9 | **Mergulha** | o detalhe é a próxima cena | `trilhoLog` no zoom, com a cena B já desenhada dentro do detalhe |
| 10 | **Recua** | a cena era parte de algo maior | o zoom ao contrário; os vizinhos chegam de um pouco mais longe |
| 11 | **Toma a tela** | o objeto vira fundo | `RECORTE.forma`, partindo do tamanho e do ângulo em que ele está |
| 12 | **Abre de um ponto** | troca de cena com origem (o dedo tocou ali) | `RECORTE.circulo(c, u, x, y)`, nunca do centro sem motivo |
| 13 | **Cortina** | muda o assunto, o estilo, a época | `RECORTE.faixas`: umas descem, outras sobem |
| 14 | **Lâmina** | dois lados, comparação, virada rápida | `RECORTE.lamina`, em diagonal |
| 15 | **Porta** | revelar o que estava atrás | `RECORTE.porta`, ou duas metades do objeto que se separam |
| 16 | **Dá meia-volta** | frente e verso, o que não se vê | `c.scale(Math.cos(g), 1)` e troca o desenho quando `g` passa de 90° |
| 17 | **Herda** | um traço serve aos dois | a linha do gráfico vira horizonte; o pingo do "i" vira botão; o ponto final cresce |
| 18 | **Encaixa** | muitos viram um | os pedaços já estavam soltos em cena e se juntam na palavra |
| 19 | **Puxa** | ir de um lugar a outro | o objeto sai e a câmera vai atrás; a cena nova está no fim do caminho |
| 20 | **Conta** | o número é a notícia | `conta()`; no valor final, um algarismo vira o próximo objeto |

Precisa de uma que não está aqui? Invente pelo parentesco. As melhores não têm nome.

## Receitas
**Escorre**
```js
const A = caixa(470, 640, 52), B = casa(A, contorno("M12 21C5 15 2 11 2 7.5A5 5 0 0 1 12 6a5 5 0 0 1 10 1.500C22 11 19 15 12 21Z", { tam: 520 }));
pinta(c, vira(A, B, faz(t, T.vira - .1, T.vira + .7), { escorre: .3, de: 180 }));   // uma ponta sai antes; de = lado que começa
```
**Entorta**
```js
const b = viaja(t, T.vira - .3, T.vira + .7);
for (let i = 0; i < 60; i++) { const p = anel(i, 60, b, { passo: 14, raio: 350, y: 180 }); c.save(); c.translate(p.x, p.y); c.rotate(p.g); pilula(c, 0, -lerp(valor[i], 30, b) / 2, 6, lerp(valor[i], 30, b)); c.fill(); c.restore(); }
```
**Toma a tela**
```js
const P = gira(FORMA, giro(t)), k = tam(t);                                          // começa exatamente de onde está
c.save(); RECORTE.forma(c, P, k * Math.exp(Math.log(15) * u ** 1.5), CX, CY); cenaNova(c, t); c.restore();
```
**Dá meia-volta**
```js
const g = 180 * viaja(t, T.vira - .35, T.vira + .55), k = Math.cos(g * RAD);
c.save(); c.scale(Math.sign(k || 1) * Math.max(.015, Math.abs(k)) * (g < 90 ? 1 : -1), 1); g < 90 ? frente(c, t) : verso(c, t); c.restore();
```
**Mergulha**
```js
const z = trilhoLog([[0, 1], [T.vira - .5, 22, 1.4]]), u = faz(z(t), 6, 22);         // B vive dentro do detalhe, em 1/22 do tamanho
c.save(); c.translate(CX, CY); c.scale(z(t), z(t)); c.translate(-detalhe.x, -detalhe.y); cenaA(c, t); c.restore(); if (u > 0) { c.save(); RECORTE.circulo(c, (z(t) * detalhe.r) / 2300, CX, CY); cenaB(c, t); c.restore(); }
```

## Planejar a sequência
Escreva assim, antes do código:

| Frase | O que se vê | Passagem | Som |
|---|---|---|---|
| Toda ideia começa num ponto. | um ponto, colado na lente, que se afasta | (abertura) | sopro longo |
| Ele vira um botão. | o ponto estica; um dedo aperta | Estica | clique |
| Um gráfico. | o botão se parte em 60 barras | Fatia | tiques |
| Um relógio. | as barras fecham um mostrador | Entorta | sopro curto |
| Uma música. | o ponteiro varre o dia e deixa um disco | Arrasta | batida entra |
| Um lugar. | o disco tomba e sobe em montanha | Tomba | grave |
| Um produto. | as curvas empilham numa lata | Empilha | tiques subindo |
| Tudo num movimento só. | a câmera recua: tudo estava vivo | Recua | sopro longo |

É a sequência do filme de exemplo. Copie o método, não a sequência.

<!-- rev 921ec97ccf -->
