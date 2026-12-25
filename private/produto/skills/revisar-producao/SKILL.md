---
name: revisar-producao
description: "Revisa se o código aguenta produção: retry, corrida, webhook, efeito e commit, deploy misto, migração, autorização, falha silenciosa, data e dinheiro. Use quando a mudança mexer em pagamento, webhook, job, migração, permissão ou dado de vários clientes, ou quando perguntarem se é seguro subir."
argument-hint: "[diff, fluxo ou área]"
---

# Revisar para produção

O código funciona no caminho feliz. A pergunta aqui é o que acontece na segunda vez, ao mesmo tempo, no meio do deploy e quando ninguém está olhando.

É relatório: conserte só com pedido. Nada de chamar provedor real, rodar migração ou testar em banco compartilhado.

## 1. Escolher as lentes
Alvo: o que o usuário deu; senão, o diff contra a base. Leia as instruções do projeto e liste cada **escrita**, **chamada externa**, **efeito** (mensagem, e-mail, evento, cache) e **leitura por id** do alvo. Cada item aponta para as lentes abaixo. Leia só as que se aplicam e diga quais pulou e por quê.

| O alvo tem | Leia |
|---|---|
| criar, cobrar, enviar, incrementar, job, webhook, API de terceiro | [repeticao-e-provedor.md](references/repeticao-e-provedor.md) |
| ler e depois gravar, limite, saldo, transação com efeito junto | [corrida-e-commit.md](references/corrida-e-commit.md) |
| migração, enum, payload de job, cache, token, API pública | [deploy-e-migracao.md](references/deploy-e-migracao.md) |
| id vindo de fora (cliente ou webhook), vários tenants, admin, ferramenta de IA/MCP | [autorizacao.md](references/autorizacao.md) |
| `except`/`catch` amplo, job, estado `pending` | [falha-silenciosa.md](references/falha-silenciosa.md) |
| valor em dinheiro, "hoje", mês, vencimento | [data-e-dinheiro.md](references/data-e-dinheiro.md) |

## 2. Provar cada suspeita
Siga o caminho do ponto de entrada até a linha, o efeito ou a resposta. Um chamador pode já proteger: busca é pista, não achado. **Só vira achado com o cenário concreto que quebra**, passo a passo. Use teste existente ou um teste local com dado sintético quando a leitura não decidir.

## 3. Relatar
Ordene: dinheiro, acesso a dado alheio, envio irreversível, perda de dado, resto.

| # | Local | Cenário que quebra | Quem sofre | Menor conserto | Teste que falta | Prova |
|---|---|---|---|---|---|---|

**Prova** é `reproduzido`, `lido no código` ou `suposição` (diga qual). Teste ausente não prova falha. Feche com: o que está protegido e por quê, o que não foi olhado e se dá para subir como está. Para virar tickets, sugira `/achados-em-tickets`.
