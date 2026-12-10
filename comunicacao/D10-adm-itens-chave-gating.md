# D10 — Adm: manter os 29 itens-chave (incluindo os de gating) ou excluir os de gating?

**Origem:** caça da 1.7, pergunta 10 (achado M-07). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §M-07; `scripts/apply_perfil_adm_17.py` (`GRANT_RANGES` "key items", `PATCHES[4]`, `AdmProfile_Grant()` em `src/new_game.c`).

## (a) Pergunta

O perfil Adm continua entregando os 29 itens-chave no nascimento, incluindo os que travam a história, ou os itens de gating saem do grant?

## (b) Contexto e evidência

- O grant entrega **todos os 29 itens-chave de Hoenn** no nascimento (`ITEM_MACH_BIKE`–`ITEM_DEVON_SCOPE`, 1x), incluindo itens que são o próprio gating da história. Lista conferida em `include/constants/items.h` + `src/data/items.h` (todos `POCKET_KEY_ITEMS`, 29/30 slots — o 30º seria o dummy `ITEM_10B` 267, pulado corretamente): `SS_TICKET` (265), `DEVON_GOODS` (269), `LETTER` (274), `EON_TICKET` (275), `RED_ORB` (276), `BLUE_ORB` (277), `SCANNER` (278), `GO_GOGGLES` (279), `METEORITE` (280), `ROOM_1_KEY`/`ROOM_2_KEY`/`ROOM_4_KEY`/`ROOM_6_KEY` (281–284), `STORAGE_KEY` (285), `ROOT_FOSSIL` (286) + `CLAW_FOSSIL` (287 — os dois; o jogo foi desenhado para o jogador escolher UM), `BASEMENT_KEY` (271), `OLD_ROD`/`GOOD_ROD`/`SUPER_ROD` (262–264, as 3 de uma vez), `MACH_BIKE` + `ACRO_BIKE` (259, 272).
- Por que é bug (o compile não pega): os event scripts da história assumem que o jogador **não** tem esses itens. `giveitem` de um item-chave já possuído falha (`VAR_RESULT = FALSE`); scripts que só setam a flag de "recebido" no caminho de sucesso podem repetir o evento para sempre (ex.: Mr. Stone tentando entregar `DEVON_GOODS` que o jogador já tem) ou pular etapas. `EON_TICKET`, `SS_TICKET`, `RED_ORB`/`BLUE_ORB` e os fósseis permitem sequence break (Southern Island, navio, os dois fósseis revividos).
- Nenhum softlock duro foi **provado** estaticamente — os eventos mais perigosos são flag-gated, não item-gated — mas **nenhum event script foi auditado com os itens pré-adquiridos**.
- Reprodução: novo jogo com nome `Adm` → abrir a bolsa (aba Key Items, 29 itens) → ir a Slateport e embarcar com `SS_TICKET` antes da história, ou falar com Mr. Stone em Rustboro com `DEVON_GOODS` já na bolsa.
- O perfil é intencionalmente "tudo" (decisão do Edu), mas o recorte atual não foi uma decisão explícita sobre esses itens.

## (c) Opções

**A. Excluir do grant os itens de gating.**
- Prós: fecha o sequence break; o perfil continua "tudo" no resto. Itens a excluir: `DEVON_GOODS`, `LETTER`, `SS_TICKET`, `EON_TICKET`, `RED_ORB`, `BLUE_ORB`, `SCANNER`, `METEORITE`, `GO_GOGGLES`, `BASEMENT_KEY`, chaves das salas, `STORAGE_KEY`, um dos dois fósseis.
- Contras: o Adm deixa de ter "tudo" no nascimento; quem testa com Adm precisa jogar a história para pegar esses itens.
- Custo: [ESTIMATIVA] baixo (lista + verificação).

**B. Manter os 29 e auditar os event scripts com os itens pré-adquiridos.**
- Prós: mantém o perfil "tudo"; descobre o comportamento real em cada evento.
- Contras: auditoria grande (Rustboro/Devon, Dewford/Steven, Slateport, Southern Island, Mt. Chimney, Abandoned Ship, Cave of Origin); cada evento problemático vira um conserto próprio.
- Custo: [ESTIMATIVA] alto.

**C. Manter os 29 e documentar como conhecido.**
- Prós: zero trabalho.
- Contras: sequence break e eventos repetidos continuam possíveis; quem testa com Adm pode travar a história sem saber por quê.
- Custo: zero.

## (d) Recomendação (não é decisão)

**A** — excluir os itens de gating do grant. O Adm é perfil de teste; quebrar a história no nascimento é pior do que não ter esses itens desde o início. Se o Edu quiser o "tudo" literal, a alternativa é **B**, nunca **C** sem aviso.

## (e) Se ficar como está

O Adm nasce com os 29 itens-chave; eventos de história podem repetir para sempre, pular etapas ou permitir sequence break — sem nenhum aviso ao jogador.
