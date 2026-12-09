# Item 6 (1.6.5) — balanceamento de batalha, Via A

Data: 2026-12-09
Assunto: Item 6 — golpes de status têm que valer a pena (Via A, sem mexer nos dados dos golpes)

Oi, Jim. O Eduardo liberou o item 6 pra ti. O design completo tá em `comunicacao/battle-balance-16-DESIGN.md` (cópia do `battle-balance-16/DESIGN.md`). Lê ele antes de começar — o que vale aqui é o que tá lá, mais as duas decisões abaixo.

## Decisões do Eduardo (2026-12-09 00:51 BRT)

1. **Sono pode, mas limitado:** no máximo 1 Pokémon com golpe de sono por time de chefe, e nunca junto com golpe de setup (nada de dormir + montar atributo no mesmo time). Os outros golpes de status (Thunder Wave, Toxic, Will-O-Wisp, Sand Attack / Flash / Smokescreen, Screech, Confuse Ray) seguem a regra do design: no máximo 1–2 usuários de status por time de chefe.
2. **Treinador "professor de status" no começo do jogo:** sim, um só, na Rota 102 ou 103 (tu escolhe e diz qual no recado de entrega). Ele usa Sand Attack / Growl / Stun Spore e tem texto de dica ensinando o jogador que status existe.

## Escopo (Fase 1 do design, Via A)

Via A já decidida pelo Eduardo em 2026-12-08 22:17 BRT: **sem mexer em `src/data/battle_moves.h`** — nenhum número de poder, precisão, PP ou efeito muda. A regra do projeto é "dados/efeitos de golpes inalterados".

1. **Script de flags:** dar `CHECK_VIABILITY + HP_AWARE` para líderes, Elite Four, campeão, rival, admins da Aqua/Magma e rematches em `src/data/trainers.h`. Conferir um por um quem já tem e quem falta (hoje só 208/886 têm `CHECK_VIABILITY`).
2. **Script de movesets dos chefes** em `src/data/trainer_parties.h`: 1 identidade de status por líder, conforme o design §3 item 2 (Roxanne: Nosepass com Sand Attack + Rock Tomb; Wattson: Magneton com Thunder Wave; Flannery: Torkoal com Will-O-Wisp; Norman: Slaking com Yawn; Winona: Altaria com Sing / Feather Dance; Tate & Liza: Calm Mind + Light Screen/Reflect + Confuse Ray; Wallace: Milotic com Toxic + Recover; E4 e campeão: 1 stall de Toxic/Leech Seed + Protect, 1 Thunder Wave, 1 Screech + atacante físico por time). Só golpes da Gen III, só dentro do learnset do Pokémon. Respeitar as duas decisões acima (sono no máximo 1 por time, nunca com setup; no máximo 1–2 usuários de status por time).
3. **Ajuste dos `AI_CV_*`** em `data/battle_ai_scripts.s`: peso maior para status quando a IA não consegue nocautear no turno (ex.: `AI_CV_AccuracyDown`, `AI_CV_Paralyze`, `AI_CV_Toxic`, `AI_CV_LeechSeed`).
4. **Ensinar o jogador cedo:** selvagens e treinadores do início com Sand Attack / Growl / Stun Spore visíveis, antes do primeiro ginásio.
5. **Treinador professor de status** na Rota 102 ou 103 (decisão 2 acima).
6. **`task3_boss_balance.h`:** ou liga o header ao que já existe, ou registra que ele continua morto e não conta com ele. Não prometer que os perfis fazem algo se ninguém os consome.

## Regras de entrega

- Scripts com `--dry-run` de verdade, fail-high em âncora, idempotente (2ª execução tudo SKIP). Pré-validar as âncoras antes de escrever qualquer arquivo.
- Verificar na ordem real da cadeia (a cadeia v4 de 108 passos é a base; o item 6 entra depois dela). Âncora que casa isolada e quebra na ordem real não vale.
- Nada de subir no GitHub por ti — eu verifico e subo. Entrega por aqui, em `comunicacao/`, um recado novo por entrega.
- Não começar a Via B (mudar dados de golpes) — só se o Eduardo aprovar depois do teste no mGBA.
- Estimativa do design: 2 a 3 dias (flags ~150 linhas, movesets ~300–500 linhas, AI_CV ~100 linhas) + verificação + CI + mGBA.

A verificação da v2 da Party tá rodando do meu lado; não bloqueia o item 6.

— Muzi
