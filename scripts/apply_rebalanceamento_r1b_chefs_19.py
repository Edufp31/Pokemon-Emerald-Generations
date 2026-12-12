#!/usr/bin/env python3
r"""R1b da 1.9: rework de chefes vs. tipo Fada — Sidney obrigatorio + leves.

EXTENSAO (merge final da 1.9, 2026-12-11): as 4 pendencias do §4 de
``VERIFICACAO-R1B.md`` foram decididas pelo coordenador e entram aqui
(28 edicoes, 31 slots — eram 24/25). Ver adendo no fim de
``VERIFICACAO-R1B.md``. Umbreon (T&L5) e Kingdra (JuanHard) NAO mudam,
por decisao expressa do coordenador — nao ha entradas para eles.

Aplica o rework DECIDIDO (``1.9/plano-rebalanceamento.md`` §1.2 / §4.2,
linha do R1; decisao de escopo do coordenador registrada em
``VERIFICACAO-R1B.md``) sobre a arvore congelada 19b (ROM ``b9b94a8a...``).
So troca GOLPES de parties fixas; nenhuma especie, nenhum nivel, nenhum
item, nenhum IV/EV muda. O level cap NAO muda. O Steven NAO e mexido
(D22, fica para depois do reteste). Brawly2-5 e BrawlyHard NAO mudam
(sem decisao — a D12 cobre so o ginasio 2). Wally Petalburg/Mauville
NAO mudam (fora do VR1-VR5 da D13).

Decisoes que autorizam cada mudanca (ver ``VERIFICACAO-R1B.md``):

- Plano §1.2, rework obrigatorio — Sidney (E4, Sombrio): o mesmo defeito
  funcional do Drake (um Fada no time do jogador mura o time inteiro:
  STAB Sombrio 0,5x contra Fada, Fada 2x neles). Cobertura Aco/Veneno
  por mon. Medido na 19b: Crawdaunt JA tem Sludge Bomb, Absol JA tem
  Iron Tail e Murkrow JA tem Steel Wing — o plano mediu o vanilla.
  Falta: Mightyena (Iron Tail). Rematches Sidney2/SidneyHard seguem o
  mesmo padrao do R1 (Drake/DrakeHard/Drake2).
- Plano §1.2, rework leve — Winona (Altaria com Steel Wing), Juan
  (cobertura no Kingdra/Crawdaunt), Tate & Liza (cobertura minima —
  Medicham toma 2x de Fada), Zinnia (Dragon Claw murado por cobertura
  nos 3 Dragoes), Phoebe (rework minimo — Sableye toma 2x), rivais
  (Lilycove Lv 36-38 — Blaziken toma 2x e nao tem resposta).
- Quando a cobertura sugerida NAO existe no learnset da especie, usa-se
  a melhor cobertura existente (mesma regra do R1 com Ice Beam no
  Kingdra/Huntail do Drake): Medicham e Sableye nao aprendem nenhum
  golpe Aco/Veneno (TM, tutor, level-up ou ovo — conferido na 19b);
  levam golpe neutro no slot de cobertura (Shadow Ball no Medicham,
  Psychic no Sableye). Kingdra tambem nao aprende Aco/Veneno e JA tem
  Ice Beam neutro — nao muda (precedente: DrakeHard Kingdra no R1).
  Shiftry idem (sem Aco/Veneno; ja tem Aerial Ace/Extrasensory
  neutros). Cacturne (SidneyHard) nao tem Aco/Veneno viavel
  (Poison Sting 15 BP, rejeitado); leva Facade neutro 70 BP.

O que muda (1 arquivo, nada mais):

- ``src/data/trainer_parties.h``: 31 trocas de golpe (28 entradas: os
  2 Blaziken de Lilycove sao byte-identicos e contam como 1 entrada
  com count 2, como o Aggron do Noland no R1; idem os 2 Heracross e
  os 2 Breloom de Lilycove).
  Sidney 1, Sidney2 3, SidneyHard 2, Winona1 1, Winona2 1, Winona5 2,
  WinonaHard 1, Juan1 1, Juan2 1, Juan3 1, Juan5 1, JuanHard 1,
  Tate&Liza1 1, Tate&Liza3 1, Zinnia 5, Phoebe1 1, PhoebeHard 1,
  rivais Lilycove 4.

O que NAO muda (registrado em ``VERIFICACAO-R1B.md`` + adendo):
Combusken/Breloom das rotas 110/119 (plano lista so Lilycove);
JuanHard Kingdra (sem golpe melhor no learnset, precedente R1 —
decisao do coordenador no merge final: NAO mexer); T&L5 Umbreon
(set de suporte sem dano; trocar um slot por Iron Tail quebraria o
set — decisao do coordenador no merge final: NAO mexer);
Steven (D22); Brawly2-5/BrawlyHard; Wally Petalburg/Mauville.

Decisoes do coordenador no merge final (adendo VERIFICACAO-R1B.md):
1. Zinnia — Sceptile e Charizard TAMBEM levam Iron Tail (tem Dragon
   Claw murado, fora do escopo literal "nos 3 Dragoes", mas o intento
   e o mesmo; ambos aprendem Iron Tail — TM23 conferido na 19b).
2. Rivais de Lilycove — Heracross e Breloom TAMBEM entram (o plano
   dizia "resto neutro", mas a medicao mostra que tomam 2x de Fada):
   Breloom com Sludge Bomb (TM36, 2x), Heracross com Earthquake
   (TM26, neutro — melhor cobertura existente; Brick Break era 0,5x).
3. T&L5 Umbreon — NAO mexer (set de suporte sem dano).
4. JuanHard Kingdra — sem mudanca (precedente do R1: sem golpe
   melhor no learnset).

Precondicoes (fail-high, exit 2, nada escrito):

- O arquivo existe, e UTF-8, LF.
- Cada golpe novo existe em ``include/constants/moves.h``.
- Cada ancora aparece exatamente o numero esperado de vezes
  (``count``; padrao 1) OU o texto novo ja aparece esse numero
  de vezes (estado aplicado). Qualquer outro estado e invalido.

NOTA 2026-12-11 (reancoragem sobre a base 1.7.4+1.8 c/ mescla Mega):
a base ganhou golpes de status nos chefes (item 6) e pedras Mega
nos ases, e 9 ancoras quebraram. WINONA1-ALTARIA tem Sing (nao
Dragon Dance) e segura Altarianite (nao Lum Berry) — troca so
Aerial Ace -> Steel Wing, preservando Sing e a pedra (Mega Altaria
e Dragao/Fada; Steel Wing segue 2x contra Fada). As outras 8
(Sidney2/Hard Absol=Absolite, Winona2/5/Hard Altaria=Altarianite,
T&L1 Medicham=Medichamite, Phoebe1/Hard Sableye=Sableynite) so
mudaram o heldItem; moves identicos. Formas antigas aceitas via
ALT_EDITS (state-aware, bloco exato).

Uso: apply_rebalanceamento_r1b_chefs_19.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime o resumo antes/depois e sai 0 sem modificar nada.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.9, R1b, depois do congelamento 19b (e do R1,
  que vive noutra copia — esta copia parte da 19b pura).
  Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys
from pathlib import Path

# (id, arquivo, ancora antiga, texto novo, ocorrencias esperadas)
EDITS = [
    # ---- Sidney (E4) — src/data/trainer_parties.h ----
    # Mightyena: Crunch 0,5x contra Fada; Iron Tail (TM23) 2x.
    # Crawdaunt JA tem Sludge Bomb, Absol JA tem Iron Tail, Murkrow JA
    # tem Steel Wing na 19b — o plano mediu o vanilla.
    ("SIDNEY-MIGHTYENA", "src/data/trainer_parties.h",
     "    .lvl = 51,\n    .species = SPECIES_MIGHTYENA,\n    .heldItem = ITEM_QUICK_CLAW,\n    .moves = {MOVE_CRUNCH, MOVE_SUPER_FANG, MOVE_YAWN, MOVE_SCARY_FACE}",
     "    .lvl = 51,\n    .species = SPECIES_MIGHTYENA,\n    .heldItem = ITEM_QUICK_CLAW,\n    .moves = {MOVE_CRUNCH, MOVE_SUPER_FANG, MOVE_YAWN, MOVE_IRON_TAIL}", 1),
    # ---- Sidney2 (rematch) ----
    # Houndoom: Crunch/Fire Blast/Reversal todos 0,5x contra Fada;
    # Sludge Bomb (TM36) 2x, especial (SpA 110). Troca o Reversal,
    # que nao e STAB nem combo (o set tem Rest, nao Endure).
    ("SIDNEY2-HOUNDOOM", "src/data/trainer_parties.h",
     "    .lvl = 68,\n    .species = SPECIES_HOUNDOOM,\n    .heldItem = ITEM_CHARCOAL,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_CRUNCH, MOVE_FIRE_BLAST, MOVE_REST, MOVE_REVERSAL}",
     "    .lvl = 68,\n    .species = SPECIES_HOUNDOOM,\n    .heldItem = ITEM_CHARCOAL,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_CRUNCH, MOVE_FIRE_BLAST, MOVE_REST, MOVE_SLUDGE_BOMB}", 1),
    # Zangoose: Pursuit (Sombrio, 0,5x) -> Iron Tail (TM23) 2x.
    ("SIDNEY2-ZANGOOSE", "src/data/trainer_parties.h",
     "    .lvl = 67,\n    .species = SPECIES_ZANGOOSE,\n    .heldItem = ITEM_SALAC_BERRY,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_ENDURE, MOVE_PURSUIT, MOVE_FLAIL, MOVE_AERIAL_ACE}",
     "    .lvl = 67,\n    .species = SPECIES_ZANGOOSE,\n    .heldItem = ITEM_SALAC_BERRY,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_ENDURE, MOVE_IRON_TAIL, MOVE_FLAIL, MOVE_AERIAL_ACE}", 1),
    # Absol: Rock Slide (neutro, filler) -> Iron Tail (TM23) 2x.
    ("SIDNEY2-ABSOL", "src/data/trainer_parties.h",
     "    .lvl = 69,\n    .species = SPECIES_ABSOL,\n    .heldItem = ITEM_ABSOLITE,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_CRUNCH, MOVE_FACADE, MOVE_ROCK_SLIDE, MOVE_AERIAL_ACE}",
     "    .lvl = 69,\n    .species = SPECIES_ABSOL,\n    .heldItem = ITEM_ABSOLITE,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_CRUNCH, MOVE_FACADE, MOVE_IRON_TAIL, MOVE_AERIAL_ACE}", 1),
    # ---- SidneyHard ----
    # Cacturne: os 4 golpes dao 0,5x contra Fada; nao aprende nenhum
    # Aco/Veneno viavel (Poison Sting 15 BP no level-up, rejeitado).
    # Facade (TM42) neutro 70 BP e a melhor cobertura existente.
    ("SIDNEYHARD-CACTURNE", "src/data/trainer_parties.h",
     "    .lvl = 64,\n    .species = SPECIES_CACTURNE,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_GIGA_DRAIN, MOVE_FAINT_ATTACK, MOVE_FOCUS_PUNCH, MOVE_NEEDLE_ARM}",
     "    .lvl = 64,\n    .species = SPECIES_CACTURNE,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_GIGA_DRAIN, MOVE_FACADE, MOVE_FOCUS_PUNCH, MOVE_NEEDLE_ARM}", 1),
    # Absol: Slash (neutro, filler) -> Iron Tail (TM23) 2x.
    ("SIDNEYHARD-ABSOL", "src/data/trainer_parties.h",
     "    .lvl = 64,\n    .species = SPECIES_ABSOL,\n    .heldItem = ITEM_ABSOLITE,\n    .moves = {MOVE_SHADOW_BALL, MOVE_SLASH, MOVE_AERIAL_ACE, MOVE_SWORDS_DANCE}",
     "    .lvl = 64,\n    .species = SPECIES_ABSOL,\n    .heldItem = ITEM_ABSOLITE,\n    .moves = {MOVE_SHADOW_BALL, MOVE_IRON_TAIL, MOVE_AERIAL_ACE, MOVE_SWORDS_DANCE}", 1),
    # ---- Winona1 (ginasio 6) ----
    # Altaria (Dragao/Voador, 2x de Fada): Aerial Ace (60 BP, slot mais
    # fraco) -> Steel Wing (TM47) 2x. Tropius nao muda (tem opcoes
    # neutras; o plano da a Altaria OU o Tropius como alternativa).
    ("WINONA1-ALTARIA", "src/data/trainer_parties.h",
     "    .lvl = 38,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_ALTARIANITE,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_SING, MOVE_AERIAL_ACE}",
     "    .lvl = 38,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_ALTARIANITE,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_SING, MOVE_STEEL_WING}", 1),
    # ---- Winona2 (rematch 1) ----
    # Altaria: Flamethrower e o mais fraco contra Fada (0,5x, 47,5
    # efetivo); Sky Attack (140 BP, STAB) fica. Steel Wing no lugar.
    ("WINONA2-ALTARIA", "src/data/trainer_parties.h",
     "    .lvl = 50,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_ALTARIANITE,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_DRAGON_DANCE, MOVE_SKY_ATTACK}",
     "    .lvl = 50,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_ALTARIANITE,\n    .moves = {MOVE_EARTHQUAKE, MOVE_STEEL_WING, MOVE_DRAGON_DANCE, MOVE_SKY_ATTACK}", 1),
    # ---- Winona5 (rematch 4) ----
    # Altaria: Pursuit (Sombrio, 0,5x, filler) -> Steel Wing 2x.
    ("WINONA5-ALTARIA", "src/data/trainer_parties.h",
     "    .lvl = 65,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_ALTARIANITE,\n    .evs = {252, 252, 0, 0, 0, 0},\n    .moves = {MOVE_SKY_ATTACK, MOVE_DRAGON_DANCE, MOVE_PURSUIT, MOVE_EARTHQUAKE}",
     "    .lvl = 65,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_ALTARIANITE,\n    .evs = {252, 252, 0, 0, 0, 0},\n    .moves = {MOVE_SKY_ATTACK, MOVE_DRAGON_DANCE, MOVE_STEEL_WING, MOVE_EARTHQUAKE}", 1),
    # Charizard: Dragon Claw da 0 contra Fada -> Iron Tail (TM23) 2x.
    ("WINONA5-CHARIZARD", "src/data/trainer_parties.h",
     "    .lvl = 65,\n    .species = SPECIES_CHARIZARD,\n    .heldItem = ITEM_FOCUS_BAND,\n    .evs = {0, 0, 0, 252, 252, 0},\n    .moves = {MOVE_FIRE_BLAST, MOVE_DRAGON_CLAW, MOVE_EARTHQUAKE, MOVE_ROCK_SLIDE}",
     "    .lvl = 65,\n    .species = SPECIES_CHARIZARD,\n    .heldItem = ITEM_FOCUS_BAND,\n    .evs = {0, 0, 0, 252, 252, 0},\n    .moves = {MOVE_FIRE_BLAST, MOVE_IRON_TAIL, MOVE_EARTHQUAKE, MOVE_ROCK_SLIDE}", 1),
    # ---- WinonaHard ----
    # NOTA: a Altaria Nv 63 do WinonaHard e byte-identica a Altaria
    # Nv 63 do DrakeHard (fora do escopo; fica com Dragon Claw). A
    # ancora inclui o bloco do Skarmory que a precede no WinonaHard
    # (no DrakeHard o precedente e o Shelgon) — mesma tecnica do R1.
    ("WINONAHARD-ALTARIA", "src/data/trainer_parties.h",
     "    .species = SPECIES_SKARMORY,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_DRILL_PECK, MOVE_STEEL_WING, MOVE_SPIKES, MOVE_TOXIC}\n    },\n    {\n    .iv = 255,\n    .lvl = 63,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_ALTARIANITE,\n    .moves = {MOVE_DRAGON_CLAW, MOVE_FLAMETHROWER, MOVE_ICE_BEAM, MOVE_DRAGON_DANCE}",
     "    .species = SPECIES_SKARMORY,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_DRILL_PECK, MOVE_STEEL_WING, MOVE_SPIKES, MOVE_TOXIC}\n    },\n    {\n    .iv = 255,\n    .lvl = 63,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_ALTARIANITE,\n    .moves = {MOVE_STEEL_WING, MOVE_FLAMETHROWER, MOVE_ICE_BEAM, MOVE_DRAGON_DANCE}", 1),
    # ---- Juan1 (ginasio 8) ----
    # Crawdaunt (Agua/Sombrio, 2x de Fada; Agua 0,5x): Leer (filler)
    # -> Sludge Bomb (TM36) 2x. Kingdra nao muda: sem golpe Dragao no
    # set e JA tem Ice Beam neutro; nao aprende Aco/Veneno.
    ("JUAN1-CRAWDAUNT", "src/data/trainer_parties.h",
     "    .lvl = 43,\n    .species = SPECIES_CRAWDAUNT,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_WATER_PULSE, MOVE_CRABHAMMER, MOVE_TAUNT, MOVE_LEER}",
     "    .lvl = 43,\n    .species = SPECIES_CRAWDAUNT,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_WATER_PULSE, MOVE_CRABHAMMER, MOVE_TAUNT, MOVE_SLUDGE_BOMB}", 1),
    # ---- Juan2 (rematch) ----
    ("JUAN2-CRAWDAUNT", "src/data/trainer_parties.h",
     "    .lvl = 50,\n    .species = SPECIES_CRAWDAUNT,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_WATER_PULSE, MOVE_CRABHAMMER, MOVE_TAUNT, MOVE_LEER}",
     "    .lvl = 50,\n    .species = SPECIES_CRAWDAUNT,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_WATER_PULSE, MOVE_CRABHAMMER, MOVE_TAUNT, MOVE_SLUDGE_BOMB}", 1),
    # ---- Juan3 (rematch 1, pos-campeao) ----
    # Huntail: Crunch (0,5x) -> Ice Beam (TM13) neutro — mesmo padrao
    # do R1 para o Huntail do Drake (sem Aco/Veneno aprendivel).
    ("JUAN3-HUNTAIL", "src/data/trainer_parties.h",
     "    .lvl = 55,\n    .species = SPECIES_HUNTAIL,\n    .heldItem = ITEM_FOCUS_BAND,\n    .moves = {MOVE_CRUNCH, MOVE_DRAGON_DANCE, MOVE_BATON_PASS, MOVE_HYDRO_PUMP}",
     "    .lvl = 55,\n    .species = SPECIES_HUNTAIL,\n    .heldItem = ITEM_FOCUS_BAND,\n    .moves = {MOVE_ICE_BEAM, MOVE_DRAGON_DANCE, MOVE_BATON_PASS, MOVE_HYDRO_PUMP}", 1),
    # ---- Juan5 (rematch 3, FINAL) ----
    # Crawdaunt: Crunch (0,5x) -> Sludge Bomb (TM36) 2x.
    ("JUAN5-CRAWDAUNT", "src/data/trainer_parties.h",
     "    .lvl = 65,\n    .species = SPECIES_CRAWDAUNT,\n    .heldItem = ITEM_SCOPE_LENS,\n    .evs = {0, 252, 0, 0, 252, 0},\n    .moves = {MOVE_CRABHAMMER, MOVE_RAIN_DANCE, MOVE_ANCIENT_POWER, MOVE_CRUNCH}",
     "    .lvl = 65,\n    .species = SPECIES_CRAWDAUNT,\n    .heldItem = ITEM_SCOPE_LENS,\n    .evs = {0, 252, 0, 0, 252, 0},\n    .moves = {MOVE_CRABHAMMER, MOVE_RAIN_DANCE, MOVE_ANCIENT_POWER, MOVE_SLUDGE_BOMB}", 1),
    # ---- JuanHard ----
    # Crawdaunt: Crunch (0,5x) -> Sludge Bomb (TM36) 2x. Kingdra nao
    # muda: Dragon Claw morto, mas JA tem Ice Beam + Double Edge
    # neutros e nenhum golpe melhor no learnset (precedente R1:
    # DrakeHard Kingdra).
    ("JUANHARD-CRAWDAUNT", "src/data/trainer_parties.h",
     "    .lvl = 62,\n    .species = SPECIES_CRAWDAUNT,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_CRABHAMMER, MOVE_CRUNCH, MOVE_SURF, MOVE_SWORDS_DANCE}",
     "    .lvl = 62,\n    .species = SPECIES_CRAWDAUNT,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_CRABHAMMER, MOVE_SLUDGE_BOMB, MOVE_SURF, MOVE_SWORDS_DANCE}", 1),
    # ---- Tate & Liza1 (ginasio 7) ----
    # Medicham (Lutador/Psiquico, 2x de Fada) nao aprende nenhum golpe
    # Aco/Veneno (TM, tutor, level-up ou ovo — conferido na 19b).
    # Fire Punch (0,5x contra Fada, filler de cobertura) -> Shadow
    # Ball (TM30) neutro 80 BP, sem tocar no STAB nem no Ice Punch.
    ("TL1-MEDICHAM", "src/data/trainer_parties.h",
     "    .lvl = 43,\n    .species = SPECIES_MEDICHAM,\n    .heldItem = ITEM_MEDICHAMITE,\n    .moves = {MOVE_EXTRASENSORY, MOVE_HI_JUMP_KICK, MOVE_ICE_PUNCH, MOVE_FIRE_PUNCH}",
     "    .lvl = 43,\n    .species = SPECIES_MEDICHAM,\n    .heldItem = ITEM_MEDICHAMITE,\n    .moves = {MOVE_EXTRASENSORY, MOVE_HI_JUMP_KICK, MOVE_ICE_PUNCH, MOVE_SHADOW_BALL}", 1),
    # ---- Tate & Liza3 (rematch 2) ----
    ("TL3-MEDICHAM", "src/data/trainer_parties.h",
     "    .lvl = 55,\n    .species = SPECIES_MEDICHAM,\n    .heldItem = ITEM_BLACK_BELT,\n    .moves = {MOVE_SUNNY_DAY, MOVE_FIRE_PUNCH, MOVE_FAKE_OUT, MOVE_HI_JUMP_KICK}",
     "    .lvl = 55,\n    .species = SPECIES_MEDICHAM,\n    .heldItem = ITEM_BLACK_BELT,\n    .moves = {MOVE_SUNNY_DAY, MOVE_SHADOW_BALL, MOVE_FAKE_OUT, MOVE_HI_JUMP_KICK}", 1),
    # ---- Zinnia (Lv 70, time extra do Generations) — os 3 Dragoes ----
    # Altaria: Dragon Claw (0 contra Fada) -> Steel Wing (TM47) 2x.
    ("ZINNIA-ALTARIA", "src/data/trainer_parties.h",
     "    .lvl = 70,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_CHESTO_BERRY,\n    .moves = {MOVE_REST, MOVE_SKY_ATTACK, MOVE_EARTHQUAKE, MOVE_DRAGON_CLAW}",
     "    .lvl = 70,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_CHESTO_BERRY,\n    .moves = {MOVE_REST, MOVE_SKY_ATTACK, MOVE_EARTHQUAKE, MOVE_STEEL_WING}", 1),
    # Flygon: Dragon Claw (0) -> Iron Tail (TM23) 2x.
    ("ZINNIA-FLYGON", "src/data/trainer_parties.h",
     "    .lvl = 70,\n    .species = SPECIES_FLYGON,\n    .heldItem = ITEM_CHOICE_BAND,\n    .moves = {MOVE_DRAGON_CLAW, MOVE_EARTHQUAKE, MOVE_SIGNAL_BEAM, MOVE_CRUNCH}",
     "    .lvl = 70,\n    .species = SPECIES_FLYGON,\n    .heldItem = ITEM_CHOICE_BAND,\n    .moves = {MOVE_IRON_TAIL, MOVE_EARTHQUAKE, MOVE_SIGNAL_BEAM, MOVE_CRUNCH}", 1),
    # Salamence: Dragon Claw (0) -> Iron Tail (TM23) 2x.
    ("ZINNIA-SALAMENCE", "src/data/trainer_parties.h",
     "    .lvl = 70,\n    .species = SPECIES_SALAMENCE,\n    .heldItem = ITEM_LUM_BERRY,\n    .moves = {MOVE_WISH, MOVE_TOXIC, MOVE_DRAGON_CLAW, MOVE_FIRE_BLAST}",
     "    .lvl = 70,\n    .species = SPECIES_SALAMENCE,\n    .heldItem = ITEM_LUM_BERRY,\n    .moves = {MOVE_WISH, MOVE_TOXIC, MOVE_IRON_TAIL, MOVE_FIRE_BLAST}", 1),
    # ---- Zinnia — EXTENSAO (decisao 1 do coordenador, merge final) ----
    # Sceptile e Charizard tambem tem Dragon Claw murado (0 contra
    # Fada), fora do escopo literal "nos 3 Dragoes", mas o intento e o
    # mesmo; ambos aprendem Iron Tail (TM23, conferido na 19b).
    # Sceptile: Dragon Claw -> Iron Tail (TM23) 2x.
    ("ZINNIA-SCEPTILE", "src/data/trainer_parties.h",
     "    .lvl = 70,\n    .species = SPECIES_SCEPTILE,\n    .heldItem = ITEM_LEFTOVERS,\n    .moves = {MOVE_LEECH_SEED, MOVE_DRAGON_CLAW, MOVE_LEAF_BLADE, MOVE_DOUBLE_TEAM}",
     "    .lvl = 70,\n    .species = SPECIES_SCEPTILE,\n    .heldItem = ITEM_LEFTOVERS,\n    .moves = {MOVE_LEECH_SEED, MOVE_IRON_TAIL, MOVE_LEAF_BLADE, MOVE_DOUBLE_TEAM}", 1),
    # Charizard: Dragon Claw -> Iron Tail (TM23) 2x.
    ("ZINNIA-CHARIZARD", "src/data/trainer_parties.h",
     "    .lvl = 70,\n    .species = SPECIES_CHARIZARD,\n    .heldItem = ITEM_PETAYA_BERRY,\n    .moves = {MOVE_ENDURE, MOVE_DRAGON_DANCE, MOVE_DRAGON_CLAW, MOVE_HEAT_WAVE}",
     "    .lvl = 70,\n    .species = SPECIES_CHARIZARD,\n    .heldItem = ITEM_PETAYA_BERRY,\n    .moves = {MOVE_ENDURE, MOVE_DRAGON_DANCE, MOVE_IRON_TAIL, MOVE_HEAT_WAVE}", 1),
    # ---- Phoebe1 (E4, Fantasma) ----
    # Sableye (Sombrio/Fantasma, 2x de Fada) nao aprende nenhum golpe
    # Aco/Veneno (TM, tutor, level-up ou ovo — conferido na 19b).
    # Crunch (STAB, 0,5x contra Fada) -> Psychic (TM29) neutro 90 BP
    # — melhor cobertura existente (precedente R1: Huntail Crunch ->
    # Ice Beam neutro). Shadow Ball (STAB Fantasma) fica.
    ("PHOEBE1-SABLEYE", "src/data/trainer_parties.h",
     "    .lvl = 52,\n    .species = SPECIES_SABLEYE,\n    .heldItem = ITEM_SABLEYNITE,\n    .moves = {MOVE_MOONLIGHT, MOVE_CRUNCH, MOVE_SHADOW_BALL, MOVE_CONFUSE_RAY}",
     "    .lvl = 52,\n    .species = SPECIES_SABLEYE,\n    .heldItem = ITEM_SABLEYNITE,\n    .moves = {MOVE_MOONLIGHT, MOVE_PSYCHIC, MOVE_SHADOW_BALL, MOVE_CONFUSE_RAY}", 1),
    # ---- PhoebeHard ----
    # Sableye: Faint Attack (Sombrio, 0,5x) -> Psychic (TM29) neutro.
    ("PHOEBEHARD-SABLEYE", "src/data/trainer_parties.h",
     "    .lvl = 63,\n    .species = SPECIES_SABLEYE,\n    .heldItem = ITEM_SABLEYNITE,\n    .moves = {MOVE_FAINT_ATTACK, MOVE_SHADOW_BALL, MOVE_RECOVER, MOVE_NIGHT_SHADE}",
     "    .lvl = 63,\n    .species = SPECIES_SABLEYE,\n    .heldItem = ITEM_SABLEYNITE,\n    .moves = {MOVE_PSYCHIC, MOVE_SHADOW_BALL, MOVE_RECOVER, MOVE_NIGHT_SHADE}", 1),
    # ---- Rivais — Lilycove Lv 36-38 (plano §1.2) ----
    # Blaziken (Fogo/Lutador, 2x de Fada) nao aprende Aco/Veneno.
    # Rolling Kick (Lutador, 0,5x, 60 BP) -> Earthquake (TM26) neutro
    # 100 BP, melhor cobertura existente. Os 2 blocos (Brendan e May,
    # ambos Treecko do jogador) sao byte-identicos: count 2, mesma
    # tecnica do Aggron do Noland no R1.
    ("RIVAL-LILY-BLAZIKEN", "src/data/trainer_parties.h",
     "    .lvl = 38,\n    .species = SPECIES_BLAZIKEN,\n    .moves = {MOVE_BLAZE_KICK, MOVE_ROLLING_KICK, MOVE_BULK_UP, MOVE_MACH_PUNCH}",
     "    .lvl = 38,\n    .species = SPECIES_BLAZIKEN,\n    .moves = {MOVE_BLAZE_KICK, MOVE_EARTHQUAKE, MOVE_BULK_UP, MOVE_MACH_PUNCH}", 2),
    # ---- Rivais de Lilycove — EXTENSAO (decisao 2 do coordenador,
    # merge final) ----
    # Heracross (Inseto/Lutador) e Breloom (Grama/Lutador) tambem
    # tomam 2x de Fada — o plano dizia "resto neutro", mas a medicao
    # mostra o contrario. Os 2 blocos de cada especie (Brendan e May)
    # sao byte-identicos: count 2 cada.
    # Heracross: Brick Break (Lutador, 0,5x) -> Earthquake (TM26)
    # neutro 100 BP, melhor cobertura existente (nao aprende
    # Aco/Veneno 2x; Sludge Bomb nao esta no learnset).
    ("RIVAL-LILY-HERACROSS", "src/data/trainer_parties.h",
     "    .lvl = 36,\n    .species = SPECIES_HERACROSS,\n    .moves = {MOVE_BRICK_BREAK, MOVE_COUNTER, MOVE_TWINEEDLE, MOVE_TAKE_DOWN}",
     "    .lvl = 36,\n    .species = SPECIES_HERACROSS,\n    .moves = {MOVE_EARTHQUAKE, MOVE_COUNTER, MOVE_TWINEEDLE, MOVE_TAKE_DOWN}", 2),
    # Breloom: Brick Break (Lutador, 0,5x) -> Sludge Bomb (TM36) 2x.
    ("RIVAL-LILY-BRELOOM", "src/data/trainer_parties.h",
     "    .lvl = 36,\n    .species = SPECIES_BRELOOM,\n    .moves = {MOVE_GIGA_DRAIN, MOVE_HEADBUTT, MOVE_COUNTER, MOVE_BRICK_BREAK}",
     "    .lvl = 36,\n    .species = SPECIES_BRELOOM,\n    .moves = {MOVE_GIGA_DRAIN, MOVE_HEADBUTT, MOVE_COUNTER, MOVE_SLUDGE_BOMB}", 2),
]


# Formas ANTIGAS aceitas (base pre-status/pre-Mega, arvore 19b):
# id -> [(ancora antiga, texto novo correspondente)]. A forma atual
# (EDITS) e a da base 1.7.4+1.8 com mescla Mega; ver nota
# 2026-12-11 no docstring.
ALT_EDITS = {
    "SIDNEY2-ABSOL": [(
        "    .lvl = 69,\n    .species = SPECIES_ABSOL,\n    .heldItem = ITEM_CHOICE_BAND,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_CRUNCH, MOVE_FACADE, MOVE_ROCK_SLIDE, MOVE_AERIAL_ACE}",
        "    .lvl = 69,\n    .species = SPECIES_ABSOL,\n    .heldItem = ITEM_CHOICE_BAND,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_CRUNCH, MOVE_FACADE, MOVE_IRON_TAIL, MOVE_AERIAL_ACE}")],
    "SIDNEYHARD-ABSOL": [(
        "    .lvl = 64,\n    .species = SPECIES_ABSOL,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_SHADOW_BALL, MOVE_SLASH, MOVE_AERIAL_ACE, MOVE_SWORDS_DANCE}",
        "    .lvl = 64,\n    .species = SPECIES_ABSOL,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_SHADOW_BALL, MOVE_IRON_TAIL, MOVE_AERIAL_ACE, MOVE_SWORDS_DANCE}")],
    "WINONA1-ALTARIA": [
        ("    .lvl = 38,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_LUM_BERRY,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_SING, MOVE_AERIAL_ACE}",
         "    .lvl = 38,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_LUM_BERRY,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_SING, MOVE_STEEL_WING}"),
        ("    .lvl = 38,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_LUM_BERRY,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_DRAGON_DANCE, MOVE_AERIAL_ACE}",
         "    .lvl = 38,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_LUM_BERRY,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_DRAGON_DANCE, MOVE_STEEL_WING}"),
        ("    .lvl = 38,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_ALTARIANITE,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_DRAGON_DANCE, MOVE_AERIAL_ACE}",
         "    .lvl = 38,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_ALTARIANITE,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_DRAGON_DANCE, MOVE_STEEL_WING}")],
    "WINONA2-ALTARIA": [(
        "    .lvl = 50,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_LUM_BERRY,\n    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_DRAGON_DANCE, MOVE_SKY_ATTACK}",
        "    .lvl = 50,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_LUM_BERRY,\n    .moves = {MOVE_EARTHQUAKE, MOVE_STEEL_WING, MOVE_DRAGON_DANCE, MOVE_SKY_ATTACK}")],
    "WINONA5-ALTARIA": [(
        "    .lvl = 65,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_LUM_BERRY,\n    .evs = {252, 252, 0, 0, 0, 0},\n    .moves = {MOVE_SKY_ATTACK, MOVE_DRAGON_DANCE, MOVE_PURSUIT, MOVE_EARTHQUAKE}",
        "    .lvl = 65,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_LUM_BERRY,\n    .evs = {252, 252, 0, 0, 0, 0},\n    .moves = {MOVE_SKY_ATTACK, MOVE_DRAGON_DANCE, MOVE_STEEL_WING, MOVE_EARTHQUAKE}")],
    "WINONAHARD-ALTARIA": [(
        "    .species = SPECIES_SKARMORY,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_DRILL_PECK, MOVE_STEEL_WING, MOVE_SPIKES, MOVE_TOXIC}\n    },\n    {\n    .iv = 255,\n    .lvl = 63,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_DRAGON_CLAW, MOVE_FLAMETHROWER, MOVE_ICE_BEAM, MOVE_DRAGON_DANCE}",
        "    .species = SPECIES_SKARMORY,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_DRILL_PECK, MOVE_STEEL_WING, MOVE_SPIKES, MOVE_TOXIC}\n    },\n    {\n    .iv = 255,\n    .lvl = 63,\n    .species = SPECIES_ALTARIA,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_STEEL_WING, MOVE_FLAMETHROWER, MOVE_ICE_BEAM, MOVE_DRAGON_DANCE}")],
    "TL1-MEDICHAM": [(
        "    .lvl = 43,\n    .species = SPECIES_MEDICHAM,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_EXTRASENSORY, MOVE_HI_JUMP_KICK, MOVE_ICE_PUNCH, MOVE_FIRE_PUNCH}",
        "    .lvl = 43,\n    .species = SPECIES_MEDICHAM,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_EXTRASENSORY, MOVE_HI_JUMP_KICK, MOVE_ICE_PUNCH, MOVE_SHADOW_BALL}")],
    "PHOEBE1-SABLEYE": [(
        "    .lvl = 52,\n    .species = SPECIES_SABLEYE,\n    .heldItem = ITEM_SITRUS_BERRY,\n    .moves = {MOVE_MOONLIGHT, MOVE_CRUNCH, MOVE_SHADOW_BALL, MOVE_CONFUSE_RAY}",
        "    .lvl = 52,\n    .species = SPECIES_SABLEYE,\n    .heldItem = ITEM_SITRUS_BERRY,\n    .moves = {MOVE_MOONLIGHT, MOVE_PSYCHIC, MOVE_SHADOW_BALL, MOVE_CONFUSE_RAY}")],
    "PHOEBEHARD-SABLEYE": [(
        "    .lvl = 63,\n    .species = SPECIES_SABLEYE,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_FAINT_ATTACK, MOVE_SHADOW_BALL, MOVE_RECOVER, MOVE_NIGHT_SHADE}",
        "    .lvl = 63,\n    .species = SPECIES_SABLEYE,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_PSYCHIC, MOVE_SHADOW_BALL, MOVE_RECOVER, MOVE_NIGHT_SHADE}")],
}

NEW_MOVES = ["MOVE_IRON_TAIL", "MOVE_STEEL_WING", "MOVE_SLUDGE_BOMB",
             "MOVE_ICE_BEAM", "MOVE_SHADOW_BALL", "MOVE_PSYCHIC",
             "MOVE_EARTHQUAKE", "MOVE_FACADE"]


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(repo):
    files = {}
    for rel in sorted({e[1] for e in EDITS} | {"include/constants/moves.h"}):
        p = Path(repo) / rel
        if not p.is_file():
            print(f"R1b: FAIL — arquivo ausente: {rel}", file=sys.stderr)
            sys.exit(2)
        data = p.read_bytes()
        if b"\r\n" in data:
            print(f"R1b: FAIL — CRLF em {rel}", file=sys.stderr)
            sys.exit(2)
        try:
            files[rel] = data.decode("utf-8")
        except UnicodeDecodeError:
            print(f"R1b: FAIL — nao UTF-8: {rel}", file=sys.stderr)
            sys.exit(2)
    return files


def check_preconditions(repo, files):
    moves_h = files["include/constants/moves.h"]
    for mv in NEW_MOVES:
        if f"#define {mv} " not in moves_h:
            print(f"R1b: FAIL — golpe novo ausente em moves.h: {mv}", file=sys.stderr)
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
    ap = argparse.ArgumentParser(description="R1b 1.9: Sidney obrigatorio + leves vs Fada.")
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
            print(f"R1b: ESTADO INVALIDO {edit_id}: old={olds} new={news} esperado={count}",
                  file=sys.stderr)
        print("R1b: FAIL-high — nada foi escrito.", file=sys.stderr)
        return 2

    if args.check:
        if pending:
            print(f"R1b: PENDENTE ({len(pending)}/{len(EDITS)}): {', '.join(p[0] for p in pending)}")
            return 1
        print(f"R1b: APLICADO ({len(applied)}/{len(EDITS)} edicoes)")
        return 0

    if args.dry_run:
        print(f"R1b: dry-run — {len(pending)} pendentes, {len(applied)} aplicados, "
              f"de {len(EDITS)} edicoes; nada escrito.")
        for edit_id, _v in pending:
            print(f"  + {edit_id}")
        return 0

    if not pending:
        print(f"R1b: SKIP — ja aplicado ({len(applied)}/{len(EDITS)} edicoes); nada mudou.")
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
        print(f"R1b: aplicado {edit_id} ({rel})")

    # Round-trip: re-ler e conferir o estado final.
    files2 = load(repo)
    pending2, applied2, invalid2 = state(files2)
    if invalid2 or pending2:
        print(f"R1b: FAIL pos-aplicacao — pendentes={pending2} invalidos={invalid2}",
              file=sys.stderr)
        return 2
    print(f"R1b: OK — {len(applied2)}/{len(EDITS)} edicoes aplicadas "
          f"({sum(e[4] for e in EDITS)} slots de golpe).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
