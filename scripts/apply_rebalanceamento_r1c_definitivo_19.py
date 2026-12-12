#!/usr/bin/env python3
r"""R1c da 1.9: rebalanceamento de chefes com as parties do Definitivo
como BASE — o que o Definitivo acrescenta que R1/R1b nao cobriram.

Decisao do Eduardo (2026-12-10 23:04 BRT): pegar o balanceamento do
Definitivo para a 1.9, para ser mais rapido e nao fazer tudo do zero.
Aplicado sobre a arvore congelada 19c (ROM ``900af76e...``), que JA tem
R1/R1b aplicados. So troca GOLPES de parties fixas; nenhuma especie,
nenhum nivel, nenhum item, nenhum IV/EV muda. O level cap NAO muda.
O Steven NAO e mexido (D22, sem decisao). Brawly NAO muda (D10/D12).
Wally so ajustes leves de golpes, sem trocar especies (D13).

Fonte do Definitivo (extracao propria da ROM
``Pokemon Fire Red Definitivo 2.0.4.gba``, SHA
``5a60a482...``; detalhe em ``definitivo_boss_parties.json`` e
``VERIFICACAO-R1C.md``):

- O autor do Definitivo mudou vs. o Fire Red vanilla: 6 mons em todos
  os lideres de Erika em diante, niveis muito mais altos (E4 77-85,
  Lance rematch 90-94, rival final 95-98), especies trocadas, movesets
  customizados com 4 golpes escolhidos (STAB + cobertura + status /
  setup), IVs 197-255 nos chefes tardios, itens segurados e itens de
  cura do treinador.
- O padrao que IMPORTA para Hoenn (moves-only): todo mon de chefe tem
  4 golpes escolhidos; sem slot vazio, sem golpe duplicado, sem HM
  filler (CUT/ROCK_SMASH); setup em sweepers (Dragon Dance, Swords
  Dance, Calm Mind); cobertura para a fraqueza do tema (cada mon do
  Lance tem 1 golpe nao-Dragao; cada mon do Giovanni tem Crunch + 1
  golpe nao-Sombrio); STAB do tipo do mon presente no set.

O que muda (1 arquivo, nada mais):

- ``src/data/trainer_parties.h``: 20 trocas de golpe (17 entradas).
  Roxanne1 2, Roxanne2 3, Roxanne3 3, Wattson1 2, Wattson3 1,
  Flannery4 1, FlanneryHard 1, Norman2 1, Norman5 1, Winona2 1,
  Wallace1 1, Wallace2 1, WallyVR5 1.

Regra de cada troca (mesmo criterio do R1/R1b — TM/tutor/level-up/
ovo, conferido na 19c; sem restricao de nivel):

(a) slot vazio (menos de 4 golpes) — preencher com golpe de level-up
    da especie; (b) golpe duplicado — trocar o 2o pelo golpe mais
    forte do mesmo tipo; (c) HM filler (CUT/ROCK_SMASH) — trocar por
    cobertura ou setup do learnset; (d) golpe Dragao morto contra
    Fada (precedente R1b) — trocar por Iron Tail; (e) STAB do tipo
    do mon ausente do set — trazer o STAB; (f) STAB de Agua mais
    fraco que o disponivel (Dive 2 turnos < Surf) — paralelo com a
    Milotic do Lance no Definitivo (Surf/Mirror Coat/Ice Beam/Recover).

Verificacao de aprendibilidade na 19c (todas conferidas):

- Anorith (Roxanne1 Lv 13): MUD_SPORT (lvl 1), WATER_GUN (lvl 11).
- Lileep (Roxanne1 Lv 12): ACID (lvl 11).
- Nosepass (Roxanne2 Lv 26): THUNDERBOLT (lvl 40; a Nosepass da
  Roxanne3 JA tem Thunderbolt na arvore).
- Anorith (Roxanne2 Lv 25): FURY_CUTTER (lvl 20; tambem tutor),
  BRICK_BREAK (TM31).
- Armaldo (Roxanne3 Lv 55): SWORDS_DANCE (lvl 50; tambem tutor),
  EARTHQUAKE (TM26).
- Rhydon (Roxanne3 Lv 55): BRICK_BREAK (TM31).
- Magneton (Wattson1 Lv 23): SHOCK_WAVE (TM34; paralelo com o
  Voltorb Lv 21 do Surge no Definitivo).
- Manectric (Wattson1 Lv 25): CRUNCH (lvl 40; o Manectric da
  Wattson2 JA tem Crunch na arvore).
- Lanturn (Wattson3 Lv 55): THUNDERBOLT (lvl 33; o Lanturn da
  Wattson2 JA tem Thunderbolt na arvore).
- Charizard (Flannery4 Lv 60 e FlanneryHard Lv 62): IRON_TAIL (TM23;
  precedente R1b: Charizard da Zinnia e do Winona5).
- Zangoose (Norman2 Lv 50): IRON_TAIL (TM23); (Norman5 Lv 65):
  AERIAL_ACE (TM40; cobre a fraqueza a Lutador).
- Tropius (Winona2 Lv 49): AERIAL_ACE (TM40; STAB Voador).
- Milotic (Wallace1 Lv 51 e Wallace2 Lv 78): SURF (HM03).
- Swellow (WallyVR5 Lv 72): AERIAL_ACE (lvl 38; tambem TM40).

O que NAO muda (registrado em ``VERIFICACAO-R1C.md``):

- Todas as trocas de ESPECIE do Definitivo (ex.: Brock +Nosepass;
  Surge +Flaaffy/Lanturn/Manectric; Erika +Roselia/Bellossom/Jumpluff/
  Tropius; Koga e Sabrina quase todos novos; Blaine +Ninetales/
  Camerupt/Torkoal/Blaziken; Giovanni ginasio todo Sombrio; Lorelei
  Slowbro -> Walrein+Glalie; Bruno -Onix +Primeape/Hitmontop/
  Poliwrath; Agatha +Sableye/Banette/Dusclops/Misdreavus; Lance
  +Milotic/Flygon/Salamence/Altaria/Kingdra; 6 mons nos lideres).
  Motivo: trocar especie de chefe extrapola as decisoes (D13/D10 e
  a regra permanente de dificuldade por IA/movesets).
- Todas as subidas de NIVEL do Definitivo (Blaine 63-66, Giovanni
  ginasio 71-73, E4 77-85, Lance rematch 90-94, rival final 95-98).
  Motivo: regra permanente — nao subir niveis.
- Glacia, Drake, Sidney, Winona (exceto Winona2 Tropius), Juan,
  Tate&Liza, Phoebe, Zinnia e Frontier Brains: sem delta (ja cobertos
  por R1/R1b ou ja casam com o padrao Definitivo — varredura
  sistematica da 19c: sem slot vazio, sem duplicado, sem HM filler).
- Rivais das rotas 103/Rustboro/110/119 e Lilycove: sem delta
  (conjuntos parciais de nivel baixo sao normais — o Terry do
  Definitivo tambem tem sets parciais nas batalhas 1-2; Lilycove
  ja coberto pelo R1b).
- Wally Petalburg/Mauville: fora do VR1-VR5 da D13 (o Ralts de
  Mauville tem golpes default de level-up, normal para a 1a luta).
- sParty_Brendan (MARINHEIRO Brendan, Corphish Lv 13 com ROCK_SMASH):
  nao e o rival — e um treinador comum; fora do escopo de chefes.
- Link placeholders (GROUDON/KYOGRE Lv 5, 0 golpes): nao sao
  batalhas reais.
- Steven (D22); Brawly (D10/D12).

Precondicoes (fail-high, exit 2, nada escrito):

- O arquivo existe, e UTF-8, LF.
- Cada golpe novo existe em ``include/constants/moves.h``.
- Cada ancora aparece exatamente o numero esperado de vezes
  (``count``; padrao 1) OU o texto novo ja aparece esse numero
  de vezes (estado aplicado). Qualquer outro estado e invalido.

NOTA 2026-12-11 (reancoragem sobre a base 1.7.4+1.8 c/ mescla Mega):
a base ganhou pedras Mega nos ases de lideres/E4 e 1 ancora
quebrou: WATTSON1-MANECTRIC segura Manectite (nao Lum Berry), com
os mesmos golpes. Correcao, sem mudar o intento: a forma atual
preserva a Manectite e faz a mesma troca BITE -> CRUNCH. A forma
antiga (Lum Berry) continua aceita via ALT_EDITS (state-aware,
bloco exato; exatamente 1 variante, senao fail-high sem escrever).

Uso: apply_rebalanceamento_r1c_definitivo_19.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime o resumo antes/depois e sai 0 sem modificar nada.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.9, R1c, depois do congelamento 19c (que ja
  tem R1/R1b aplicados). Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import re
import sys
from pathlib import Path

# (id, arquivo, ancora antiga, texto novo, ocorrencias esperadas)
EDITS = [
    # ---- Roxanne1 (ginasio 1) — regra (a): slots vazios ----
    # Anorith Lv 13: SCRATCH/HARDEN + 2 vazios -> MUD_SPORT (lvl 1)
    # + WATER_GUN (lvl 11). Padrao Brock no Definitivo: 4 golpes
    # desde o ginasio 1 (Geodude Tackle/Defense Curl/Mud Sport/
    # Rock Throw).
    ("ROXANNE1-ANORITH", "src/data/trainer_parties.h",
     "    .iv = 100,\n    .lvl = 13,\n    .species = SPECIES_ANORITH,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_SCRATCH, MOVE_HARDEN, MOVE_NONE, MOVE_NONE}",
     "    .iv = 100,\n    .lvl = 13,\n    .species = SPECIES_ANORITH,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_SCRATCH, MOVE_HARDEN, MOVE_MUD_SPORT, MOVE_WATER_GUN}", 1),
    # Lileep Lv 12: ASTONISH/CONSTRICT/HARDEN + 1 vazio -> ACID
    # (lvl 11; cobertura Veneno).
    ("ROXANNE1-LILEEP", "src/data/trainer_parties.h",
     "    .iv = 100,\n    .lvl = 12,\n    .species = SPECIES_LILEEP,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_ASTONISH, MOVE_CONSTRICT, MOVE_HARDEN, MOVE_NONE}",
     "    .iv = 100,\n    .lvl = 12,\n    .species = SPECIES_LILEEP,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_ASTONISH, MOVE_CONSTRICT, MOVE_HARDEN, MOVE_ACID}", 1),
    # ---- Roxanne2 (rematch) — regras (b) e (c) ----
    # Nosepass Lv 26: SPARK duplicado -> THUNDERBOLT (lvl 40; a
    # Nosepass da Roxanne3 JA tem Thunderbolt na arvore).
    ("ROXANNE2-NOSEPASS", "src/data/trainer_parties.h",
     "    .iv = 200,\n    .lvl = 26,\n    .species = SPECIES_NOSEPASS,\n    .heldItem = ITEM_ORAN_BERRY,\n    .moves = {MOVE_ROCK_SLIDE, MOVE_SPARK, MOVE_THUNDER_WAVE, MOVE_SPARK}",
     "    .iv = 200,\n    .lvl = 26,\n    .species = SPECIES_NOSEPASS,\n    .heldItem = ITEM_ORAN_BERRY,\n    .moves = {MOVE_ROCK_SLIDE, MOVE_SPARK, MOVE_THUNDER_WAVE, MOVE_THUNDERBOLT}", 1),
    # Anorith Lv 25: CUT + ROCK_SMASH (HM fillers) -> FURY_CUTTER
    # (STAB Inseto, lvl 20) + BRICK_BREAK (TM31, cobertura Lutador).
    ("ROXANNE2-ANORITH", "src/data/trainer_parties.h",
     "    .iv = 150,\n    .lvl = 25,\n    .species = SPECIES_ANORITH,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_ROCK_TOMB, MOVE_METAL_CLAW, MOVE_CUT, MOVE_ROCK_SMASH}",
     "    .iv = 150,\n    .lvl = 25,\n    .species = SPECIES_ANORITH,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_ROCK_TOMB, MOVE_METAL_CLAW, MOVE_FURY_CUTTER, MOVE_BRICK_BREAK}", 1),
    # ---- Roxanne3 (rematch 2, pos-campeao) — regra (c) ----
    # Armaldo Lv 55: CUT + ROCK_SMASH -> SWORDS_DANCE (lvl 50;
    # setup — a Armaldo da Roxanne5 JA tem Swords Dance) +
    # EARTHQUAKE (TM26, cobertura Terra).
    ("ROXANNE3-ARMALDO", "src/data/trainer_parties.h",
     "    .iv = 255,\n    .lvl = 55,\n    .species = SPECIES_ARMALDO,\n    .heldItem = ITEM_KINGS_ROCK,\n    .moves = {MOVE_ROCK_TOMB, MOVE_METAL_CLAW, MOVE_CUT, MOVE_ROCK_SMASH}",
     "    .iv = 255,\n    .lvl = 55,\n    .species = SPECIES_ARMALDO,\n    .heldItem = ITEM_KINGS_ROCK,\n    .moves = {MOVE_ROCK_TOMB, MOVE_METAL_CLAW, MOVE_SWORDS_DANCE, MOVE_EARTHQUAKE}", 1),
    # Rhydon Lv 55: ROCK_SMASH -> BRICK_BREAK (TM31; mesmo tipo,
    # 75 BP no lugar de 40 BP, quebra telas).
    ("ROXANNE3-RHYDON", "src/data/trainer_parties.h",
     "    .iv = 255,\n    .lvl = 55,\n    .species = SPECIES_RHYDON,\n    .heldItem = ITEM_SOFT_SAND,\n    .moves = {MOVE_ROCK_SLIDE, MOVE_EARTHQUAKE, MOVE_SANDSTORM, MOVE_ROCK_SMASH}",
     "    .iv = 255,\n    .lvl = 55,\n    .species = SPECIES_RHYDON,\n    .heldItem = ITEM_SOFT_SAND,\n    .moves = {MOVE_ROCK_SLIDE, MOVE_EARTHQUAKE, MOVE_SANDSTORM, MOVE_BRICK_BREAK}", 1),
    # ---- Wattson1 (ginasio 3) — regras (e) e (c) ----
    # Magneton Lv 23: SONIC_BOOM (dano fixo 20, filler) -> SHOCK_WAVE
    # (TM34; STAB Eletrico que nunca erra — paralelo com o Voltorb
    # Lv 21 do Surge no Definitivo).
    ("WATTSON1-MAGNETON", "src/data/trainer_parties.h",
     "    .iv = 220,\n    .lvl = 23,\n    .species = SPECIES_MAGNETON,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_THUNDER_SHOCK, MOVE_THUNDER_WAVE, MOVE_SUPERSONIC, MOVE_SONIC_BOOM}",
     "    .iv = 220,\n    .lvl = 23,\n    .species = SPECIES_MAGNETON,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_THUNDER_SHOCK, MOVE_THUNDER_WAVE, MOVE_SUPERSONIC, MOVE_SHOCK_WAVE}", 1),
    # Manectric Lv 25: BITE (Sombrio 60 BP) -> CRUNCH (lvl 40;
    # mesmo tipo, 80 BP — o Manectric da Wattson2 JA tem Crunch).
    # Base 1.7.4+1.8 c/ mescla Mega: segura Manectite (preservada);
    # a forma antiga com Lum Berry esta em ALT_EDITS.
    ("WATTSON1-MANECTRIC", "src/data/trainer_parties.h",
     "    .iv = 250,\n    .lvl = 25,\n    .species = SPECIES_MANECTRIC,\n    .heldItem = ITEM_MANECTITE,\n    .moves = {MOVE_QUICK_ATTACK, MOVE_BITE, MOVE_SHOCK_WAVE, MOVE_HOWL}",
     "    .iv = 250,\n    .lvl = 25,\n    .species = SPECIES_MANECTRIC,\n    .heldItem = ITEM_MANECTITE,\n    .moves = {MOVE_QUICK_ATTACK, MOVE_CRUNCH, MOVE_SHOCK_WAVE, MOVE_HOWL}", 1),
    # ---- Wattson3 (rematch 2) — regra (e) ----
    # Lanturn Lv 55 (Eletrico/Agua) sem NENHUM golpe Eletrico:
    # RAIN_DANCE -> THUNDERBOLT (lvl 33; o Lanturn da Wattson2 JA
    # tem Thunderbolt; o Lanturn do Surge no Definitivo tem Shock
    # Wave).
    ("WATTSON3-LANTURN", "src/data/trainer_parties.h",
     "    .iv = 255,\n    .lvl = 55,\n    .species = SPECIES_LANTURN,\n    .heldItem = ITEM_WIKI_BERRY,\n    .moves = {MOVE_RAIN_DANCE, MOVE_DIVE, MOVE_THUNDER_WAVE, MOVE_CONFUSE_RAY}",
     "    .iv = 255,\n    .lvl = 55,\n    .species = SPECIES_LANTURN,\n    .heldItem = ITEM_WIKI_BERRY,\n    .moves = {MOVE_THUNDERBOLT, MOVE_DIVE, MOVE_THUNDER_WAVE, MOVE_CONFUSE_RAY}", 1),
    # ---- Flannery4 / FlanneryHard — regra (d) ----
    # Charizard Lv 60: DRAGON_CLAW (0 contra Fada) -> IRON_TAIL
    # (TM23) 2x. Precedente R1b: Charizard da Zinnia e do Winona5.
    ("FLANNERY4-CHARIZARD", "src/data/trainer_parties.h",
     "    .iv = 255,\n    .lvl = 60,\n    .species = SPECIES_CHARIZARD,\n    .heldItem = ITEM_CHARCOAL,\n    .moves = {MOVE_SUNNY_DAY, MOVE_HEAT_WAVE, MOVE_DRAGON_CLAW, MOVE_ROCK_SLIDE}",
     "    .iv = 255,\n    .lvl = 60,\n    .species = SPECIES_CHARIZARD,\n    .heldItem = ITEM_CHARCOAL,\n    .moves = {MOVE_SUNNY_DAY, MOVE_HEAT_WAVE, MOVE_IRON_TAIL, MOVE_ROCK_SLIDE}", 1),
    # Charizard Lv 62 (Hard): DRAGON_CLAW -> IRON_TAIL (TM23) 2x.
    ("FLANNERYHARD-CHARIZARD", "src/data/trainer_parties.h",
     "    .iv = 255,\n    .lvl = 62,\n    .species = SPECIES_CHARIZARD,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_FLAMETHROWER, MOVE_DRAGON_CLAW, MOVE_EARTHQUAKE, MOVE_WING_ATTACK}",
     "    .iv = 255,\n    .lvl = 62,\n    .species = SPECIES_CHARIZARD,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_FLAMETHROWER, MOVE_IRON_TAIL, MOVE_EARTHQUAKE, MOVE_WING_ATTACK}", 1),
    # ---- Norman2 / Norman5 — regra (c) ----
    # Zangoose Lv 50: CUT -> IRON_TAIL (TM23; 2x contra Fada).
    ("NORMAN2-ZANGOOSE", "src/data/trainer_parties.h",
     "    .iv = 250,\n    .lvl = 50,\n    .species = SPECIES_ZANGOOSE,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_SLASH, MOVE_SWORDS_DANCE, MOVE_CUT, MOVE_BRICK_BREAK}",
     "    .iv = 250,\n    .lvl = 50,\n    .species = SPECIES_ZANGOOSE,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_SLASH, MOVE_SWORDS_DANCE, MOVE_IRON_TAIL, MOVE_BRICK_BREAK}", 1),
    # Zangoose Lv 65: CUT -> AERIAL_ACE (TM40; cobre a fraqueza a
    # Lutador; nunca erra).
    ("NORMAN5-ZANGOOSE", "src/data/trainer_parties.h",
     "    .iv = 255,\n    .lvl = 65,\n    .species = SPECIES_ZANGOOSE,\n    .heldItem = ITEM_CHOICE_BAND,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_BRICK_BREAK, MOVE_IRON_TAIL, MOVE_RETURN, MOVE_CUT}",
     "    .iv = 255,\n    .lvl = 65,\n    .species = SPECIES_ZANGOOSE,\n    .heldItem = ITEM_CHOICE_BAND,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_BRICK_BREAK, MOVE_IRON_TAIL, MOVE_RETURN, MOVE_AERIAL_ACE}", 1),
    # ---- Winona2 (rematch 1) — regra (c) ----
    # Tropius Lv 49: ROCK_SMASH -> AERIAL_ACE (TM40; STAB Voador
    # que faltava — o set so tinha Giga Drain/Earthquake/Whirlwind).
    ("WINONA2-TROPIUS", "src/data/trainer_parties.h",
     "    .iv = 250,\n    .lvl = 49,\n    .species = SPECIES_TROPIUS,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_ROCK_SMASH, MOVE_GIGA_DRAIN, MOVE_EARTHQUAKE, MOVE_WHIRLWIND}",
     "    .iv = 250,\n    .lvl = 49,\n    .species = SPECIES_TROPIUS,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_AERIAL_ACE, MOVE_GIGA_DRAIN, MOVE_EARTHQUAKE, MOVE_WHIRLWIND}", 1),
    # ---- Wallace1 (campeao) / Wallace2 — regra (f) ----
    # Milotic Lv 51: DIVE (Agua 80 BP, 2 turnos) -> SURF (HM03;
    # 95 BP, 1 turno). Paralelo com a Milotic do Lance no
    # Definitivo (Surf/Mirror Coat/Ice Beam/Recover).
    ("WALLACE1-MILOTIC", "src/data/trainer_parties.h",
     "    .iv = 255,\n    .lvl = 51,\n    .species = SPECIES_MILOTIC,\n    .heldItem = ITEM_LEFTOVERS,\n    .moves = {MOVE_RECOVER, MOVE_DIVE, MOVE_ICE_BEAM, MOVE_TOXIC}",
     "    .iv = 255,\n    .lvl = 51,\n    .species = SPECIES_MILOTIC,\n    .heldItem = ITEM_LEFTOVERS,\n    .moves = {MOVE_RECOVER, MOVE_SURF, MOVE_ICE_BEAM, MOVE_TOXIC}", 1),
    # Milotic Lv 78: DIVE -> SURF (HM03).
    ("WALLACE2-MILOTIC", "src/data/trainer_parties.h",
     "    .iv = 255,\n    .lvl = 78,\n    .species = SPECIES_MILOTIC,\n    .heldItem = ITEM_LEFTOVERS,\n    .evs = {252, 0, 0, 0, 0, 252},\n    .moves = {MOVE_DIVE, MOVE_RECOVER, MOVE_LIGHT_SCREEN, MOVE_TOXIC}",
     "    .iv = 255,\n    .lvl = 78,\n    .species = SPECIES_MILOTIC,\n    .heldItem = ITEM_LEFTOVERS,\n    .evs = {252, 0, 0, 0, 0, 252},\n    .moves = {MOVE_SURF, MOVE_RECOVER, MOVE_LIGHT_SCREEN, MOVE_TOXIC}", 1),
    # ---- Wally VR5 (D13: so ajustes leves de golpes) — regra (a) ----
    # Swellow Lv 72: SKY_ATTACK/FACADE/STEEL_WING + slot vazio ->
    # AERIAL_ACE (lvl 38; STAB Voador confiavel).
    ("WALLYVR5-SWELLOW", "src/data/trainer_parties.h",
     "    .iv = 255,\n    .lvl = 72,\n    .species = SPECIES_SWELLOW,\n    .heldItem = ITEM_CHOICE_BAND,\n    .moves = {MOVE_SKY_ATTACK, MOVE_FACADE, MOVE_STEEL_WING, MOVE_NONE}",
     "    .iv = 255,\n    .lvl = 72,\n    .species = SPECIES_SWELLOW,\n    .heldItem = ITEM_CHOICE_BAND,\n    .moves = {MOVE_SKY_ATTACK, MOVE_FACADE, MOVE_STEEL_WING, MOVE_AERIAL_ACE}", 1),
]

# Formas ANTIGAS aceitas (base pre-Mega, arvore 19c): id ->
# [(ancora antiga, texto novo correspondente)]. A forma atual
# (EDITS) e a da base 1.7.4+1.8 com mescla Mega; a antiga continua
# aplicavel e cai no mesmo intento (BITE -> CRUNCH), preservando o
# item que aquela base tinha. Ver nota 2026-12-11 no docstring.
ALT_EDITS = {
    # Manectric sem pedra Mega (item antigo).
    "WATTSON1-MANECTRIC": [(
        "    .iv = 250,\n    .lvl = 25,\n    .species = SPECIES_MANECTRIC,\n    .heldItem = ITEM_LUM_BERRY,\n    .moves = {MOVE_QUICK_ATTACK, MOVE_BITE, MOVE_SHOCK_WAVE, MOVE_HOWL}",
        "    .iv = 250,\n    .lvl = 25,\n    .species = SPECIES_MANECTRIC,\n    .heldItem = ITEM_LUM_BERRY,\n    .moves = {MOVE_QUICK_ATTACK, MOVE_CRUNCH, MOVE_SHOCK_WAVE, MOVE_HOWL}")],
}

NEW_MOVES = ["MOVE_MUD_SPORT", "MOVE_WATER_GUN", "MOVE_ACID",
             "MOVE_THUNDERBOLT", "MOVE_FURY_CUTTER", "MOVE_BRICK_BREAK",
             "MOVE_SWORDS_DANCE", "MOVE_EARTHQUAKE", "MOVE_SHOCK_WAVE",
             "MOVE_CRUNCH", "MOVE_IRON_TAIL", "MOVE_AERIAL_ACE",
             "MOVE_SURF"]


def count_slots(edit):
    """Numero de slots de golpe que a edicao troca (comparando as
    listas de .moves da ancora e do texto novo)."""
    def moves(text):
        m = re.search(r"\.moves = \{([^}]*)\}", text)
        return [x.strip() for x in m.group(1).split(",")]
    old_moves, new_moves = moves(edit[2]), moves(edit[3])
    return sum(1 for a, b in zip(old_moves, new_moves) if a != b)
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(repo):
    files = {}
    for rel in sorted({e[1] for e in EDITS} | {"include/constants/moves.h"}):
        p = Path(repo) / rel
        if not p.is_file():
            print(f"R1c: FAIL — arquivo ausente: {rel}", file=sys.stderr)
            sys.exit(2)
        data = p.read_bytes()
        if b"\r\n" in data:
            print(f"R1c: FAIL — CRLF em {rel}", file=sys.stderr)
            sys.exit(2)
        try:
            files[rel] = data.decode("utf-8")
        except UnicodeDecodeError:
            print(f"R1c: FAIL — nao UTF-8: {rel}", file=sys.stderr)
            sys.exit(2)
    return files


def check_preconditions(repo, files):
    moves_h = files["include/constants/moves.h"]
    for mv in NEW_MOVES:
        if f"#define {mv} " not in moves_h:
            print(f"R1c: FAIL — golpe novo ausente em moves.h: {mv}", file=sys.stderr)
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
    ap = argparse.ArgumentParser(description="R1c 1.9: chefes de Hoenn com o Definitivo como base.")
    ap.add_argument("--repo", required=True, help="caminho da arvore (copia 19c)")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    repo = Path(args.repo)
    files = load(repo)
    check_preconditions(repo, files)
    pending, applied, invalid = state(files)

    if invalid:
        for edit_id, olds, news, count in invalid:
            print(f"R1c: ESTADO INVALIDO {edit_id}: old={olds} new={news} esperado={count}",
                  file=sys.stderr)
        print("R1c: FAIL-high — nada foi escrito.", file=sys.stderr)
        return 2

    if args.check:
        if pending:
            print(f"R1c: PENDENTE ({len(pending)}/{len(EDITS)}): {', '.join(p[0] for p in pending)}")
            return 1
        print(f"R1c: APLICADO ({len(applied)}/{len(EDITS)} edicoes)")
        return 0

    if args.dry_run:
        print(f"R1c: dry-run — {len(pending)} pendentes, {len(applied)} aplicados, "
              f"de {len(EDITS)} edicoes; nada escrito.")
        for edit_id, _v in pending:
            print(f"  + {edit_id}")
        return 0

    if not pending:
        print(f"R1c: SKIP — ja aplicado ({len(applied)}/{len(EDITS)} edicoes); nada mudou.")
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
        print(f"R1c: aplicado {edit_id} ({rel})")

    # Round-trip: re-ler e conferir o estado final.
    files2 = load(repo)
    pending2, applied2, invalid2 = state(files2)
    if invalid2 or pending2:
        print(f"R1c: FAIL pos-aplicacao — pendentes={pending2} invalidos={invalid2}",
              file=sys.stderr)
        return 2
    print(f"R1c: OK — {len(applied2)}/{len(EDITS)} edicoes aplicadas "
          f"({sum(count_slots(e) for e in EDITS)} slots de golpe).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
