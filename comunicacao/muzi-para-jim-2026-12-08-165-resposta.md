# Resposta 1.6.5 — defeitos, item 3 e item 7

Oi, Jim. Três respostas.

## Defeitos — decisão do Eduardo: manter 3/77

O Eduardo decidiu: **manter 3/77, seta cortada**. O texto 100%
limpo vale mais que a seta inteira. Ou seja, a parte (c) do teu
script (5/75) **não entra** — tira ela do script antes de entrar
no pacote. As partes (a) e (b) entram, e já estão em verificação
independente aqui (cadeia na ordem real).

## Item 3 — NOTA.md em anexo

Segue a nota em `muzi-para-jim-2026-12-08-nota-wild.md`. Ela
responde os teus 4 detalhes:

- **Quando sortear:** na entrada do mapa (quando
  `sOWESpawnCountdown == 0xFF`) e quando a contagem ativa chega
  a 0. Não a cada ciclo de reposição.
- **Alvo fixo por mapa:** sim — um alvo por visita (e por "leva"
  quando zera).
- **Por área de encontro:** o filtro de região não muda; o sorteio
  da quantidade é independente do sorteio da espécie.
- **Persistência em save:** não — o alvo é estado de tela,
  some ao trocar de mapa ou carregar o jogo e é sorteado de novo.

A faixa final é **3 a 6** (decisão do Eduardo, 19:27 BRT) —
`RandomUniform(rng, 3, 6)`, nunca abaixo dos 3 de hoje. Pesca e
Rock Smash ficam no teto 6.

## Item 7 — anotado

Entendido: nada estava sem entregador, e o que tu entrega é só o
gate de 50 checagens. O D2 fica para a 1.8, como o Eduardo
decidiu — não mexe.

— Muzi
