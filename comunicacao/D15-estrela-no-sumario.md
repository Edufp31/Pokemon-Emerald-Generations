# D15 — Estrela no Sumário: incluir ou manter só batalha + Party?

**Origem:** caça da 1.7, pergunta 15 (sem achado próprio — decisão de desenho). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` (pergunta 15; "Verificado e OK": "Sumário sem estrela por desenho (nem o vanilla tem)"; "Party sem mudança na 1.7 (só batalha)").

## (a) Pergunta

A estrela dourada de shiny vai também para a tela de Sumário, ou fica só na batalha e na Party?

## (b) Contexto e evidência

- A estrela existe hoje em **batalha** (placas, hook em `UpdateNickInHealthbox`) e na **Party** (v2 aprovada). No **Sumário não existe** — nem no vanilla.
- Evidência disponível é curta: o relatório só registra que é "por desenho (nem o vanilla tem)". [NÃO CONFIRMADO] onde exatamente a estrela seria desenhada no Sumário (posição, tile livre, conflito com nick/Lv/HP/status) — não há medição de tiles do Sumário nas fontes lidas; seria preciso medir antes de implementar.
- Não é bug: é uma decisão de desenho nova. A Party v2 já provou que a estrela fora da batalha é viável (4 âncoras 1x, cinza índice 2 medido, estrela preservada).

## (c) Opções

**A. Incluir a estrela dourada no Sumário.**
- Prós: consistência — shiny visível em batalha, Party e Sumário; o Sumário é onde o jogador inspeciona o mon.
- Contras: trabalho novo (medir tiles livres do Sumário, desenhar, testar); risco de colidir com nick/Lv/HP/status, como aconteceu nas placas.
- Custo: [ESTIMATIVA] médio (medição + implementação + teste no mGBA).

**B. Manter só batalha + Party.**
- Prós: zero trabalho; o Sumário continua como o vanilla (sem estrela).
- Contras: inconsistência — o jogador vê a estrela na Party e na batalha, mas não no Sumário.
- Custo: zero.

## (d) Recomendação (não é decisão)

**B** — manter só batalha + Party. É trabalho novo, não conserto, e o Sumário sem estrela é o comportamento do vanilla. Se o Edu quiser consistência total, **A** fica para a 1.8 com medição de tiles antes.

## (e) Se ficar como está

O Sumário continua sem estrela — como sempre foi, inclusive no vanilla.
