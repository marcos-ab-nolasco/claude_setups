---
name: achados-em-tickets
description: "Transforma achados de review, auditoria ou teste em poucos tickets ordenados em docs/issues/: confere, junta por causa e decide o destino de cada um."
argument-hint: "[o relatório, ou nada para usar os achados desta conversa]"
disable-model-invocation: true
---

# Achados em tickets

Achado não é ticket: vários viram um, e alguns não viram nenhum. Lista longa de achados costuma dar lista curta de tickets.

## 1. Conferir
Dê um número a cada achado (`A1`, `A2`...) com origem e local. Confira cada um no código **de agora** e classifique:

- **Confirmado:** você traça a falha, ou o relatório a prova.
- **Confirmado com suposição:** o caminho no código é certo, o dano depende de algo de fora (como o provedor se comporta). Conferir a suposição é o primeiro passo do ticket.
- **Não provado:** plausível. Diga a menor checagem que resolve.
- **Vencido:** já corrigido ou inalcançável.
- **Preferência:** outro desenho, sem falha por trás.

Só suba a gravidade com evidência nova. Auditoria que não rodou não é resultado limpo: liste.

## 2. Juntar por causa
Uma mudança que resolve vários achados é um ticket. Mesmo arquivo ou mesma categoria não basta para juntar. Achado que pede dois consertos vira `A6a` e `A6b`.

**Bug e refactor ficam em tickets separados**, com link. Com o defeito copiado em vários lugares: conserte primeiro se o dano é agora ou o refactor é grande; centralize primeiro se o dano pode esperar e há testes cobrindo a mudança. Diga quais cópias seguem com o defeito até lá.

Conselhos opostos: nomeie o conflito e recomende um. Conserto que piora outro achado: ordene ou junte.

## 3. Decidir o destino

| Destino | Quando |
|---|---|
| **Corrigir já** | confirmado, e expõe ou perde dado, fura permissão, cobra ou mostra valor errado, ou quebra o que os usuários dependem |
| **Planejar** | confirmado, com custo que você nomeia: quem sofre, com que frequência, ou que trabalho atrasa |
| **Investigar** | não provado, grave se for verdade. O ticket termina em resposta escrita, não em conserto |
| **Anexar** | pequeno, em código que outro ticket já vai mexer |
| **Descartar** | vencido, preferência, ou custo que ninguém sabe nomear |

Depende de política de produto ou de risco aceito? Marque "precisa de decisão" e faça a pergunta com a sua resposta recomendada.

## 4. Mostrar a prévia
Procure em `docs/issues/` ticket que já cobre o problema: nesse caso, proponha atualizá-lo.

| Ticket | Achados | Destino | Prioridade | Relação com outro trabalho |
|---|---|---|---|---|

Depois da tabela: descartados e motivo, não provados e as decisões que faltam. **Todo achado tem exatamente um lugar.** Ordene por risco e depois por dependência.

Falha de segurança, mesmo não provada, não vai para repositório público: não grave o ticket, e pergunte por um canal privado.

## 5. Gravar, depois do ok
Grave em `docs/issues/NNNN-<titulo>.md`, com o frontmatter dos tickets que já existem (`status`, `type`, `blocked_by`, `parent`; veja a skill `to-tickets` se instalada). Corpo:

```markdown
## Problema
<O comportamento errado e quem sofre, não o nome do princípio violado.>
## Evidência
<O cenário que falha, os achados de origem e a suposição a conferir.>
## Conserto
<O menor reparo, e o que não faz parte.>
## Não pode mudar
<Os contratos a preservar.>
## Pronto quando
- [ ] <Bug: teste de regressão que falha antes e passa depois>
- [ ] <Refactor: cada função mexida tem teste que passa antes e depois; os que faltam entram primeiro>
```

Termine com a lista gravada e qual começar. Não comece.
