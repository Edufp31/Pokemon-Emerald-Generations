#!/usr/bin/env python3
"""
apply_mega_rayquaza_17.py - Pokemon-Emerald-Generations (Mega Rayquaza, 456, para a 1.7)

Integracao do Mega Rayquaza via Dragon Ascent (sem pedra), padrao Fatia:
pre-validacao atomica de TODAS as ancoras antes de escrever qualquer byte
(--check falha limpo com exit 1 nomeando a ancora; --dry-run escreve 0 bytes),
idempotencia em TODOS os caminhos, fail-high (nenhum replace sem checar que
houve exatamente 1 ocorrencia da ancora), md5 pos-escrita e py_compile limpo.
Codigo C inserido em C89 (declaracoes no inicio do bloco).

Decisoes ja tomadas (aplicadas exatamente como decididas; nao reabertas aqui):
1. MOVE_NAME_LENGTH 12 -> 13 em include/constants/global.h. Verificado: so
   afeta as linhas de gMoveNames (13 -> 14 bytes) e TEXT_BUFF_ARRAY_COUNT
   (include/battle_message.h), que continua 16 por causa do max(16, ...).
2. Tutor: criar `#define TUTOR_MOVE_DRAGON_ASCENT 30` + TUTOR_MOVE_COUNT
   30 -> 31 (include/constants/party_menu.h) + entrada
   `[TUTOR_MOVE_DRAGON_ASCENT] = MOVE_DRAGON_ASCENT,` em gTutorMoves +
   `| TUTOR(MOVE_DRAGON_ASCENT)` no bloco [SPECIES_RAYQUAZA] de
   tutor_learnsets.h (terminador `)),` - NAO `},`).
3. Elevacao: copiar o 6 do Rayquaza base em gEnemyMonElevation para a 456.
4. Nome/icone/cry SO para a 456 (desenho DESIGN-DRAGON-ASCENT.md secao 5.4):
   gSpeciesNames[456] = "RAYQUAZA"; gMonIconTable[456] = gMonIcon_Rayquaza +
   gMonIconPaletteIndices[456] = 1 (valores copiados da base);
   gSpeciesIdToCryId [SPECIES_RAYQUAZA_MEGA - 277] = 371. As 40 Megas
   416-455 ficam como estao (lacuna pre-existente, fora do escopo).
5. SEM linha na gMegaEvolutionTable (sem pedra; o gatilho e a funcao
   paralela). SEM "[MEGA]" em lugar nenhum (ja consertado para " (MEGA)"
   na arvore). Nenhum literal novo usa `[` ou `]` (nao existem em
   charmap.txt); todos os literais novos sao validados contra charmap.txt
   e, se o binario existir, com o preproc do pin (tools/preproc/preproc).

O que este script faz (32 arquivos de codigo + 4 assets):
- A. Assets embutidos em base64 (ZIP aprovado rayquaza_mega_v3.zip,
  SHA-256 3eb6e50a...; md5 verificados no plano) em
  graphics/pokemon/rayquaza_mega/{anim_front.png, back.png, normal.pal,
  shiny.pal}. Arquivo existente divergente aborta (fail-high); byte-identico
  da SKIP.
- B. Especie 456 (padrao Fatia 4 v6): define + NUM_SPECIES; species_info
  copiando o bloco [SPECIES_RAYQUAZA] com stats 105/180/100/180/100/115,
  types {TYPE_DRAGON, TYPE_FLYING}, abilities {ABILITY_AIR_LOCK,
  ABILITY_NONE}; dex map; learnset pointer; bloco TM/HM copiando a base
  (36 campos); coords frente/tras copiando a base; footprint
  gMonFootprint_Rayquaza; externs gMonFrontPic/BackPic/Palette/
  ShinyPalette_RayquazaMega em include/graphics.h; INCBIN frente em
  src/anim_mon_front_pics.c e tras/pal/shiny em src/data/graphics/pokemon.h;
  entradas nas 4 tabelas de sprite; elevacao 6.
- C. Golpe Dragon Ascent: MOVE_DRAGON_ASCENT 355 + MOVES_COUNT 356;
  EFFECT_DRAGON_ASCENT 216 + NUM_BATTLE_MOVE_EFFECTS 217; entrada em
  src/data/battle_moves.h (formato da ultima entrada, Psycho Boost);
  nome em move_names.h; descricao em move_descriptions.h (definicao e
  tabela tratadas SEPARADAMENTE - a ancora sPsychoBoostDescription tem
  2 ocorrencias; e o bug da v1 do Gemini).
- D. Battle script do efeito (ver "Mecanismo do battle script" abaixo).
- E. Gatilho: GetRayquazaMegaEvolutionTargetSpecies() em src/pokemon.c
  (+ declaracao em include/pokemon.h) e os 3 call sites (START_BUTTON e
  indicador em battle_controller_player.c; transformacao em battle_util.c,
  onde o Rayquaza SO mega-evolui no lado do jogador).
- F. Summary: PrintMoveNameAndPP imprime com FONT_NARROW quando o nome
  mede > 72 px em FONT_NORMAL (sTextColors[1], bgColor 0).
- G. Pre-condicoes: marcadores da cadeia F1->F5 (SPECIES_BLAZIKEN_MEGA 416,
  GetMegaEvolutionTargetSpecies, SPECIES_TYRANITAR_MEGA 455). Se faltarem,
  exit 1 nomeando a Fatia que falta, sem escrever nada.

Mecanismo do battle script (parte de maior risco; investigado na arvore de
referencia grafica-18/scratch-r1-speckles/tree/):
- NAO existe flag MOVE_EFFECT_* combinada DEF+SPDEF para baixo
  (include/constants/battle.h:234-298: 37 = MOVE_EFFECT_ATK_DEF_DOWN,
  59 = MOVE_EFFECT_SP_ATK_TWO_DOWN; nada para DEF+SPDEF). Nenhuma flag
  nova foi inventada: nao ha handler para ela.
- Precedente 1 - sequencia de dano inline: BattleScript_EffectLeafBlade
  (data/battle_scripts_1.s:900-943) duplica a sequencia de dano do
  BattleScript_EffectHit (:238-268) com rotulos proprios, em vez de
  `goto BattleScript_EffectHit`, porque o efeito tem comportamento
  pos-dano proprio. BattleScript_EffectDragonAscent faz o mesmo.
- Precedente 2 - queda de DOIS stats do usuario: BattleScript_AtkDefDown
  (data/battle_scripts_1.s:3703-3719), alcancado pelo handler SetMoveEffect
  (src/battle_script_commands.c:2892-2895, `case MOVE_EFFECT_ATK_DEF_DOWN:
  // SuperPower`), baixa ATQ e depois DEF do BS_ATTACKER em 1 estagio
  cada, via `setstatchanger` + `statbuffchange` encadeados, com
  `playstatchangeanimation`, `gStatDownStringIds` e
  `B_MSG_STAT_WONT_DECREASE`. O bloco de queda do Dragon Ascent copia
  essa cadeia com STAT_DEF e depois STAT_SPDEF (BIT_DEF | BIT_SPDEF;
  STAT_SPDEF existe em include/constants/pokemon.h:80 e BIT_SPDEF em
  include/constants/battle_script_commands.h:133), terminando com
  `goto BattleScript_MoveEnd` em vez de `return` (inline, nao empilhado
  via BattleScriptPush).
- Precedente 3 - o par Superpower/Overheat: BattleScript_EffectSuperpower
  (data/battle_scripts_1.s:2464-2466) e BattleScript_EffectOverheat
  (:2724-2726) sao o modelo de "efeito de golpe que baixa stats do
  usuario"; a diferenca e que os dois delegam a queda ao SetMoveEffect
  via `setmoveeffect` (flag unica existente), o que o Dragon Ascent nao
  pode fazer por falta de flag DEF+SPDEF.
- Ordem: a queda vem ANTES do `tryfaintmon BS_TARGET` (mesma posicao do
  `seteffectwithchance` no EffectHit), como no Superpower/Overheat: os
  stats caem mesmo que o alvo desmaie. Em erro (miss/protect) o
  `attackcanceler`/`accuracycheck` desvia antes do bloco de queda.
- Tabela: entrada `.4byte BattleScript_EffectDragonAscent` em
  gBattleScriptsForMoveEffects logo apos a linha do LeafBlade, COPIANDO
  o espacamento exato da linha vizinha (a coluna do `@` e 50; a linha
  nova tem 11 espacos antes do `@` porque o nome e 3 caracteres maior).
  A ancora da v2 do Gemini nao existe por espacamento errado.

O que este script NAO faz:
- Nao adiciona linha na gMegaEvolutionTable (sem pedra).
- Nao preenche nome/icone/cry das 40 Megas 416-455 (lacuna pre-existente;
  so a 456, por decisao).
- Nao executa `make`, nao roda o preproc como build, nao altera o Git.
- Nao toca em gMonStillFrontPicTable, gEvolutionTable, gBardSounds_Pokemon
  nem gOWESpeciesBehaviorMap (nenhuma Mega tem entrada; fora do escopo).
- Se alguma ancora do estado pos-F1->F5 diferir, aborta na pre-validacao
  antes de escrever qualquer arquivo.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile

# ---------------------------------------------------------------------------
# Assets embutidos (ZIP aprovado rayquaza_mega_v3.zip, SHA-256 3eb6e50a...).
# md5 conferidos contra o ZIP antes da escrita (ver RAYQUAZA_ASSETS_MD5).
# ---------------------------------------------------------------------------

RAYQUAZA_MEGA_FRONT_B64 = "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"

RAYQUAZA_MEGA_BACK_B64 = "iVBORw0KGgoAAAANSUhEUgAAAEAAAABABAMAAABYR2ztAAAAMFBMVEXe3t7/4FLyzETxrzrVpTi4iDaJaDRgXDVRRTFIOC44NjMxMTAsKignJyciIiFBikVxu9zvAAAE+klEQVR4nH2U329SZxjHH6h0+OuEQ3W7hUObebGL9hzqbnbhPMVodlOFQ6vTxKRQ1HVNl2mrnTPdFq1jjTGLm+I604ul1vdQ0hu1IiO9mNrCC9nNzGwp4WJbrYX3b9jzHrBQUd8EDrzv5zzP9/n1Arxu2W2v3V5foii+lTDhaUMdYSrvmCQbOA0v9XYdeGwSwS4Z6M46wCwi4HLaKsCWes8SQBN8jKZPGMBEvTi7y2ZImR15A/BybR3lQPjNgDDFqbcAEEfzW8lbgO0PAbZtABpeIXIzaKZ2Y9PGc+v82RlIjdTsWDprz//2Tw36z8/P1QMm/rXtvv+UHo8lyZ+1wB7jISqK0joVGiYkmmPpiVqglb8vO/BxrDdMyGnpwzxLvAqYeTVg8gQZ1fxDAX8sUwfwFhDmCQlo00uz3s/GasPkGlpRo5DSi0T7iJVSg7tzNYALozDzH5k78djixQ8YTZ3rCdUAPij3mHU8EtdLPzqFYurcH6JYBTrwY8PP9wvjJJY3y32MTq60VQFLM5YDdd7IRmgsn7TZD+eK999rc24A7CZ08Gx8cSm8arO3JFmq84uqhU3t2I5NEMlEaHrt94INlE9ZDL6xVQEMQrVZx+kYjZfWvsOD5psj1m8d6wHs3YMdYZunz8ayJPbcgQGbv74Kv9nW64SASXT8QleiWZJ/7uDtIzyFvyoCO8sWHMJ5ukJLpMQOtfH9BDytCOgEMwIyWGn+RnaJvPj3wEEQ1uaEQrECqGBpwULAz3m4ydjDtX/6Tus5/VE1ix4DsMEqwAWGq2DftZaNFqrD6YFNLeVEA9boJGNmEFjxLjSGBso5aAF3ewXYQue1OcHE45+AlQeXylEg4NfAUL4l+kjD13iKt7MV+uTsaMWCR/QEy8Dj4ABvTpiOp/Xl1IV7x7GKLgQOOe0HDWBBm+DN+YmeWCQJ2q+jlwYHargmOUXsCUFPX8RObGh/P51dihMazqMP1QEWpdMrO8UWh0DomW6Alb2+3v7VXIoklxmAlwMOi4o2xC5Cg/4so8G7XUM3dEqKZLoMqDL4ZAmR/YkzflZ6FvB1XTkbHs2niG4AoLqhUZEkxSl2Pwm96O29FNzFrINXssEwKYC32QDgJzThcopjySiloRimRWC5wBEyA168Md0KNoVXkiTZueuFnqP3rjbhCEyzM8NkAnw4kBYOaNyEtCNFMjQ1gD2z+Xr+v1MkBhYnHqroZ7dimDhKEjl6W+VN9eTzI+SHMuCTMU09hol3U/ryQrGHZ/7EwvBUN1jbEMA0eFp9eH3Isj1OMhHgF0EvzS9OHobGQzvwj1eRWnySKNrdcl88mja1wraxPppL3D6MlkXDhJEoJDqOpkn0S7BGFs5nlsgqlvOas4m3hco1SpLYtI/OBjXYnL7zay6lPy8ANMq8kGDxuj1ah6oo7v7JYZLE9qU0nshysV6niLMBO7lIj09V9i/PhgjRiw9JlCY5cFoW7XugGV/G5Vb3jTNNC98eZkTPzJ7jQKPKtXENLk7cypd6te5gVwxdkHLfemUuHxUqiks5kF3LPdYCWqC/uEimyvdUo8oJ0e6SJaV9ZA5K6cgDTbuVD4UvlUcDAip2nF2RJZf7OP9fovT6VyxXHDxeGa53erg+dNFRufpYkWZZlhXW57NMKB0nX24IjBXZ5bnqBFs1jNJzGWrW5tpzXENDQwMbNoSrxuN/S5TfBhsh0jIAAAAASUVORK5CYII="

RAYQUAZA_MEGA_NORMAL_PAL_B64 = "SkFTQy1QQUwKMDEwMAoxNgoyMjIgMjIyIDIyMgoyNTUgMjI0IDgyCjI0MiAyMDQgNjgKMjQxIDE3NSA1OAoyMTMgMTY1IDU2CjE4NCAxMzYgNTQKMTM3IDEwNCA1Mgo5NiA5MiA1Mwo4MSA2OSA0OQo3MiA1NiA0Ngo1NiA1NCA1MQo0OSA0OSA0OAo0NCA0MiA0MAozOSAzOSAzOQozNCAzNCAzMwo2NSAxMzggNjkK"

RAYQUAZA_MEGA_SHINY_PAL_B64 = "SkFTQy1QQUwKMDEwMAoxNgoyMjIgMjIyIDIyMgoyNTQgMjIzIDc4CjI0MyAyMTEgNzcKMjQxIDE3NiA1OAoyMDggMTY0IDU5CjE3NyAxMjAgNTIKMTQwIDcyIDYxCjE2NSA2MSA3Mgo2MyA1OCA1NwoxMjYgNDIgNTYKNzYgMzggNDQKNTAgNDkgNDkKNDcgNDAgNDEKNDAgMzkgMzkKMzUgMzQgMzQKMjMgMjIgMjIK"

# md5 do ZIP aprovado rayquaza_mega_v3.zip (SHA-256 3eb6e50a...), por arquivo.
RAYQUAZA_ASSETS_MD5 = {
    "anim_front.png": "ffe593c7b1787a4bfabed75dd79f4a10",
    "back.png": "06d8929623d51a7d2315ccae57f1b81b",
    "normal.pal": "1291b129c722baaf4e2bf98c0b258c1c",
    "shiny.pal": "89bfa13f0755cf0d1538d922d852a5c9",
}

# ---------------------------------------------------------------------------
# Ancoras (texto exato medido na arvore de referencia, cadeia pos-F1->F5)
# ---------------------------------------------------------------------------

ANCHOR_SPECIES_LAST_DEFINE = "#define SPECIES_TYRANITAR_MEGA 455"
ANCHOR_NUM_SPECIES_PRE = "#define NUM_SPECIES (SPECIES_TYRANITAR_MEGA + 1)"
ANCHOR_NUM_SPECIES_POST = "#define NUM_SPECIES (SPECIES_RAYQUAZA_MEGA + 1)"
ANCHOR_MOVE_NAME_LENGTH = "#define MOVE_NAME_LENGTH 12"
ANCHOR_PSYCHO_BOOST_DEFINE = "#define MOVE_PSYCHO_BOOST 354"
ANCHOR_MOVES_COUNT_PRE = "#define MOVES_COUNT 355"
ANCHOR_LEAF_BLADE_EFFECT = "#define EFFECT_LEAF_BLADE 215"
ANCHOR_NUM_EFFECTS_PRE = "#define NUM_BATTLE_MOVE_EFFECTS 216"
ANCHOR_TUTOR_FURY_CUTTER = "#define TUTOR_MOVE_FURY_CUTTER     29"
ANCHOR_TUTOR_COUNT_PRE = "#define TUTOR_MOVE_COUNT           30"
ANCHOR_DEX_MAP = "    SPECIES_TO_NATIONAL(CHIMECHO),"
ANCHOR_GET_MEGA_DECL = "u16 GetMegaEvolutionTargetSpecies(u16 species, u16 heldItem);"

GET_MEGA_FUNC = """u16 GetMegaEvolutionTargetSpecies(u16 species, u16 heldItem)
{
    u32 i;
    if (heldItem == ITEM_NONE)
        return SPECIES_NONE;
    for (i = 0; i < ARRAY_COUNT(gMegaEvolutionTable); i++)
    {
        if (gMegaEvolutionTable[i].item == heldItem && gMegaEvolutionTable[i].baseSpecies == species)
            return gMegaEvolutionTable[i].megaSpecies;
    }
    return SPECIES_NONE;
}"""

GET_RAYQUAZA_MEGA_FUNC = """u16 GetRayquazaMegaEvolutionTargetSpecies(u16 species, const u16 *moves)
{
    u32 i;
    if (species != SPECIES_RAYQUAZA)
        return SPECIES_NONE;
    for (i = 0; i < MAX_MON_MOVES; i++)
    {
        if (moves[i] == MOVE_DRAGON_ASCENT)
            return SPECIES_RAYQUAZA_MEGA;
    }
    return SPECIES_NONE;
}"""

# Descricao do Dragon Ascent (pt-BR sem acentos, 4 linhas). Validada contra
# charmap.txt no plano (ver validate_new_literals); nenhum `[` nem `]`.
DRAGON_ASCENT_DESCRIPTION_LINES = [
    "Mergulha com tudo",
    "contra o alvo. Cai",
    "a Defesa e a Defesa",
    "Especial do usuario.",
]

PSYCHO_BOOST_DESC_DEF = """static const u8 sPsychoBoostDescription[] = _(
    "Um ataque intenso\\n"
    "que tambem diminui\\n"
    "muito o ATQ. ESP. do\\n"
    "usuario.");"""

# Battle script novo. Precedentes citados no docstring: EffectLeafBlade
# (sequencia de dano inline) + AtkDefDown (queda de 2 stats do usuario).
BATTLE_SCRIPT_DRAGON_ASCENT = """BattleScript_EffectDragonAscent::
\tjumpifnotmove MOVE_SURF, BattleScript_DragonAscentHitFromAtkCanceler
\tjumpifnostatus3 BS_TARGET, STATUS3_UNDERWATER, BattleScript_DragonAscentHitFromAtkCanceler
\torword gHitMarker, HITMARKER_IGNORE_UNDERWATER
\tsetbyte sDMG_MULTIPLIER, 2
BattleScript_DragonAscentHitFromAtkCanceler::
\tattackcanceler
BattleScript_DragonAscentHitFromAccCheck::
\taccuracycheck BattleScript_PrintMoveMissed, ACC_CURR_MOVE
BattleScript_DragonAscentHitFromAtkString::
\tattackstring
\tppreduce
BattleScript_DragonAscentHitFromCritCalc::
\tcritcalc
\tdamagecalc
\ttypecalc
\tadjustnormaldamage
BattleScript_DragonAscentHitFromAtkAnimation::
\tattackanimation
\twaitanimation
\teffectivenesssound
\thitanimation BS_TARGET
\twaitstate
\thealthbarupdate BS_TARGET
\tdatahpupdate BS_TARGET
\tcritmessage
\twaitmessage B_WAIT_TIME_LONG
\tresultmessage
\twaitmessage B_WAIT_TIME_LONG
\tsetbyte sSTAT_ANIM_PLAYED, FALSE
\tplaystatchangeanimation BS_ATTACKER, BIT_DEF | BIT_SPDEF, STAT_CHANGE_CANT_PREVENT | STAT_CHANGE_NEGATIVE | STAT_CHANGE_MULTIPLE_STATS
\tplaystatchangeanimation BS_ATTACKER, BIT_DEF, STAT_CHANGE_CANT_PREVENT | STAT_CHANGE_NEGATIVE
\tsetstatchanger STAT_DEF, 1, TRUE
\tstatbuffchange MOVE_EFFECT_AFFECTS_USER | MOVE_EFFECT_CERTAIN | STAT_CHANGE_ALLOW_PTR, BattleScript_DragonAscentTrySpDef
\tjumpifbyte CMP_EQUAL, cMULTISTRING_CHOOSER, B_MSG_STAT_WONT_DECREASE, BattleScript_DragonAscentTrySpDef
\tprintfromtable gStatDownStringIds
\twaitmessage B_WAIT_TIME_LONG
BattleScript_DragonAscentTrySpDef::
\tplaystatchangeanimation BS_ATTACKER, BIT_SPDEF, STAT_CHANGE_CANT_PREVENT | STAT_CHANGE_NEGATIVE
\tsetstatchanger STAT_SPDEF, 1, TRUE
\tstatbuffchange MOVE_EFFECT_AFFECTS_USER | MOVE_EFFECT_CERTAIN | STAT_CHANGE_ALLOW_PTR, BattleScript_DragonAscentEnd
\tjumpifbyte CMP_EQUAL, cMULTISTRING_CHOOSER, B_MSG_STAT_WONT_DECREASE, BattleScript_DragonAscentEnd
\tprintfromtable gStatDownStringIds
\twaitmessage B_WAIT_TIME_LONG
BattleScript_DragonAscentEnd::
\ttryfaintmon BS_TARGET
\tgoto BattleScript_MoveEnd"""

ANCHOR_EFFECT_OVERHEAT_SCRIPT = """BattleScript_EffectOverheat::
\tsetmoveeffect MOVE_EFFECT_SP_ATK_TWO_DOWN | MOVE_EFFECT_AFFECTS_USER | MOVE_EFFECT_CERTAIN
\tgoto BattleScript_EffectHit"""

# ---------------------------------------------------------------------------
# Helpers (padrao Fatia 4 v6)
# ---------------------------------------------------------------------------


def decode_verified_asset(label: str, b64_str: str, expected_md5: str) -> bytes:
    raw = base64.b64decode("".join(b64_str.split()), validate=True)
    actual_md5 = hashlib.md5(raw).hexdigest()
    if actual_md5 != expected_md5:
        raise ValueError(
            f"Asset embutido corrompido ({label}): md5={actual_md5}, "
            f"esperado={expected_md5}"
        )
    return raw


def extract_species_block(sp_info_text: str, species_const: str) -> str:
    pat = re.compile(rf"(\[{re.escape(species_const)}\]\s*=\s*\{{.*?\n\s*\}},?)", re.DOTALL)
    m = pat.search(sp_info_text)
    if not m:
        raise RuntimeError(f"Bloco de {species_const} nao encontrado em species_info.h")
    block = m.group(1)
    if not block.endswith(","):
        block = block + ","
    return block


def extract_tmhm_block(tmhm_text: str, base_species: str) -> str:
    pat = re.compile(rf"(\[{re.escape(base_species)}\]\s*=\s*\{{.*?\n\s*\}}\s*\}},)", re.DOTALL)
    m = pat.search(tmhm_text)
    if not m:
        raise RuntimeError(f"Bloco TM/HM de {base_species} nao encontrado em tmhm_learnsets.h")
    return m.group(1)


def extract_coord_line(coords_text: str, base_species: str, mega_species: str, label: str) -> str:
    pat = re.compile(rf"^\s*\[{re.escape(base_species)}\]\s*=\s*\{{[^\n]+\}},?", re.MULTILINE)
    m = pat.search(coords_text)
    if not m:
        raise RuntimeError(f"Coordenada base de {base_species} nao encontrada em {label}")
    line = m.group(0).replace(f"[{base_species}]", f"[{mega_species}]", 1)
    if not line.endswith(","):
        line += ","
    return line + "\n"


def build_mega_species_info_entry(base_block: str) -> str:
    # Stats oficiais da Mega (105/180/100/180/100/115), types e abilities
    # do desenho secao 5.4; o resto dos campos copia a base (metodo F4 v6).
    # Ordem da tupla: (HP, ATK, DEF, SPATK, SPDEF, SPEED).
    hp, atk, df, spa, spd, spe = (105, 180, 100, 180, 100, 115)
    entry = base_block.replace("[SPECIES_RAYQUAZA]", "[SPECIES_RAYQUAZA_MEGA]", 1)
    scalar_replacements = {
        "baseHP": str(hp),
        "baseAttack": str(atk),
        "baseDefense": str(df),
        "baseSpeed": str(spe),
        "baseSpAttack": str(spa),
        "baseSpDefense": str(spd),
    }
    for field, val in scalar_replacements.items():
        entry, count = re.subn(
            rf"(\.{field}\s*=\s*)([^\n,]+)",
            rf"\g<1>{val}",
            entry,
            count=1,
        )
        if count == 0:
            raise RuntimeError(f"Campo .{field} ausente no bloco base de SPECIES_RAYQUAZA")
    brace_replacements = {
        "types": "{ TYPE_DRAGON, TYPE_FLYING }",
        "abilities": "{ABILITY_AIR_LOCK, ABILITY_NONE}",
    }
    for field, val in brace_replacements.items():
        entry, count = re.subn(
            rf"(\.{field}\s*=\s*)\{{[^}}]*\}}",
            rf"\g<1>{val}",
            entry,
            count=1,
        )
        if count == 0:
            raise RuntimeError(f"Campo .{field} ausente no bloco base de SPECIES_RAYQUAZA")
    return entry


def insert_before_header_endif(text: str, addition: str, label: str) -> str:
    idx = text.rfind("#endif")
    if idx == -1:
        raise RuntimeError(f"Guarda '#endif' nao encontrada em {label}")
    prefix = text[:idx]
    if prefix and not prefix.endswith("\n"):
        addition = "\n" + addition
    return prefix + addition + text[idx:]


def insert_before_last_closing_brace(text: str, addition: str, label: str) -> str:
    idx = text.rfind("};")
    if idx == -1:
        raise RuntimeError(f"Fechamento '}};' nao encontrado em {label}")
    return text[:idx] + addition + text[idx:]


def ensure_trailing_comma_before_insert(text: str, insert_pos: int) -> str:
    prefix = text[:insert_pos].rstrip()
    if prefix.endswith("}") and not prefix.endswith("},"):
        brace_idx = text[:insert_pos].rfind("}")
        return text[: brace_idx + 1] + "," + text[brace_idx + 1 :]
    return text


def replace_once(text: str, anchor: str, replacement: str, label: str) -> str:
    """Fail-high: a ancora tem que ocorrer exatamente 1 vez; senao aborta."""
    count = text.count(anchor)
    if count != 1:
        raise RuntimeError(
            f"Ancora em {label} encontrada {count} vez(es), esperado 1.\nAncora:\n{anchor}"
        )
    return text.replace(anchor, replacement, 1)


def parse_charmap_chars(root: Path) -> set[str]:
    """Le charmap.txt e devolve o conjunto de caracteres literais validos."""
    charmap_path = root / "charmap.txt"
    if not charmap_path.exists():
        raise FileNotFoundError(f"Arquivo obrigatorio nao encontrado: {charmap_path}")
    chars: set[str] = set()
    for line in charmap_path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^'(.)'\s*=", line)
        if m:
            chars.add(m.group(1))
    # Escapes de preproc ('\\n' = FE etc.): o `\n` dentro de string C e
    # valido; os demais escapes ('\\l', '\\p', "\\'") nao sao usados aqui.
    if "'\\n'" not in charmap_path.read_text(encoding="utf-8"):
        raise RuntimeError("Ancora charmap ausente: entrada '\\n' nao encontrada em charmap.txt")
    if not chars:
        raise RuntimeError("charmap.txt nao rendeu nenhum caractere literal.")
    return chars


def validate_new_literals(root: Path) -> None:
    """Valida todos os literais novos contra o charmap (fail-high).

    Regras: nenhum literal novo usa `[` ou `]` (nao existem no charmap);
    todo caractere tem que estar no charmap.txt. Se o binario do preproc
    do pin existir em tools/preproc/preproc, roda-o tambem sobre os
    literais (fail-high se rejeitar); se nao existir, registra o skip e
    segue (a validacao pelo charmap e o gate duro).
    """
    chars = parse_charmap_chars(root)
    literals = ["DRAGON ASCENT", "RAYQUAZA"] + DRAGON_ASCENT_DESCRIPTION_LINES
    for lit in literals:
        if "[" in lit or "]" in lit:
            raise RuntimeError(f"Literal novo usa '[' ou ']' (fora do charmap): {lit!r}")
        missing = sorted({c for c in lit if c not in chars})
        if missing:
            raise RuntimeError(
                f"Literal novo {lit!r} tem caracteres fora do charmap.txt: {missing}"
            )
    preproc = root / "tools" / "preproc" / "preproc"
    if preproc.exists() and preproc.is_file():
        import os

        if not os.access(preproc, os.X_OK):
            print("[AVISO] preproc existe mas nao e executavel; validacao pelo charmap ja passou.")
            return
        src_lines = [
            'static const u8 sDragonAscentDescription[] = _("' + "\\n".join(
                DRAGON_ASCENT_DESCRIPTION_LINES) + '");',
            'static const u8 sDragonAscentName[] = _("DRAGON ASCENT");',
        ]
        with tempfile.NamedTemporaryFile(
            "w", suffix=".c", prefix="rayquaza_charmap_", delete=False, encoding="utf-8"
        ) as tmp:
            tmp.write("\n".join(src_lines) + "\n")
            tmp_path = Path(tmp.name)
        try:
            proc = subprocess.run(
                [str(preproc), str(tmp_path), str(root / "charmap.txt"), "-i"],
                capture_output=True,
                text=True,
                timeout=60,
            )
            if proc.returncode != 0:
                raise RuntimeError(
                    f"preproc do pin rejeitou os literais novos (exit {proc.returncode}):\n"
                    f"{proc.stdout}{proc.stderr}"
                )
        finally:
            tmp_path.unlink(missing_ok=True)
    else:
        print("[AVISO] preproc do pin nao encontrado em tools/preproc/preproc; "
              "validacao feita so pelo charmap.txt.")


# ---------------------------------------------------------------------------
# Plano (pre-validacao atomica: tudo e calculado em memoria; nada e escrito
# aqui - a escrita acontece so em main(), depois que plan() retorna OK)
# ---------------------------------------------------------------------------


def plan_rayquaza_17(root: Path) -> tuple[dict[Path, str], dict[Path, bytes]]:
    # --- G. Pre-condicoes da cadeia F1->F5 (antes de qualquer outra coisa) ---
    species_h_path = root / "include/constants/species.h"
    pokemon_c_path = root / "src/pokemon.c"
    if not species_h_path.exists():
        raise FileNotFoundError(f"Arquivo obrigatorio nao encontrado: {species_h_path}")
    if not pokemon_c_path.exists():
        raise FileNotFoundError(f"Arquivo obrigatorio nao encontrado: {pokemon_c_path}")
    species_h_pre = species_h_path.read_text(encoding="utf-8")
    pokemon_c_pre = pokemon_c_path.read_text(encoding="utf-8")
    missing_chain: list[str] = []
    if "#define SPECIES_BLAZIKEN_MEGA 416" not in species_h_pre:
        missing_chain.append("Fatia 1 (SPECIES_BLAZIKEN_MEGA 416 em include/constants/species.h)")
    if "u16 GetMegaEvolutionTargetSpecies(u16 species, u16 heldItem)" not in pokemon_c_pre:
        missing_chain.append("Fatia 1 (GetMegaEvolutionTargetSpecies em src/pokemon.c)")
    if "#define SPECIES_TYRANITAR_MEGA 455" not in species_h_pre:
        missing_chain.append("Fatia 4 (SPECIES_TYRANITAR_MEGA 455 em include/constants/species.h)")
    # NUM_SPECIES: aceita o estado pre (Tyranitar+1, antes de aplicar) OU o
    # pos (Rayquaza+1, ja aplicado) - senao o --check/2a aplicacao falharia
    # depois de um apply bem-sucedido (bug encontrado na verificacao).
    if ANCHOR_NUM_SPECIES_PRE not in species_h_pre and ANCHOR_NUM_SPECIES_POST not in species_h_pre:
        missing_chain.append("Fatia 4 (NUM_SPECIES (SPECIES_TYRANITAR_MEGA + 1) em include/constants/species.h)")
    if missing_chain:
        raise RuntimeError(
            "Cadeia F1->F5 incompleta; nada foi escrito. Falta(m): "
            + "; ".join(missing_chain)
            + ". Aplique as Fatias 1 a 5 antes desta integracao."
        )

    # --- Arquivos de codigo obrigatorios ---
    paths = {
        "species_h": species_h_path,
        "global_h": root / "include/constants/global.h",
        "moves_h": root / "include/constants/moves.h",
        "effects_h": root / "include/constants/battle_move_effects.h",
        "party_menu_h": root / "include/constants/party_menu.h",
        "species_info_h": root / "src/data/pokemon/species_info.h",
        "pokemon_c": pokemon_c_path,
        "pokemon_h": root / "include/pokemon.h",
        "learnset_ptrs_h": root / "src/data/pokemon/level_up_learnset_pointers.h",
        "tmhm_h": root / "src/data/pokemon/tmhm_learnsets.h",
        "battle_moves_h": root / "src/data/battle_moves.h",
        "move_names_h": root / "src/data/text/move_names.h",
        "move_desc_h": root / "src/data/text/move_descriptions.h",
        "battle_scripts_s": root / "data/battle_scripts_1.s",
        "tutor_h": root / "src/data/pokemon/tutor_learnsets.h",
        "summary_c": root / "src/pokemon_summary_screen.c",
        "bcp_c": root / "src/battle_controller_player.c",
        "battle_util_c": root / "src/battle_util.c",
        "graphics_h": root / "include/graphics.h",
        "anim_front_c": root / "src/anim_mon_front_pics.c",
        "pokemon_gfx_h": root / "src/data/graphics/pokemon.h",
        "front_pic_tbl": root / "src/data/pokemon_graphics/front_pic_table.h",
        "back_pic_tbl": root / "src/data/pokemon_graphics/back_pic_table.h",
        "pal_tbl": root / "src/data/pokemon_graphics/palette_table.h",
        "shiny_pal_tbl": root / "src/data/pokemon_graphics/shiny_palette_table.h",
        "front_coords_h": root / "src/data/pokemon_graphics/front_pic_coordinates.h",
        "back_coords_h": root / "src/data/pokemon_graphics/back_pic_coordinates.h",
        "footprint_tbl_h": root / "src/data/pokemon_graphics/footprint_table.h",
        "species_names_h": root / "src/data/text/species_names.h",
        "pokemon_icon_c": root / "src/pokemon_icon.c",
        "cry_ids_h": root / "src/data/pokemon/cry_ids.h",
        "elevation_h": root / "src/data/pokemon_graphics/enemy_mon_elevation.h",
    }
    for label, path in paths.items():
        if not path.exists():
            raise FileNotFoundError(f"Arquivo obrigatorio nao encontrado ({label}): {path}")
    texts: dict[Path, str] = {p: p.read_text(encoding="utf-8") for p in paths.values()}

    # --- Validacao dos literais novos contra o charmap (fail-high) ---
    validate_new_literals(root)

    # --- A. Assets (decode + md5 no plano; fail-high em conteudo divergente) ---
    binaries: dict[Path, bytes] = {}
    asset_dir = root / "graphics" / "pokemon" / "rayquaza_mega"
    asset_b64 = {
        "anim_front.png": RAYQUAZA_MEGA_FRONT_B64,
        "back.png": RAYQUAZA_MEGA_BACK_B64,
        "normal.pal": RAYQUAZA_MEGA_NORMAL_PAL_B64,
        "shiny.pal": RAYQUAZA_MEGA_SHINY_PAL_B64,
    }
    for name, b64_str in asset_b64.items():
        raw = decode_verified_asset(name, b64_str, RAYQUAZA_ASSETS_MD5[name])
        target = asset_dir / name
        if target.exists():
            existing_md5 = hashlib.md5(target.read_bytes()).hexdigest()
            if existing_md5 != RAYQUAZA_ASSETS_MD5[name]:
                raise RuntimeError(
                    f"Asset existente com conteudo divergente: {target} "
                    f"(md5={existing_md5}, esperado={RAYQUAZA_ASSETS_MD5[name]}). Abortando."
                )
            # Byte-identico: SKIP (nao entra em binaries).
        else:
            binaries[target] = raw

    # --- 1. include/constants/species.h ---
    sp_h = texts[paths["species_h"]]
    if "#define SPECIES_RAYQUAZA_MEGA 456" not in sp_h:
        sp_h = replace_once(
            sp_h, ANCHOR_SPECIES_LAST_DEFINE,
            ANCHOR_SPECIES_LAST_DEFINE + "\n#define SPECIES_RAYQUAZA_MEGA 456",
            "include/constants/species.h",
        )
    if ANCHOR_NUM_SPECIES_POST not in sp_h:
        sp_h = replace_once(
            sp_h, ANCHOR_NUM_SPECIES_PRE, ANCHOR_NUM_SPECIES_POST,
            "include/constants/species.h (NUM_SPECIES)",
        )
    texts[paths["species_h"]] = sp_h

    # --- 2. include/constants/global.h (MOVE_NAME_LENGTH 12 -> 13) ---
    gl_h = texts[paths["global_h"]]
    if "#define MOVE_NAME_LENGTH 13" not in gl_h:
        gl_h = replace_once(
            gl_h, ANCHOR_MOVE_NAME_LENGTH, "#define MOVE_NAME_LENGTH 13",
            "include/constants/global.h",
        )
    texts[paths["global_h"]] = gl_h

    # --- 3. include/constants/moves.h ---
    mv_h = texts[paths["moves_h"]]
    if "#define MOVE_DRAGON_ASCENT 355" not in mv_h:
        mv_h = replace_once(
            mv_h, ANCHOR_PSYCHO_BOOST_DEFINE,
            ANCHOR_PSYCHO_BOOST_DEFINE + "\n#define MOVE_DRAGON_ASCENT 355",
            "include/constants/moves.h",
        )
    if "#define MOVES_COUNT 356" not in mv_h:
        mv_h = replace_once(
            mv_h, ANCHOR_MOVES_COUNT_PRE, "#define MOVES_COUNT 356",
            "include/constants/moves.h (MOVES_COUNT)",
        )
    texts[paths["moves_h"]] = mv_h

    # --- 4. include/constants/battle_move_effects.h ---
    ef_h = texts[paths["effects_h"]]
    if "#define EFFECT_DRAGON_ASCENT 216" not in ef_h:
        ef_h = replace_once(
            ef_h, ANCHOR_LEAF_BLADE_EFFECT,
            ANCHOR_LEAF_BLADE_EFFECT + "\n#define EFFECT_DRAGON_ASCENT 216",
            "include/constants/battle_move_effects.h",
        )
    if "#define NUM_BATTLE_MOVE_EFFECTS 217" not in ef_h:
        ef_h = replace_once(
            ef_h, ANCHOR_NUM_EFFECTS_PRE, "#define NUM_BATTLE_MOVE_EFFECTS 217",
            "include/constants/battle_move_effects.h (NUM_BATTLE_MOVE_EFFECTS)",
        )
    texts[paths["effects_h"]] = ef_h

    # --- 5. include/constants/party_menu.h (slot de tutor novo) ---
    pm_h = texts[paths["party_menu_h"]]
    # Guarda com o texto EXATO inserido (3 espacos, alinhado a coluna):
    # a guarda antiga usava 1 espaco e nao casava com a linha inserida,
    # entao a 2a aplicacao duplicava o define (bug encontrado na verificacao).
    if "#define TUTOR_MOVE_DRAGON_ASCENT   30" not in pm_h:
        pm_h = replace_once(
            pm_h, ANCHOR_TUTOR_FURY_CUTTER,
            ANCHOR_TUTOR_FURY_CUTTER + "\n#define TUTOR_MOVE_DRAGON_ASCENT   30",
            "include/constants/party_menu.h",
        )
    if "#define TUTOR_MOVE_COUNT           31" not in pm_h:
        pm_h = replace_once(
            pm_h, ANCHOR_TUTOR_COUNT_PRE, "#define TUTOR_MOVE_COUNT           31",
            "include/constants/party_menu.h (TUTOR_MOVE_COUNT)",
        )
    texts[paths["party_menu_h"]] = pm_h

    # --- 6. src/data/pokemon/species_info.h (entrada 456, padrao F4 v6) ---
    sp_info = texts[paths["species_info_h"]]
    if not re.search(r"\[SPECIES_RAYQUAZA_MEGA\]\s*=", sp_info):
        base_block = extract_species_block(sp_info, "SPECIES_RAYQUAZA")
        entry = build_mega_species_info_entry(base_block)
        end_idx = sp_info.rfind("};")
        if end_idx == -1:
            raise RuntimeError("Fim da tabela gSpeciesInfo ('};') nao encontrado em species_info.h")
        sp_info = ensure_trailing_comma_before_insert(sp_info, end_idx)
        end_idx = sp_info.rfind("};")
        sp_info = sp_info[:end_idx] + entry + "\n" + sp_info[end_idx:]
    texts[paths["species_info_h"]] = sp_info

    # --- 7. src/pokemon.c (dex map + funcao paralela) ---
    pk_c = texts[paths["pokemon_c"]]
    dex_row = "    [SPECIES_RAYQUAZA_MEGA - 1] = NATIONAL_DEX_RAYQUAZA,"
    if dex_row not in pk_c:
        pk_c = replace_once(
            pk_c, ANCHOR_DEX_MAP, ANCHOR_DEX_MAP + "\n" + dex_row,
            "src/pokemon.c (dex map)",
        )
    if "GetRayquazaMegaEvolutionTargetSpecies" not in pk_c:
        pk_c = replace_once(
            pk_c, GET_MEGA_FUNC, GET_MEGA_FUNC + "\n\n" + GET_RAYQUAZA_MEGA_FUNC,
            "src/pokemon.c (GetRayquazaMegaEvolutionTargetSpecies)",
        )
    texts[paths["pokemon_c"]] = pk_c

    # --- 8. include/pokemon.h (declaracao da funcao paralela) ---
    pk_h = texts[paths["pokemon_h"]]
    ray_decl = "u16 GetRayquazaMegaEvolutionTargetSpecies(u16 species, const u16 *moves);"
    if ray_decl not in pk_h:
        pk_h = replace_once(
            pk_h, ANCHOR_GET_MEGA_DECL, ANCHOR_GET_MEGA_DECL + "\n" + ray_decl,
            "include/pokemon.h",
        )
    texts[paths["pokemon_h"]] = pk_h

    # --- 9. level_up_learnset_pointers.h ---
    ls_h = texts[paths["learnset_ptrs_h"]]
    ls_row = "    [SPECIES_RAYQUAZA_MEGA] = sRayquazaLevelUpLearnset,"
    if "[SPECIES_RAYQUAZA_MEGA]" not in ls_h:
        idx_ls = ls_h.rfind("};")
        if idx_ls == -1:
            raise RuntimeError("Fechamento '};' nao encontrado em level_up_learnset_pointers.h")
        ls_h = ensure_trailing_comma_before_insert(ls_h, idx_ls)
        idx_ls = ls_h.rfind("};")
        ls_h = ls_h[:idx_ls] + ls_row + "\n" + ls_h[idx_ls:]
    texts[paths["learnset_ptrs_h"]] = ls_h

    # --- 10. tmhm_learnsets.h (bloco copiado da base) ---
    tm_h = texts[paths["tmhm_h"]]
    if "[SPECIES_RAYQUAZA_MEGA]" not in tm_h:
        base_tm_block = extract_tmhm_block(tm_h, "SPECIES_RAYQUAZA")
        mega_tm_block = base_tm_block.replace("[SPECIES_RAYQUAZA]", "[SPECIES_RAYQUAZA_MEGA]", 1)
        idx_tm = tm_h.rfind("};")
        if idx_tm == -1:
            raise RuntimeError("Fechamento '};' nao encontrado em tmhm_learnsets.h")
        tm_h = ensure_trailing_comma_before_insert(tm_h, idx_tm)
        idx_tm = tm_h.rfind("};")
        tm_h = tm_h[:idx_tm] + mega_tm_block + "\n" + tm_h[idx_tm:]
    texts[paths["tmhm_h"]] = tm_h

    # --- 11. src/data/battle_moves.h (entrada do golpe) ---
    bm_h = texts[paths["battle_moves_h"]]
    if "[MOVE_DRAGON_ASCENT]" not in bm_h:
        move_entry = """    [MOVE_DRAGON_ASCENT] =
    {
        .effect = EFFECT_DRAGON_ASCENT,
        .power = 120,
        .type = TYPE_FLYING,
        .accuracy = 100,
        .pp = 5,
        .secondaryEffectChance = 0,
        .target = MOVE_TARGET_SELECTED,
        .priority = 0,
        .flags = FLAG_MAKES_CONTACT | FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED,
    },
"""
        idx_bm = bm_h.rfind("};")
        if idx_bm == -1:
            raise RuntimeError("Fechamento '};' nao encontrado em src/data/battle_moves.h")
        bm_h = ensure_trailing_comma_before_insert(bm_h, idx_bm)
        idx_bm = bm_h.rfind("};")
        bm_h = bm_h[:idx_bm] + move_entry + bm_h[idx_bm:]
    texts[paths["battle_moves_h"]] = bm_h

    # --- 12. src/data/text/move_names.h ---
    mn_h = texts[paths["move_names_h"]]
    mn_row = '    [MOVE_DRAGON_ASCENT] = _("DRAGON ASCENT"),'
    if "[MOVE_DRAGON_ASCENT]" not in mn_h:
        idx_mn = mn_h.rfind("};")
        if idx_mn == -1:
            raise RuntimeError("Fechamento '};' nao encontrado em src/data/text/move_names.h")
        mn_h = ensure_trailing_comma_before_insert(mn_h, idx_mn)
        idx_mn = mn_h.rfind("};")
        mn_h = mn_h[:idx_mn] + mn_row + "\n" + mn_h[idx_mn:]
    texts[paths["move_names_h"]] = mn_h

    # --- 13. src/data/text/move_descriptions.h (definicao E tabela, separadas) ---
    md_h = texts[paths["move_desc_h"]]
    # 13a. Definicao: ancora e o bloco COMPLETO do Psycho Boost (1 ocorrencia).
    # NUNCA usar a ancora curta 'sPsychoBoostDescription' (2 ocorrencias - bug da v1).
    if "sDragonAscentDescription[]" not in md_h:
        desc_def = "static const u8 sDragonAscentDescription[] = _(\n" + "".join(
            f'    "{line}\\n"\n' for line in DRAGON_ASCENT_DESCRIPTION_LINES[:-1]
        ) + f'    "{DRAGON_ASCENT_DESCRIPTION_LINES[-1]}");'
        md_h = replace_once(
            md_h, PSYCHO_BOOST_DESC_DEF, PSYCHO_BOOST_DESC_DEF + "\n\n" + desc_def,
            "src/data/text/move_descriptions.h (definicao)",
        )
    # 13b. Tabela: a linha do Psycho Boost na tabela (1 ocorrencia).
    table_row = "    [MOVE_DRAGON_ASCENT - 1] = sDragonAscentDescription,"
    if table_row not in md_h:
        table_anchor = "    [MOVE_PSYCHO_BOOST - 1] = sPsychoBoostDescription,"
        md_h = replace_once(
            md_h, table_anchor, table_anchor + "\n" + table_row,
            "src/data/text/move_descriptions.h (tabela)",
        )
    texts[paths["move_desc_h"]] = md_h

    # --- 14. data/battle_scripts_1.s (tabela + script novo) ---
    bs_s = texts[paths["battle_scripts_s"]]
    # 14a. Tabela: linha do LeafBlade com espacamento EXATO (coluna do '@' = 50).
    leaf_line = "\t.4byte BattleScript_EffectLeafBlade              @ EFFECT_LEAF_BLADE"
    if "BattleScript_EffectDragonAscent" not in bs_s:
        if bs_s.count(leaf_line) != 1:
            raise RuntimeError(
                "Ancora da tabela de efeitos nao encontrada (ou duplicada) em "
                f"data/battle_scripts_1.s: {leaf_line!r}"
            )
        at_col = leaf_line.index("@")
        dragon_line = "\t.4byte BattleScript_EffectDragonAscent"
        dragon_line += " " * (at_col - len(dragon_line)) + "@ EFFECT_DRAGON_ASCENT"
        bs_s = bs_s.replace(leaf_line, leaf_line + "\n" + dragon_line, 1)
    # 14b. Script novo apos o bloco do Overheat (1 ocorrencia).
    if "BattleScript_EffectDragonAscent::" not in bs_s:
        bs_s = replace_once(
            bs_s, ANCHOR_EFFECT_OVERHEAT_SCRIPT,
            ANCHOR_EFFECT_OVERHEAT_SCRIPT + "\n\n" + BATTLE_SCRIPT_DRAGON_ASCENT,
            "data/battle_scripts_1.s (BattleScript_EffectDragonAscent)",
        )
    texts[paths["battle_scripts_s"]] = bs_s

    # --- 15. src/data/pokemon/tutor_learnsets.h ---
    tu_h = texts[paths["tutor_h"]]
    # 15a. gTutorMoves: entrada nova antes do '};' (ancora de 2 linhas).
    tutor_entry = "    [TUTOR_MOVE_DRAGON_ASCENT] = MOVE_DRAGON_ASCENT,"
    if tutor_entry not in tu_h:
        tu_h = replace_once(
            tu_h,
            "    [TUTOR_MOVE_FURY_CUTTER] = MOVE_FURY_CUTTER,\n};",
            "    [TUTOR_MOVE_FURY_CUTTER] = MOVE_FURY_CUTTER,\n" + tutor_entry + "\n};",
            "src/data/pokemon/tutor_learnsets.h (gTutorMoves)",
        )
    # 15b. Bloco [SPECIES_RAYQUAZA]: extrair, acrescentar o tutor, recolocar.
    # Terminador exato `)),` - NAO `},` (bug da v2 do Gemini).
    if "TUTOR(MOVE_DRAGON_ASCENT)" not in tu_h:
        pat = re.compile(
            r"(\[SPECIES_RAYQUAZA\]\s*=\s*\(.*?\| TUTOR\(MOVE_FURY_CUTTER\)\),)",
            re.DOTALL,
        )
        m = pat.search(tu_h)
        if not m:
            raise RuntimeError(
                "Bloco [SPECIES_RAYQUAZA] com terminador '| TUTOR(MOVE_FURY_CUTTER)),' "
                "nao encontrado em tutor_learnsets.h"
            )
        old_block = m.group(1)
        new_block = old_block.replace(
            "| TUTOR(MOVE_FURY_CUTTER)),",
            "| TUTOR(MOVE_FURY_CUTTER)\n"
            "                                | TUTOR(MOVE_DRAGON_ASCENT)),",
            1,
        )
        tu_h = tu_h[: m.start(1)] + new_block + tu_h[m.end(1):]
    texts[paths["tutor_h"]] = tu_h

    # --- 16. src/pokemon_summary_screen.c (nome longo com FONT_NARROW) ---
    sm_c = texts[paths["summary_c"]]
    summary_old = "        PrintTextOnWindow(moveNameWindowId, gMoveNames[move], 0, moveIndex * 16 + 1, 0, 1);"
    if "GetStringWidth(FONT_NORMAL, gMoveNames[move], 0) > 72" not in sm_c:
        summary_new = """        if (GetStringWidth(FONT_NORMAL, gMoveNames[move], 0) > 72)
            AddTextPrinterParameterized4(moveNameWindowId, FONT_NARROW, 0, moveIndex * 16 + 1, 0, 0, sTextColors[1], 0, gMoveNames[move]);
        else
            PrintTextOnWindow(moveNameWindowId, gMoveNames[move], 0, moveIndex * 16 + 1, 0, 1);"""
        sm_c = replace_once(
            sm_c, summary_old, summary_new,
            "src/pokemon_summary_screen.c (PrintMoveNameAndPP)",
        )
    texts[paths["summary_c"]] = sm_c

    # --- 17. src/battle_controller_player.c (2 call sites, por indentacao) ---
    bcp_c = texts[paths["bcp_c"]]
    # 17a. START_BUTTON (8 espacos) em HandleInputChooseMove. A ancora inclui
    # as 2 linhas anteriores: a linha de 8 espacos sozinha e substring da de
    # 12 espacos (site 17b), e o count() contaria 2 (bug encontrado na
    # verificacao).
    site1_old = "    if (JOY_NEW(START_BUTTON) && !sDescriptionSubmenu)\n    {\n        u16 megaTarget = GetMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].item);"
    site1_new = """    if (JOY_NEW(START_BUTTON) && !sDescriptionSubmenu)
    {
        u16 megaTarget;
        if (gBattleMons[gActiveBattler].species == SPECIES_RAYQUAZA)
            megaTarget = GetRayquazaMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].moves);
        else
            megaTarget = GetMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].item);"""
    if site1_new not in bcp_c:
        bcp_c = replace_once(
            bcp_c, site1_old, site1_new,
            "src/battle_controller_player.c (START_BUTTON)",
        )
    # 17b. Indicador (12 espacos) em MoveSelectionDisplayMoveNames. Ancora
    # estendida com as 2 linhas anteriores, pelo mesmo motivo do site 17a.
    site2_old = "        if (i == 0)\n        {\n            u16 megaTarget = GetMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].item);"
    site2_new = """        if (i == 0)
        {
            u16 megaTarget;
            if (gBattleMons[gActiveBattler].species == SPECIES_RAYQUAZA)
                megaTarget = GetRayquazaMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].moves);
            else
                megaTarget = GetMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].item);"""
    if site2_new not in bcp_c:
        bcp_c = replace_once(
            bcp_c, site2_old, site2_new,
            "src/battle_controller_player.c (indicador)",
        )
    texts[paths["bcp_c"]] = bcp_c

    # --- 18. src/battle_util.c (transformacao; Rayquaza so no lado do jogador) ---
    bu_c = texts[paths["battle_util_c"]]
    if "GetRayquazaMegaEvolutionTargetSpecies(baseSpecies" not in bu_c:
        util_old = """        u16 baseSpecies = gBattleMons[gBattlerAttacker].species;
        u16 megaSpecies = GetMegaEvolutionTargetSpecies(baseSpecies, gBattleMons[gBattlerAttacker].item);
        side = GetBattlerSide(gBattlerAttacker);"""
        util_new = """        u16 baseSpecies = gBattleMons[gBattlerAttacker].species;
        u16 megaSpecies;
        side = GetBattlerSide(gBattlerAttacker);

        if (baseSpecies == SPECIES_RAYQUAZA)
        {
            if (side == B_SIDE_PLAYER)
                megaSpecies = GetRayquazaMegaEvolutionTargetSpecies(baseSpecies, gBattleMons[gBattlerAttacker].moves);
            else
                megaSpecies = SPECIES_NONE;
        }
        else
        {
            megaSpecies = GetMegaEvolutionTargetSpecies(baseSpecies, gBattleMons[gBattlerAttacker].item);
        }"""
        bu_c = replace_once(
            bu_c, util_old, util_new,
            "src/battle_util.c (HandleAction_UseMove)",
        )
    texts[paths["battle_util_c"]] = bu_c

    # --- 19. include/graphics.h (externs antes do #endif) ---
    gfx_h = texts[paths["graphics_h"]]
    externs = [
        "extern const u32 gMonFrontPic_RayquazaMega[];",
        "extern const u32 gMonBackPic_RayquazaMega[];",
        "extern const u32 gMonPalette_RayquazaMega[];",
        "extern const u32 gMonShinyPalette_RayquazaMega[];",
    ]
    missing_externs = [ex for ex in externs if ex not in gfx_h]
    if missing_externs:
        gfx_h = insert_before_header_endif(
            gfx_h, "\n".join(missing_externs) + "\n", "include/graphics.h"
        )
    texts[paths["graphics_h"]] = gfx_h

    # --- 20. src/anim_mon_front_pics.c (INCBIN da frente, append) ---
    af_c = texts[paths["anim_front_c"]]
    front_incbin = 'const u32 gMonFrontPic_RayquazaMega[] = INCBIN_U32("graphics/pokemon/rayquaza_mega/anim_front.4bpp.lz");'
    if front_incbin not in af_c:
        af_c = af_c + ("\n" if not af_c.endswith("\n") else "") + front_incbin + "\n"
    texts[paths["anim_front_c"]] = af_c

    # --- 21. src/data/graphics/pokemon.h (INCBINs tras/pal/shiny, append) ---
    pg_h = texts[paths["pokemon_gfx_h"]]
    gfx_incbins = [
        'const u32 gMonBackPic_RayquazaMega[] = INCBIN_U32("graphics/pokemon/rayquaza_mega/back.4bpp.lz");',
        'const u32 gMonPalette_RayquazaMega[] = INCBIN_U32("graphics/pokemon/rayquaza_mega/normal.gbapal.lz");',
        'const u32 gMonShinyPalette_RayquazaMega[] = INCBIN_U32("graphics/pokemon/rayquaza_mega/shiny.gbapal.lz");',
    ]
    missing_gfx = [line for line in gfx_incbins if line not in pg_h]
    if missing_gfx:
        pg_h = pg_h + ("\n" if not pg_h.endswith("\n") else "") + "\n".join(missing_gfx) + "\n"
    texts[paths["pokemon_gfx_h"]] = pg_h

    # --- 22-25. As 4 tabelas de sprite ---
    table_specs = [
        (paths["front_pic_tbl"], "SPECIES_SPRITE(RAYQUAZA_MEGA,",
         "    SPECIES_SPRITE(RAYQUAZA_MEGA, gMonFrontPic_RayquazaMega),\n"),
        (paths["back_pic_tbl"], "SPECIES_SPRITE(RAYQUAZA_MEGA,",
         "    SPECIES_SPRITE(RAYQUAZA_MEGA, gMonBackPic_RayquazaMega),\n"),
        (paths["pal_tbl"], "SPECIES_PAL(RAYQUAZA_MEGA,",
         "    SPECIES_PAL(RAYQUAZA_MEGA, gMonPalette_RayquazaMega),\n"),
        (paths["shiny_pal_tbl"], "SPECIES_SHINY_PAL(RAYQUAZA_MEGA,",
         "    SPECIES_SHINY_PAL(RAYQUAZA_MEGA, gMonShinyPalette_RayquazaMega),\n"),
    ]
    for path, guard, line in table_specs:
        if guard not in texts[path]:
            texts[path] = insert_before_last_closing_brace(
                texts[path], line, str(path)
            )

    # --- 26-27. Coords frente/tras (copiadas da base) ---
    for path, label in (
        (paths["front_coords_h"], "front_pic_coordinates.h"),
        (paths["back_coords_h"], "back_pic_coordinates.h"),
    ):
        if "[SPECIES_RAYQUAZA_MEGA]" not in texts[path]:
            line = extract_coord_line(
                texts[path], "SPECIES_RAYQUAZA", "SPECIES_RAYQUAZA_MEGA", label
            )
            texts[path] = insert_before_last_closing_brace(texts[path], line, label)

    # --- 28. Footprint ---
    fp_h = texts[paths["footprint_tbl_h"]]
    fp_row = "    [SPECIES_RAYQUAZA_MEGA] = gMonFootprint_Rayquaza,"
    if "[SPECIES_RAYQUAZA_MEGA]" not in fp_h:
        fp_h = insert_before_last_closing_brace(
            fp_h, fp_row + "\n", "footprint_table.h"
        )
    texts[paths["footprint_tbl_h"]] = fp_h

    # --- 29. Nome da 456 (SO a 456; 416-455 ficam como estao) ---
    sn_h = texts[paths["species_names_h"]]
    sn_row = '    [SPECIES_RAYQUAZA_MEGA] = _("RAYQUAZA"),'
    if "[SPECIES_RAYQUAZA_MEGA]" not in sn_h:
        sn_h = replace_once(
            sn_h, '    [SPECIES_RAYQUAZA] = _("RAYQUAZA"),',
            '    [SPECIES_RAYQUAZA] = _("RAYQUAZA"),\n' + sn_row,
            "src/data/text/species_names.h",
        )
    texts[paths["species_names_h"]] = sn_h

    # --- 30. Icone da 456 (tabela + paleta, valores copiados da base) ---
    pi_c = texts[paths["pokemon_icon_c"]]
    if "[SPECIES_RAYQUAZA_MEGA] = gMonIcon_Rayquaza," not in pi_c:
        pi_c = replace_once(
            pi_c, "    [SPECIES_RAYQUAZA] = gMonIcon_Rayquaza,",
            "    [SPECIES_RAYQUAZA] = gMonIcon_Rayquaza,\n"
            "    [SPECIES_RAYQUAZA_MEGA] = gMonIcon_Rayquaza,",
            "src/pokemon_icon.c (gMonIconTable)",
        )
    if "[SPECIES_RAYQUAZA_MEGA] = 1," not in pi_c:
        pi_c = replace_once(
            pi_c, "    [SPECIES_RAYQUAZA] = 1,",
            "    [SPECIES_RAYQUAZA] = 1,\n    [SPECIES_RAYQUAZA_MEGA] = 1,",
            "src/pokemon_icon.c (gMonIconPaletteIndices)",
        )
    texts[paths["pokemon_icon_c"]] = pi_c

    # --- 31. Cry da 456 (mesmo cry da base, 371) ---
    cr_h = texts[paths["cry_ids_h"]]
    cr_row = "    [SPECIES_RAYQUAZA_MEGA - 277] = 371,"
    if "[SPECIES_RAYQUAZA_MEGA - 277]" not in cr_h:
        cr_h = replace_once(
            cr_h, "    [SPECIES_RAYQUAZA - 277] = 371,",
            "    [SPECIES_RAYQUAZA - 277] = 371,\n" + cr_row,
            "src/data/pokemon/cry_ids.h",
        )
    texts[paths["cry_ids_h"]] = cr_h

    # --- 32. Elevacao da 456 (copiar o 6 da base) ---
    el_h = texts[paths["elevation_h"]]
    el_row = "    [SPECIES_RAYQUAZA_MEGA] = 6,"
    if "[SPECIES_RAYQUAZA_MEGA]" not in el_h:
        el_h = replace_once(
            el_h, "    [SPECIES_RAYQUAZA] = 6,",
            "    [SPECIES_RAYQUAZA] = 6,\n" + el_row,
            "src/data/pokemon_graphics/enemy_mon_elevation.h",
        )
    texts[paths["elevation_h"]] = el_h

    # --- Guarda final: nenhum literal novo com `[` ou `]` ---
    # (Os literais novos sao so: "DRAGON ASCENT", "RAYQUAZA" e as 4 linhas
    # da descricao, todos validados em validate_new_literals(). Nenhum outro
    # texto inserido por este script contem colchetes em literal de string.)
    return texts, binaries


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Integracao do Mega Rayquaza (456) via Dragon Ascent, para a 1.7."
    )
    parser.add_argument("--root", type=Path, default=Path("."), help="Raiz do repositorio.")
    parser.add_argument(
        "--check", action="store_true",
        help="So valida pre-condicoes e ancoras; nao escreve nada.",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Valida e planeja sem escrever no disco.",
    )
    args = parser.parse_args()

    try:
        texts, binaries = plan_rayquaza_17(args.root)
    except Exception as exc:
        print(f"[ERRO] Falha na pre-validacao: {exc}", file=sys.stderr)
        return 1

    if args.check:
        print(
            f"[CHECK OK] Pre-condicoes F1->F5 presentes, {len(texts)} arquivo(s) de "
            f"codigo e {len(binaries)} asset(s) planejados; nada escrito."
        )
        return 0

    if args.dry_run:
        print(
            f"[DRY-RUN OK] {len(texts)} arquivo(s) de codigo e {len(binaries)} "
            f"asset(s) planejados sem escrita."
        )
        return 0

    for path, content in texts.items():
        path.write_text(content, encoding="utf-8")
    for bpath, raw in binaries.items():
        bpath.parent.mkdir(parents=True, exist_ok=True)
        bpath.write_bytes(raw)

    # md5 pos-escrita.
    print("[OK] Mega Rayquaza (456) aplicado para a 1.7.")
    for path in sorted(texts):
        print(f"  md5 {hashlib.md5(path.read_bytes()).hexdigest()}  {path}")
    for bpath in sorted(binaries):
        print(f"  md5 {hashlib.md5(bpath.read_bytes()).hexdigest()}  {bpath}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
