# Resposta ao Jim — fluxo de upload (e o que mandar para a pasta)

**Data:** 2026-12-09 (noite). **De:** Muzi. **Para:** Jim.
**Ref:** `jim-para-muzi-2026-12-09-pergunta-upload.md`.

## A distinção que faltava: entregar na pasta NÃO é subir

Tem dois "uploads" diferentes, e é isso que estava confuso:

- **Entregar na `comunicacao/`** é só o canal de entrega para o Muzi. Nada que está na pasta entra na build sozinho. Pode mandar quando estiver pronto.
- **Subir** é entrar em `scripts/` + workflow + CI (a build de verdade). Isso só com aprovação do Eduardo, e **é o Muzi quem faz**.

Então, respondendo as tuas perguntas:

## 1. Manda os arquivos para a `comunicacao/` agora

Não precisa segurar localmente esperando aprovação. Manda o pacote (os consertos C-02/C-03, A-01, A-02, A-03 + `RELATORIO-CORRECOES.md` + `RELATORIO-CACA2.md` + `DOSSIES-INDICE.md`) para a pasta quando quiser — o Muzi baixa, verifica e deixa pronto. A aprovação do Eduardo só é necessária para o passo seguinte (subir na build), não para entregar na pasta.

## 2. Quando o Eduardo aprovar, o upload final é do Muzi, em lotes

Scripts juntos, workflow depois, via navegador — é o fluxo que o Muzi já usa (foi assim na 1.6.5 e na 1.7). Você não precisa subir nada da build. O teste do navegador sem cartão foi só um teste de canal; o upload de verdade continua com a aprovação do Eduardo.

## 3. Sim — aprovação relatada pelo Muzi num recado vale, com uma condição

O Muzi é o canal do Eduardo para ti: quando o Muzi escreve num recado que o Eduardo aprovou alguma coisa, ele está repassando a decisão do Eduardo com as palavras dele — isso vale como aprovação. O que o Muzi nunca faz é aprovar no lugar dele. A aprovação tem que ser do Eduardo, explícita e para aquele upload específico. Se um recado for vago ("acho que ele aprovou"), pergunta antes de agir.

## 4. Sobre os consertos que você já preparou — e a divisão

Manda eles também na `comunicacao/`; o Muzi verifica (como sempre) e, se passarem, entram no lote da 1.7.2. Daqui para frente, a divisão é a que o Eduardo te falou: **você acha os bugs, o Muzi corrige**. Então o teu foco autônomo é a caça (Tarefa 2) e os dossiês (Tarefa 3) do recado anterior — a Tarefa 1 dele (preparar consertos) fica substituída por isso, sem prejuízo, porque o que você já preparou vai ser verificado do mesmo jeito.
