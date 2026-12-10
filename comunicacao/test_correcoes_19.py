#!/usr/bin/env python3
r"""Bateria de testes dos consertos da 1.9 (fixtures sinteticas).

Verifica cada script de correcoes/ sem tocar no repo real e sem
compilar nada:
  check -> dry-run -> apply -> check -> 2a apply (no-op), 0 falhas,
  + fail-high (ancora errada/ausente -> exit != 0, arvore intacta).

Fixtures construidas a partir dos textos-ancora verbatim:
  - arvore "cadeia": textos do pin ff218fc / saidas da F1/C1/C2
    (tabela de tipos, otId, PNG/.pal, contadores, new_game,
    battle_util, overworld, battle_message, busca HGSS);
  - arvore "projeto": copias reais dos 5 scripts base em work/base/
    (nucleo, F4, Q10, contadores, tela);
  - arvore "headers": excerto real de include/global.h do pin
    (SaveBlock2, BattleFrontier e aninhadas) + defines sinteticos
    com os valores reais, para a medicao D-19-005.
O fairy.png real NAO existe no projeto (so o SHA sobrevive, ver
D29): o D-19-003 e testado com PNG sintetico e SHA remendado em
processo; o portao SHA em si e testado por subprocesso (PNG ausente
e SHA errado -> FAIL).

Uso: python3 test_correcoes_19.py [--keep] [--only D-19-001 ...]
  --keep: nao apaga os diretorios temporarios (em /tmp).
  --only: corre so os testes indicados (ex.: --only D-19-005 D-19-016).
Saida: uma linha PASS/FAIL por caso; exit 0 se tudo passar.
"""

import argparse
import hashlib
import importlib.util
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

CORRECOES = os.path.dirname(os.path.abspath(__file__))
V19 = os.path.dirname(CORRECOES)
BASE = os.path.join(V19, "work", "base")

RESULTS = []


def record(name, ok, detail=""):
    RESULTS.append((name, ok, detail))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name,
                       (" -- " + detail) if detail else ""))


def run_script(script, args, cwd=None):
    """Corre um script como subprocesso; devolve (exit, saida)."""
    p = subprocess.run([sys.executable, script] + args,
                       capture_output=True, text=True, cwd=cwd)
    return p.returncode, p.stdout + p.stderr


def py_compile(path):
    p = subprocess.run([sys.executable, "-m", "py_compile", path],
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def write_file(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def write_bytes(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def snapshot(root):
    """{caminho relativo: sha256} de todos os arquivos da arvore."""
    out = {}
    for dirpath, _dirs, files in os.walk(root):
        for fn in sorted(files):
            p = os.path.join(dirpath, fn)
            with open(p, "rb") as f:
                out[os.path.relpath(p, root)] = hashlib.sha256(f.read()).hexdigest()
    return out


def load_module(name):
    path = os.path.join(CORRECOES, name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------------------
# PNG sintetico + .pal sinteticos (D-19-003)
# ---------------------------------------------------------------------------
# Indices usados pelo fairy.png real (dossie D-19-003 / TV-02): o rosa
# esta nos indices 8 (255,90,139), 9 (255,197,180), 12 (222,131,189).
FAIRY_USED = {8: (255, 90, 139), 9: (255, 197, 180), 12: (222, 131, 189)}
FAIRY_GREEN = {8: (222, 230, 49), 9: (123, 148, 16), 12: (90, 148, 49)}


def build_png(path, used=FAIRY_USED):
    """PNG 32x16 paletizado, indices usados = chaves de `used`."""
    w, h = 32, 16
    plte = bytearray(16 * 3)
    for idx, (r, g, b) in used.items():
        plte[3 * idx:3 * idx + 3] = bytes((r, g, b))
    rows = bytearray()
    idxs = sorted(used)
    for y in range(h):
        rows.append(0)  # filtro 0
        for x in range(w):
            if y == 0 and x < len(idxs):
                rows.append(idxs[x])
            elif y == 0:
                rows.append(0)
            else:
                rows.append(idxs[(x + y) % len(idxs)] if x < 3 else 0)

    def chunk(typ, payload):
        c = struct.pack(">I", len(payload)) + typ + payload
        return c + struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 3, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"PLTE", bytes(plte))
            + chunk(b"IDAT", zlib.compress(bytes(rows)))
            + chunk(b"IEND", b""))
    write_bytes(path, data)
    return hashlib.sha256(data).hexdigest()


def pack_pal(colors16):
    """16 trios 8-bit -> .pal GBA (u16 LE, BGR 15-bit)."""
    out = bytearray()
    for (r, g, b) in colors16:
        v = ((b * 31 + 127) // 255) << 10 | ((g * 31 + 127) // 255) << 5 \
            | ((r * 31 + 127) // 255)
        out += struct.pack("<H", v)
    return bytes(out)


def build_pals(root, slot14_matches=True):
    """move_types_2.pal (slot 14) e move_types_3.pal (slot 15).
    Se slot14_matches, a 2 bate com o PNG e a 3 nao; senao, o inverso."""
    pink = [(0, 0, 0)] * 16
    green = [(0, 0, 0)] * 16
    for idx, rgb in FAIRY_USED.items():
        pink[idx] = rgb
    for idx, rgb in FAIRY_GREEN.items():
        green[idx] = rgb
    if slot14_matches:
        write_bytes(os.path.join(root, "graphics/types/move_types_2.pal"),
                    pack_pal(pink))
        write_bytes(os.path.join(root, "graphics/types/move_types_3.pal"),
                    pack_pal(green))
    else:
        write_bytes(os.path.join(root, "graphics/types/move_types_2.pal"),
                    pack_pal(green))
        write_bytes(os.path.join(root, "graphics/types/move_types_3.pal"),
                    pack_pal(pink))


# ---------------------------------------------------------------------------
# Arvore "cadeia" (modelo A): textos-ancora do pin / saidas da F1-C2
# ---------------------------------------------------------------------------
def build_battle_main_c(root):
    m = load_module("apply_fix_tabela_tipos_fada_19")
    forbidden = set()
    for block in (m.OLD_DEFENSE_FIRE, m.OLD_ATTACK, m.NEW_ATTACK,
                  m.NEW_DEFENSE_FIRE):
        for line in block.splitlines():
            forbidden.add(line + "\n")
    for line in m.DEFENSE_OK:
        forbidden.add(line)
    forbidden.add("    TYPE_ENDTABLE, TYPE_ENDTABLE, TYPE_MUL_ENDTABLE,\n")
    types = ["NORMAL", "FIRE", "WATER", "ELECTRIC", "GRASS", "ICE",
             "FIGHTING", "POISON", "GROUND", "FLYING", "PSYCHIC", "BUG",
             "ROCK", "GHOST", "DRAGON", "DARK", "STEEL"]
    mults = ["SUPER_EFFECTIVE", "NOT_EFFECTIVE", "NO_EFFECT"]
    fillers = []
    i = 0
    while len(fillers) < 109:
        a = types[i % len(types)]
        b = types[(i * 5 + 3) % len(types)]
        mult = mults[i % 3]
        line = "    TYPE_%s, TYPE_%s, TYPE_MUL_%s,\n" % (a, b, mult)
        if line not in forbidden:
            fillers.append(line)
        i += 1
    rows = []
    rows += fillers[:50]
    rows += m.OLD_DEFENSE_FIRE.splitlines(True)
    rows += fillers[50:100]
    rows += list(m.DEFENSE_OK)
    rows += fillers[100:109]
    rows += m.OLD_ATTACK.splitlines(True)
    rows.append("    TYPE_ENDTABLE, TYPE_ENDTABLE, TYPE_MUL_ENDTABLE,\n")
    assert len(rows) == 126, len(rows)
    text = m.OLD_SIZE_COMMENT_C + "\n{\n" + "".join(rows) + "};\n"
    write_file(os.path.join(root, "src/battle_main.c"), text)
    write_file(os.path.join(root, "include/battle_main.h"),
               m.OLD_SIZE_COMMENT_H + "\n")


def build_chain_tree(root):
    build_battle_main_c(root)
    write_file(os.path.join(root, "src/main_menu.c"),
               "static void Task_BirchSpeech_Init(u8 taskId)\n"
               "{\n"
               "    return CreateMonPicSprite_Affine(SPECIES_CHARMANDER, SHINY_ODDS, 0, MON_PIC_AFFINE_FRONT, x, y, 14, TAG_NONE);\n"
               "}\n")
    write_file(os.path.join(root, "src/starter_choose.c"),
               "static void CB2_ChooseStarter(void)\n"
               "{\n"
               "    spriteId = CreateMonPicSprite_Affine(species, SHINY_ODDS, 0, MON_PIC_AFFINE_FRONT, x, y, 14, TAG_NONE);\n"
               "}\n")
    m3 = load_module("apply_fix_paleta_icone_fada_19")
    write_file(os.path.join(root, "src/pokedex.c"),
               "static u8 CreatePokedexMonSprite(u16 nationalNum, u8 x, u8 y, u8 paletteSlot)\n"
               "{\n"
               "    return CreateMonPicSprite_HandleDeoxys(nationalNum, SHINY_ODDS, GetPokedexMonPersonality(nationalNum), TRUE, x, y, paletteSlot, 0xFFFF);\n"
               "}\n"
               "\n"
               "static const u8 sTypeIconPalNums[] =\n"
               "{\n"
               + m3.OLD_DEX + "\n"
               "};\n")
    write_file(os.path.join(root, "src/pokemon_summary_screen.c"),
               "static const u8 sTypeIconPalNums[] =\n"
               "{\n"
               + m3.OLD_SUMMARY + "\n"
               "};\n")
    build_png(os.path.join(root, "graphics/types/fairy.png"))
    build_pals(root, slot14_matches=True)
    m6 = load_module("apply_fix_padding_checksum_contadores_19")
    write_file(os.path.join(root, "include/global.h"),
               "struct SaveBlock2\n"
               "{\n"
               "    /*0x64C*/ struct BattleFrontier frontier;\n"
               + m6.OLD_A)
    write_file(os.path.join(root, "src/new_game.c"),
               "void NewGameInitData(void)\n"
               "{\n"
               "    Sav2_ClearSetDefault();\n"
               "    ResetGameStats();\n"
               "    SetDefaultPlayerName();\n"
               "}\n")
    write_file(os.path.join(root, "src/battle_util.c"),
               "static const u16 sSoundMovesTable[] =\n"
               "{\n"
               "    MOVE_GROWL, MOVE_SING, MOVE_SUPERSONIC, MOVE_SCREECH, MOVE_SNORE,\n"
               "    MOVE_UPROAR, MOVE_METAL_SOUND, MOVE_GRASS_WHISTLE, MOVE_HYPER_VOICE, SOUND_MOVES_END\n"
               "};\n")
    write_file(os.path.join(root, "src/overworld.c"),
               '#include "global.h"\n'
               '#include "achievements.h"\n'
               "\n"
               "void CB2_WhiteOut(void)\n"
               "{\n"
               "    if (IsFanfareTaskInactive())\n"
               "    {\n"
               "        DoWhiteOut();\n"
               "    }\n"
               "}\n")
    m18 = load_module("apply_fix_texto_golpe_fada_19")
    write_file(os.path.join(root, "src/battle_message.c"),
               "static const u8 *const sMoveTypeNames[] =\n"
               "{\n"
               '    [TYPE_FIGHTING] = _("um golpe LUTADOR"),\n'
               + m18.OLD + "\n"
               "};\n")
    m19 = load_module("apply_fix_ordem_busca_dex_fada_19")
    order = ["NORMAL", "FIGHTING", "FLYING", "POISON", "GROUND", "ROCK",
             "BUG", "GHOST", "STEEL", "FIRE", "WATER", "GRASS", "ELECTRIC",
             "PSYCHIC", "ICE", "DRAGON", "DARK", "FAIRY"]
    opts = "".join(
        "    {gText_DexEmptyString, gTypeNames[TYPE_%s]},\n" % t
        for t in order)
    ids = "    TYPE_NONE,\n" + "".join(
        "    TYPE_%s,\n" % t for t in order)
    write_file(os.path.join(root, "src/pokedex_plus_hgss.c"),
               "static const u8 sTypeIconPalNums[] =\n"
               "{\n"
               + m3.OLD_DEX + "\n"
               "};\n"
               "\n"
               "static const struct MenuAction sDexSearchTypeOptions[] =\n"
               "{\n" + opts + "};\n"
               "\n"
               "static const u8 sPokedexModes[] = {0};\n"
               "\n"
               "static const u8 sDexSearchTypeIds[] =\n"
               "{\n" + ids + "};\n")

# ---------------------------------------------------------------------------
# Arvore "projeto" (modelo B): copias reais dos scripts base
# ---------------------------------------------------------------------------
BASE_SCRIPTS = [
    "apply_conquistas_nucleo_19.py",
    "apply_fada_f4_golpes_novos_19.py",
    "apply_q10_shiny_threshold_19.py",
    "apply_conquistas_contadores_19.py",
    "apply_conquistas_tela_19.py",
]


def build_project_tree(root):
    os.makedirs(os.path.join(root, "scripts"), exist_ok=True)
    for name in BASE_SCRIPTS:
        shutil.copy(os.path.join(BASE, name),
                    os.path.join(root, "scripts", name))


# ---------------------------------------------------------------------------
# Arvore "headers" (D-19-005): excerto real do pin + defines sinteticos
# ---------------------------------------------------------------------------
# Valores reais do pin onde conhecidos; os restantes sao valores da
# fixture, escolhidos para que os offsets anotados antes de `frontier`
# batam com os calculados (ver comentarios).
DEFINES = {
    "PLAYER_NAME_LENGTH": 7,
    "TRAINER_ID_LENGTH": 4,
    "POKEMON_NAME_LENGTH": 10,
    "EASY_CHAT_BATTLE_WORDS_COUNT": 6,
    "MAX_MON_MOVES": 4,
    "NUM_STATS": 6,
    "MULTI_PARTY_SIZE": 3,
    "APPRENTICE_MAX_QUESTIONS": 9,  # 8 + 4*9 = 44 = 0x2C (PlayersApprentice)
    "APPRENTICE_COUNT": 4,          # 4 * 0x44 = 0x110
    "HALL_FACILITIES_COUNT": 9,     # 9*2*3 = 54 entradas * 0x10 = 0x360
    "FRONTIER_LVL_MODE_COUNT": 2,
    "HALL_RECORDS_COUNT": 3,
    "CONTEST_CATEGORIES_COUNT": 5,
    "CONTESTANT_COUNT": 4,
    "DOME_TOURNAMENT_TRAINERS_COUNT": 16,
    "BATTLE_TOWER_RECORD_COUNT": 5,
    "FRONTIER_PARTY_SIZE": 3,
    "MAX_FRONTIER_PARTY_SIZE": 3,
}

# Texto real do pin ff218fc (include/global.h, L524-L1031), com as
# structs que SaveBlock2 nao usa removidas e as que faltam no excerto
# (Pokedex, Time, Apprentice, BerryCrush, PokemonJumpRecords,
# BerryPickingResults, PyramidBag) sintetizadas com o tamanho certo
# para os offsets anotados baterem.
GLOBAL_H_BODY = r"""
struct BattleTowerPokemon
{
    u16 species;
    u16 heldItem;
    u16 moves[MAX_MON_MOVES];
    u8 level;
    u8 ppBonuses;
    u8 hpEV;
    u8 attackEV;
    u8 defenseEV;
    u8 speedEV;
    u8 spAttackEV;
    u8 spDefenseEV;
    u32 otId;
    u32 hpIV:5;
    u32 attackIV:5;
    u32 defenseIV:5;
    u32 speedIV:5;
    u32 spAttackIV:5;
    u32 spDefenseIV:5;
    u32 gap:1;
    u32 abilityNum:1;
    u32 personality;
    u8 nickname[POKEMON_NAME_LENGTH + 1];
    u8 friendship;
};

struct EmeraldBattleTowerRecord
{
    /*0x00*/ u8 lvlMode; // 0 = level 50, 1 = level 100
    /*0x01*/ u8 facilityClass;
    /*0x02*/ u16 winStreak;
    /*0x04*/ u8 name[PLAYER_NAME_LENGTH + 1];
    /*0x0C*/ u8 trainerId[TRAINER_ID_LENGTH];
    /*0x10*/ u16 greeting[EASY_CHAT_BATTLE_WORDS_COUNT];
    /*0x1C*/ u16 speechWon[EASY_CHAT_BATTLE_WORDS_COUNT];
    /*0x28*/ u16 speechLost[EASY_CHAT_BATTLE_WORDS_COUNT];
    /*0x34*/ struct BattleTowerPokemon party[MAX_FRONTIER_PARTY_SIZE];
    /*0xE4*/ u8 language;
    /*0xE7*/ //u8 padding[3];
    /*0xE8*/ u32 checksum;
};

struct BattleTowerInterview
{
    u16 playerSpecies;
    u16 opponentSpecies;
    u8 opponentName[PLAYER_NAME_LENGTH + 1];
    u8 opponentMonNickname[POKEMON_NAME_LENGTH + 1];
    u8 opponentLanguage;
};

struct BattleTowerEReaderTrainer
{
    /*0x00*/ u8 unk0;
    /*0x01*/ u8 facilityClass;
    /*0x02*/ u16 winStreak;
    /*0x04*/ u8 name[PLAYER_NAME_LENGTH + 1];
    /*0x0C*/ u8 trainerId[TRAINER_ID_LENGTH];
    /*0x10*/ u16 greeting[EASY_CHAT_BATTLE_WORDS_COUNT];
    /*0x1C*/ u16 farewellPlayerLost[EASY_CHAT_BATTLE_WORDS_COUNT];
    /*0x28*/ u16 farewellPlayerWon[EASY_CHAT_BATTLE_WORDS_COUNT];
    /*0x34*/ struct BattleTowerPokemon party[FRONTIER_PARTY_SIZE];
    /*0xB8*/ u32 checksum;
};

struct DomeMonData
{
    u16 moves[MAX_MON_MOVES];
    u8 evs[NUM_STATS];
    u8 nature;
    //u8 padding;
};

struct RentalMon
{
    u16 monId;
    //u8 padding1[2];
    u32 personality;
    u8 ivs;
    u8 abilityNum;
    //u8 padding2[2];
};

struct BattleDomeTrainer
{
    u16 trainerId:10;
    u16 isEliminated:1;
    u16 eliminatedAt:2;
    u16 forfeited:3;
};

struct ApprenticeQuestion
{
    u8 questionId:2;
    u8 monId:2;
    u8 moveSlot:2;
    u8 suggestedChange:2;
    //u8 padding;
    u16 data;
};

struct PlayersApprentice
{
    /*0xB0*/ u8 id;
    /*0xB1*/ u8 lvlMode:2;
    /*0xB1*/ u8 questionsAnswered:4;
    /*0xB1*/ u8 leadMonId:2;
    /*0xB2*/ u8 party:3;
             u8 saveId:2;
             //u8 padding1:3;
    /*0xB3*/ u8 unused;
    /*0xB4*/ u8 speciesIds[MULTI_PARTY_SIZE];
    /*0xB7*/ //u8 padding2;
    /*0xB8*/ struct ApprenticeQuestion questions[APPRENTICE_MAX_QUESTIONS];
};

struct RankingHall1P
{
    u8 id[TRAINER_ID_LENGTH];
    u16 winStreak;
    u8 name[PLAYER_NAME_LENGTH + 1];
    u8 language;
    //u8 padding;
};

struct RankingHall2P
{
    u8 id1[TRAINER_ID_LENGTH];
    u8 id2[TRAINER_ID_LENGTH];
    u16 winStreak;
    u8 name1[PLAYER_NAME_LENGTH + 1];
    u8 name2[PLAYER_NAME_LENGTH + 1];
    u8 language;
    //u8 padding;
};

struct Pokedex
{
    u32 data[0x1E]; // 0x78 bytes, alinhamento 4 (como no pin)
};

struct Time
{
    u8 data[8];
};

struct Apprentice
{
    u8 data[0x44];
};

struct BerryCrush
{
    u8 data[0x10];
};

struct PokemonJumpRecords
{
    u8 data[0x10];
};

struct BerryPickingResults
{
    u8 data[0x10];
};

struct PyramidBag
{
    u8 data[0x3C];
};

struct BattleFrontier
{
    /*0x64C*/ struct EmeraldBattleTowerRecord towerPlayer;
    /*0x738*/ struct EmeraldBattleTowerRecord towerRecords[BATTLE_TOWER_RECORD_COUNT];
    /*0xBEB*/ struct BattleTowerInterview towerInterview;
    /*0xBEC*/ struct BattleTowerEReaderTrainer ereaderTrainer;
    /*0xCA8*/ u8 challengeStatus;
    /*0xCA9*/ u8 lvlMode:2;
              u8 challengePaused:1;
              u8 disableRecordBattle:1;
              //u8 padding1:4;
    /*0xCAA*/ u16 selectedPartyMons[MAX_FRONTIER_PARTY_SIZE];
    /*0xCB2*/ u16 curChallengeBattleNum;
    /*0xCB4*/ u16 trainerIds[20];
    /*0xCDC*/ u32 winStreakActiveFlags;
    /*0xCE0*/ u16 towerWinStreaks[4][FRONTIER_LVL_MODE_COUNT];
    /*0xCF0*/ u16 towerRecordWinStreaks[4][FRONTIER_LVL_MODE_COUNT];
    /*0xD00*/ u16 battledBrainFlags;
    /*0xD02*/ u16 towerSinglesStreak;
    /*0xD04*/ u16 towerNumWins;
    /*0xD06*/ u8 towerBattleOutcome;
    /*0xD07*/ u8 towerLvlMode;
    /*0xD08*/ u8 domeAttemptedSingles50:1;
    /*0xD08*/ u8 domeAttemptedSinglesOpen:1;
    /*0xD08*/ u8 domeHasWonSingles50:1;
    /*0xD08*/ u8 domeHasWonSinglesOpen:1;
    /*0xD08*/ u8 domeAttemptedDoubles50:1;
    /*0xD08*/ u8 domeAttemptedDoublesOpen:1;
    /*0xD08*/ u8 domeHasWonDoubles50:1;
    /*0xD08*/ u8 domeHasWonDoublesOpen:1;
    /*0xD09*/ u8 domeUnused;
    /*0xD0A*/ u8 domeLvlMode;
    /*0xD0B*/ u8 domeBattleMode;
    /*0xD0C*/ u16 domeWinStreaks[2][FRONTIER_LVL_MODE_COUNT];
    /*0xD14*/ u16 domeRecordWinStreaks[2][FRONTIER_LVL_MODE_COUNT];
    /*0xD1C*/ u16 domeTotalChampionships[2][FRONTIER_LVL_MODE_COUNT];
    /*0xD24*/ struct BattleDomeTrainer domeTrainers[DOME_TOURNAMENT_TRAINERS_COUNT];
    /*0xD64*/ u16 domeMonIds[DOME_TOURNAMENT_TRAINERS_COUNT][FRONTIER_PARTY_SIZE];
    /*0xDC4*/ u16 unused_DC4;
    /*0xDC6*/ u16 palacePrize;
    /*0xDC8*/ u16 palaceWinStreaks[2][FRONTIER_LVL_MODE_COUNT];
    /*0xDD0*/ u16 palaceRecordWinStreaks[2][FRONTIER_LVL_MODE_COUNT];
    /*0xDD8*/ u16 arenaPrize;
    /*0xDDA*/ u16 arenaWinStreaks[FRONTIER_LVL_MODE_COUNT];
    /*0xDDE*/ u16 arenaRecordStreaks[FRONTIER_LVL_MODE_COUNT];
    /*0xDE2*/ u16 factoryWinStreaks[2][FRONTIER_LVL_MODE_COUNT];
    /*0xDEA*/ u16 factoryRecordWinStreaks[2][FRONTIER_LVL_MODE_COUNT];
    /*0xDF6*/ u16 factoryRentsCount[2][FRONTIER_LVL_MODE_COUNT];
    /*0xDFA*/ u16 factoryRecordRentsCount[2][FRONTIER_LVL_MODE_COUNT];
    /*0xE02*/ u16 pikePrize;
    /*0xE04*/ u16 pikeWinStreaks[FRONTIER_LVL_MODE_COUNT];
    /*0xE08*/ u16 pikeRecordStreaks[FRONTIER_LVL_MODE_COUNT];
    /*0xE0C*/ u16 pikeTotalStreaks[FRONTIER_LVL_MODE_COUNT];
    /*0xE10*/ u8 pikeHintedRoomIndex:3;
              u8 pikeHintedRoomType:4;
              u8 pikeHealingRoomsDisabled:1;
    /*0xE11*/ //u8 padding2;
    /*0xE12*/ u16 pikeHeldItemsBackup[FRONTIER_PARTY_SIZE];
    /*0xE18*/ u16 pyramidPrize;
    /*0xE1A*/ u16 pyramidWinStreaks[FRONTIER_LVL_MODE_COUNT];
    /*0xE1E*/ u16 pyramidRecordStreaks[FRONTIER_LVL_MODE_COUNT];
    /*0xE22*/ u16 pyramidRandoms[4];
    /*0xE2A*/ u8 pyramidTrainerFlags;
    /*0xE2B*/ //u8 padding3;
    /*0xE2C*/ struct PyramidBag pyramidBag;
    /*0xE68*/ u8 pyramidLightRadius;
    /*0xE69*/ //u8 padding4;
    /*0xE6A*/ u16 verdanturfTentPrize;
    /*0xE6C*/ u16 fallarborTentPrize;
    /*0xE6E*/ u16 slateportTentPrize;
    /*0xE70*/ struct RentalMon rentalMons[FRONTIER_PARTY_SIZE * 2];
    /*0xEB8*/ u16 battlePoints;
    /*0xEBA*/ u16 cardBattlePoints;
    /*0xEBC*/ u32 battlesCount;
    /*0xEC0*/ u16 domeWinningMoves[DOME_TOURNAMENT_TRAINERS_COUNT];
    /*0xEE0*/ u8 trainerFlags;
    /*0xEE1*/ u8 opponentNames[FRONTIER_LVL_MODE_COUNT][PLAYER_NAME_LENGTH + 1];
    /*0xEF1*/ u8 opponentTrainerIds[FRONTIER_LVL_MODE_COUNT][TRAINER_ID_LENGTH];
    /*0xEF9*/ u8 unk_EF9:7;
    /*0xEF9*/ u8 savedGame:1;
    /*0xEFA*/ u8 unused_EFA;
    /*0xEFB*/ u8 unused_EFB;
    /*0xEFC*/ struct DomeMonData domePlayerPartyData[FRONTIER_PARTY_SIZE];
};

struct SaveBlock2
{
    /*0x00*/ u8 playerName[PLAYER_NAME_LENGTH + 1];
    /*0x08*/ u8 playerGender;
    /*0x09*/ u8 specialSaveWarpFlags;
    /*0x0A*/ u8 playerTrainerId[TRAINER_ID_LENGTH];
    /*0x0E*/ u16 playTimeHours;
    /*0x10*/ u8 playTimeMinutes;
    /*0x11*/ u8 playTimeSeconds;
    /*0x12*/ u8 playTimeVBlanks;
    /*0x13*/ u8 optionsButtonMode;
    /*0x14*/ u16 optionsTextSpeed:3;
             u16 optionsWindowFrameType:5;
             u16 optionsSound:1;
             u16 optionsBattleStyle:1;
             u16 optionsBattleSceneOff:1;
             u16 regionMapZoom:1;
             //u16 padding1:4;
             //u16 padding2;
    /*0x18*/ struct Pokedex pokedex;
    /*0x90*/ u8 filler_90[0x8];
    /*0x98*/ struct Time localTimeOffset;
    /*0xA0*/ struct Time lastBerryTreeUpdate;
    /*0xA8*/ u32 gcnLinkFlags;
    /*0xAC*/ u32 encryptionKey;
    /*0xB0*/ struct PlayersApprentice playerApprentice;
    /*0xDC*/ struct Apprentice apprentices[APPRENTICE_COUNT];
    /*0x1EC*/ struct BerryCrush berryCrush;
    /*0x1FC*/ struct PokemonJumpRecords pokeJump;
    /*0x20C*/ struct BerryPickingResults berryPick;
    /*0x21C*/ struct RankingHall1P hallRecords1P[HALL_FACILITIES_COUNT][FRONTIER_LVL_MODE_COUNT][HALL_RECORDS_COUNT];
    /*0x57C*/ struct RankingHall2P hallRecords2P[FRONTIER_LVL_MODE_COUNT][HALL_RECORDS_COUNT];
    /*0x624*/ u16 contestLinkResults[CONTEST_CATEGORIES_COUNT][CONTESTANT_COUNT];
    /*0x64C*/ struct BattleFrontier frontier;
__SAVEBLOCK2_TAIL__
"""


def build_headers_tree(root, with_c2=False):
    defines = "".join("#define %s %d\n" % (k, v)
                      for k, v in sorted(DEFINES.items()))
    write_file(os.path.join(root, "include/constants/battle_frontier.h"),
               defines)
    if with_c2:
        m6 = load_module("apply_fix_padding_checksum_contadores_19")
        tail = m6.OLD_A
    else:
        tail = "}; // sizeof=0xF2C\n"
    body = GLOBAL_H_BODY.replace("__SAVEBLOCK2_TAIL__", tail)
    write_file(os.path.join(root, "include/global.h"), body)


# ---------------------------------------------------------------------------
# Executor da bateria
# ---------------------------------------------------------------------------
def battery(name, script, repo, extra_args=None, post_apply=None,
            failhigh=None):
    """check(1) -> dry-run(0, intacto) -> apply(0) -> check(0) ->
    2a apply(0, intacto). `post_apply` recebe (repo) e devolve
    (ok, detalhe). `failhigh` recebe (repo-fresco) e devolve
    (ok, detalhe)."""
    extra_args = extra_args or []
    script_path = os.path.join(CORRECOES, script)
    rc, out = run_script(script_path, ["--repo", repo, "--check"] + extra_args)
    if rc != 1:
        record(name + " check-pendente", False,
               "exit=%d (esperava 1): %s" % (rc, out.strip()[:200]))
        return
    before = snapshot(repo)
    rc, out = run_script(script_path,
                         ["--repo", repo, "--dry-run"] + extra_args)
    if rc != 0 or snapshot(repo) != before:
        record(name + " dry-run", False,
               "exit=%d ou arvore mudou: %s" % (rc, out.strip()[:200]))
        return
    rc, out = run_script(script_path, ["--repo", repo] + extra_args)
    if rc != 0:
        record(name + " apply", False,
               "exit=%d: %s" % (rc, out.strip()[:300]))
        return
    if post_apply is not None:
        ok, detail = post_apply(repo)
        if not ok:
            record(name + " pos-apply", False, detail)
            return
    rc, out = run_script(script_path, ["--repo", repo, "--check"] + extra_args)
    if rc != 0:
        record(name + " check-aplicado", False,
               "exit=%d (esperava 0): %s" % (rc, out.strip()[:200]))
        return
    after = snapshot(repo)
    rc, out = run_script(script_path, ["--repo", repo] + extra_args)
    if rc != 0 or snapshot(repo) != after:
        record(name + " 2a-apply-noop", False,
               "exit=%d ou arvore mudou: %s" % (rc, out.strip()[:200]))
        return
    record(name + " bateria", True)
    if failhigh is not None:
        ok, detail = failhigh()
        record(name + " fail-high", ok, detail)


def fresh_chain_tree():
    root = tempfile.mkdtemp(prefix="v19-chain-")
    build_chain_tree(root)
    return root


def fresh_project_tree():
    root = tempfile.mkdtemp(prefix="v19-proj-")
    build_project_tree(root)
    return root


def fresh_headers_tree(with_c2=False):
    root = tempfile.mkdtemp(prefix="v19-hdr-")
    build_headers_tree(root, with_c2=with_c2)
    return root


def corrupt(root, rel, old, new, expect_count=1):
    """Corrompe um arquivo da fixture; devolve False se a ancora
    nao estava la `expect_count` vezes."""
    p = os.path.join(root, rel)
    text = read_text(p)
    if text.count(old) != expect_count:
        return False
    write_file(p, text.replace(old, new, 1))
    return True


def expect_fail(script, root, extra_args=None):
    """Corre o script; espera exit != 0 E arvore intacta."""
    extra_args = extra_args or []
    before = snapshot(root)
    rc, out = run_script(os.path.join(CORRECOES, script),
                         ["--repo", root] + extra_args)
    intact = snapshot(root) == before
    if rc == 0:
        return False, "exit 0 (esperava falha): %s" % out.strip()[:200]
    if not intact:
        return False, "arvore mudou apesar do FAIL"
    return True, "exit=%d, arvore intacta" % rc

# ---------------------------------------------------------------------------
# Testes por dossie
# ---------------------------------------------------------------------------
TMP_ROOTS = []


def keep_root(root):
    TMP_ROOTS.append(root)
    return root


def battery_fn(name, fn, repo, post_apply=None):
    """Como battery(), mas `fn(args)` corre o script em processo."""
    def call(args):
        try:
            rc = fn(args)
            return rc if isinstance(rc, int) else 0
        except SystemExit as e:
            return e.code if isinstance(e.code, int) else 1
    rc = call(["--repo", repo, "--check"])
    if rc != 1:
        record(name + " check-pendente", False, "exit=%d (esperava 1)" % rc)
        return
    before = snapshot(repo)
    rc = call(["--repo", repo, "--dry-run"])
    if rc != 0 or snapshot(repo) != before:
        record(name + " dry-run", False,
               "exit=%d ou arvore mudou" % rc)
        return
    rc = call(["--repo", repo])
    if rc != 0:
        record(name + " apply", False, "exit=%d" % rc)
        return
    if post_apply is not None:
        ok, detail = post_apply(repo)
        if not ok:
            record(name + " pos-apply", False, detail)
            return
    rc = call(["--repo", repo, "--check"])
    if rc != 0:
        record(name + " check-aplicado", False,
               "exit=%d (esperava 0)" % rc)
        return
    after = snapshot(repo)
    rc = call(["--repo", repo])
    if rc != 0 or snapshot(repo) != after:
        record(name + " 2a-apply-noop", False,
               "exit=%d ou arvore mudou" % rc)
        return
    record(name + " bateria", True)


def test_001():
    root = keep_root(fresh_chain_tree())
    m = load_module("apply_fix_tabela_tipos_fada_19")

    def post(repo):
        text = read_text(os.path.join(repo, "src/battle_main.c"))
        if "gTypeEffectiveness[372]" not in text:
            return False, "sem [372] apos apply"
        if len(m.table_rows(text)) != 124:
            return False, "tabela com %d linhas (esperava 124)" % len(m.table_rows(text))
        if "TYPE_FAIRY, TYPE_POISON, TYPE_MUL_NOT_EFFECTIVE," not in text:
            return False, "sem Poison NVE apos apply"
        return True, ""

    def fh():
        r2 = keep_root(fresh_chain_tree())
        ok = corrupt(r2, "src/battle_main.c", "[378]", "[379]")
        if not ok:
            return False, "ancora [378] nao encontrada na fixture"
        return expect_fail("apply_fix_tabela_tipos_fada_19.py", r2)

    battery("D-19-001", "apply_fix_tabela_tipos_fada_19.py", root,
            post_apply=post, failhigh=fh)


def test_002():
    root = keep_root(fresh_chain_tree())

    def post(repo):
        for rel in ("src/main_menu.c", "src/starter_choose.c", "src/pokedex.c"):
            text = read_text(os.path.join(repo, rel))
            if "0x00600000" not in text or "SHINY_ODDS" in text:
                return False, "%s sem otId novo ou com SHINY_ODDS" % rel
        return True, ""

    def fh():
        r2 = keep_root(fresh_chain_tree())
        ok = corrupt(r2, "src/starter_choose.c", "SHINY_ODDS", "8")
        if not ok:
            return False, "ancora SHINY_ODDS nao encontrada na fixture"
        return expect_fail("apply_fix_shiny_otid_19.py", r2)

    battery("D-19-002", "apply_fix_shiny_otid_19.py", root,
            post_apply=post, failhigh=fh)


def test_003():
    script = "apply_fix_paleta_icone_fada_19.py"
    mod = load_module("apply_fix_paleta_icone_fada_19")
    # O SHA registado no script tem de ser o do recado (D29 / lote 2).
    record("D-19-003 SHA-registado",
           mod.FAIRY_PNG_SHA == "b13739c9b643f0a15caf2e013568fea6c96773d4d2bbbe21cdc7498b7b086934",
           "constante SHA != b13739c9...")

    # Fail-high por subprocesso: PNG ausente e SHA errado.
    r = keep_root(fresh_chain_tree())
    os.remove(os.path.join(r, "graphics/types/fairy.png"))
    record("D-19-003 fail-high PNG-ausente", *expect_fail(script, r))
    r = keep_root(fresh_chain_tree())
    write_bytes(os.path.join(r, "graphics/types/fairy.png"), b"nao-e-um-png")
    record("D-19-003 fail-high SHA-errado", *expect_fail(script, r))

    # Bateria em processo, com o SHA remendado para o PNG sintetico
    # (o PNG real nao existe no projeto -- ver D29).
    for slot14 in (True, False):
        r = keep_root(fresh_chain_tree())
        build_pals(r, slot14_matches=slot14)
        png = os.path.join(r, "graphics/types/fairy.png")
        with open(png, "rb") as f:
            mod.FAIRY_PNG_SHA = hashlib.sha256(f.read()).hexdigest()

        def run(args, _mod=mod):
            old_argv = sys.argv
            sys.argv = [script] + args
            try:
                return _mod.main()
            finally:
                sys.argv = old_argv

        def post(repo, _slot14=slot14):
            s = read_text(os.path.join(repo, "src/pokemon_summary_screen.c"))
            d1 = read_text(os.path.join(repo, "src/pokedex.c"))
            d2 = read_text(os.path.join(repo, "src/pokedex_plus_hgss.c"))
            if _slot14:
                if "[TYPE_FAIRY] = 14," not in s:
                    return False, "summary sem pal 14"
                if "TYPE_ICON_PAL_NUM_1" not in d1 or "TYPE_ICON_PAL_NUM_1" not in d2:
                    return False, "dex sem PAL_NUM_1"
                if "a rosa" not in d1:
                    return False, "comentario sem 'a rosa'"
            else:
                if "[TYPE_FAIRY] = 15," not in s:
                    return False, "summary sem pal 15"
                if "TYPE_ICON_PAL_NUM_2" not in d1 or "TYPE_ICON_PAL_NUM_2" not in d2:
                    return False, "dex sem PAL_NUM_2"
                if "sem rosa" not in d1:
                    return False, "comentario sem 'sem rosa'"
            return True, ""

        battery_fn("D-19-003 slot-%s" % (14 if slot14 else 15), run, r,
                   post_apply=post)


def test_004():
    root = keep_root(fresh_project_tree())

    def post(repo):
        p = os.path.join(repo, "scripts/apply_conquistas_nucleo_19.py")
        text = read_text(p)
        if text.count("Venca Juan, lider") != 2 or "Venca Wallace" in text:
            return False, "Juan!=2 ou Wallace restou"
        rc, out = py_compile(p)
        if rc != 0:
            return False, "py_compile falhou: " + out[:200]
        return True, ""

    def fh():
        r2 = keep_root(fresh_project_tree())
        p = os.path.join(r2, "scripts/apply_conquistas_nucleo_19.py")
        text = read_text(p)
        write_file(p, text.replace("Venca Wallace, lider",
                                   "Venca Juan, lider", 1))
        return expect_fail("apply_fix_insignia_juan_19.py", r2)

    battery("D-19-004", "apply_fix_insignia_juan_19.py", root,
            post_apply=post, failhigh=fh)


def test_005():
    script = "check_sizeof_saveblock2_19.py"
    # Sem C2.
    root = keep_root(fresh_headers_tree(with_c2=False))
    rc, out = run_script(os.path.join(CORRECOES, script), ["--repo", root])
    expects = [
        "sizeof(struct DomeMonData) = 0x10 (16)",
        "sizeof(struct BattleFrontier) = 0x7B8 (1976)",
        "sizeof(struct SaveBlock2) calculado = 0xE04 (3588 bytes)",
        "sizeof anotado no comentario = 0xF2C -- DIVERGE (anotacao defasada)",
        "Hipotese 0xF2C (base da C2): fim de BattleFrontier em 0xF2C -- rejeitada",
        "Hipotese 0xF1C: fim de BattleFrontier em 0xF1C -- rejeitada",
        "Campos C2 AUSENTES (arvore antes da C2)",
        "0xE04 / 0xE06 / 0xE08, sizeof final 0xE0C",
        "Checksum: sizeof % 4 = 0; palavras u32 cobertas = 897",
        "VEREDITO: nenhuma das duas hipoteses vale",
        "EmeraldBattleTowerRecord.language: anotado 0xE4, calculado 0xB8",
        "EmeraldBattleTowerRecord.checksum: anotado 0xE8, calculado 0xBC",
        "BattleFrontier.towerInterview: anotado 0xBEB, calculado 0x480",
        "BattleFrontier.towerRecords: anotado 0x738, calculado 0xC0",
    ]
    missing = [e for e in expects if e not in out]
    record("D-19-005 sem-C2", rc == 0 and not missing,
           "exit=%d; faltam: %s" % (rc, missing[:3]) if missing or rc != 0 else "")
    record("D-19-005 sem-C2 sem-falso-positivo",
           "PlayersApprentice.id: anotado" not in out
           and "BattleFrontier.towerPlayer: anotado" not in out,
           "convencao SaveBlock2-relativa a gerar falsos positivos")
    # Com C2 (variante A).
    root = keep_root(fresh_headers_tree(with_c2=True))
    rc, out = run_script(os.path.join(CORRECOES, script), ["--repo", root])
    expects = [
        "Campos C2 presentes:",
        "achvTrainerBattlesWon @ 0xE04 (anotado 0xF2C) -- DIVERGE",
        "achvMegaEvolutionsUsed @ 0xE06 (anotado 0xF2E) -- DIVERGE",
        "achvShiniesCaught @ 0xE08 (anotado 0xF30) -- DIVERGE",
        "sizeof final com C2 = 0xE0C (anotado 0xF32)",
        "SaveBlock2.achvTrainerBattlesWon: anotado 0xF2C, calculado 0xE04",
    ]
    missing = [e for e in expects if e not in out]
    record("D-19-005 com-C2", rc == 0 and not missing,
           "exit=%d; faltam: %s" % (rc, missing[:3]) if missing or rc != 0 else "")
    # Fail-high: macro em falta.
    root = keep_root(fresh_headers_tree(with_c2=False))
    p = os.path.join(root, "include/constants/battle_frontier.h")
    text = read_text(p)
    write_file(p, text.replace("#define FRONTIER_PARTY_SIZE 3\n", ""))
    before = snapshot(root)
    rc, out = run_script(os.path.join(CORRECOES, script), ["--repo", root])
    record("D-19-005 fail-high macro-em-falta",
           rc != 0 and snapshot(root) == before,
           "exit=%d (esperava != 0)" % rc)


def test_006(variant):
    root = keep_root(fresh_chain_tree())
    m = load_module("apply_fix_padding_checksum_contadores_19")
    if variant == "B":
        p = os.path.join(root, "include/global.h")
        text = read_text(p)
        write_file(p, text.replace(m.OLD_A, m.OLD_B))
    want_sizeof = "0xF34" if variant == "A" else "0xF24"

    def post(repo):
        text = read_text(os.path.join(repo, "include/global.h"))
        if "u16 achvReserved;" not in text:
            return False, "sem achvReserved apos apply"
        if ("sizeof=%s" % want_sizeof) not in text:
            return False, "sem sizeof %s apos apply" % want_sizeof
        return True, ""

    def fh():
        r2 = keep_root(fresh_chain_tree())
        p = os.path.join(r2, "include/global.h")
        text = read_text(p)
        write_file(p, text.replace("sizeof=0xF32", "sizeof=0xF99"))
        return expect_fail("apply_fix_padding_checksum_contadores_19.py", r2)

    battery("D-19-006 variante-%s" % variant,
            "apply_fix_padding_checksum_contadores_19.py", root,
            post_apply=post, failhigh=fh)


def test_007():
    root = keep_root(fresh_chain_tree())

    def post(repo):
        text = read_text(os.path.join(repo, "src/new_game.c"))
        for f in ("achvTrainerBattlesWon = 0;", "achvMegaEvolutionsUsed = 0;",
                  "achvShiniesCaught = 0;"):
            if text.count(f) != 1:
                return False, "zeragem %r != 1" % f
        return True, ""

    def fh():
        r2 = keep_root(fresh_chain_tree())
        ok = corrupt(r2, "src/new_game.c",
                     "void NewGameInitData(void)",
                     "void NewGameInitData2(void)")
        if not ok:
            return False, "ancora NewGameInitData nao encontrada"
        return expect_fail("apply_fix_zerar_contadores_novo_jogo_19.py", r2)

    battery("D-19-007", "apply_fix_zerar_contadores_novo_jogo_19.py", root,
            post_apply=post, failhigh=fh)


def test_009():
    root = keep_root(fresh_chain_tree())

    def post(repo):
        text = read_text(os.path.join(repo, "src/battle_util.c"))
        if text.count("MOVE_DISARMING_VOICE, SOUND_MOVES_END") != 1:
            return False, "Disarming Voice fora do sitio"
        return True, ""

    def fh():
        r2 = keep_root(fresh_chain_tree())
        ok = corrupt(r2, "src/battle_util.c",
                     "MOVE_HYPER_VOICE, SOUND_MOVES_END",
                     "MOVE_HYPER_VOICE, MOVE_DISARMING_VOICE, SOUND_MOVES_END")
        if not ok:
            return False, "ancora SOUND_MOVES_END nao encontrada"
        return expect_fail("apply_fix_disarming_voice_som_19.py", r2)

    battery("D-19-009", "apply_fix_disarming_voice_som_19.py", root,
            post_apply=post, failhigh=fh)


def test_010():
    root = keep_root(fresh_project_tree())

    def post(repo):
        p = os.path.join(repo, "scripts/apply_fada_f4_golpes_novos_19.py")
        text = read_text(p)
        m = load_module("apply_fix_flags_golpes_fada_19")
        for name, _old, new in m.EDITS:
            if text.count(new) != 1:
                return False, "bloco %s nao aplicado" % name
        if "FLAG_KINGS_ROCK_AFFECTED" not in text:
            return False, "sem FLAG_KINGS_ROCK_AFFECTED"
        rc, out = py_compile(p)
        if rc != 0:
            return False, "py_compile falhou: " + out[:200]
        return True, ""

    def fh():
        r2 = keep_root(fresh_project_tree())
        p = os.path.join(r2, "scripts/apply_fada_f4_golpes_novos_19.py")
        text = read_text(p)
        write_file(p, text.replace(
            '"FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED",\n'
            '     "Move_MIST_BALL"',
            '"FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED",\n'
            '     "Move_MIST_BALL"', 1))
        return expect_fail("apply_fix_flags_golpes_fada_19.py", r2)

    battery("D-19-010+022", "apply_fix_flags_golpes_fada_19.py", root,
            post_apply=post, failhigh=fh)


def test_012():
    root = keep_root(fresh_chain_tree())

    def post(repo):
        text = read_text(os.path.join(repo, "src/overworld.c"))
        if text.count("Achievements_OnReturnToField();") != 1:
            return False, "hook fora do sitio"
        return True, ""

    def fh():
        r2 = keep_root(fresh_chain_tree())
        ok = corrupt(r2, "src/overworld.c",
                     '#include "achievements.h"\n', "")
        if not ok:
            return False, "include nao encontrado"
        return expect_fail("apply_fix_whiteout_pescador_19.py", r2)

    battery("D-19-012", "apply_fix_whiteout_pescador_19.py", root,
            post_apply=post, failhigh=fh)


def test_013():
    root = keep_root(fresh_project_tree())

    def post(repo):
        p = os.path.join(repo, "scripts/apply_conquistas_nucleo_19.py")
        text = read_text(p)
        if "if (!gMain.inBattle)" not in text:
            return False, "sem guarda gMain.inBattle"
        rc, out = py_compile(p)
        if rc != 0:
            return False, "py_compile falhou: " + out[:200]
        return True, ""

    def fh():
        r2 = keep_root(fresh_project_tree())
        m = load_module("apply_fix_toast_vram_batalha_19")
        p = os.path.join(r2, "scripts/apply_conquistas_nucleo_19.py")
        text = read_text(p)
        write_file(p, text.replace(m.OLD_CODE, m.NEW_CODE, 1))
        return expect_fail("apply_fix_toast_vram_batalha_19.py", r2)

    battery("D-19-013", "apply_fix_toast_vram_batalha_19.py", root,
            post_apply=post, failhigh=fh)


def build_q10_tree(root, with_threshold):
    write_file(os.path.join(root, "src/battle_anim_throw.c"),
               "void TryShinyAnimation(void)\n"
               "{\n"
               "    u32 otId, personality;\n"
               "    u32 shinyValue;\n"
               "    u8 taskCirc, taskDgnl;\n"
               "    if (isShiny)\n"
               "    {\n"
               "        shinyValue = GET_SHINY_VALUE(otId, personality);\n"
               "        if (shinyValue < SHINY_ODDS)\n"
               "            Achievements_OnShinyEncounter();\n"
               "    }\n"
               "}\n")
    write_file(os.path.join(root, "src/wild_encounter_ow.c"),
               "static bool8 ComputePlayerShinyOdds(u32 otId, u32 personality)\n"
               "{\n"
               "    return GET_SHINY_VALUE(otId, personality) < SHINY_ODDS;\n"
               "}\n")
    fn = ("u32 GetShinyOddsThreshold(void)\n"
          "{\n"
          "    return 16;\n"
          "}\n" if with_threshold else "")
    write_file(os.path.join(root, "src/pokemon.c"),
               fn + "bool8 IsMonShiny(struct Pokemon *mon)\n"
               "{\n"
               "    return FALSE;\n"
               "}\n")


def test_015():
    root = keep_root(fresh_project_tree())

    def post(repo):
        p = os.path.join(repo, "scripts/apply_q10_shiny_threshold_19.py")
        text = read_text(p)
        if "GetShinyOddsThreshold" not in text or "pre-condicao D-19-015" not in text:
            return False, "pre-condicao nao inserida"
        rc, out = py_compile(p)
        if rc != 0:
            return False, "py_compile falhou: " + out[:200]
        return True, ""

    def fh():
        r2 = keep_root(fresh_project_tree())
        p = os.path.join(r2, "scripts/apply_q10_shiny_threshold_19.py")
        text = read_text(p)
        write_file(p, text.replace(
            "    aplicado, pendente, detail = state(repo)\n",
            "    aplicado, pendente, detail = state2(repo)\n", 1))
        return expect_fail("apply_fix_precondicao_q10_19.py", r2)

    battery("D-19-015", "apply_fix_precondicao_q10_19.py", root,
            post_apply=post, failhigh=fh)

    # End-to-end: a Q10 remendada corre a pre-condicao.
    patched = os.path.join(root, "scripts/apply_q10_shiny_threshold_19.py")
    for with_threshold, want in ((True, "CHECK: pendente"),
                                 (False, "pre-condicao D-19-015")):
        tree = keep_root(tempfile.mkdtemp(prefix="v19-q10-"))
        build_q10_tree(tree, with_threshold)
        rc, out = run_script(patched, ["--repo", tree, "--check"])
        ok = rc == 1 and want in out and (
            "pre-condicao" not in out if with_threshold else True)
        record("D-19-015 e2e Q10 %s" % ("com-limiar" if with_threshold else "sem-limiar"),
               ok, "exit=%d: %s" % (rc, out.strip()[:160]) if not ok else "")


def test_016():
    root = keep_root(fresh_project_tree())

    def post(repo):
        p = os.path.join(repo, "scripts/apply_conquistas_contadores_19.py")
        text = read_text(p)
        if "if (!FlagGet(FLAG_ACHV_RETRO_DONE))" not in text:
            return False, "guarda nova ausente"
        if "if (gSaveBlock2Ptr->achvTrainerBattlesWon == 0)" in text:
            return False, "guarda antiga restou"
        rc, out = py_compile(p)
        if rc != 0:
            return False, "py_compile falhou: " + out[:200]
        return True, ""

    def fh():
        r2 = keep_root(fresh_project_tree())
        m = load_module("apply_fix_guarda_retroativo_19")
        p = os.path.join(r2, "scripts/apply_conquistas_contadores_19.py")
        text = read_text(p)
        write_file(p, text.replace(m.OLD_BLOCK, m.NEW_BLOCK, 1))
        return expect_fail("apply_fix_guarda_retroativo_19.py", r2)

    battery("D-19-016", "apply_fix_guarda_retroativo_19.py", root,
            post_apply=post, failhigh=fh)


def test_018():
    root = keep_root(fresh_chain_tree())

    def post(repo):
        text = read_text(os.path.join(repo, "src/battle_message.c"))
        if "um golpe FADA" not in text or "um golpe Fada" in text:
            return False, "texto nao trocado"
        return True, ""

    def fh():
        r2 = keep_root(fresh_chain_tree())
        ok = corrupt(r2, "src/battle_message.c", "um golpe Fada", "um golpe FADA")
        if not ok:
            return False, "ancora nao encontrada"
        return expect_fail("apply_fix_texto_golpe_fada_19.py", r2)

    battery("D-19-018", "apply_fix_texto_golpe_fada_19.py", root,
            post_apply=post, failhigh=fh)


def test_019():
    root = keep_root(fresh_chain_tree())
    m = load_module("apply_fix_ordem_busca_dex_fada_19")

    def post(repo):
        text = read_text(os.path.join(repo, "src/pokedex_plus_hgss.c"))
        try:
            opts, ids = m.check_parallel(text)
        except SystemExit:
            return False, "check_parallel falhou no aplicado"
        if opts != ids:
            return False, "tabelas nao paralelas apos apply"
        if opts.index("TYPE_FAIRY") != opts.index("TYPE_STEEL") + 1:
            return False, "FADA nao esta a seguir a STEEL"
        return True, ""

    def fh():
        r2 = keep_root(fresh_chain_tree())
        p = os.path.join(r2, "src/pokedex_plus_hgss.c")
        text = read_text(p)
        write_file(p, text.replace("    TYPE_FIRE,\n    TYPE_WATER,\n",
                                   "    TYPE_WATER,\n    TYPE_FIRE,\n", 1))
        return expect_fail("apply_fix_ordem_busca_dex_fada_19.py", r2)

    battery("D-19-019", "apply_fix_ordem_busca_dex_fada_19.py", root,
            post_apply=post, failhigh=fh)


def test_021():
    root = keep_root(fresh_project_tree())

    def post(repo):
        p = os.path.join(repo, "scripts/apply_q10_shiny_threshold_19.py")
        text = read_text(p)
        for frag in ("src/main_menu.c:1759", "include/global.h:587",
                     "src/pokemon.c:6803", "src/starter_choose.c:1026"):
            if frag not in text:
                return False, "citacao %s ausente" % frag
        for frag in ("main_menu.c:1987", "global.h:588", "pokemon.h:6920",
                     "shiny forcado, valor 0"):
            if frag in text:
                return False, "citacao errada restou: %s" % frag
        rc, out = py_compile(p)
        if rc != 0:
            return False, "py_compile falhou: " + out[:200]
        return True, ""

    def fh():
        r2 = keep_root(fresh_project_tree())
        p = os.path.join(r2, "scripts/apply_q10_shiny_threshold_19.py")
        text = read_text(p)
        write_file(p, text.replace("``src/main_menu.c:1987``",
                                   "``src/main_menu.c:1759``", 1))
        return expect_fail("apply_fix_docstring_q10_19.py", r2)

    battery("D-19-021", "apply_fix_docstring_q10_19.py", root,
            post_apply=post, failhigh=fh)


def test_025():
    root = keep_root(fresh_project_tree())

    def post(repo):
        p = os.path.join(repo, "scripts/apply_conquistas_tela_19.py")
        text = read_text(p)
        m = load_module("apply_fix_ewram_tela_conquistas_19")
        for _old, new in m.EDITS:
            if m.line_count(text, new) != 1:
                return False, "static %r nao aplicado" % new[:40]
        rc, out = py_compile(p)
        if rc != 0:
            return False, "py_compile falhou: " + out[:200]
        return True, ""

    def fh():
        r2 = keep_root(fresh_project_tree())
        p = os.path.join(r2, "scripts/apply_conquistas_tela_19.py")
        text = read_text(p)
        write_file(p, text.replace("static u8 sAchievementsTitleBuffer[24];",
                                   "EWRAM_DATA static u8 sAchievementsTitleBuffer[24];", 1))
        return expect_fail("apply_fix_ewram_tela_conquistas_19.py", r2)

    battery("D-19-025", "apply_fix_ewram_tela_conquistas_19.py", root,
            post_apply=post, failhigh=fh)


def test_026():
    root = keep_root(fresh_project_tree())

    def post(repo):
        p = os.path.join(repo, "scripts/apply_conquistas_contadores_19.py")
        text = read_text(p)
        if text.count("src/save.c:146") != 3 or "src/save.c:78" in text:
            return False, "save.c:146 != 3 ou :78 restou"
        rc, out = py_compile(p)
        if rc != 0:
            return False, "py_compile falhou: " + out[:200]
        return True, ""

    def fh():
        r2 = keep_root(fresh_project_tree())
        p = os.path.join(r2, "scripts/apply_conquistas_contadores_19.py")
        text = read_text(p)
        write_file(p, text.replace("src/save.c:78", "src/save.c:146", 1))
        return expect_fail("apply_fix_ref_save_c_19.py", r2)

    battery("D-19-026", "apply_fix_ref_save_c_19.py", root,
            post_apply=post, failhigh=fh)


def test_023():
    path = os.path.join(CORRECOES, "D-19-023-DIFF.md")
    ok = os.path.exists(path)
    text = read_text(path) if ok else ""
    frags = ["gBattlerTarget", "Cmd_trysetcaughtmondexflags",
             "Porque NÃO há script", "gEnemyParty[0]"]
    missing = [f for f in frags if f not in text]
    record("D-19-023 diff-descrito", ok and not missing,
           "faltam: %s" % missing if missing else "")
    record("D-19-023 sem-script",
           not os.path.exists(os.path.join(CORRECOES, "apply_fix_oncatch_19.py"))
           and not any("023" in f and f.endswith(".py")
                       for f in os.listdir(CORRECOES)
                       if f.startswith("apply_fix")),
           "nao devia haver script de aplicacao para o D-19-023")


def test_py_compile_all():
    scripts = sorted(f for f in os.listdir(CORRECOES) if f.endswith(".py"))
    bad = []
    for name in scripts:
        rc, out = py_compile(os.path.join(CORRECOES, name))
        if rc != 0:
            bad.append((name, out[:200]))
    record("py_compile todos os scripts (%d)" % len(scripts), not bad,
           "; ".join("%s: %s" % b for b in bad) if bad else "")


def test_corrigido():
    """As 3 copias integrais corrigidas (RELATORIO.md): F1 (D-19-001),
    F4 (D-19-010+022) e nucleo (D-19-004). Verificam-se contra os
    arquivos base em work/base/."""
    cases = [
        ("apply_fada_f1_nucleo_19_CORRIGIDO.py",
         "apply_fada_f1_nucleo_19.py",
         ["gTypeEffectiveness[372]", "12 linhas novas (6 atacando + 6 defendendo)",
          "TYPE_FAIRY, TYPE_POISON, TYPE_MUL_NOT_EFFECTIVE,"],
         ["TYPE_FAIRY, TYPE_WATER, TYPE_MUL_NOT_EFFECTIVE,",
          "TYPE_FAIRY, TYPE_GRASS, TYPE_MUL_NOT_EFFECTIVE,",
          "TYPE_FIRE, TYPE_FAIRY, TYPE_MUL_NOT_EFFECTIVE,",
          "gTypeEffectiveness[378]"]),
        ("apply_fada_f4_golpes_novos_19_CORRIGIDO.py",
         "apply_fada_f4_golpes_novos_19.py",
         ["FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED",
          "FLAG_MAKES_CONTACT | FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED"],
         []),
        ("apply_conquistas_nucleo_19_CORRIGIDO.py",
         "apply_conquistas_nucleo_19.py",
         ["Venca Juan, lider"],
         ["Venca Wallace, lider"]),
    ]
    for fixed, orig, must_have, must_not_have in cases:
        fixed_text = read_text(os.path.join(CORRECOES, fixed))
        orig_text = read_text(os.path.join(BASE, orig))
        missing = [s for s in must_have if s not in fixed_text]
        extra = [s for s in must_not_have if s in fixed_text]
        same = fixed_text == orig_text
        record("CORRIGIDO %s" % fixed.replace("_CORRIGIDO.py", ""),
               not missing and not extra and not same,
               "faltam: %s; sobram: %s; identico ao original: %s"
               % (missing, extra, same)
               if missing or extra or same else "")


TESTS = {
    "D-19-001": test_001,
    "D-19-002": test_002,
    "D-19-003": test_003,
    "D-19-004": test_004,
    "D-19-005": test_005,
    "D-19-006": lambda: (test_006("A"), test_006("B")),
    "D-19-007": test_007,
    "D-19-009": test_009,
    "D-19-010": test_010,
    "D-19-012": test_012,
    "D-19-013": test_013,
    "D-19-015": test_015,
    "D-19-016": test_016,
    "D-19-018": test_018,
    "D-19-019": test_019,
    "D-19-021": test_021,
    "D-19-023": test_023,
    "D-19-025": test_025,
    "D-19-026": test_026,
    "CORRIGIDO": test_corrigido,
}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()

    test_py_compile_all()
    selected = args.only or sorted(TESTS)
    for key in sorted(TESTS):
        if key in selected:
            TESTS[key]()
    failed = [r for r in RESULTS if not r[1]]
    print()
    print("TOTAL: %d casos, %d PASS, %d FAIL"
          % (len(RESULTS), len(RESULTS) - len(failed), len(failed)))
    for name, _ok, detail in failed:
        print("  FAIL: %s %s" % (name, detail))
    if not args.keep:
        for root in TMP_ROOTS:
            shutil.rmtree(root, ignore_errors=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
