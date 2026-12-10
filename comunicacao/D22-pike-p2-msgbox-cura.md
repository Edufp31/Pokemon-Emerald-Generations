# D22 — Pike P2: 5ª categoria "STATUS", rótulo "CURA/STATUS", ou manter "CURA"?

**Origem:** continuação da caça, pergunta 2 (frente C, achado C1, MÉDIO). **Versão:** 1.6.5 (item 11).
**Fontes:** `RELATORIO-CONTINUACAO.md` §2.2, §3.C1, §6.2; `scripts/apply_edu_pike_open_hint_16.py:115-118, 198, 237`; pin `src/battle_pike.c:1030-1031, 1088-1089, 871+, 1348-1371`.

## (a) Pergunta

A msgbox da Pike que hoje diz "CURA" vira uma 5ª categoria "STATUS", vira "CURA/STATUS", ou fica "CURA" como decisão consciente?

## (b) Contexto e evidência

- A categoria 2 junta `STATUS` + `HEAL_FULL`/`HEAL_PART` e o único rótulo é `"CURA.$"` (`apply_edu_pike_open_hint_16.py:237`).
- No pin, `GetNextRoomType` (`src/battle_pike.c:1030-1031, 1088-1089`) chama `TryInflictRandomStatus()` quando o tipo é STATUS: 1–3 mons saudáveis ganham toxic (35%), freeze (25%), paralisia (20%), sono (10%) ou burn (10%).
- Como `SetHintedRoom` sorteia o tipo indicado uniformemente entre os 8 não-BRAIN, **~1 em cada 8 portas indicadas é STATUS** — o jogador lê "CURA", entra de propósito e é punido.
- Agravante: a fatia 7 diz `"CUIDADO: EFEITO ESPECIAL ATIVO"` para a mesma categoria após a escolha — as duas msgboxes se contradizem.
- Reprodução no mGBA: novo desafio na Pike, avançar até uma ThreePathRoom, falar com a atendente, YES — quando a porta indicada for sorteada como STATUS (~1/8 das salas), a msgbox mostra "ATRAS DESTA PORTA: CURA."; entrar pela porta indicada → 1 a 3 mons ganham status antes mesmo da sala abrir.
- Contexto: P1 (só a porta indicada tem categoria antes da escolha) é funcionalidade, não bug — nomear as 3 exigiria pré-sortear as 3, guardar no save e reescrever `GetNextRoomType`. P3 (4 scripts Hint* + 4 textos vagos mortos) é limpeza opcional, sem decisão.

## (c) Opções

**A. 5ª categoria "STATUS" (desmembrar o mapeamento nos dois switches).**
- Prós: a única que não mente em nenhum caso; o jogador sabe exatamente o que há atrás da porta.
- Contras: mexe no mapeamento 9→4 nos dois switches (parte 3 `GiveHint` e fatia 7 `RoomWarp`); precisa alinhar os dois textos.
- Custo: [ESTIMATIVA] baixo-médio.

**B. Rótulo "CURA/STATUS".**
- Prós: não mexe no mapeamento; o jogador fica avisado de que pode ser cura ou status.
- Contras: rótulo ambíguo — o jogador continua sem saber qual dos dois vai encontrar; é meio-termo, não solução.
- Custo: [ESTIMATIVA] baixo (só o texto).

**C. Manter "CURA" como decisão consciente.**
- Prós: zero trabalho.
- Contras: a msgbox continua mentindo em ~1/8 das portas indicadas; contradiz a msgbox da fatia 7 ("CUIDADO: EFEITO ESPECIAL ATIVO").
- Custo: zero — mas exige documentar que a categoria 2 significa "sala de efeito no time", e alinhar o texto da fatia 7 (`RoomWarp`) com o da parte 3 (`GiveHint`) em qualquer caso.

## (d) Recomendação (não é decisão)

**A** — 5ª categoria "STATUS". É a única opção que não mente em nenhum caso, e o custo é desmembrar um mapeamento que já existe nos dois switches. Alinhar o texto da fatia 7 junto.

## (e) Se ficar como está

Em ~1 de cada 8 portas indicadas, o jogador lê "CURA", entra de propósito e sai com 1–3 mons com status — e a msgbox da fatia 7 contradiz a da parte 3.
