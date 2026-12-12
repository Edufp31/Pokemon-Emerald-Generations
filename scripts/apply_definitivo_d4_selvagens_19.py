#!/usr/bin/env python3
r"""Fatia D4 da 1.9 (Definitivo / D19): selvagens — lacunas das 386.

Auditoria (audit_obtainability_19.py, sobre a arvore 1.7.2 — as
fatias F1-F5 e C1-C2 nao mexem em obtibilidade: nenhum dos scripts
delas contem givemon/setwildbattle/seteventmon/wild_encounters):
380/386 obtiveis numa jogada solo; 6 lacunas. O Modern Emerald (pin
ff218fc) JA resolve quase tudo sozinho: os 9 iniciais, Eevee (Trick
House), Porygon (Game Corner), fosseis, Castform, Beldum, Sudowoodo,
Kecleon, os 3 Regis, Groudon/Kyogre/Rayquaza, 1 Lati (roamer), os
lendarios das quests (Articuno/Zapdos/Moltres por rematches,
Entei/Raikou/Suicune pelo Weather Institute, Mewtwo pelos simbolos
de prata, Celebi pelo relogio, Jirachi pela cena do Birch), as
evolucoes de troca JA sao por level/item na arvore (P-02 nao existe
aqui: Kadabra->Alakazam e EVO_LEVEL 42 etc.), e Feebas pesca na
Rota 119 por codigo (src/wild_encounter.c:67, 6 tiles, Nv 20-25).

Lacunas (6) e o que este script faz — SO elas, nada mais:
1. MEW #151, Nv 50 — MeteorFalls_B1F_2R (7,3), estatico lendario
   (seteventmon + BattleSetup_StartLegendaryBattle, padrao
   ScorchedSlab). Referencia Definitivo: Cerulean Cave B1F, MAPA 80;
   aqui: caverna do meteoro, sala escondida da Waterfall (8a
   insignia, cap 58; 50 <= 58, sem portao extra). Flags existentes:
   FLAG_HIDE_MEW 0x2CE, FLAG_CAUGHT_MEW 0x1CA, FLAG_DEFEATED_MEW 0x1C7.
2. LUGIA #249, Nv 70 — AbandonedShip_Room_B1F (6,3), estatico
   lendario, SO pos-campeao (FLAG_SYS_GAME_CLEAR). Referencia:
   Ilha Seis, MAPA 70; aqui: navio naufragado (guardiao do mar).
   Flags existentes: HIDE 0x320, CAUGHT 0x91, DEFEATED 0x1DD.
3. HO_OH #250, Nv 70 — SkyPillar_5F (4,2), estatico lendario, SO
   pos-campeao. Referencia: Ilha Seis, MAPA 70; aqui: torre do ceu
   (5F, fora do chao rachado; o tile 0x32BE e igual nos dois layouts
   5F/5F_CLEAN). Flags existentes: HIDE 0x321, CAUGHT 0x92,
   DEFEATED 0x1DC. OnTransition existente preservado (CleanFloor).
4. DEOXYS #386, Nv 70 — MossdeepCity_SpaceCenter_2F (8,2), estatico
   lendario, SO pos-campeao. Referencia: Ilha Seis, MAPA 70; aqui:
   Centro Espacial (virus do espaco). Flags existentes: HIDE 0x2FB,
   DEFEATED 0x1AC; NOVA: FLAG_CAUGHT_DEOXYS 0x2AF (primeira livre
   apos o bloco 0x290-0x2AE das conquistas C1).
5. UNOWN #201 — selvagem na Mt. Pyre 5F, slot 11 (taxa 1%), Nv 28
   (variante 1) e Nv 25 (variante 2), nas DUAS variantes do mapa
   (VAR_MT_PYRE_5F_WILD_SET). NAO e estatico MAPA: nao existe
   OBJ_EVENT_GFX_UNOWN na arvore (so os pics/sPicTable_Unown_A e o
   follower); criar o sprite de overworld exigiria constante nova +
   struct de graphics info + palette tag + paleta — fora do escopo
   desta fatia e invisivel ao `make`. Alternativa: selvagem na torre,
   exatamente como o Definitivo (Torre Pokemon 3F, grama, Nv 16-19).
   Troca 1 slot de Duskull por variante (Duskull segue nos slots
   7-10); cap na 6a insignia e 47.
6. LATIOS #381 (o Lati que NAO vagueia) — LilycoveCity_Harbor: o
   atendente da balsa oferece a viagem a Southern Island, sem Eon
   Ticket, SO pos-campeao (a balsa ja exige FLAG_SYS_GAME_CLEAR) e
   SO se o Lati ainda nao foi capturado/derrotado. O evento da
   Southern Island JA existe e entrega o Lati que nao e o roamer
   (VAR_ROAMER_POKEMON, Nv 50, Soul Dew). O branch seta
   FLAG_ENABLE_SHIP_SOUTHERN_ISLAND (o portao do evento) e usa o
   mesmo warp (13,22) do fluxo com bilhete; recusar cai no fluxo
   normal (Slateport/Battle Frontier). Texto novo em pt-BR sem
   acento. Nada muda no menu da balsa (script_menu.c exige o item;
   sem bilhete, a ilha nao aparece la — o acesso e so pelo rumor).

Tiles medidos no blockdata (data/layouts/*/map.bin): cada estatico
esta num tile de chao igual ao dos objetos vizinhos (Meteor Falls
0x3201, Abandoned Ship 0x3238, Sky Pillar 0x32BE, Space Center
0x3366), fora de warps, coord/bg events e objetos existentes.

Precondicoes (fail-high, nada e escrito se falhar)
--------------------------------------------------
- Arvore limpa do pin ff218fc (ou copia dela): cada ancora ocorre
  exatamente 1 vez; cada arquivo existe, e UTF-8, LF.
- Estado pendente: marcadores ausentes + textos antigos presentes.
  Estado aplicado: marcadores presentes + textos novos presentes e
  textos antigos ausentes. Estado misto = conflito, aborta.
- As 4 map.json sao editadas por texto (nao por round-trip JSON:
  SkyPillar_5F e SpaceCenter_2F usam `[\n  ],` em arrays vazios e
  o json.dumps as reescreveria); o `make` regenera events.inc /
  header.inc / connections.inc desses 4 mapas via mapjson.

Uso: apply_definitivo_d4_selvagens_19.py [--check | --dry-run]
       --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime o plano e sai 0 sem modificar nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Nao gera BPS, nao sobe nada.
"""

import argparse
import os
import sys

MARKER = "EDU_DEFINITIVO_D4_19"

FLAGS_REL = "include/constants/flags.h"
WILD_REL = "src/data/wild_encounters.json"
HARBOR_REL = "data/maps/LilycoveCity_Harbor/scripts.inc"

OLD_UNUSED_FLAG = "#define FLAG_UNUSED_0x2AF  0x2AF // Unused Flag"
NEW_CAUGHT_DEOXYS = ("#define FLAG_CAUGHT_DEOXYS  0x2AF"
                     " // D4 (1.9): Deoxys do Space Center capturado")


def _obj_entry(gfx, x, y, script, flag):
    return ('    {\n'
            '      "graphics_id": "%s",\n'
            '      "x": %d,\n'
            '      "y": %d,\n'
            '      "elevation": 3,\n'
            '      "movement_type": "MOVEMENT_TYPE_FACE_DOWN",\n'
            '      "movement_range_x": 0,\n'
            '      "movement_range_y": 0,\n'
            '      "trainer_type": "TRAINER_TYPE_NONE",\n'
            '      "trainer_sight_or_berry_tree_id": "0",\n'
            '      "script": "%s",\n'
            '      "flag": "%s"\n'
            '    }' % (gfx, x, y, script, flag))


def _legendary_scripts(prefix, localid, species, level, hide, caught,
                       defeated, gated, localid_num, cap):
    """Corpo de estatico lendario, copiado do padrao ScorchedSlab
    (Entei): Hide/TryShow/OnResume/TryRemove/EventScript/
    Defeated/RanFrom com LegendaryFlewAway. `gated` acrescenta o
    portao pos-campeao (FLAG_SYS_GAME_CLEAR) no TryShow. Sem
    MapScripts e sem OnTransition: quem chama acrescenta esses.
    `cap` e o sufixo dos rotulos (ex.: "HoOh" — nao usar
    species.capitalize(), que daria "Ho_oh" e quebraria os rotulos)."""
    gate_check = ""
    if gated:
        gate_check = ("\n\tgoto_if_unset FLAG_SYS_GAME_CLEAR, "
                      "Common_EventScript_NopReturn")
    return ("""@ %(marker)s: %(species)s fixo (D19) — %(prefix)s, Nv %(level)d
.set LOCALID_%(localid)s, %(num)d

%(prefix)s_EventScript_Hide%(cap)s::
\tsetflag FLAG_%(hide)s
\treturn

%(prefix)s_EventScript_TryShow%(cap)s::
\tgoto_if_set FLAG_%(defeated)s, Common_EventScript_NopReturn%(gate_check)s
\tclearflag FLAG_%(hide)s
\treturn

%(prefix)s_OnResume:
\tcall_if_set FLAG_SYS_CTRL_OBJ_DELETE, %(prefix)s_EventScript_TryRemove%(cap)s
\tend

%(prefix)s_EventScript_TryRemove%(cap)s::
\tspecialvar VAR_RESULT, GetBattleOutcome
\tgoto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, Common_EventScript_NopReturn
\tremoveobject LOCALID_%(localid)s
\treturn

%(prefix)s_EventScript_%(cap)s::
\tplaymoncry SPECIES_%(species)s, CRY_MODE_ENCOUNTER
\tdelay 40
\twaitmoncry
\tsetvar VAR_LAST_TALKED, LOCALID_%(localid)s
\tseteventmon SPECIES_%(species)s, %(level)d
\tsetflag FLAG_SYS_CTRL_OBJ_DELETE
\tspecial BattleSetup_StartLegendaryBattle
\twaitstate
\tclearflag FLAG_SYS_CTRL_OBJ_DELETE
\tspecialvar VAR_RESULT, GetBattleOutcome
\tgoto_if_eq VAR_RESULT, B_OUTCOME_WON, %(prefix)s_EventScript_Defeated%(cap)s
\tgoto_if_eq VAR_RESULT, B_OUTCOME_RAN, %(prefix)s_EventScript_RanFrom%(cap)s
\tgoto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, %(prefix)s_EventScript_RanFrom%(cap)s
\tsetflag FLAG_%(caught)s
\treleaseall
\tend

%(prefix)s_EventScript_Defeated%(cap)s::
\tsetflag FLAG_%(defeated)s
\tsetvar VAR_0x8004, SPECIES_%(species)s
\tgoto Common_EventScript_LegendaryFlewAway
\tend

%(prefix)s_EventScript_RanFrom%(cap)s::
\tsetvar VAR_0x8004, SPECIES_%(species)s
\tgoto Common_EventScript_LegendaryFlewAway
\tend
""" % {"marker": MARKER, "prefix": prefix, "localid": localid,
       "species": species, "level": level, "hide": hide, "caught": caught,
       "defeated": defeated, "cap": cap, "num": localid_num,
       "gate_check": gate_check})


def _full_mapscripts(prefix, ontransition_calls, onresume_label):
    """MapScripts + OnTransition completos (mapas sem scripts)."""
    return ("""%(prefix)s_MapScripts::
\tmap_script MAP_SCRIPT_ON_TRANSITION, %(prefix)s_OnTransition
\tmap_script MAP_SCRIPT_ON_RESUME, %(prefix)s_OnResume
\t.byte 0

%(prefix)s_OnTransition:
%(calls)s
\tend

""" % {"prefix": prefix, "calls": ontransition_calls})


def _ontransition_calls(prefix, cap, caught, gated):
    lines = ["\tcall_if_set FLAG_%s, %s_EventScript_Hide%s"
             % (caught, prefix, cap)]
    if gated:
        lines.append("\tcall_if_unset FLAG_SYS_GAME_CLEAR, "
                     "%s_EventScript_Hide%s" % (prefix, cap))
    lines.append("\tcall_if_unset FLAG_%s, %s_EventScript_TryShow%s"
                 % (caught, prefix, cap))
    return "\n".join(lines)


# --- Mew: Meteor Falls B1F 2R (arquivo inteiro e a ancora).
# --- Nv 50, sem portao pos-campeao (8a insignia, cap 58).
MEW_BODY = _legendary_scripts(
    "MeteorFalls_B1F_2R", "MEW", "MEW", 50,
    "HIDE_MEW", "CAUGHT_MEW", "DEFEATED_MEW", gated=False, localid_num=2,
    cap="Mew")
MEW_OLD = "MeteorFalls_B1F_2R_MapScripts::\n\t.byte 0\n"
MEW_NEW = (_full_mapscripts(
    "MeteorFalls_B1F_2R",
    _ontransition_calls("MeteorFalls_B1F_2R", "Mew", "CAUGHT_MEW",
                        gated=False), None) + MEW_BODY)

# --- Lugia: Abandoned Ship Room B1F (idem). Nv 70, pos-campeao.
LUGIA_BODY = _legendary_scripts(
    "AbandonedShip_Room_B1F", "LUGIA", "LUGIA", 70,
    "HIDE_LUGIA", "CAUGHT_LUGIA", "DEFEATED_LUGIA", gated=True,
    localid_num=2, cap="Lugia")
LUGIA_OLD = "AbandonedShip_Room_B1F_MapScripts::\n\t.byte 0\n"
LUGIA_NEW = (_full_mapscripts(
    "AbandonedShip_Room_B1F",
    _ontransition_calls("AbandonedShip_Room_B1F", "Lugia", "CAUGHT_LUGIA",
                        gated=True), None) + LUGIA_BODY)

# --- Ho-Oh: Sky Pillar 5F (OnTransition existente: CleanFloor fica).
# --- O .set LOCALID_HOOH vai no inicio do bloco append (antes dos
# --- usos); o OnTransition/OnResume do mapa sao editados a parte.
HOOH_BODY = _legendary_scripts(
    "SkyPillar_5F", "HOOH", "HO_OH", 70,
    "HIDE_HO_OH", "CAUGHT_HO_OH", "DEFEATED_HO_OH", gated=True,
    localid_num=2, cap="HoOh")
HOOH_MAPSCRIPTS_OLD = (
    "SkyPillar_5F_MapScripts::\n"
    "\tmap_script MAP_SCRIPT_ON_TRANSITION, SkyPillar_5F_OnTransition\n"
    "\t.byte 0")
HOOH_MAPSCRIPTS_NEW = (
    "SkyPillar_5F_MapScripts::\n"
    "\tmap_script MAP_SCRIPT_ON_TRANSITION, SkyPillar_5F_OnTransition\n"
    "\tmap_script MAP_SCRIPT_ON_RESUME, SkyPillar_5F_OnResume\n"
    "\t.byte 0")
HOOH_ONTRANS_OLD = (
    "SkyPillar_5F_OnTransition:\n"
    "\tcall_if_lt VAR_SKY_PILLAR_STATE, 2, "
    "SkyPillar_5F_EventScript_CleanFloor\n"
    "\treturn")
HOOH_ONTRANS_NEW = (
    "SkyPillar_5F_OnTransition:\n"
    "\tcall_if_lt VAR_SKY_PILLAR_STATE, 2, "
    "SkyPillar_5F_EventScript_CleanFloor\n"
    + _ontransition_calls("SkyPillar_5F", "HoOh", "CAUGHT_HO_OH",
                         gated=True) + "\n"
    "\treturn")

# --- Deoxys: Space Center 2F (OnTransition existente preservado).
# --- O .set LOCALID_DEOXYS vai junto aos .set existentes, no topo.
DEOXYS_BODY = _legendary_scripts(
    "MossdeepCity_SpaceCenter_2F", "DEOXYS", "DEOXYS", 70,
    "HIDE_DEOXYS", "CAUGHT_DEOXYS", "DEFEATED_DEOXYS", gated=True,
    localid_num=11, cap="Deoxys")
# O bloco gerado comeca com marcador + .set; aqui o .set ja entra
# pela edicao DEOXYS_LOCALID_*, entao o append comeca no marcador
# sem o .set (o marcador fica, para o estado ser detectavel).
DEOXYS_APPEND = DEOXYS_BODY.split(".set LOCALID_DEOXYS, 11\n", 1)
DEOXYS_APPEND = DEOXYS_APPEND[0] + DEOXYS_APPEND[1]
DEOXYS_LOCALID_OLD = ".set LOCALID_COURTNEY, 10\n"
DEOXYS_LOCALID_NEW = ".set LOCALID_COURTNEY, 10\n.set LOCALID_DEOXYS, 11\n"
DEOXYS_MAPSCRIPTS_OLD = (
    "\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, "
    "MossdeepCity_SpaceCenter_2F_OnFrame\n"
    "\t.byte 0")
DEOXYS_MAPSCRIPTS_NEW = (
    "\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, "
    "MossdeepCity_SpaceCenter_2F_OnFrame\n"
    "\tmap_script MAP_SCRIPT_ON_RESUME, "
    "MossdeepCity_SpaceCenter_2F_OnResume\n"
    "\t.byte 0")
DEOXYS_ONTRANS_OLD = (
    "\tcall_if_eq VAR_MOSSDEEP_SPACE_CENTER_STATE, 2, "
    "MossdeepCity_SpaceCenter_2F_EventScript_MoveDefeatedGrunts\n"
    "\tend")
DEOXYS_ONTRANS_NEW = (
    "\tcall_if_eq VAR_MOSSDEEP_SPACE_CENTER_STATE, 2, "
    "MossdeepCity_SpaceCenter_2F_EventScript_MoveDefeatedGrunts\n"
    + _ontransition_calls("MossdeepCity_SpaceCenter_2F", "Deoxys",
                         "CAUGHT_DEOXYS", gated=True) + "\n"
    "\tend")

# --- Porto de Lilycove: rumor da Southern Island (o outro Lati).
HARBOR_OLD = (
    "LilycoveCity_Harbor_EventScript_NoEventTickets::\n"
    "\tmsgbox LilycoveCity_Harbor_Text_MayISeeYourTicket, MSGBOX_DEFAULT\n"
    "\tmessage LilycoveCity_Harbor_Text_FlashTicketWhereTo\n"
    "\twaitmessage\n"
    "\tgoto LilycoveCity_Harbor_EventScript_FerryRegularLocationSelect\n"
    "\tend\n")
HARBOR_NEW = (
    "LilycoveCity_Harbor_EventScript_NoEventTickets::\n"
    "\tgoto_if_set FLAG_CAUGHT_LATIAS_OR_LATIOS, "
    "LilycoveCity_Harbor_EventScript_NoEventTicketsRegular\n"
    "\tgoto_if_set FLAG_DEFEATED_LATIAS_OR_LATIOS, "
    "LilycoveCity_Harbor_EventScript_NoEventTicketsRegular\n"
    "\tmsgbox LilycoveCity_Harbor_Text_SouthernIslandRumor, MSGBOX_YESNO\n"
    "\tgoto_if_eq VAR_RESULT, NO, "
    "LilycoveCity_Harbor_EventScript_NoEventTicketsRegular\n"
    "\tsetflag FLAG_ENABLE_SHIP_SOUTHERN_ISLAND\n"
    "\tcall LilycoveCity_Harbor_EventScript_BoardFerry\n"
    "\twarp MAP_SOUTHERN_ISLAND_EXTERIOR, 13, 22\n"
    "\twaitstate\n"
    "\trelease\n"
    "\tend\n"
    "\n"
    "LilycoveCity_Harbor_EventScript_NoEventTicketsRegular::\n"
    "\tmsgbox LilycoveCity_Harbor_Text_MayISeeYourTicket, MSGBOX_DEFAULT\n"
    "\tmessage LilycoveCity_Harbor_Text_FlashTicketWhereTo\n"
    "\twaitmessage\n"
    "\tgoto LilycoveCity_Harbor_EventScript_FerryRegularLocationSelect\n"
    "\tend\n")
HARBOR_TEXT = (
    "@ " + MARKER + ": rumor da Southern Island (D19 — o outro Lati)\n"
    "LilycoveCity_Harbor_Text_SouthernIslandRumor:\n"
    "\t.string \"A propósito! Há rumores de um\\n\"\n"
    "\t.string \"POKÉMON misterioso na\\n\"\n"
    "\t.string \"SOUTHERN ISLAND.\\p\"\n"
    "\t.string \"Quer ir até lá investigar?$\"\n")

# --- map.json: acrescentar o object_event no fim do array.
MAPJSON_EDITS = {
    "data/maps/MeteorFalls_B1F_2R/map.json": (
        '      "script": "MeteorFalls_B1F_2R_EventScript_ItemTMDragonClaw",\n'
        '      "flag": "FLAG_ITEM_METEOR_FALLS_B1F_2R_TM_DRAGON_CLAW"\n'
        '    }\n'
        '  ],',
        _obj_entry("OBJ_EVENT_GFX_MEW", 7, 3,
                   "MeteorFalls_B1F_2R_EventScript_Mew", "FLAG_HIDE_MEW")),
    "data/maps/AbandonedShip_Room_B1F/map.json": (
        '      "script": "AbandonedShip_Room_B1F_EventScript_ItemTMIceBeam",\n'
        '      "flag": "FLAG_ITEM_ABANDONED_SHIP_ROOMS_B1F_TM_ICE_BEAM"\n'
        '    }\n'
        '  ],',
        _obj_entry("OBJ_EVENT_GFX_LUGIA", 6, 3,
                   "AbandonedShip_Room_B1F_EventScript_Lugia",
                   "FLAG_HIDE_LUGIA")),
    "data/maps/SkyPillar_5F/map.json": (
        '      "script": "SkyPillar_5F_EventScript_Zinnia",\n'
        '      "flag": "FLAG_HIDE_ZINNIA_5F"\n'
        '    }\n'
        '  ],',
        _obj_entry("OBJ_EVENT_GFX_HOOH", 4, 2,
                   "SkyPillar_5F_EventScript_HoOh", "FLAG_HIDE_HO_OH")),
    "data/maps/MossdeepCity_SpaceCenter_2F/map.json": (
        '      "script": "MossdeepCity_SpaceCenter_2F_EventScript_Courtney",\n'
        '      "flag": "FLAG_HIDE_MOSSDEEP_CITY_SPACE_CENTER_2F_TEAM_MAGMA"\n'
        '    }\n'
        '  ],',
        _obj_entry("OBJ_EVENT_GFX_DEOXYS", 8, 2,
                   "MossdeepCity_SpaceCenter_2F_EventScript_Deoxys",
                   "FLAG_HIDE_DEOXYS")),
}

# --- scripts.inc: substituicoes (ancora -> novo). Para insercoes
# --- (old e prefixo de new), o estado aplicado aceita old presente.
SCRIPT_EDITS = {
    "data/maps/MeteorFalls_B1F_2R/scripts.inc": [(MEW_OLD, MEW_NEW, 1)],
    "data/maps/AbandonedShip_Room_B1F/scripts.inc": [
        (LUGIA_OLD, LUGIA_NEW, 1)],
    "data/maps/SkyPillar_5F/scripts.inc": [
        (HOOH_MAPSCRIPTS_OLD, HOOH_MAPSCRIPTS_NEW, 1),
        (HOOH_ONTRANS_OLD, HOOH_ONTRANS_NEW, 1)],
    "data/maps/MossdeepCity_SpaceCenter_2F/scripts.inc": [
        (DEOXYS_LOCALID_OLD, DEOXYS_LOCALID_NEW, 1),
        (DEOXYS_MAPSCRIPTS_OLD, DEOXYS_MAPSCRIPTS_NEW, 1),
        (DEOXYS_ONTRANS_OLD, DEOXYS_ONTRANS_NEW, 1)],
    HARBOR_REL: [(HARBOR_OLD, HARBOR_NEW, 1)],
}

# --- appends no fim do arquivo (uma linha em branco antes do bloco).
APPENDS = {
    "data/maps/SkyPillar_5F/scripts.inc": HOOH_BODY,
    "data/maps/MossdeepCity_SpaceCenter_2F/scripts.inc": DEOXYS_APPEND,
    HARBOR_REL: HARBOR_TEXT,
}

# --- Unown selvagem: ultimo mon de cada variante da Mt. Pyre 5F.
WILD_SPANS = [
    ("gMtPyre_5F",
     '              {\n'
     '                "min_level": 32,\n'
     '                "max_level": 32,\n'
     '                "species": "SPECIES_DUSKULL"\n'
     '              }',
     '              {\n'
     '                "min_level": 28,\n'
     '                "max_level": 28,\n'
     '                "species": "SPECIES_UNOWN"\n'
     '              }'),
    ("gMtPyre_5F_2",
     '              {\n'
     '                "min_level": 29,\n'
     '                "max_level": 29,\n'
     '                "species": "SPECIES_DUSKULL"\n'
     '              }',
     '              {\n'
     '                "min_level": 25,\n'
     '                "max_level": 25,\n'
     '                "species": "SPECIES_UNOWN"\n'
     '              }'),
]


def fail(msg):
    print("ERRO: %s" % msg, file=sys.stderr)
    sys.exit(2)


def read_text(repo, rel):
    path = os.path.join(repo, rel)
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError:
        fail("arquivo nao existe: %s" % path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % rel)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % rel)


def write_text(repo, rel, text):
    path = os.path.join(repo, rel)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def mapjson_new(old_tail, new_entry):
    """Insere o novo object_event depois da ultima entrada do array:
    `    }` vira `    },` + nova entrada + `    }`."""
    head = old_tail[:old_tail.rfind("    }\n")]
    return head + "    },\n" + new_entry + "\n  ],"


def wild_span_state(text):
    """'pendente'|'aplicado'|'conflito' para as 2 variantes."""
    states = []
    for label, old_block, new_block in WILD_SPANS:
        key = '"base_label": "%s",' % label
        if text.count(key) != 1:
            return "conflito"
        start = text.index(key)
        end = text.find("\n        },", start)
        if end == -1:
            return "conflito"
        span = text[start:end]
        has_old = span.count(old_block) == 1
        has_new = span.count(new_block) == 1
        if has_old and not has_new:
            states.append("pendente")
        elif has_new and not has_old:
            states.append("aplicado")
        else:
            return "conflito"
    if all(s == "pendente" for s in states):
        return "pendente"
    if all(s == "aplicado" for s in states):
        return "aplicado"
    return "conflito"


def wild_span_apply(text):
    for label, old_block, new_block in WILD_SPANS:
        key = '"base_label": "%s",' % label
        start = text.index(key)
        end = text.find("\n        },", start)
        span = text[start:end]
        if span.count(old_block) != 1:
            fail("ancora selvagem nao encontrada 1x em %s" % label)
        text = text[:start] + span.replace(old_block, new_block) + text[end:]
    return text


def edit_state(text, edits):
    """Estado de um arquivo com substituicoes (old -> new).
    Insercao (old e prefixo de new) conta como aplicada se new
    estiver presente 1x (old pode continuar presente)."""
    olds_ok = all(text.count(old) == n for old, _new, n in edits)
    news_ok = all(text.count(new) == 1 for _old, new, _n in edits)
    olds_gone = all(text.count(old) == 0 or old in new
                    for old, new, _n in edits)
    if olds_ok and not news_ok:
        return "pendente"
    if news_ok and olds_gone:
        return "aplicado"
    return "conflito"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    rels = ([FLAGS_REL, WILD_REL, HARBOR_REL]
            + sorted(MAPJSON_EDITS) + sorted(SCRIPT_EDITS))
    texts = {rel: read_text(repo, rel) for rel in sorted(set(rels))}

    # --- estado atual, por arquivo ---
    flag_old = texts[FLAGS_REL].count(OLD_UNUSED_FLAG)
    flag_new = texts[FLAGS_REL].count(NEW_CAUGHT_DEOXYS)
    flag_state = ("pendente" if flag_old == 1 and flag_new == 0
                  else "aplicado" if flag_new == 1 and flag_old == 0
                  else "conflito")
    wild_state = wild_span_state(texts[WILD_REL])
    mapjson_state = {}
    for rel, (tail, entry) in MAPJSON_EDITS.items():
        has_tail = texts[rel].count(tail) == 1
        has_entry = texts[rel].count(entry) == 1
        if has_tail and not has_entry:
            mapjson_state[rel] = "pendente"
        elif has_entry and not has_tail:
            mapjson_state[rel] = "aplicado"
        else:
            mapjson_state[rel] = "conflito"
    script_state = {rel: edit_state(texts[rel], edits)
                    for rel, edits in SCRIPT_EDITS.items()}
    append_state = {}
    for rel, block in APPENDS.items():
        n = texts[rel].count(block)
        if n == 1 and MARKER in block:
            append_state[rel] = "aplicado"
        elif n == 0:
            append_state[rel] = "pendente"
        else:
            append_state[rel] = "conflito"

    states = ([flag_state, wild_state] + list(mapjson_state.values())
              + list(script_state.values()) + list(append_state.values()))
    if "conflito" in states:
        print("estado por arquivo:")
        print("  flags.h: %s" % flag_state)
        print("  wild_encounters.json: %s" % wild_state)
        for rel, s in mapjson_state.items():
            print("  %s: %s" % (rel, s))
        for rel, s in script_state.items():
            print("  %s: %s" % (rel, s))
        for rel, s in append_state.items():
            print("  %s (append): %s" % (rel, s))
        fail("estado misto/conflito — nada foi escrito")
    all_applied = all(s == "aplicado" for s in states)
    all_pending = all(s == "pendente" for s in states)
    if not all_applied and not all_pending:
        fail("estado misto (parte aplicada, parte pendente) — nada escrito")

    if args.check:
        print("D4: %s" % ("APLICADO" if all_applied else "PENDENTE"))
        sys.exit(0 if all_applied else 1)

    plan = [
        "flags.h: FLAG_CAUGHT_DEOXYS 0x2AF (nova)",
        "wild_encounters.json: Unown Nv 28/25 no slot 11 da Mt. Pyre 5F"
        " (2 variantes)",
        "MeteorFalls_B1F_2R: Mew Nv 50 em (7,3)",
        "AbandonedShip_Room_B1F: Lugia Nv 70 em (6,3), pos-campeao",
        "SkyPillar_5F: Ho-Oh Nv 70 em (4,2), pos-campeao",
        "MossdeepCity_SpaceCenter_2F: Deoxys Nv 70 em (8,2), pos-campeao",
        "LilycoveCity_Harbor: rumor da Southern Island (outro Lati)",
    ]
    if args.dry_run:
        print("D4 (dry-run, estado atual: %s): aplicaria %d edicoes"
              % ("APLICADO" if all_applied else "PENDENTE", len(plan)))
        for line in plan:
            print("  - %s" % line)
        sys.exit(0)

    if all_applied:
        print("SKIP: D4 ja aplicada (marcadores presentes)")
        sys.exit(0)

    # --- aplicar ---
    out = dict(texts)
    out[FLAGS_REL] = out[FLAGS_REL].replace(OLD_UNUSED_FLAG,
                                            NEW_CAUGHT_DEOXYS, 1)
    out[WILD_REL] = wild_span_apply(out[WILD_REL])
    for rel, (tail, entry) in MAPJSON_EDITS.items():
        if out[rel].count(tail) != 1:
            fail("ancora map.json nao encontrada 1x em %s" % rel)
        out[rel] = out[rel].replace(tail, mapjson_new(tail, entry), 1)
    for rel, edits in SCRIPT_EDITS.items():
        for old, new, n in edits:
            if out[rel].count(old) != n:
                fail("ancora nao encontrada %dx em %s" % (n, rel))
            out[rel] = out[rel].replace(old, new, n)
    for rel, block in APPENDS.items():
        if block in out[rel]:
            fail("append ja presente em %s" % rel)
        out[rel] = out[rel].rstrip("\n") + "\n\n" + block
    for rel in sorted(set(rels)):
        write_text(repo, rel, out[rel])

    print("D4 aplicada:")
    for line in plan:
        print("  - %s" % line)
    sys.exit(0)


if __name__ == "__main__":
    main()
