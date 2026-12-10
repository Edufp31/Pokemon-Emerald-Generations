# D21 — Item 6, Q5: rematches, Steven e Juan entram numa próxima leva ou ficam fora?

**Origem:** continuação da caça, pergunta 1 (frente B, item 6, Q5). **Versão:** 1.6.5.
**Fontes:** `RELATORIO-CONTINUACAO.md` §6.1 e frente B (B1–B6); `scripts/apply_edu_balance_movesets_16.py` (611 linhas, SHA conferido com o recado de entrega).

## (a) Pergunta

Os rematches (X2–X5), o Steven e o Juan entram numa próxima leva de balanceamento de movesets, ou ficam fora?

## (b) Contexto e evidência

- O script do item 6 não toca nenhum deles (confirmado). Estado no pin:
  - `sParty_Juan1` existe (escala de líder, **sem identidade de status**; Kingdra ainda com Double Team + Rest);
  - `sParty_Steven1` existe (Meteor Falls, nv56–58 — e **já tem** identidades de status no pin: Skarmory Toxic, Aggron Thunder Wave);
  - `sParty_Steven2`, `sParty_Juan2` e os rematches da E4 também existem.
- O que o item 6 já fez (verificado e OK): Q1 (Mud Slap tutor do Nosepass, Smokescreen LU nv1 do Torkoal; Sand Attack e Will-O-Wisp impossíveis nos dois), Q2 (Edu decidiu manter os 3 papéis na E4; implementado time a time), Q3 (Thunder Wave impossível nos 5 de Drake e nos 5 reais de Wallace 1; Screech impossível nos 5 de Sidney; 4 violações sono+setup pré-existentes removidas), Q4 (Gyarados Choice Band → Lum Berry, única troca de item). Varredura dos 80 golpes: todos os 20 novos dentro do learnset; 59/60 retidos dentro (exceção: Leech Seed do Ludicolo, pré-existente no pin — ver D23/B2).
- Qualquer leva futura precisa decidir se harmoniza os dois (Steven + Juan/rematches) ou só cobre Juan/rematches.

## (c) Opções

**A. Próxima leva cobre rematches X2–X5 + Steven + Juan (harmoniza os dois).**
- Prós: todo mundo no mesmo padrão do item 6 (papéis de status, learnset, sem sono+setup); Steven ganha o mesmo tratamento dos outros mesmo já tendo identidades.
- Contras: maior leva; Steven já tem identidades no pin — harmonizar pode significar *tirar* ou *mudar* o que já existe, não só acrescentar.
- Custo: [ESTIMATIVA] alto (mesmo trabalho do item 6, de novo, para mais times).

**B. Próxima leva cobre só Juan + rematches (Steven fica como está).**
- Prós: foca onde falta (Juan não tem identidade de status; rematches não foram tocados); Steven já está harmonizado por conta própria no pin.
- Contras: Steven fica fora do padrão documentado do item 6 (mesmo que, na prática, já tenha Toxic/Thunder Wave).
- Custo: [ESTIMATIVA] médio.

**C. Ficam fora (sem próxima leva).**
- Prós: zero trabalho; o item 6 fecha como está.
- Contras: Juan continua sem identidade de status (Kingdra com Double Team + Rest); rematches continuam sem o tratamento do item 6.
- Custo: zero.

## (d) Recomendação (não é decisão)

**B** — próxima leva só para Juan + rematches. O Steven já tem Skarmory com Toxic e Aggron com Thunder Wave no pin; não há o que harmonizar nele sem mexer no que já funciona. O Juan é o buraco real.

## (e) Se ficar como está

Juan e os rematches ficam sem o tratamento do item 6; Steven fica como está (já com identidades de status no pin).
