#!/usr/bin/env python3
r"""R1 da 1.9: rebalanceamento de chefes contra o tipo Fada.

Aplica o rework DECIDIDO (``1.9/DECISOES-D12-D22.md`` + ``1.9/plano-
rebalanceamento.md`` §4.2 / ``1.9/ESCOPO-19.md`` §7.2) sobre a arvore
congelada 19b (ROM ``b9b94a8a...``). So troca GOLPES de parties fixas;
nenhuma especie, nenhum nivel, nenhum item, nenhum IV/EV muda. O level
cap NAO muda. O Steven NAO e mexido (D22, fica para depois do reteste).

Decisoes que autorizam cada mudanca (ver ``VERIFICACAO-R1.md``):

- D10/D12 — Brawly (ginasio 2): MANTER o acesso a Fada cedo e ACEITAR
  o ginasio mais facil. Brawly1 (+ variantes 1_2 e 1_3) NAO muda.
  Sem decisao para os rematches (Brawly2-5, BrawlyHard): NAO mudam.
- D10 (plano §1.2) — Drake: rework de golpes. Todo Dragao com golpe
  Dragao que da 0 contra Fada ganha cobertura Aco/Veneno (Iron Tail,
  Steel Wing) ou, quando a especie nao aprende Aco/Veneno (Kingdra,
  Huntail), Ice Beam neutro no lugar do golpe Dragao morto.
- D13 — Wally VR1-VR5: ajustes LEVES de golpes, sem trocar especies.
  Cada mon Fada ganha 1 STAB Fada (Moonblast/Play Rough, ambos no
  learnset F5 da especie e no nivel da party); a Altaria (Dragao/
  Voador, nao Fada) ganha Steel Wing onde havia slot de cobertura.
- D21 — Frontier Brains: mesmo rework leve de cobertura Fada, nas
  7 parties de ``sFrontierBrainsMons`` (``src/frontier_util.c``).
  As parties ``sParty_Anabel`` etc. de ``trainer_parties.h`` sao
  placeholders (Beldum Nv 5) e NAO sao as parties reais.

O que muda (2 arquivos, nada mais):

- ``src/data/trainer_parties.h``: 26 trocas de golpe
  (Drake 5, DrakeHard 4, Drake2 1, Wally VR1 3, VR2 4, VR3 3, VR4 3,
  VR5 3).
- ``src/frontier_util.c``: 6 trocas de golpe (7 slots: o Aggron do
  Noland aparece identico em Silver e Gold, conta 2).

O que NAO muda, por falta de decisao neste R1 (registrado em
``VERIFICACAO-R1.md``): Sidney (rework obrigatorio no plano §1.2,
fora do escopo desta tarefa), Winona/Juan/Tate&Liza/rivais/Zinnia/
Phoebe (rework leve no plano), Brawly2-5 + BrawlyHard, Wally
Petalburg/Mauville (fora de VR1-VR5), Steven (D22).

Precondicoes (fail-high, exit 2, nada escrito):

- Os 2 arquivos existem, sao UTF-8, LF.
- Cada golpe novo (``MOVE_MOONBLAST``, ``MOVE_PLAY_ROUGH``,
  ``MOVE_IRON_TAIL``, ``MOVE_STEEL_WING``, ``MOVE_ICE_BEAM``,
  ``MOVE_SLUDGE_BOMB``, ``MOVE_FLAMETHROWER``) existe em
  ``include/constants/moves.h``.
- Cada ancora aparece exatamente o numero esperado de vezes
  (``count``; padrao 1) OU o texto novo ja aparece esse numero
  de vezes (estado aplicado). Qualquer outro estado e invalido.

NOTA 2026-12-11 (reancoragem sobre a base 1.7.4+1.8 c/ mescla Mega):
a base ganhou golpes de status nos chefes (item 6) e pedras Mega
nos ases de lideres/E4, e 4 ancoras quebraram. Correcoes, sem mudar
o intento: DRAKE-FLYGON tem Screech (nao Signal Beam) — decisao
delegada: Iron Tail entra no lugar do Crunch (Sombrio 0,5x vs Fada,
sem STAB, slot mais fraco; Earthquake e STAB e Flamethrower e a
cobertura especial, Screech e o status do item 6 e fica);
DRAKE-KINGDRA tem Toxic/Protect (nao Rest/Sleep Talk) — troca so
Dragon Breath -> Ice Beam; DRAKE-SALAMENCE e DRAKEHARD-SALAMENCE
seguram Salamencite (moves iguais). As formas antigas continuam
aceitas via ALT_EDITS (state-aware, bloco exato).

Uso: apply_rebalanceamento_r1_chefs_19.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime o resumo antes/depois e sai 0 sem modificar nada.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.9, R1, depois do congelamento 19b.
  Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys
from pathlib import Path

# (id, arquivo, ancora antiga, texto novo, ocorrencias esperadas)
EDITS = [
    # ---- Drake (E4) — src/data/trainer_parties.h ----
    ("DRAKE-FLYGON", "src/data/trainer_parties.h",
     "    .lvl = 54,\n    .species = SPECIES_FLYGON,\n    .heldItem = ITEM_QUICK_CLAW,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_SCREECH, MOVE_CRUNCH}",
     "    .lvl = 54,\n    .species = SPECIES_FLYGON,\n    .heldItem = ITEM_QUICK_CLAW,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_SCREECH, MOVE_IRON_TAIL}", 1),
    ("DRAKE-ALTARIA", "src/data/trainer_parties.h",
     "    .lvl = 55,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_SHARP_BEAK,\n    .moves = {MOVE_SKY_ATTACK, MOVE_EARTHQUAKE, MOVE_DRAGON_DANCE, MOVE_DOUBLE_EDGE}",
     "    .lvl = 55,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_SHARP_BEAK,\n    .moves = {MOVE_SKY_ATTACK, MOVE_EARTHQUAKE, MOVE_DRAGON_DANCE, MOVE_STEEL_WING}", 1),
    ("DRAKE-HUNTAIL", "src/data/trainer_parties.h",
     "    .lvl = 53,\n    .species = SPECIES_HUNTAIL,\n    .heldItem = ITEM_PETAYA_BERRY,\n    .moves = {MOVE_BODY_SLAM, MOVE_CRUNCH, MOVE_HYDRO_PUMP, MOVE_CONFUSE_RAY}",
     "    .lvl = 53,\n    .species = SPECIES_HUNTAIL,\n    .heldItem = ITEM_PETAYA_BERRY,\n    .moves = {MOVE_BODY_SLAM, MOVE_ICE_BEAM, MOVE_HYDRO_PUMP, MOVE_CONFUSE_RAY}", 1),
    ("DRAKE-KINGDRA", "src/data/trainer_parties.h",
     "    .lvl = 55,\n    .species = SPECIES_KINGDRA,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_TOXIC, MOVE_PROTECT, MOVE_SURF, MOVE_DRAGON_BREATH}",
     "    .lvl = 55,\n    .species = SPECIES_KINGDRA,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_TOXIC, MOVE_PROTECT, MOVE_SURF, MOVE_ICE_BEAM}", 1),
    ("DRAKE-SALAMENCE", "src/data/trainer_parties.h",
     "    .lvl = 56,\n    .species = SPECIES_SALAMENCE,\n    .heldItem = ITEM_SALAMENCITE,\n    .moves = {MOVE_FLAMETHROWER, MOVE_DRAGON_CLAW, MOVE_ROCK_SLIDE, MOVE_CRUNCH}",
     "    .lvl = 56,\n    .species = SPECIES_SALAMENCE,\n    .heldItem = ITEM_SALAMENCITE,\n    .moves = {MOVE_FLAMETHROWER, MOVE_IRON_TAIL, MOVE_ROCK_SLIDE, MOVE_CRUNCH}", 1),
    # ---- DrakeHard ----
    # NOTA: a Altaria Nv 63 do DrakeHard e byte-identica a Altaria Nv 63
    # do WinonaHard (fora do escopo); a ancora inclui o bloco do Shelgon
    # que a precede no DrakeHard, e esta edicao roda ANTES da do Shelgon.
    # O 6o campo (new_check) e o estado FINAL combinado (Shelgon ja com
    # Flamethrower + Altaria com Steel Wing), usado pelo --check/round-
    # trip; a aplicacao escreve o estado intermediario (Shelgon antigo).
    ("DRAKEHARD-ALTARIA", "src/data/trainer_parties.h",
     "    .species = SPECIES_SHELGON,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_DRAGON_CLAW, MOVE_DOUBLE_EDGE, MOVE_ROCK_SLIDE, MOVE_PROTECT}\n    },\n    {\n    .iv = 255,\n    .lvl = 63,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_DRAGON_CLAW, MOVE_FLAMETHROWER, MOVE_ICE_BEAM, MOVE_DRAGON_DANCE}",
     "    .species = SPECIES_SHELGON,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_DRAGON_CLAW, MOVE_DOUBLE_EDGE, MOVE_ROCK_SLIDE, MOVE_PROTECT}\n    },\n    {\n    .iv = 255,\n    .lvl = 63,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_STEEL_WING, MOVE_FLAMETHROWER, MOVE_ICE_BEAM, MOVE_DRAGON_DANCE}", 1,
     "    .species = SPECIES_SHELGON,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_FLAMETHROWER, MOVE_DOUBLE_EDGE, MOVE_ROCK_SLIDE, MOVE_PROTECT}\n    },\n    {\n    .iv = 255,\n    .lvl = 63,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_STEEL_WING, MOVE_FLAMETHROWER, MOVE_ICE_BEAM, MOVE_DRAGON_DANCE}"),
    ("DRAKEHARD-SHELGON", "src/data/trainer_parties.h",
     "    .lvl = 63,\n    .species = SPECIES_SHELGON,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_DRAGON_CLAW, MOVE_DOUBLE_EDGE, MOVE_ROCK_SLIDE, MOVE_PROTECT}",
     "    .lvl = 63,\n    .species = SPECIES_SHELGON,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_FLAMETHROWER, MOVE_DOUBLE_EDGE, MOVE_ROCK_SLIDE, MOVE_PROTECT}", 1),
    ("DRAKEHARD-FLYGON", "src/data/trainer_parties.h",
     "    .lvl = 64,\n    .species = SPECIES_FLYGON,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_EARTHQUAKE, MOVE_DRAGON_CLAW, MOVE_FIRE_BLAST, MOVE_CRUNCH}",
     "    .lvl = 64,\n    .species = SPECIES_FLYGON,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_EARTHQUAKE, MOVE_IRON_TAIL, MOVE_FIRE_BLAST, MOVE_CRUNCH}", 1),
    ("DRAKEHARD-SALAMENCE", "src/data/trainer_parties.h",
     "    .lvl = 65,\n    .species = SPECIES_SALAMENCE,\n    .heldItem = ITEM_SALAMENCITE,\n    .moves = {MOVE_DRAGON_CLAW, MOVE_DOUBLE_EDGE, MOVE_EARTHQUAKE, MOVE_DRAGON_DANCE}",
     "    .lvl = 65,\n    .species = SPECIES_SALAMENCE,\n    .heldItem = ITEM_SALAMENCITE,\n    .moves = {MOVE_IRON_TAIL, MOVE_DOUBLE_EDGE, MOVE_EARTHQUAKE, MOVE_DRAGON_DANCE}", 1),
    # ---- Drake2 (rematch) ----
    ("DRAKE2-SCEPTILE", "src/data/trainer_parties.h",
     "    .lvl = 72,\n    .species = SPECIES_SCEPTILE,\n    .heldItem = ITEM_PETAYA_BERRY,\n    .evs = {0, 0, 0, 252, 252, 0},\n    .moves = {MOVE_LEAF_BLADE, MOVE_DRAGON_CLAW, MOVE_THUNDER_PUNCH, MOVE_ENDURE}",
     "    .lvl = 72,\n    .species = SPECIES_SCEPTILE,\n    .heldItem = ITEM_PETAYA_BERRY,\n    .evs = {0, 0, 0, 252, 252, 0},\n    .moves = {MOVE_LEAF_BLADE, MOVE_IRON_TAIL, MOVE_THUNDER_PUNCH, MOVE_ENDURE}", 1),
    # ---- Wally VR1 ----
    ("WALLY-VR1-AZUMARILL", "src/data/trainer_parties.h",
     "    .lvl = 48,\n    .species = SPECIES_AZUMARILL,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_SURF, MOVE_DOUBLE_EDGE, MOVE_SUPERPOWER, MOVE_ICE_BEAM}",
     "    .lvl = 48,\n    .species = SPECIES_AZUMARILL,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_SURF, MOVE_PLAY_ROUGH, MOVE_SUPERPOWER, MOVE_ICE_BEAM}", 1),
    ("WALLY-VR1-ALTARIA", "src/data/trainer_parties.h",
     "    .lvl = 49,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_SHARP_BEAK,\n    .moves = {MOVE_AERIAL_ACE, MOVE_EARTHQUAKE, MOVE_FIRE_BLAST, MOVE_DRAGON_DANCE}",
     "    .lvl = 49,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_SHARP_BEAK,\n    .moves = {MOVE_AERIAL_ACE, MOVE_EARTHQUAKE, MOVE_STEEL_WING, MOVE_DRAGON_DANCE}", 1),
    ("WALLY-VR1-GARDEVOIR", "src/data/trainer_parties.h",
     "    .lvl = 50,\n    .species = SPECIES_GARDEVOIR,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_PSYCHIC, MOVE_THUNDERBOLT, MOVE_CALM_MIND, MOVE_DOUBLE_TEAM}",
     "    .lvl = 50,\n    .species = SPECIES_GARDEVOIR,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_PSYCHIC, MOVE_THUNDERBOLT, MOVE_CALM_MIND, MOVE_MOONBLAST}", 1),
    # ---- Wally VR2 ----
    ("WALLY-VR2-MAWILE", "src/data/trainer_parties.h",
     "    .lvl = 55,\n    .species = SPECIES_MAWILE,\n    .heldItem = ITEM_QUICK_CLAW,\n    .moves = {MOVE_SWORDS_DANCE, MOVE_BATON_PASS, MOVE_METEOR_MASH, MOVE_BATON_PASS}",
     "    .lvl = 55,\n    .species = SPECIES_MAWILE,\n    .heldItem = ITEM_QUICK_CLAW,\n    .moves = {MOVE_SWORDS_DANCE, MOVE_BATON_PASS, MOVE_METEOR_MASH, MOVE_PLAY_ROUGH}", 1),
    ("WALLY-VR2-AZUMARILL", "src/data/trainer_parties.h",
     "    .lvl = 56,\n    .species = SPECIES_AZUMARILL,\n    .heldItem = ITEM_MYSTIC_WATER,\n    .moves = {MOVE_SURF, MOVE_DOUBLE_EDGE, MOVE_SUPERPOWER, MOVE_ICE_BEAM}",
     "    .lvl = 56,\n    .species = SPECIES_AZUMARILL,\n    .heldItem = ITEM_MYSTIC_WATER,\n    .moves = {MOVE_SURF, MOVE_PLAY_ROUGH, MOVE_SUPERPOWER, MOVE_ICE_BEAM}", 1),
    ("WALLY-VR2-ALTARIA", "src/data/trainer_parties.h",
     "    .lvl = 56,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_SHARP_BEAK,\n    .moves = {MOVE_AERIAL_ACE, MOVE_EARTHQUAKE, MOVE_FIRE_BLAST, MOVE_DRAGON_DANCE}",
     "    .lvl = 56,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_SHARP_BEAK,\n    .moves = {MOVE_AERIAL_ACE, MOVE_EARTHQUAKE, MOVE_STEEL_WING, MOVE_DRAGON_DANCE}", 1),
    ("WALLY-VR2-GARDEVOIR", "src/data/trainer_parties.h",
     "    .lvl = 57,\n    .species = SPECIES_GARDEVOIR,\n    .heldItem = ITEM_LEFTOVERS,\n    .moves = {MOVE_FIRE_PUNCH, MOVE_THUNDER_PUNCH, MOVE_ICE_PUNCH, MOVE_CALM_MIND}",
     "    .lvl = 57,\n    .species = SPECIES_GARDEVOIR,\n    .heldItem = ITEM_LEFTOVERS,\n    .moves = {MOVE_FIRE_PUNCH, MOVE_THUNDER_PUNCH, MOVE_MOONBLAST, MOVE_CALM_MIND}", 1),
    # ---- Wally VR3 ----
    ("WALLY-VR3-MAWILE", "src/data/trainer_parties.h",
     "    .lvl = 60,\n    .species = SPECIES_MAWILE,\n    .heldItem = ITEM_QUICK_CLAW,\n    .moves = {MOVE_SWORDS_DANCE, MOVE_CRUNCH, MOVE_METEOR_MASH, MOVE_BATON_PASS}",
     "    .lvl = 60,\n    .species = SPECIES_MAWILE,\n    .heldItem = ITEM_QUICK_CLAW,\n    .moves = {MOVE_SWORDS_DANCE, MOVE_PLAY_ROUGH, MOVE_METEOR_MASH, MOVE_BATON_PASS}", 1),
    ("WALLY-VR3-AZUMARILL", "src/data/trainer_parties.h",
     "    .lvl = 61,\n    .species = SPECIES_AZUMARILL,\n    .heldItem = ITEM_BLACK_BELT,\n    .moves = {MOVE_SURF, MOVE_DOUBLE_EDGE, MOVE_SUPERPOWER, MOVE_ICE_BEAM}",
     "    .lvl = 61,\n    .species = SPECIES_AZUMARILL,\n    .heldItem = ITEM_BLACK_BELT,\n    .moves = {MOVE_SURF, MOVE_PLAY_ROUGH, MOVE_SUPERPOWER, MOVE_ICE_BEAM}", 1),
    ("WALLY-VR3-GARDEVOIR", "src/data/trainer_parties.h",
     "    .lvl = 62,\n    .species = SPECIES_GARDEVOIR,\n    .heldItem = ITEM_LEFTOVERS,\n    .moves = {MOVE_PSYCHIC, MOVE_THUNDERBOLT, MOVE_CALM_MIND, MOVE_PROTECT}",
     "    .lvl = 62,\n    .species = SPECIES_GARDEVOIR,\n    .heldItem = ITEM_LEFTOVERS,\n    .moves = {MOVE_PSYCHIC, MOVE_THUNDERBOLT, MOVE_CALM_MIND, MOVE_MOONBLAST}", 1),
    # ---- Wally VR4 ----
    ("WALLY-VR4-GRANBULL", "src/data/trainer_parties.h",
     "    .lvl = 66,\n    .species = SPECIES_GRANBULL,\n    .heldItem = ITEM_SILK_SCARF,\n    .moves = {MOVE_DOUBLE_EDGE, MOVE_CRUNCH, MOVE_IRON_TAIL, MOVE_HEAL_BELL}",
     "    .lvl = 66,\n    .species = SPECIES_GRANBULL,\n    .heldItem = ITEM_SILK_SCARF,\n    .moves = {MOVE_DOUBLE_EDGE, MOVE_PLAY_ROUGH, MOVE_IRON_TAIL, MOVE_HEAL_BELL}", 1),
    ("WALLY-VR4-AZUMARILL", "src/data/trainer_parties.h",
     "    .lvl = 67,\n    .species = SPECIES_AZUMARILL,\n    .heldItem = ITEM_BLACK_BELT,\n    .moves = {MOVE_SURF, MOVE_DOUBLE_EDGE, MOVE_SUPERPOWER, MOVE_ICE_BEAM}",
     "    .lvl = 67,\n    .species = SPECIES_AZUMARILL,\n    .heldItem = ITEM_BLACK_BELT,\n    .moves = {MOVE_SURF, MOVE_PLAY_ROUGH, MOVE_SUPERPOWER, MOVE_ICE_BEAM}", 1),
    ("WALLY-VR4-GARDEVOIR", "src/data/trainer_parties.h",
     "    .lvl = 67,\n    .species = SPECIES_GARDEVOIR,\n    .heldItem = ITEM_SALAC_BERRY,\n    .moves = {MOVE_PSYCHIC, MOVE_THUNDERBOLT, MOVE_CALM_MIND, MOVE_ICE_PUNCH}",
     "    .lvl = 67,\n    .species = SPECIES_GARDEVOIR,\n    .heldItem = ITEM_SALAC_BERRY,\n    .moves = {MOVE_PSYCHIC, MOVE_THUNDERBOLT, MOVE_CALM_MIND, MOVE_MOONBLAST}", 1),
    # ---- Wally VR5 ----
    ("WALLY-VR5-CLEFABLE", "src/data/trainer_parties.h",
     "    .lvl = 72,\n    .species = SPECIES_CLEFABLE,\n    .heldItem = ITEM_WIKI_BERRY,\n    .moves = {MOVE_BODY_SLAM, MOVE_METEOR_MASH, MOVE_FOLLOW_ME, MOVE_TOXIC}",
     "    .lvl = 72,\n    .species = SPECIES_CLEFABLE,\n    .heldItem = ITEM_WIKI_BERRY,\n    .moves = {MOVE_MOONBLAST, MOVE_METEOR_MASH, MOVE_FOLLOW_ME, MOVE_TOXIC}", 1),
    ("WALLY-VR5-AZUMARILL", "src/data/trainer_parties.h",
     "    .lvl = 73,\n    .species = SPECIES_AZUMARILL,\n    .heldItem = ITEM_WHITE_HERB,\n    .moves = {MOVE_IRON_TAIL, MOVE_DOUBLE_EDGE, MOVE_SUPERPOWER, MOVE_HYDRO_PUMP}",
     "    .lvl = 73,\n    .species = SPECIES_AZUMARILL,\n    .heldItem = ITEM_WHITE_HERB,\n    .moves = {MOVE_IRON_TAIL, MOVE_PLAY_ROUGH, MOVE_SUPERPOWER, MOVE_HYDRO_PUMP}", 1),
    ("WALLY-VR5-GARDEVOIR", "src/data/trainer_parties.h",
     "    .lvl = 73,\n    .species = SPECIES_GARDEVOIR,\n    .heldItem = ITEM_LUM_BERRY,\n    .moves = {MOVE_PSYCHIC, MOVE_THUNDERBOLT, MOVE_CALM_MIND, MOVE_FIRE_PUNCH}",
     "    .lvl = 73,\n    .species = SPECIES_GARDEVOIR,\n    .heldItem = ITEM_LUM_BERRY,\n    .moves = {MOVE_PSYCHIC, MOVE_THUNDERBOLT, MOVE_CALM_MIND, MOVE_MOONBLAST}", 1),
    # ---- Frontier Brains — src/frontier_util.c ----
    ("BRAIN-ANABEL-LATIOS", "src/frontier_util.c",
     "                .species = SPECIES_LATIOS,\n                .heldItem = ITEM_LEFTOVERS,\n                .fixedIV = MAX_PER_STAT_IVS,\n                .nature = NATURE_MODEST,\n                .evs = {6, 0, 0, 252, 252, 0},\n                .moves = {MOVE_ICE_BEAM, MOVE_LUSTER_PURGE, MOVE_RECOVER, MOVE_DRAGON_CLAW},",
     "                .species = SPECIES_LATIOS,\n                .heldItem = ITEM_LEFTOVERS,\n                .fixedIV = MAX_PER_STAT_IVS,\n                .nature = NATURE_MODEST,\n                .evs = {6, 0, 0, 252, 252, 0},\n                .moves = {MOVE_ICE_BEAM, MOVE_LUSTER_PURGE, MOVE_RECOVER, MOVE_STEEL_WING},", 1),
    ("BRAIN-TUCKER-SALAMENCE", "src/frontier_util.c",
     "                .species = SPECIES_SALAMENCE,\n                .heldItem = ITEM_LUM_BERRY,\n                .fixedIV = 20,\n                .nature = NATURE_ADAMANT,\n                .evs = {106, 0, 0, 152, 252, 0},\n                .moves = {MOVE_EARTHQUAKE, MOVE_FIRE_BLAST, MOVE_DRAGON_CLAW, MOVE_HYDRO_PUMP},",
     "                .species = SPECIES_SALAMENCE,\n                .heldItem = ITEM_LUM_BERRY,\n                .fixedIV = 20,\n                .nature = NATURE_ADAMANT,\n                .evs = {106, 0, 0, 152, 252, 0},\n                .moves = {MOVE_EARTHQUAKE, MOVE_FIRE_BLAST, MOVE_IRON_TAIL, MOVE_HYDRO_PUMP},", 1),
    ("BRAIN-SPENSER-CROBAT", "src/frontier_util.c",
     "                .species = SPECIES_CROBAT,\n                .heldItem = ITEM_BRIGHT_POWDER,\n                .fixedIV = 16,\n                .nature = NATURE_ADAMANT,\n                .evs = {152, 0, 0, 152, 100, 106},\n                .moves = {MOVE_CONFUSE_RAY, MOVE_DOUBLE_TEAM, MOVE_TOXIC, MOVE_FLY},",
     "                .species = SPECIES_CROBAT,\n                .heldItem = ITEM_BRIGHT_POWDER,\n                .fixedIV = 16,\n                .nature = NATURE_ADAMANT,\n                .evs = {152, 0, 0, 152, 100, 106},\n                .moves = {MOVE_CONFUSE_RAY, MOVE_SLUDGE_BOMB, MOVE_TOXIC, MOVE_FLY},", 1),
    ("BRAIN-GRETA-UMBREON", "src/frontier_util.c",
     "                .species = SPECIES_UMBREON,\n                .heldItem = ITEM_LEFTOVERS,\n                .fixedIV = 20,\n                .nature = NATURE_CALM,\n                .evs = {152, 0, 100, 0, 152, 106},\n                .moves = {MOVE_BODY_SLAM, MOVE_CONFUSE_RAY, MOVE_PSYCHIC, MOVE_FAINT_ATTACK},",
     "                .species = SPECIES_UMBREON,\n                .heldItem = ITEM_LEFTOVERS,\n                .fixedIV = 20,\n                .nature = NATURE_CALM,\n                .evs = {152, 0, 100, 0, 152, 106},\n                .moves = {MOVE_BODY_SLAM, MOVE_CONFUSE_RAY, MOVE_PSYCHIC, MOVE_IRON_TAIL},", 1),
    ("BRAIN-NOLAND-AGGRON", "src/frontier_util.c",
     "                .moves = {MOVE_THUNDERBOLT, MOVE_PROTECT, MOVE_SOLAR_BEAM, MOVE_DRAGON_CLAW},",
     "                .moves = {MOVE_THUNDERBOLT, MOVE_PROTECT, MOVE_SOLAR_BEAM, MOVE_IRON_TAIL},", 2),
    ("BRAIN-LUCY-DRAGONITE", "src/frontier_util.c",
     "                .species = SPECIES_DRAGONITE,\n                .heldItem = ITEM_LUM_BERRY,\n                .fixedIV = MAX_PER_STAT_IVS,\n                .nature = NATURE_ADAMANT,\n                .evs = {252, 6, 0, 0, 0, 252},\n                .moves = {MOVE_DRAGON_DANCE, MOVE_EARTHQUAKE, MOVE_OUTRAGE, MOVE_DYNAMIC_PUNCH},",
     "                .species = SPECIES_DRAGONITE,\n                .heldItem = ITEM_LUM_BERRY,\n                .fixedIV = MAX_PER_STAT_IVS,\n                .nature = NATURE_ADAMANT,\n                .evs = {252, 6, 0, 0, 0, 252},\n                .moves = {MOVE_DRAGON_DANCE, MOVE_EARTHQUAKE, MOVE_IRON_TAIL, MOVE_DYNAMIC_PUNCH},", 1),
]

# Formas ANTIGAS aceitas (base pre-status/pre-Mega, arvore 19b):
# id -> [(ancora antiga, texto novo correspondente)]. A forma atual
# (EDITS) e a da base 1.7.4+1.8 com mescla Mega; a antiga continua
# aplicavel e cai no mesmo intento (cobertura vs Fada), preservando
# o que aquela base tinha. Ver nota 2026-12-11 no docstring.
ALT_EDITS = {
    # Flygon antigo (sem Screech): Signal Beam -> Iron Tail, como o
    # plano original; na base atual o Iron Tail entra no lugar do
    # Crunch e o Screech (status, item 6) fica.
    "DRAKE-FLYGON": [(
        "    .lvl = 54,\n    .species = SPECIES_FLYGON,\n    .heldItem = ITEM_QUICK_CLAW,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_SIGNAL_BEAM, MOVE_CRUNCH}",
        "    .lvl = 54,\n    .species = SPECIES_FLYGON,\n    .heldItem = ITEM_QUICK_CLAW,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_IRON_TAIL, MOVE_CRUNCH}")],
    # Kingdra antigo (Rest/Sleep Talk): Dragon Breath -> Ice Beam;
    # na base atual mantem Toxic/Protect e troca o mesmo slot.
    "DRAKE-KINGDRA": [(
        "    .lvl = 55,\n    .species = SPECIES_KINGDRA,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_REST, MOVE_SLEEP_TALK, MOVE_SURF, MOVE_DRAGON_BREATH}",
        "    .lvl = 55,\n    .species = SPECIES_KINGDRA,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_REST, MOVE_SLEEP_TALK, MOVE_SURF, MOVE_ICE_BEAM}")],
    # Salamence sem pedra Mega (item antigo).
    "DRAKE-SALAMENCE": [(
        "    .lvl = 56,\n    .species = SPECIES_SALAMENCE,\n    .heldItem = ITEM_LEFTOVERS,\n    .moves = {MOVE_FLAMETHROWER, MOVE_DRAGON_CLAW, MOVE_ROCK_SLIDE, MOVE_CRUNCH}",
        "    .lvl = 56,\n    .species = SPECIES_SALAMENCE,\n    .heldItem = ITEM_LEFTOVERS,\n    .moves = {MOVE_FLAMETHROWER, MOVE_IRON_TAIL, MOVE_ROCK_SLIDE, MOVE_CRUNCH}")],
    "DRAKEHARD-SALAMENCE": [(
        "    .lvl = 65,\n    .species = SPECIES_SALAMENCE,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_DRAGON_CLAW, MOVE_DOUBLE_EDGE, MOVE_EARTHQUAKE, MOVE_DRAGON_DANCE}",
        "    .lvl = 65,\n    .species = SPECIES_SALAMENCE,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_IRON_TAIL, MOVE_DOUBLE_EDGE, MOVE_EARTHQUAKE, MOVE_DRAGON_DANCE}")],
}

NEW_MOVES = ["MOVE_MOONBLAST", "MOVE_PLAY_ROUGH", "MOVE_IRON_TAIL",
             "MOVE_STEEL_WING", "MOVE_ICE_BEAM", "MOVE_SLUDGE_BOMB",
             "MOVE_FLAMETHROWER"]


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(repo):
    files = {}
    for rel in sorted({e[1] for e in EDITS} | {"include/constants/moves.h"}):
        p = Path(repo) / rel
        if not p.is_file():
            print(f"R1: FAIL — arquivo ausente: {rel}", file=sys.stderr)
            sys.exit(2)
        data = p.read_bytes()
        if b"\r\n" in data:
            print(f"R1: FAIL — CRLF em {rel}", file=sys.stderr)
            sys.exit(2)
        try:
            files[rel] = data.decode("utf-8")
        except UnicodeDecodeError:
            print(f"R1: FAIL — nao UTF-8: {rel}", file=sys.stderr)
            sys.exit(2)
    return files


def check_preconditions(repo, files):
    moves_h = files["include/constants/moves.h"]
    for mv in NEW_MOVES:
        if f"#define {mv} " not in moves_h:
            print(f"R1: FAIL — golpe novo ausente em moves.h: {mv}", file=sys.stderr)
            sys.exit(2)


def variants(edit):
    """[(old, new, new_check)] — forma atual (base 1.8) + formas
    antigas aceitas de ALT_EDITS. Cada variante e um bloco exato e
    completo (nivel+especie+item+moves): aceitar a forma antiga nao
    enfraquece a checagem, so reconhece a base anterior."""
    edit_id, rel, old, new, count = edit[:5]
    # new_check (6o campo, quando presente) e o texto do estado
    # final; new e o texto escrito na aplicacao (podem diferir
    # quando duas edicoes se encadeiam na mesma regiao).
    new_check = edit[5] if len(edit) > 5 else new
    return [(old, new, new_check)] + [(o, n, n) for o, n in ALT_EDITS.get(edit_id, [])]


def state(files):
    """Retorna (pendentes, aplicados, invalidos).
    pendentes: [(id, indice_da_variante)]; aplicados: [id]."""
    pending, applied, invalid = [], [], []
    for edit in EDITS:
        edit_id, rel, count = edit[0], edit[1], edit[4]
        text = files[rel]
        vs = variants(edit)
        olds = [text.count(v[0]) for v in vs]
        news = [text.count(v[2]) for v in vs]
        pend = [i for i in range(len(vs))
                if olds[i] == count and sum(olds) == count and sum(news) == 0]
        appl = [i for i in range(len(vs))
                if news[i] == count and sum(news) == count and sum(olds) == 0]
        if len(pend) == 1:
            pending.append((edit_id, pend[0]))
        elif len(appl) == 1:
            applied.append(edit_id)
        else:
            invalid.append((edit_id, tuple(olds), tuple(news), count))
    return pending, applied, invalid


def main():
    ap = argparse.ArgumentParser(description="R1 1.9: rebalanceamento de chefes vs Fada.")
    ap.add_argument("--repo", required=True, help="caminho da arvore (copia 19b)")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    repo = Path(args.repo)
    files = load(repo)
    check_preconditions(repo, files)
    pending, applied, invalid = state(files)

    if invalid:
        for edit_id, olds, news, count in invalid:
            print(f"R1: ESTADO INVALIDO {edit_id}: old={olds} new={news} esperado={count}",
                  file=sys.stderr)
        print("R1: FAIL-high — nada foi escrito.", file=sys.stderr)
        return 2

    if args.check:
        if pending:
            print(f"R1: PENDENTE ({len(pending)}/{len(EDITS)}): {', '.join(p[0] for p in pending)}")
            return 1
        print(f"R1: APLICADO ({len(applied)}/{len(EDITS)} edicoes)")
        return 0

    if args.dry_run:
        print(f"R1: dry-run — {len(pending)} pendentes, {len(applied)} aplicados, "
              f"de {len(EDITS)} edicoes; nada escrito.")
        for edit_id, _v in pending:
            print(f"  + {edit_id}")
        return 0

    if not pending:
        print(f"R1: SKIP — ja aplicado ({len(applied)}/{len(EDITS)} edicoes); nada mudou.")
        return 0

    choice = dict(pending)
    for edit in EDITS:
        edit_id, rel, count = edit[0], edit[1], edit[4]
        if edit_id not in choice:
            continue
        old, new, _check = variants(edit)[choice[edit_id]]
        p = Path(repo) / rel
        text = p.read_text(encoding="utf-8")
        assert text.count(old) == count and text.count(new) == 0, edit_id
        p.write_text(text.replace(old, new), encoding="utf-8")
        print(f"R1: aplicado {edit_id} ({rel})")

    # Round-trip: re-ler e conferir o estado final.
    files2 = load(repo)
    pending2, applied2, invalid2 = state(files2)
    if invalid2 or pending2:
        print(f"R1: FAIL pos-aplicacao — pendentes={pending2} invalidos={invalid2}",
              file=sys.stderr)
        return 2
    print(f"R1: OK — {len(applied2)}/{len(EDITS)} edicoes aplicadas "
          f"({sum(e[4] for e in EDITS)} slots de golpe).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
