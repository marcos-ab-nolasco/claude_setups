---
name: mkt-8-placar
description: "Faz a conta antes de gravar e lê os números depois: quantas views precisa, o que está travando e se é para escalar, ajustar ou parar."
argument-hint: "[preço e meta, ou os números da semana]"
disable-model-invocation: true
---

# Placar

Todo número é **medido** (com origem e período) ou **chute** (e você diz qual teste o troca por medido). Sem dado não é zero: é "sem dado".

Leia `docs/marketing/oferta.md`, `formatos.csv`, os roteiros e `aprendizados.md`.

## Antes de gravar: a conta
```
vendas necessárias = meta de lucro ÷ margem por venda
visitas = vendas ÷ taxa de compra da página
views   = visitas ÷ taxa de view para visita
vídeos  = views ÷ MEDIANA de views da conta
horas   = vídeos × horas por vídeo
```
Peça o prazo da meta e leve as horas para o mesmo período. **Taxa que ninguém mediu:** faça a conta ao contrário. Com as horas que a pessoa tem, quantos vídeos e views saem, e que taxa de view até compra a meta exigiria? Mostre essa taxa exigida e o menor teste que a mede, em vez de escolher uma taxa.

Com taxa medida, faça três cenários: ruim, mediano, bom. Use a **mediana**, não a média: poucos vídeos concentram quase todas as views, e a média promete um vídeo que quase nunca acontece. Se nem o cenário bom cabe nas horas da pessoa, diga que esse canal sozinho não chega na meta e compare com a melhor alternativa para as mesmas horas, inclusive não fazer.

Depois escreva o teste em `docs/marketing/testes.md`, **antes** de publicar: hipótese, o que muda, quantos vídeos, prazo, número que aprova e número que **reprova**.

## Toda semana: a leitura
Cada link tem UTM própria, e a compra pergunta "onde nos conheceu?". Peça os números que faltarem; não estime no lugar deles.

Ache o **primeiro** ponto fraco, nesta ordem, e só mexa nele:
1. poucos ficam 3 s → gancho
2. ficam e largam → ponte ou assunto
3. assistem e não visitam → pedido, ou o público errado
4. visitam e não começam → página
5. começam e não chegam ao primeiro resultado → produto
6. usam e não pagam → oferta

Compare com o histórico da própria conta, na mesma idade de post; número de outra conta é referência, não meta. View alta sem visita é entretenimento: não conta como vitória. Execução ruim (áudio, atraso, link quebrado) não reprova a hipótese: refaça.

## Veredito, um por formato
- **ESCALAR:** bateu o número combinado. Refaça em até 48 h com situação e desfecho novos. Só ponha dinheiro no post que passou de 2× a mediana da conta **e** trouxe visita ou venda, usando o próprio post (`/mkt-7-trafego`).
- **AJUSTAR:** um ponto fraco claro. Muda uma coisa, com novo prazo.
- **PARAR:** bateu o número de reprovação. Sem "mais uma semana".
- **SEM DADO:** a amostra combinada não foi atingida. Diga quanto falta.

Diferença pequena com pouco tráfego é ruído: teste mudança grande ou não teste.

## Entregar
Uma tela: o número que importa (vendas ou primeiro uso) contra a meta, tabela de vereditos, o ponto fraco, **a única coisa a fazer nesta semana** e o que parar. Registre em `aprendizados.md`. Não suavize: se não está funcionando, a primeira frase diz isso, com o número.
