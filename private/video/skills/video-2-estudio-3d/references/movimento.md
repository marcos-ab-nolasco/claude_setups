# O filme

Um filme de produto tem **uma ideia** e, se der, **um plano só**. O produto nunca fica congelado: quando "para", ainda gira devagar ou a luz ainda anda.

```python
FILME = dict(dur=8., fps=60, amostras=40)
def monta(c): ...        # uma vez: cria peças, luz e chão e guarda em c
def quadro(c, t): ...    # em todo quadro: põe cada coisa no lugar do segundo t
SOM = [...]              # o que se ouve e quando
```

## Tempo
- `vai(t, a, b, curva)`: 0 antes de `a`, 1 depois de `b`. Curvas: `'macia'` (padrão), `'suave'`, `'chega'` (rápida e assenta), `'expo'`, `'passa'` (passa do ponto e volta), `'linear'`.
- `kf(t, (0, 10), (2, 40), (5, 35))`: passa por todas as chaves sem tranco. Aceita ponto: `(2, (0, 0, 40))`.
- `kfz`: igual, para distância e zoom.
- `pulso(t, t0, sobe, desce)`: pisca. `mola(t, t0)`: assenta balançando. `flutua(t)`: deriva quase imperceptível.
- `rnd(i)`: sorteio que dá sempre o mesmo número.

**Ritmo:** escolha a batida antes (100 BPM = uma a cada 0,6 s) e faça cada encaixe cair nela. Movimento de produto leva de 0,6 a 1,4 s. Mais rápido parece jogo; mais lento, defeito.

## As cenas que funcionam
### 1. Macro que vira produto
Comece tão perto que ninguém sabe o que é, com a luz correndo. Recue num movimento só. Está em `filmes/_novo.py`.

### 2. Vista explodida
Separe no eixo em que o produto foi montado, uma peça um pouco depois da outra:
```python
pecas = [p.tampa, p.vidro, p.placa, p.bateria, p.fundo]      # de cima para baixo; cada uma é um grupo na origem
def quadro(c, t):
    for i, g in enumerate(pecas):
        k = vai(t, 2 + i * .05, 3.2 + i * .05, 'chega') - vai(t, 5 + i * .05, 5.5 + i * .05, 'expo')
        poe(g, z=(len(pecas) / 2 - i) * 22 * k)
```
Aberto, gire uns 20 graus e deixe a luz passar. Feche mais rápido do que abriu, com um clique por peça. Com 15 peças, veja `abre_no_eixo` em `modelos/lente.py`.

### 3. Um produto vira outro
Uma linha de luz sobe; embaixo dela já é o próximo:
```python
zero = grupo('zero')
sai, entra = nasce(a.g, zero, some=True), nasce(b.g, zero)          # em monta()
z = -4 + 108 * vai(t, 3.3, 3.95, 'suave'); sai.pos(z); entra.pos(z)  # em quadro()
mostra(a.g, t < 3.95); mostra(b.g, t >= 3.3)
```
Serve também para uma peça nascer do nada: use só o `nasce`. Face chata e paralela ao corte (fundo de caixa, tampo) não acende, para não virar um clarão de um quadro; se quiser o clarão, `chapado=True`.

### 4. Raio X
```python
x = raio_x([p.corpo, p.tampa], p.g, 'x')       # só as cascas; o miolo fica como está
x.pos(kf(t, (2, -60), (3.5, 60)))              # o plano atravessa, em mm
```

### 5. Corte
```python
k = corte([p.corpo, p.base], p.g, 'y', c='#8e9196'); k.pos(kf(t, (2, -50), (3.4, 0)))
```
Passe só o que deve ser cortado. Mola, vidro e engrenagem inteiros no meio do corte ficam mais bonitos.

### 6. Abrir a caixa
Tampa sobe devagar (0,9 a 1,2 s), sai do quadro, a câmera olha de cima. Está em `filmes/exemplo.py`, de 12,3 s em diante.

### 7. Giro que emenda
`node 3d.mjs gira nome`. Para página de produto e anúncio em repetição.

### 8. Várias cores
```python
cores = [anodizado(c) for c in ('#2c2d31', '#7d8694', '#b8a58a')]
```
Crie uma cópia do produto para cada cor e troque com a linha de luz da cena 3, ou ponha todas lado a lado e ande com a câmera.

## Mapa antes de escrever
| segundo | o que se vê | o que se ouve | como vira a próxima |
|---|---|---|---|
| 0–1,8 | detalhe da tampa, luz correndo | ar subindo | a câmera recua |
| 1,8–4,8 | tampa desce e fecha | catraca, encaixe no 4,8 | o clique para o giro |
| 4,8–8 | produto inteiro, nome à esquerda | acorde longo | fim |

## Texto em cima do vídeo
O texto da campanha entra depois, por cima do mp4, com a skill `video-2-filme-particulas`, com `video-2-motion-curto` ou no editor da pessoa. Dentro do 3D fica só o que está impresso no produto.

## O que estraga
- Zoom seco a cada segundo. Corte só onde muda a ideia.
- Produto girando como frango no espeto, sem luz mudando.
- Câmera que gira e se afasta e sobe ao mesmo tempo, sem motivo.
- Tudo começar e acabar junto. Desencontre 0,03 a 0,08 s.

<!-- v1.0.0+85117b4606 -->
