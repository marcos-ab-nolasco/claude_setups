---
name: atacar-mudanca
description: "Tenta quebrar uma mudança pronta com testes adversariais locais e deixa como regressão os que valem. Não mexe no código de produção."
argument-hint: "[PR, branch ou arquivos; vazio usa o diff contra a base]"
disable-model-invocation: true
---

# Atacar a mudança

Prove que a mudança falha. **Ataque que o código aguentou também é resultado:** o objetivo é o mapa de onde ele segura e onde cede.

Você escreve só testes, mocks e fixtures, com dado sintético, e roda tudo local. O conserto é outro pedido.

## 1. Alvo e base verde
Alvo: o PR ou os arquivos dados; senão, o diff contra a branch base. Sem alvo, pergunte. Rode os testes existentes da área tocada. **Vermelho antes do ataque: pare e mostre**, porque não dá para separar achado de ambiente quebrado.

## 2. Plano de ataque
Do diff, liste os arquivos de produção, os contratos (schema, API, payload de job) e as promessas do ticket: cada promessa se ataca pela negação. Pule o que o autor já testou. Escolha até **10 ataques**, por impacto × probabilidade:

- **Limites:** zero, negativo, vazio, um, N+1, inteiro máximo, 29 de fevereiro, virada de mês no fuso local
- **Ausência:** opcional omitido, nulo, objeto vazio, campo que a API não mandou
- **Dinheiro:** centavo no arredondamento, soma das parcelas ≠ total, desconto > 100%, `0.1 + 0.2`
- **Dependência hostil:** 500, 429, timeout, JSON cortado, sucesso cuja resposta se perdeu
- **Repetição e corrida:** mesmo pedido duas vezes, webhook duplicado ou fora de ordem, job que morre no meio
- **Entrada hostil:** emoji, 10 mil caracteres, HTML e SQL em texto livre, número como texto
- **Estado inesperado:** enum desconhecido, referência órfã, sessão expirada, status "impossível"

O que é sagrado neste domínio (dinheiro, saúde, dado pessoal) define o que é crítico. Mostre o plano em até 15 linhas e siga.

## 3. Escrever e rodar
Siga as convenções de teste do projeto (pytest, vitest...). Um teste por ataque, com o nome da hipótese. Confirme que o runner **achou** cada um.

**O teste afirma o comportamento correto**, não o bug: se falha, é achado, e o mesmo teste vira a regressão depois do conserto.

- **QUEBROU:** o código falhou. Reduza à menor entrada que ainda quebra.
- **AGUENTOU:** passou.
- **INCONCLUSIVO:** o errado é o teste (mock, relógio, ambiente). Duas tentativas de arrumar e registra.

No máximo 3 rodadas: o plano e duas de aprofundamento no que quebrou.

## 4. Julgar
Para cada QUEBROU, faça a defesa: existe leitura em que isto é intencional (ticket, comentário, ADR)? Se existe, marque **contestável**. Gravidade: crítico (corrompe o sagrado), alto (quebra fluxo principal ou promessa), médio (caso de borda), baixo.

## 5. Entregar
- **AGUENTOU e cobre lacuna real:** o teste fica.
- **QUEBROU:** o teste fica, falhando, e você diz isso com clareza. Se o código já está na base, marque como falha esperada (`xfail`, `it.fails`) com o motivo.
- **Redundante ou inconclusivo:** apague os que você criou.

Relatório: placar, tabela `ataque | veredito | gravidade | menor repro | teste`, o que ficou fora do plano e por quê. Só commite com pedido. Para virar tickets, sugira `/achados-em-tickets`.
