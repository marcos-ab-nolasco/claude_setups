---
name: contraexemplo
description: Tenta derrubar uma regra de negócio recebida pronta (ticket, áudio, planilha) antes ou depois de implementá-la, construindo um contraexemplo contra o invariante do domínio.
disable-model-invocation: true
---

Uma regra que chega pronta é uma **hipótese**, não um requisito. O trabalho aqui é falsificá-la: achar o **invariante** que ela tenta expressar e construir um **contraexemplo** onde os dois divergem. Implementar a regra fiel ao ticket e testá-la com variações do mesmo caso confirma a hipótese; nunca a testa.

Alvo em dois momentos, mesmo processo:

- **Pré**: só a regra existe. Saída é parecer sobre a regra.
- **Pós**: a regra já virou código numa branch. Saída inclui onde o código a codificou e qual teste a distingue do invariante.

Exemplo canônico, para quando um passo ficar abstrato: [`exemplo.md`](exemplo.md).

## 1. Fixar a regra

Transcrever a regra **nas palavras de quem mandou**, com fonte (ticket, mensagem, data). Em modo pós, localizar a função que a codifica e o diff contra o ponto fixo (`git diff <ponto>...HEAD`).

Pronto quando: a regra está escrita como fórmula sobre campos nomeados da fonte de dados, e cada campo foi conferido na fonte real (código instalado, schema, documento de origem), não presumido.

## 2. Nomear o invariante

O invariante é a restrição de fundo que a regra tenta satisfazer: lei, contrato, identidade contábil, limite do parceiro. Vem de fonte primária, `CONTEXT.md` e ADRs, nunca do ticket. Escrever como desigualdade ou equação sobre os mesmos campos.

Pronto quando: o invariante está escrito sem usar nenhuma palavra da regra. Sem invariante nomeável, parar e perguntar ao usuário: regra sem invariante não tem como ser revisada, só obedecida.

## 3. Condições de igualdade

Fazer a álgebra: em que condições a regra produz o mesmo número que o invariante? Listar cada condição. "Sempre" exige a derivação escrita.

Pronto quando: a lista existe e cada condição é um predicado checável sobre os campos (ex.: "nenhuma faixa reservada tem folga"), não uma frase vaga.

## 4. Construir o contraexemplo

Partir da fixture do caso real mais próximo e mudar **um** campo para sair das condições do passo 3. Calcular regra e invariante nessa entrada, com números. Repetir para cada condição listada.

Achado sem número não é achado. Entrada concreta, valor da regra, valor do invariante, e **quem perde**: a regra oferta a mais (risco operacional) ou a menos (negócio perdido). Severidade segue daí, sem inflar.

Pronto quando: cada condição do passo 3 tem um contraexemplo calculado, ou a derivação de que nenhum existe.

## 5. Auditar a fonte

Olhar a fonte de dados inteira, não só a coluna que o ticket apontou. Frequentemente o termo do invariante já vem impresso pronto (um total, um máximo, um saldo) e a regra o reconstrói de forma lossy a partir de colunas derivadas.

Pronto quando: para cada termo do invariante existe um campo primário identificado ou a confirmação de que ele precisa ser derivado.

## 6. Reportar

Um achado por contraexemplo, no formato:

- **Entrada**: a fixture alterada, campo a campo.
- **Regra dá** X, **invariante dá** Y, quem perde.
- **Teste que discrimina**: nome e asserção de um teste em que a regra e o invariante dão respostas diferentes. Em modo pós, confirmar que nenhum teste existente já o faz; se nenhum faz, a regra ainda não foi testada.
- **Fórmula fiel ao invariante**, se diferir da regra.

Fechar com um veredito: regra equivale ao invariante, regra é mais conservadora, ou regra erra para o lado perigoso. Correção só a pedido do usuário.
