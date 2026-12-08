#!/usr/bin/env python3
"""Rematches HARD dos lideres e da Elite 4 (v1.6) — Pokemon Emerald: Generations.

Base: Modern Emerald, pin ff218fcf18679e87e61a2b2523c83aa9e3f0df69.
Alvo: v1.6 (a rodada 3 do Gemini para este item foi REJEITADA; este
script reimplementa o item do zero, com chamador real).

O problema (verificacao da rodada 3, secao 3 de
gemini-v16-retorno-2026-12-08-v3/VERIFICACAO.md):
- A v3 chamava BattleSetup_ConfigureTrainerBattle() com 0 argumentos
  (a assinatura real e const u8 *BattleSetup_ConfigureTrainerBattle(
  const u8 *data), battle_setup.c:1092) — nao compilava.
- Nao existiam TRAINER_* nem sParty_* nem entradas gTrainers reais.
- Nao havia chamador: nenhum script chamava nada do modulo.
- O docstring afirmava wiring que nao existia e a prova de grep era
  fabricada; havia ainda um "return NULL != NULL ? TRUE : FALSE"
  (sempre FALSE) e uma variavel "spec" morta.
- A lista de chefes da v3 estava errada para esta base: trazia o
  Wallace como chefe de ginasio e o Steven como campeao, pulando o
  Juan. Nesta base o 8o ginasio tem o Wallace como lider pre-Liga e
  o Juan como lider pos-Liga (hall_of_fame.inc:30-31 troca os dois),
  o Wallace e o campeao (TRAINER_WALLACE_2) e o Steven tem duas
  batalhas roteirizadas (STEVEN_1 na ChampionsRoom, STEVEN_2 no
  Meteor Falls).

O desenho deste script (nada de funcao C nova chamando
BattleSetup_ConfigureTrainerBattle: o proprio comando
"trainerbattle" do script ja faz essa chamada com os dados do
comando — ScrCmd_trainerbattle, scrcmd.c:1915, faz
ctx->scriptPtr = BattleSetup_ConfigureTrainerBattle(ctx->scriptPtr);
o bug da v3 some por eliminacao):
1. 12 treinadores HARD novos (ids 886-897, TRAINERS_COUNT 886 -> 898,
   dentro de MAX_TRAINERS_COUNT = 960; as flags 0x876-0x882 cabem no
   intervalo reservado e nao mudam o save): TRAINER_*_HARD em
   include/constants/opponents.h, entradas gTrainers em
   src/data/trainers.h (copiadas das entradas _5 / _2, so mudando o
   party e doubleBattle) e times sParty_*Hard em
   src/data/trainer_parties.h.
2. Os times sao os da v3 (auditoria de identificadores ja estava
   limpa; revalidados aqui por define exato), 49 mons, niveis 58-65,
   para 11 chefes: Roxanne, Brawly, Wattson, Flannery, Norman,
   Winona, Tate & Liza, Sidney, Phoebe, Glacia, Drake. O time do
   Juan e novo, no mesmo estilo v3 (Kingdra 64, Walrein 63,
   Crawdaunt 62, Whiscash 62), porque a v3 nao tinha time para ele.
3. Um unico special novo, HardRematches_IsUnlocked
   (src/hard_rematches.c, registrado em data/specials.inc), que
   responde TRUE quando FLAG_SYS_GAME_CLEAR esta setada. E a unica
   peca nova em C; nao ha funcao que configure oponente nem estado
   novo no save.
4. Um gancho por chefe (12), no script de fala do lider / no ramo de
   rematch da Elite 4, ANTES do fluxo normal de rematch: checa o
   portao -> oferece a revanche HARD (MSGBOX_YESNO) -> SIM luta com
   trainerbattle_no_intro TRAINER_*_HARD (trainerbattle_double para
   Tate & Liza, com checagem de 2 mons usaveis antes) -> texto
   pos-batalha e release/end. NAO aceita: cai no fluxo normal
   (ShouldTryRematchBattle / rematch _2 / fala pos-batalha). A
   revanche HARD e repetivel (trainerbattle_no_intro nao checa a
   flag do treinador) e nao toca no sistema de rematch vanilla
   (gRematchTable, estagios 1-5 e recompensas continuam iguais).

O que este script NAO faz (limitacoes honestas):
- Nao inclui o Wallace nem o Steven. Wallace (ginasio): some do
  ginasio ao zerar o jogo (setflag FLAG_HIDE_SOOTOPOLIS_GYM_WALLACE,
  hall_of_fame.inc:30), entao um gancho gated por
  FLAG_SYS_GAME_CLEAR seria inalcançavel. Wallace (campeao): o
  rematch dele ja e Lv 75-78 (sParty_Wallace2); um HARD Lv 63-65
  seria mais facil que o normal. Steven: STEVEN_1 e uma batalha
  unica (a sala passa a ir para o Wallace quando FLAG_IS_CHAMPION
  seta) e STEVEN_2 ja e Lv 75-78. Os times da v3 para Wallace (5
  mons) e Steven (6 mons) ficam sem uso, de proposito.
- Nao muda os times _5 (Lv 65-69) nem _2 (Lv 67-69): o HARD
  (Lv 58-65, .iv 255, sem EVs nem held items, como na v3) e um
  desafio pos-Liga de acesso imediato, nao o mais dificil do jogo —
  o estagio 5 do rematch vanilla continua sendo o teto e exige o
  grind dos simbolos de prata. Buffar o HARD com EVs/itens e um
  trabalho de design separado, nao feito aqui.
- As batalhas HARD da Elite 4 sao sempre simples (1x1), mesmo
  quando o jogador tem 2 mons usaveis — como o _2_SINGLE vanilla.
  So Tate & Liza e dupla.
- Sem compilacao ARM local (nao ha arm-none-eabi-gcc neste
  ambiente): a checagem de identificadores e feita com grep
  ficheiro:linha; a compilacao de verdade fica para o CI e o teste
  no mGBA fica para o Eduardo.

Uso:
    python3 apply_edu_hard_rematches_v16.py --repo <raiz-do-repo>
    python3 apply_edu_hard_rematches_v16.py --repo <raiz> --dry-run
Idempotente: segunda execucao nao muda nada (sentinelas por arquivo:
TRAINER_*_HARD, sParty_*Hard, HardRematches_IsUnlocked, labels
*HardContinue / *HardOffer). Ancora com contagem exata: qualquer
divergencia aborta antes de escrever qualquer arquivo.
"""

import argparse
import sys
from pathlib import Path

MARKER = "EDU_V16_HARD_REMATCHES"

OPPONENTS_H = "include/constants/opponents.h"
TRAINER_PARTIES_H = "src/data/trainer_parties.h"
TRAINERS_H = "src/data/trainers.h"
HARD_REMATCHES_H = "include/hard_rematches.h"
HARD_REMATCHES_C = "src/hard_rematches.c"
SPECIALS_INC = "data/specials.inc"

# ---------------------------------------------------------------------------
# Dados dos 12 chefes.
# party: lista de (species, lvl, move1, move2, move3, move4).
# Os times de 11 chefes sao os da v3 do Gemini (rodada 3, item 3);
# o do Juan e novo, no mesmo estilo v3. Todos com .iv = 255 e
# .heldItem = ITEM_NONE, como na v3.
# trainer: campos copiados da entrada _5 (ginasios) ou _2 (Elite 4).
# ---------------------------------------------------------------------------

BOSSES = [
    {
        "key": "Roxanne",
        "trainer_id": 886,
        "trainer_define": "TRAINER_ROXANNE_HARD",
        "party_name": "sParty_RoxanneHard",
        "map_file": "data/maps/RustboroCity_Gym/scripts.inc",
        "map_prefix": "RustboroCity_Gym",
        "hook_before": "\ttrainerbattle_single TRAINER_ROXANNE_1, RustboroCity_Gym_Text_RoxanneIntro, RustboroCity_Gym_Text_RoxanneDefeat, RustboroCity_Gym_EventScript_RoxanneDefeated, NO_MUSIC\n",
        "hook_after": "\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n",
        "battle_kind": "single",
        "trainer_class": "TRAINER_CLASS_LEADER",
        "music": "F_TRAINER_FEMALE | TRAINER_ENCOUNTER_MUSIC_FEMALE",
        "pic": "TRAINER_PIC_LEADER_ROXANNE",
        "name": "ROXANNE",
        "items": "{ITEM_POTION, ITEM_NONE, ITEM_NONE, ITEM_NONE}",
        "ai": "AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_HP_AWARE | AI_SCRIPT_SETUP_FIRST_TURN",
        "party": [
            ("SPECIES_NOSEPASS", 58, "MOVE_ROCK_SLIDE", "MOVE_EARTHQUAKE", "MOVE_THUNDER_WAVE", "MOVE_PROTECT"),
            ("SPECIES_ARMALDO", 59, "MOVE_CRUSH_CLAW", "MOVE_ROCK_SLIDE", "MOVE_WATER_PULSE", "MOVE_SWORDS_DANCE"),
            ("SPECIES_CRADILY", 59, "MOVE_GIGA_DRAIN", "MOVE_ANCIENT_POWER", "MOVE_RECOVER", "MOVE_TOXIC"),
            ("SPECIES_GOLEM", 60, "MOVE_EARTHQUAKE", "MOVE_ROCK_SLIDE", "MOVE_DOUBLE_EDGE", "MOVE_EXPLOSION"),
        ],
        "offer": ["Voce voltou depois de vencer", "a LIGA! Quer lutar contra o", "meu time mais forte, o HARD?"],
        "defeat": ["Incrivel... Voce superou ate", "meu time mais forte!"],
        "post": ["Continue treinando. O topo do", "mundo espera por voce!"],
    },
    {
        "key": "Brawly",
        "trainer_id": 887,
        "trainer_define": "TRAINER_BRAWLY_HARD",
        "party_name": "sParty_BrawlyHard",
        "map_file": "data/maps/DewfordTown_Gym/scripts.inc",
        "map_prefix": "DewfordTown_Gym",
        "hook_before": "DewfordTown_Gym_EventScript_ContinueBrawly::\n",
        "hook_after": "\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n",
        "battle_kind": "single",
        "trainer_class": "TRAINER_CLASS_LEADER",
        "music": "TRAINER_ENCOUNTER_MUSIC_MALE",
        "pic": "TRAINER_PIC_LEADER_BRAWLY",
        "name": "BRAWLY",
        "items": "{ITEM_SUPER_POTION, ITEM_NONE, ITEM_NONE, ITEM_NONE}",
        "ai": "AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_HP_AWARE | AI_SCRIPT_SETUP_FIRST_TURN",
        "party": [
            ("SPECIES_HARIYAMA", 59, "MOVE_CROSS_CHOP", "MOVE_KNOCK_OFF", "MOVE_FAKE_OUT", "MOVE_PROTECT"),
            ("SPECIES_MEDICHAM", 59, "MOVE_HI_JUMP_KICK", "MOVE_PSYCHIC", "MOVE_SHADOW_BALL", "MOVE_RECOVER"),
            ("SPECIES_BRELOOM", 60, "MOVE_GIGA_DRAIN", "MOVE_MACH_PUNCH", "MOVE_SPORE", "MOVE_SWORDS_DANCE"),
            ("SPECIES_HERACROSS", 60, "MOVE_MEGAHORN", "MOVE_BRICK_BREAK", "MOVE_ROCK_SLIDE", "MOVE_SWORDS_DANCE"),
        ],
        "offer": ["O mar me deixou mais forte!", "Quer encarar meu time HARD?"],
        "defeat": ["Que forca! Voce e um verdadeiro", "mestre do combate!"],
        "post": ["Volte quando quiser. O mar", "sempre traz novos desafios!"],
    },
    {
        "key": "Wattson",
        "trainer_id": 888,
        "trainer_define": "TRAINER_WATTSON_HARD",
        "party_name": "sParty_WattsonHard",
        "map_file": "data/maps/MauvilleCity_Gym/scripts.inc",
        "map_prefix": "MauvilleCity_Gym",
        "hook_before": "\ttrainerbattle_single TRAINER_WATTSON_1, MauvilleCity_Gym_Text_WattsonIntro, MauvilleCity_Gym_Text_WattsonDefeat, MauvilleCity_Gym_EventScript_WattsonDefeated, NO_MUSIC\n",
        "hook_after": "\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n",
        "battle_kind": "single",
        "trainer_class": "TRAINER_CLASS_LEADER",
        "music": "TRAINER_ENCOUNTER_MUSIC_MALE",
        "pic": "TRAINER_PIC_LEADER_WATTSON",
        "name": "WATTSON",
        "items": "{ITEM_SUPER_POTION, ITEM_SUPER_POTION, ITEM_NONE, ITEM_NONE}",
        "ai": "AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_HP_AWARE | AI_SCRIPT_SETUP_FIRST_TURN",
        "party": [
            ("SPECIES_MAGNETON", 60, "MOVE_THUNDERBOLT", "MOVE_TRI_ATTACK", "MOVE_THUNDER_WAVE", "MOVE_PROTECT"),
            ("SPECIES_ELECTRODE", 60, "MOVE_THUNDERBOLT", "MOVE_EXPLOSION", "MOVE_THUNDER_WAVE", "MOVE_LIGHT_SCREEN"),
            ("SPECIES_MANECTRIC", 61, "MOVE_THUNDERBOLT", "MOVE_FLAMETHROWER", "MOVE_CRUNCH", "MOVE_THUNDER_WAVE"),
            ("SPECIES_JOLTEON", 61, "MOVE_THUNDERBOLT", "MOVE_BITE", "MOVE_SHADOW_BALL", "MOVE_THUNDER_WAVE"),
        ],
        "offer": ["Minha energia esta no maximo!", "Quer testar seu time contra", "o meu time HARD?"],
        "defeat": ["Voce me deixou sem energia!", "Que batalha eletrica!"],
        "post": ["Sua energia e impressionante!", "Volte para outra batalha!"],
    },
    {
        "key": "Flannery",
        "trainer_id": 889,
        "trainer_define": "TRAINER_FLANNERY_HARD",
        "party_name": "sParty_FlanneryHard",
        "map_file": "data/maps/LavaridgeTown_Gym_1F/scripts.inc",
        "map_prefix": "LavaridgeTown_Gym_1F",
        "hook_before": "\ttrainerbattle_single TRAINER_FLANNERY_1, LavaridgeTown_Gym_1F_Text_FlanneryIntro, LavaridgeTown_Gym_1F_Text_FlanneryDefeat, LavaridgeTown_Gym_1F_EventScript_FlanneryDefeated, NO_MUSIC\n",
        "hook_after": "\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n",
        "battle_kind": "single",
        "trainer_class": "TRAINER_CLASS_LEADER",
        "music": "F_TRAINER_FEMALE | TRAINER_ENCOUNTER_MUSIC_FEMALE",
        "pic": "TRAINER_PIC_LEADER_FLANNERY",
        "name": "FLANNERY",
        "items": "{ITEM_SUPER_POTION, ITEM_SUPER_POTION, ITEM_NONE, ITEM_NONE}",
        "ai": "AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_HP_AWARE | AI_SCRIPT_SETUP_FIRST_TURN",
        "party": [
            ("SPECIES_TORKOAL", 61, "MOVE_FLAMETHROWER", "MOVE_SOLAR_BEAM", "MOVE_EARTHQUAKE", "MOVE_OVERHEAT"),
            ("SPECIES_CAMERUPT", 61, "MOVE_FIRE_BLAST", "MOVE_EARTHQUAKE", "MOVE_ROCK_SLIDE", "MOVE_BODY_SLAM"),
            ("SPECIES_NINETALES", 62, "MOVE_FLAMETHROWER", "MOVE_WILL_O_WISP", "MOVE_CONFUSE_RAY", "MOVE_QUICK_ATTACK"),
            ("SPECIES_CHARIZARD", 62, "MOVE_FLAMETHROWER", "MOVE_DRAGON_CLAW", "MOVE_EARTHQUAKE", "MOVE_WING_ATTACK"),
        ],
        "offer": ["Meu fogo esta queimando mais", "forte que nunca! Quer lutar", "contra meu time HARD?"],
        "defeat": ["Voce apagou meu fogo... Mas", "que batalha quente!"],
        "post": ["Que calor! Volte quando quiser", "me desafiar de novo!"],
    },
    {
        "key": "Norman",
        "trainer_id": 890,
        "trainer_define": "TRAINER_NORMAN_HARD",
        "party_name": "sParty_NormanHard",
        "map_file": "data/maps/PetalburgCity_Gym/scripts.inc",
        "map_prefix": "PetalburgCity_Gym",
        "hook_before": "PetalburgCity_Gym_EventScript_NormanRematch::\n",
        "hook_after": "\tgoto_if_set FLAG_GOT_NORMAN_REMATCH_REWARD, PetalburgCity_Gym_EventScript_NormanRematchContinue\n",
        "battle_kind": "single",
        "trainer_class": "TRAINER_CLASS_LEADER",
        "music": "TRAINER_ENCOUNTER_MUSIC_MALE",
        "pic": "TRAINER_PIC_LEADER_NORMAN",
        "name": "NORMAN",
        "items": "{ITEM_HYPER_POTION, ITEM_HYPER_POTION, ITEM_NONE, ITEM_NONE}",
        "ai": "AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_HP_AWARE | AI_SCRIPT_SETUP_FIRST_TURN",
        "party": [
            ("SPECIES_LINOONE", 62, "MOVE_EXTREME_SPEED", "MOVE_SHADOW_BALL", "MOVE_SURF", "MOVE_BELLY_DRUM"),
            ("SPECIES_VIGOROTH", 62, "MOVE_RETURN", "MOVE_SHADOW_BALL", "MOVE_BULK_UP", "MOVE_SLACK_OFF"),
            ("SPECIES_SNORLAX", 63, "MOVE_BODY_SLAM", "MOVE_SHADOW_BALL", "MOVE_EARTHQUAKE", "MOVE_REST"),
            ("SPECIES_SLAKING", 63, "MOVE_HYPER_BEAM", "MOVE_SHADOW_BALL", "MOVE_EARTHQUAKE", "MOVE_FOCUS_PUNCH"),
        ],
        "offer": ["Voce virou campeao da LIGA.", "Quer provar sua forca contra", "meu time HARD?"],
        "defeat": ["Voce e mesmo o campeao da", "LIGA. Que orgulho!"],
        "post": ["Voce honra nossa familia.", "Estou orgulhoso de voce!"],
    },
    {
        "key": "Winona",
        "trainer_id": 891,
        "trainer_define": "TRAINER_WINONA_HARD",
        "party_name": "sParty_WinonaHard",
        "map_file": "data/maps/FortreeCity_Gym/scripts.inc",
        "map_prefix": "FortreeCity_Gym",
        "hook_before": "\ttrainerbattle_single TRAINER_WINONA_1, FortreeCity_Gym_Text_WinonaIntro, FortreeCity_Gym_Text_WinonaDefeat, FortreeCity_Gym_EventScript_WinonaDefeated, NO_MUSIC\n",
        "hook_after": "\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n",
        "battle_kind": "single",
        "trainer_class": "TRAINER_CLASS_LEADER",
        "music": "F_TRAINER_FEMALE | TRAINER_ENCOUNTER_MUSIC_FEMALE",
        "pic": "TRAINER_PIC_LEADER_WINONA",
        "name": "WINONA",
        "items": "{ITEM_HYPER_POTION, ITEM_HYPER_POTION, ITEM_NONE, ITEM_NONE}",
        "ai": "AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_RISKY | AI_SCRIPT_HP_AWARE | AI_SCRIPT_SETUP_FIRST_TURN",
        "party": [
            ("SPECIES_PELIPPER", 62, "MOVE_SURF", "MOVE_ICE_BEAM", "MOVE_PROTECT", "MOVE_TOXIC"),
            ("SPECIES_TROPIUS", 62, "MOVE_SOLAR_BEAM", "MOVE_FLY", "MOVE_EARTHQUAKE", "MOVE_SYNTHESIS"),
            ("SPECIES_SKARMORY", 63, "MOVE_DRILL_PECK", "MOVE_STEEL_WING", "MOVE_SPIKES", "MOVE_TOXIC"),
            ("SPECIES_ALTARIA", 63, "MOVE_DRAGON_CLAW", "MOVE_FLAMETHROWER", "MOVE_ICE_BEAM", "MOVE_DRAGON_DANCE"),
        ],
        "offer": ["O vento me trouxe voce de", "volta! Quer voar contra o", "meu time HARD?"],
        "defeat": ["Voce voou mais alto que eu!", "Parabens, campeao!"],
        "post": ["O ceu e o limite! Volte para", "voarmos juntos de novo!"],
    },
    {
        "key": "TateAndLiza",
        "trainer_id": 892,
        "trainer_define": "TRAINER_TATE_AND_LIZA_HARD",
        "party_name": "sParty_TateAndLizaHard",
        "map_file": "data/maps/MossdeepCity_Gym/scripts.inc",
        "map_prefix": "MossdeepCity_Gym",
        "hook_before": "\ttrainerbattle_double TRAINER_TATE_AND_LIZA_1, MossdeepCity_Gym_Text_TateAndLizaIntro, MossdeepCity_Gym_Text_TateAndLizaDefeat, MossdeepCity_Gym_Text_TateAndLizaNeedTwoMons, MossdeepCity_Gym_EventScript_TateAndLizaDefeated, NO_MUSIC\n",
        "hook_after": "\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n",
        "battle_kind": "double",
        "trainer_class": "TRAINER_CLASS_LEADER",
        "music": "TRAINER_ENCOUNTER_MUSIC_FEMALE",
        "pic": "TRAINER_PIC_LEADER_TATE_AND_LIZA",
        "name": "TATE&LIZA",
        "items": "{ITEM_HYPER_POTION, ITEM_HYPER_POTION, ITEM_NONE, ITEM_NONE}",
        "ai": "AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_HP_AWARE | AI_SCRIPT_SETUP_FIRST_TURN",
        "party": [
            ("SPECIES_SOLROCK", 63, "MOVE_ROCK_SLIDE", "MOVE_PSYCHIC", "MOVE_OVERHEAT", "MOVE_SOLAR_BEAM"),
            ("SPECIES_LUNATONE", 63, "MOVE_ICE_BEAM", "MOVE_PSYCHIC", "MOVE_SHADOW_BALL", "MOVE_CALM_MIND"),
            ("SPECIES_CLAYDOL", 64, "MOVE_EARTHQUAKE", "MOVE_PSYCHIC", "MOVE_SHADOW_BALL", "MOVE_ICE_BEAM"),
            ("SPECIES_METAGROSS", 64, "MOVE_METEOR_MASH", "MOVE_PSYCHIC", "MOVE_EARTHQUAKE", "MOVE_SHADOW_BALL"),
        ],
        "offer": ["TATE: Nos treinamos muito!", "LIZA: Quer lutar contra o nosso", "time HARD em dupla?"],
        "defeat": ["TATE: Perdemos... LIZA: Mas foi", "uma batalha incrivel!"],
        "post": ["TATE: Foi demais! LIZA: Volte", "para brincarmos de novo!"],
        "intro": ["TATE: Vamos com tudo, LIZA!", "LIZA: Dessa vez nao vamos", "perder!"],
        "needtwo": ["Voce precisa de dois POKEMON", "que possam lutar para uma", "batalha em dupla!"],
    },
    {
        "key": "Juan",
        "trainer_id": 893,
        "trainer_define": "TRAINER_JUAN_HARD",
        "party_name": "sParty_JuanHard",
        "map_file": "data/maps/SootopolisCity_Gym_1F/scripts.inc",
        "map_prefix": "SootopolisCity_Gym_1F",
        "hook_before": "\ttrainerbattle_single TRAINER_JUAN_1, SootopolisCity_Gym_1F_Text_JuanIntro, SootopolisCity_Gym_1F_Text_JuanDefeat, SootopolisCity_Gym_1F_EventScript_WallaceDefeated, NO_MUSIC\n",
        "hook_after": "\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n",
        "battle_kind": "single",
        "trainer_class": "TRAINER_CLASS_LEADER",
        "music": "TRAINER_ENCOUNTER_MUSIC_MALE",
        "pic": "TRAINER_PIC_LEADER_JUAN",
        "name": "JUAN",
        "items": "{ITEM_HYPER_POTION, ITEM_HYPER_POTION, ITEM_NONE, ITEM_NONE}",
        "ai": "AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_HP_AWARE | AI_SCRIPT_SETUP_FIRST_TURN",
        "party": [
            ("SPECIES_WHISCASH", 62, "MOVE_EARTHQUAKE", "MOVE_SURF", "MOVE_ICE_BEAM", "MOVE_AMNESIA"),
            ("SPECIES_CRAWDAUNT", 62, "MOVE_CRABHAMMER", "MOVE_CRUNCH", "MOVE_SURF", "MOVE_SWORDS_DANCE"),
            ("SPECIES_WALREIN", 63, "MOVE_ICE_BEAM", "MOVE_SURF", "MOVE_EARTHQUAKE", "MOVE_BODY_SLAM"),
            ("SPECIES_KINGDRA", 64, "MOVE_HYDRO_PUMP", "MOVE_DRAGON_CLAW", "MOVE_ICE_BEAM", "MOVE_DOUBLE_EDGE"),
        ],
        "offer": ["A agua do mar me deu forca!", "Quer enfrentar meu time HARD?"],
        "defeat": ["A correnteza foi mais forte", "que eu... Parabens!"],
        "post": ["A agua sempre volta ao mar.", "Volte quando quiser!"],
    },
    {
        "key": "Sidney",
        "trainer_id": 894,
        "trainer_define": "TRAINER_SIDNEY_HARD",
        "party_name": "sParty_SidneyHard",
        "map_file": "data/maps/EverGrandeCity_SidneysRoom/scripts.inc",
        "map_prefix": "EverGrandeCity_SidneysRoom",
        "hook_before": "EverGrandeCity_SidneysRoom_EventScript_SidneyRematch::\n\tlock\n\tfaceplayer\n",
        "hook_after": "\tgoto_if_set FLAG_DEFEATED_ELITE_4_SIDNEY, EverGrandeCity_SidneysRoom_EventScript_RematchPostBattleSpeech\n",
        "battle_kind": "elite4",
        "trainer_class": "TRAINER_CLASS_ELITE_FOUR",
        "music": "TRAINER_ENCOUNTER_MUSIC_ELITE_FOUR",
        "pic": "TRAINER_PIC_ELITE_FOUR_SIDNEY",
        "name": "SIDNEY",
        "items": "{ITEM_FULL_RESTORE, ITEM_FULL_RESTORE, ITEM_NONE, ITEM_NONE}",
        "ai": "AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_SETUP_FIRST_TURN | AI_SCRIPT_PREFER_BATON_PASS | AI_SCRIPT_HP_AWARE",
        "party": [
            ("SPECIES_MIGHTYENA", 63, "MOVE_CRUNCH", "MOVE_SHADOW_BALL", "MOVE_IRON_TAIL", "MOVE_HOWL"),
            ("SPECIES_SHIFTRY", 63, "MOVE_LEAF_BLADE", "MOVE_SHADOW_BALL", "MOVE_EXTRASENSORY", "MOVE_SWAGGER"),
            ("SPECIES_CACTURNE", 64, "MOVE_GIGA_DRAIN", "MOVE_FAINT_ATTACK", "MOVE_FOCUS_PUNCH", "MOVE_NEEDLE_ARM"),
            ("SPECIES_ABSOL", 64, "MOVE_SHADOW_BALL", "MOVE_SLASH", "MOVE_AERIAL_ACE", "MOVE_SWORDS_DANCE"),
            ("SPECIES_SHARPEDO", 65, "MOVE_SURF", "MOVE_CRUNCH", "MOVE_ICE_BEAM", "MOVE_EARTHQUAKE"),
        ],
        "offer": ["Voce voltou, campeao! Quer", "sentir o poder do meu time", "HARD da ELITE 4?"],
        "defeat": ["Voce e mesmo o campeao! Que", "batalha sombria e bela!"],
        "post": ["A ELITE 4 sempre tera um", "lugar para voce, campeao!"],
    },
    {
        "key": "Phoebe",
        "trainer_id": 895,
        "trainer_define": "TRAINER_PHOEBE_HARD",
        "party_name": "sParty_PhoebeHard",
        "map_file": "data/maps/EverGrandeCity_PhoebesRoom/scripts.inc",
        "map_prefix": "EverGrandeCity_PhoebesRoom",
        "hook_before": "EverGrandeCity_PhoebesRoom_EventScript_PhoebeRematch::\n\tlock\n\tfaceplayer\n",
        "hook_after": "\tgoto_if_set FLAG_DEFEATED_ELITE_4_PHOEBE, EverGrandeCity_PhoebesRoom_EventScript_RematchPostBattleSpeech\n",
        "battle_kind": "elite4",
        "trainer_class": "TRAINER_CLASS_ELITE_FOUR",
        "music": "F_TRAINER_FEMALE | TRAINER_ENCOUNTER_MUSIC_ELITE_FOUR",
        "pic": "TRAINER_PIC_ELITE_FOUR_PHOEBE",
        "name": "PHOEBE",
        "items": "{ITEM_FULL_RESTORE, ITEM_FULL_RESTORE, ITEM_NONE, ITEM_NONE}",
        "ai": "AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_HP_AWARE | AI_SCRIPT_SETUP_FIRST_TURN",
        "party": [
            ("SPECIES_BANETTE", 63, "MOVE_SHADOW_BALL", "MOVE_KNOCK_OFF", "MOVE_WILL_O_WISP", "MOVE_THUNDERBOLT"),
            ("SPECIES_SABLEYE", 63, "MOVE_FAINT_ATTACK", "MOVE_SHADOW_BALL", "MOVE_RECOVER", "MOVE_NIGHT_SHADE"),
            ("SPECIES_DUSCLOPS", 64, "MOVE_SHADOW_BALL", "MOVE_ICE_BEAM", "MOVE_WILL_O_WISP", "MOVE_PROTECT"),
            ("SPECIES_DUSCLOPS", 64, "MOVE_NIGHT_SHADE", "MOVE_ICE_BEAM", "MOVE_PAIN_SPLIT", "MOVE_WILL_O_WISP"),
            ("SPECIES_DUSCLOPS", 65, "MOVE_SHADOW_BALL", "MOVE_EARTHQUAKE", "MOVE_ICE_BEAM", "MOVE_PAIN_SPLIT"),
        ],
        "offer": ["Os espiritos me avisaram que", "voce viria! Quer lutar contra", "meu time HARD?"],
        "defeat": ["Os espiritos riem de alegria!", "Voce venceu de novo!"],
        "post": ["Os espiritos ja sentem sua", "falta! Volte logo!"],
    },
    {
        "key": "Glacia",
        "trainer_id": 896,
        "trainer_define": "TRAINER_GLACIA_HARD",
        "party_name": "sParty_GlaciaHard",
        "map_file": "data/maps/EverGrandeCity_GlaciasRoom/scripts.inc",
        "map_prefix": "EverGrandeCity_GlaciasRoom",
        "hook_before": "EverGrandeCity_GlaciasRoom_EventScript_GlaciaRematch::\n\tlock\n\tfaceplayer\n",
        "hook_after": "\tgoto_if_set FLAG_DEFEATED_ELITE_4_GLACIA, EverGrandeCity_GlaciasRoom_EventScript_RematchPostBattleSpeech\n",
        "battle_kind": "elite4",
        "trainer_class": "TRAINER_CLASS_ELITE_FOUR",
        "music": "F_TRAINER_FEMALE | TRAINER_ENCOUNTER_MUSIC_ELITE_FOUR",
        "pic": "TRAINER_PIC_ELITE_FOUR_GLACIA",
        "name": "GLACIA",
        "items": "{ITEM_FULL_RESTORE, ITEM_FULL_RESTORE, ITEM_NONE, ITEM_NONE}",
        "ai": "AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_HP_AWARE | AI_SCRIPT_SETUP_FIRST_TURN",
        "party": [
            ("SPECIES_GLALIE", 63, "MOVE_ICE_BEAM", "MOVE_CRUNCH", "MOVE_SHADOW_BALL", "MOVE_EXPLOSION"),
            ("SPECIES_SEALEO", 63, "MOVE_ICE_BEAM", "MOVE_SURF", "MOVE_BODY_SLAM", "MOVE_ENCORE"),
            ("SPECIES_GLALIE", 64, "MOVE_ICE_BEAM", "MOVE_SHADOW_BALL", "MOVE_CRUNCH", "MOVE_PROTECT"),
            ("SPECIES_WALREIN", 64, "MOVE_ICE_BEAM", "MOVE_SURF", "MOVE_EARTHQUAKE", "MOVE_BODY_SLAM"),
            ("SPECIES_WALREIN", 65, "MOVE_ICE_BEAM", "MOVE_SURF", "MOVE_SHEER_COLD", "MOVE_REST"),
        ],
        "offer": ["O frio daqui me deixou mais", "forte! Quer encarar meu time", "HARD?"],
        "defeat": ["Voce derreteu meu gelo com", "sua forca! Parabens!"],
        "post": ["O frio guarda sua vitoria.", "Volte para outra batalha!"],
    },
    {
        "key": "Drake",
        "trainer_id": 897,
        "trainer_define": "TRAINER_DRAKE_HARD",
        "party_name": "sParty_DrakeHard",
        "map_file": "data/maps/EverGrandeCity_DrakesRoom/scripts.inc",
        "map_prefix": "EverGrandeCity_DrakesRoom",
        "hook_before": "EverGrandeCity_DrakesRoom_EventScript_DrakeRematch::\n\tlock\n\tfaceplayer\n",
        "hook_after": "\tgoto_if_set FLAG_DEFEATED_ELITE_4_DRAKE, EverGrandeCity_DrakesRoom_EventScript_RematchPostBattleSpeech\n",
        "battle_kind": "elite4",
        "trainer_class": "TRAINER_CLASS_ELITE_FOUR",
        "music": "TRAINER_ENCOUNTER_MUSIC_ELITE_FOUR",
        "pic": "TRAINER_PIC_ELITE_FOUR_DRAKE",
        "name": "DRAKE",
        "items": "{ITEM_FULL_RESTORE, ITEM_FULL_RESTORE, ITEM_NONE, ITEM_NONE}",
        "ai": "AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_HP_AWARE | AI_SCRIPT_SETUP_FIRST_TURN",
        "party": [
            ("SPECIES_SHELGON", 63, "MOVE_DRAGON_CLAW", "MOVE_DOUBLE_EDGE", "MOVE_ROCK_SLIDE", "MOVE_PROTECT"),
            ("SPECIES_ALTARIA", 63, "MOVE_DRAGON_CLAW", "MOVE_FLAMETHROWER", "MOVE_ICE_BEAM", "MOVE_DRAGON_DANCE"),
            ("SPECIES_FLYGON", 64, "MOVE_EARTHQUAKE", "MOVE_DRAGON_CLAW", "MOVE_FIRE_BLAST", "MOVE_CRUNCH"),
            ("SPECIES_KINGDRA", 64, "MOVE_HYDRO_PUMP", "MOVE_DRAGON_CLAW", "MOVE_ICE_BEAM", "MOVE_BODY_SLAM"),
            ("SPECIES_SALAMENCE", 65, "MOVE_DRAGON_CLAW", "MOVE_DOUBLE_EDGE", "MOVE_EARTHQUAKE", "MOVE_DRAGON_DANCE"),
        ],
        "offer": ["Um mestre dos dragoes nunca", "descansa! Quer lutar contra", "meu time HARD?"],
        "defeat": ["Voce domou ate meus dragoes!", "Um verdadeiro campeao!"],
        "post": ["Um campeao de verdade nunca", "para de lutar. Volte!"],
    },
]

# ---------------------------------------------------------------------------
# Geradores de texto.
# ---------------------------------------------------------------------------

def text_block(label, lines):
    """Um bloco .string no estilo dos scripts.inc (pt-BR, sem acentos)."""
    out = ["%s:" % label]
    for i, line in enumerate(lines):
        if i < len(lines) - 1:
            out.append('\t.string "%s\\n"' % line)
        else:
            out.append('\t.string "%s$"' % line)
    return "\n".join(out) + "\n"


def party_block(boss):
    """Um array sParty_*Hard em src/data/trainer_parties.h."""
    lines = ["static const struct TrainerMon %s[] = {" % boss["party_name"]]
    for (species, lvl, m1, m2, m3, m4) in boss["party"]:
        lines.append("    {")
        lines.append("    .iv = 255,")
        lines.append("    .lvl = %d," % lvl)
        lines.append("    .species = %s," % species)
        lines.append("    .heldItem = ITEM_NONE,")
        lines.append("    .moves = {%s, %s, %s, %s}" % (m1, m2, m3, m4))
        lines.append("    },")
    lines.append("};")
    return "\n".join(lines) + "\n"


def trainer_block(boss):
    """Uma entrada gTrainers em src/data/trainers.h."""
    double = "TRUE" if boss["battle_kind"] == "double" else "FALSE"
    return (
        "    [%s] =\n"
        "    {\n"
        "        .trainerClass = %s,\n"
        "        .encounterMusic_gender = %s,\n"
        "        .trainerPic = %s,\n"
        "        .trainerName = _(\"%s\"),\n"
        "        .items = %s,\n"
        "        .doubleBattle = %s,\n"
        "        .aiFlags = %s,\n"
        "        .party = TRAINER_MON(%s),\n"
        "    },\n"
        % (
            boss["trainer_define"],
            boss["trainer_class"],
            boss["music"],
            boss["pic"],
            boss["name"],
            boss["items"],
            double,
            boss["ai"],
            boss["party_name"],
        )
    )


def hook_block(boss):
    """O gancho inserido no script do chefe (antes do fluxo normal)."""
    p = boss["map_prefix"]
    k = boss["key"]
    cont = "%s_EventScript_%sHardContinue" % (p, k)
    offer = "%s_Text_%sHardOffer" % (p, k)
    defeat = "%s_Text_%sHardDefeat" % (p, k)
    post = "%s_Text_%sHardPostBattle" % (p, k)
    lines = []
    lines.append("\tspecialvar VAR_RESULT, HardRematches_IsUnlocked")
    lines.append("\tgoto_if_eq VAR_RESULT, FALSE, %s" % cont)
    if boss["battle_kind"] == "double":
        # Batalha dupla: so oferece se o jogador tem 2 mons usaveis
        # (o texto de "precisa de dois" do trainerbattle_double fica
        # como defesa; na pratica e inalcançavel por causa desta
        # checagem, igual ao rematch vanilla da Elite 4).
        lines.append("\tspecial HasEnoughMonsForDoubleBattle")
        lines.append("\tgoto_if_ne VAR_RESULT, PLAYER_HAS_TWO_USABLE_MONS, %s" % cont)
    lines.append("\tmsgbox %s, MSGBOX_YESNO" % offer)
    lines.append("\tgoto_if_eq VAR_RESULT, NO, %s" % cont)
    if boss["battle_kind"] == "elite4":
        lines.append("\tplaybgm MUS_ENCOUNTER_ELITE_FOUR, FALSE")
    if boss["battle_kind"] == "double":
        lines.append(
            "\ttrainerbattle_double %s, %s_Text_%sHardIntro, %s, %s_Text_%sHardNeedTwoMons, FALSE, NO_MUSIC"
            % (boss["trainer_define"], p, k, defeat, p, k)
        )
    else:
        lines.append("\ttrainerbattle_no_intro %s, %s" % (boss["trainer_define"], defeat))
    lines.append("\tmsgbox %s, MSGBOX_DEFAULT" % post)
    lines.append("\trelease")
    lines.append("\tend")
    lines.append("%s::" % cont)
    return "\n".join(lines) + "\n"


def texts_block(boss):
    """Os textos do chefe, para o fim do scripts.inc do mapa."""
    p = boss["map_prefix"]
    k = boss["key"]
    parts = [
        text_block("%s_Text_%sHardOffer" % (p, k), boss["offer"]),
        text_block("%s_Text_%sHardDefeat" % (p, k), boss["defeat"]),
        text_block("%s_Text_%sHardPostBattle" % (p, k), boss["post"]),
    ]
    if "intro" in boss:
        parts.append(text_block("%s_Text_%sHardIntro" % (p, k), boss["intro"]))
    if "needtwo" in boss:
        parts.append(text_block("%s_Text_%sHardNeedTwoMons" % (p, k), boss["needtwo"]))
    return "\n".join(parts)


HARD_REMATCHES_H_CONTENT = """#ifndef GUARD_HARD_REMATCHES_H
#define GUARD_HARD_REMATCHES_H

// Rematches HARD (v1.6) — Pokemon Emerald: Generations.
//
// O que este modulo faz: responder se as revanchas HARD estao
// liberadas (FLAG_SYS_GAME_CLEAR, ou seja, jogo zerado). E so isso.
// Nao ha funcao que configure oponente nem estado novo no save.
//
// Como a batalha comeca (o wiring): cada chefe tem um gancho no seu
// script de mapa (data/maps/*/scripts.inc), colocado antes do fluxo
// normal de rematch. O gancho chama este special, oferece a revanche
// (MSGBOX_YESNO) e, se o jogador aceitar, luta com o comando
// "trainerbattle_no_intro TRAINER_*_HARD" (ou "trainerbattle_double"
// para Tate & Liza). O proprio comando trainerbattle faz a chamada
// BattleSetup_ConfigureTrainerBattle(data) com os dados do comando
// (ScrCmd_trainerbattle, scrcmd.c) — nao existe funcao C nova
// chamando BattleSetup_ConfigureTrainerBattle diretamente (a v3 do
// Gemini tentou isso com 0 argumentos e nao compilava).
//
// Chefes com revanche HARD (12): os 8 lideres de ginasio (Roxanne,
// Brawly, Wattson, Flannery, Norman, Winona, Tate & Liza, Juan) e a
// Elite 4 (Sidney, Phoebe, Glacia, Drake). Sem Wallace e sem Steven:
// o Wallace do ginasio some ao zerar o jogo (hall_of_fame.inc) e o
// rematch do Wallace campeao ja e Lv 75-78; o Steven_1 e batalha
// unica e o Steven_2 ja e Lv 75-78. As batalhas HARD da Elite 4 sao
// sempre simples (1x1); so Tate & Liza e dupla.
//
// Os treinadores vivem em src/data/trainers.h (TRAINER_*_HARD,
// ids 886-897) e os times em src/data/trainer_parties.h
// (sParty_*Hard, .iv 255, niveis 58-65, dados da v3 do Gemini
// exceto o time do Juan, novo no mesmo estilo).

bool8 HardRematches_IsUnlocked(void);

#endif  // GUARD_HARD_REMATCHES_H
"""

HARD_REMATCHES_C_CONTENT = """// Rematches HARD (v1.6) — Pokemon Emerald: Generations.
// Ve o header include/hard_rematches.h para o desenho completo.
// Este arquivo tem uma unica funcao: o special que diz se as
// revanchas HARD estao liberadas (jogo zerado). A batalha em si e
// disparada pelos ganchos nos scripts dos mapas, com os comandos
// trainerbattle_no_intro / trainerbattle_double — o comando e que
// chama BattleSetup_ConfigureTrainerBattle com os seus dados.

#include "global.h"
#include "constants/flags.h"
#include "event_data.h"
#include "hard_rematches.h"

bool8 HardRematches_IsUnlocked(void)
{
    return FlagGet(FLAG_SYS_GAME_CLEAR) ? TRUE : FALSE;
}
"""

# ---------------------------------------------------------------------------
# Utilidades de edicao (falha alta, idempotente).
# ---------------------------------------------------------------------------


class PatchError(Exception):
    pass


def read(path):
    return path.read_text(encoding="utf-8", errors="strict")


def write(path, text, dry_run):
    if dry_run:
        print("  [dry-run] escreveria %s (%d bytes)" % (path, len(text)))
        return
    path.write_text(text, encoding="utf-8")


def replace_once(text, anchor, replacement, where):
    """Substitui a ancora exatamente 1 vez; 0 ou 2+ aborta."""
    n = text.count(anchor)
    if n == 0:
        raise PatchError("ancora nao encontrada em %s:\n%s" % (where, anchor))
    if n > 1:
        raise PatchError("ancora ambigua (%d ocorrencias) em %s:\n%s" % (n, where, anchor))
    return text.replace(anchor, replacement, 1)


def check_newlines(text, path):
    if "\r" in text:
        raise PatchError("%s tem CRLF (esperado LF)" % path)


def apply_opponents(repo, dry_run):
    path = repo / OPPONENTS_H
    text = read(path)
    check_newlines(text, path)
    defines = "".join(
        "#define %-36s%d\n" % (b["trainer_define"], b["trainer_id"]) for b in BOSSES
    )
    old_tail = (
        "#define TRAINER_PHOEBE_2_SINGLE             885\n"
        "\n"
        "// NOTE: Because each Trainer uses a flag to determine when they are defeated, there is only space for 9 additional trainers before trainer flag space overflows\n"
        "//       More space can be made by shifting flags around in constants/flags.h or changing how trainer flags are handled\n"
        "//       MAX_TRAINERS_COUNT can be increased but will take up additional saveblock space\n"
        "\n"
        "#define TRAINERS_COUNT                      886\n"
    )
    # O comentario "so 9 treinadores" esta desatualizado desde que
    # MAX_TRAINERS_COUNT virou 960 (era 864): as flags de treinador
    # vao de TRAINER_FLAGS_START (0x500) ate 0x500 + MAX - 1 = 0x8BF,
    # e SYSTEM_FLAGS comeca em 0x8C0. Corrigido com a aritmetica real.
    new_tail = (
        "#define TRAINER_PHOEBE_2_SINGLE             885\n"
        + defines
        + "\n"
        "// NOTE: Because each Trainer uses a flag to determine when they are defeated, trainer flags occupy TRAINER_FLAGS_START (0x500) .. TRAINER_FLAGS_END (0x500 + MAX_TRAINERS_COUNT - 1 = 0x8BF).\n"
        "//       With MAX_TRAINERS_COUNT = 960 there is room for 960 - TRAINERS_COUNT more trainers before trainer flag space overflows (SYSTEM_FLAGS starts at 0x8C0).\n"
        "//       MAX_TRAINERS_COUNT can be increased but will take up additional saveblock space.\n"
        "\n"
        "#define TRAINERS_COUNT                      898\n"
    )
    if "TRAINER_ROXANNE_HARD" in text:
        print("  [skip] %s ja tem os TRAINER_*_HARD" % OPPONENTS_H)
        return 0
    text = replace_once(text, old_tail, new_tail, OPPONENTS_H)
    write(path, text, dry_run)
    print("  [ok] %s: 12 defines HARD (886-897), TRAINERS_COUNT 886 -> 898" % OPPONENTS_H)
    return 1


def apply_trainer_parties(repo, dry_run):
    path = repo / TRAINER_PARTIES_H
    text = read(path)
    check_newlines(text, path)
    if "sParty_RoxanneHard" in text:
        print("  [skip] %s ja tem os sParty_*Hard" % TRAINER_PARTIES_H)
        return 0
    if not text.endswith("\n"):
        text += "\n"
    block = "\n// %s: times das revanchas HARD (v1.6).\n" % MARKER
    block += "\n".join(party_block(b) for b in BOSSES)
    text = text + block
    write(path, text, dry_run)
    print("  [ok] %s: 12 arrays sParty_*Hard (%d mons)" % (TRAINER_PARTIES_H, sum(len(b["party"]) for b in BOSSES)))
    return 1


def apply_trainers(repo, dry_run):
    path = repo / TRAINERS_H
    text = read(path)
    check_newlines(text, path)
    if "TRAINER_ROXANNE_HARD" in text:
        print("  [skip] %s ja tem as entradas HARD" % TRAINERS_H)
        return 0
    # Ancora: a ultima entrada do arquivo (PHOEBE_2_SINGLE) e o
    # fechamento do array. O par .party + "}," + "};" no fim do
    # arquivo e unico.
    anchor = (
        "        .party = TRAINER_MON(sParty_Phoebe2),\n"
        "    },\n"
        "};\n"
    )
    block = "".join(trainer_block(b) for b in BOSSES)
    replacement = (
        "        .party = TRAINER_MON(sParty_Phoebe2),\n"
        "    },\n"
        "\n"
        "    // %s: treinadores das revanchas HARD (v1.6).\n" % MARKER
        + block
        + "};\n"
    )
    text = replace_once(text, anchor, replacement, TRAINERS_H)
    write(path, text, dry_run)
    print("  [ok] %s: 12 entradas gTrainers HARD" % TRAINERS_H)
    return 1


def apply_new_file(repo, rel, content, dry_run):
    path = repo / rel
    if path.exists():
        if read(path) == content:
            print("  [skip] %s ja existe com o conteudo esperado" % rel)
            return 0
        raise PatchError("%s ja existe com conteudo diferente — revisar a mao" % rel)
    write(path, content, dry_run)
    print("  [ok] %s criado (%d bytes)" % (rel, len(content)))
    return 1


def apply_specials(repo, dry_run):
    path = repo / SPECIALS_INC
    text = read(path)
    check_newlines(text, path)
    if "HardRematches_IsUnlocked" in text:
        print("  [skip] %s ja registra HardRematches_IsUnlocked" % SPECIALS_INC)
        return 0
    anchor = "\tdef_special UpdateGymLeaderRematch\n"
    replacement = anchor + "\tdef_special HardRematches_IsUnlocked\n"
    text = replace_once(text, anchor, replacement, SPECIALS_INC)
    write(path, text, dry_run)
    print("  [ok] %s: def_special HardRematches_IsUnlocked" % SPECIALS_INC)
    return 1


def apply_map_hook(repo, boss, dry_run):
    path = repo / boss["map_file"]
    text = read(path)
    check_newlines(text, path)
    p = boss["map_prefix"]
    k = boss["key"]
    cont_label = "%s_EventScript_%sHardContinue::" % (p, k)
    offer_label = "%s_Text_%sHardOffer:" % (p, k)
    changed = 0
    # 1. Gancho (inserido entre hook_before e hook_after).
    if cont_label in text:
        print("  [skip] %s: gancho %s ja existe" % (boss["map_file"], k))
    else:
        anchor = boss["hook_before"] + boss["hook_after"]
        replacement = boss["hook_before"] + hook_block(boss) + boss["hook_after"]
        text = replace_once(text, anchor, replacement, boss["map_file"])
        changed += 1
    # 2. Textos (anexados no fim do arquivo).
    if offer_label in text:
        print("  [skip] %s: textos %s ja existem" % (boss["map_file"], k))
    else:
        if not text.endswith("\n"):
            text += "\n"
        text += "\n" + texts_block(boss)
        changed += 1
    if changed:
        write(path, text, dry_run)
        print("  [ok] %s: gancho + textos %s" % (boss["map_file"], k))
    return changed


def main(argv=None):
    ap = argparse.ArgumentParser(description="Rematches HARD v1.6 (Muzi).")
    ap.add_argument("--repo", required=True, help="raiz do repositorio")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    if not (repo / OPPONENTS_H).is_file():
        print("ERRO: %s nao parece a raiz do repo (falta %s)" % (repo, OPPONENTS_H))
        return 2
    # Sanidade dos dados antes de tocar em qualquer arquivo: ids
    # contiguos 886-897, 12 chefes, sem texto com acento e sem linha
    # de texto com mais de 32 caracteres (janela de mensagem).
    ids = [b["trainer_id"] for b in BOSSES]
    assert ids == list(range(886, 898)), "ids HARD tem que ser 886-897 contiguos"
    assert len(BOSSES) == 12, "tem que ser 12 chefes"
    for b in BOSSES:
        for field in ("offer", "defeat", "post", "intro", "needtwo"):
            for line in b.get(field, []):
                assert len(line) <= 32, "%s %s: linha > 32 chars: %r" % (b["key"], field, line)
                for ch in line:
                    assert ord(ch) < 128, "%s %s: acento/caractere nao-ASCII: %r" % (b["key"], field, line)
    print("Aplicando rematches HARD v1.6 em %s%s" % (repo, " (dry-run)" if args.dry_run else ""))
    n = 0
    try:
        n += apply_opponents(repo, args.dry_run)
        n += apply_trainer_parties(repo, args.dry_run)
        n += apply_trainers(repo, args.dry_run)
        n += apply_new_file(repo, HARD_REMATCHES_H, HARD_REMATCHES_H_CONTENT, args.dry_run)
        n += apply_new_file(repo, HARD_REMATCHES_C, HARD_REMATCHES_C_CONTENT, args.dry_run)
        n += apply_specials(repo, args.dry_run)
        for boss in BOSSES:
            n += apply_map_hook(repo, boss, args.dry_run)
    except PatchError as e:
        print("ERRO: %s" % e)
        return 1
    if n == 0:
        print("Nada a fazer (tudo ja aplicado / SKIPPED).")
    else:
        print("Feito: %d arquivo(s) alterado(s)/criado(s)." % n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
