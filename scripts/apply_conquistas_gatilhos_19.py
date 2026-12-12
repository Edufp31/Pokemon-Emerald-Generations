#!/usr/bin/env python3
r"""Conquistas C1 (1.9) -- gatilhos: instala os hooks que disparam as
conquistas nos pontos ja medidos da cadeia 1.7.2.

Pre-requisito: o script 1 (nucleo) aplicado -- include/achievements.h
com o marcador EDU_CONQUISTAS_C1_NUCLEO_19.

Hooks instalados (1 chamada por ponto, salvo indicacao):

  src/evolution_scene.c      2x apos IncrementGameStat(GAME_STAT_EVOLVED_POKEMON)
                             -> Achievements_OnFirstEvolution()  (A-02: ancora
                             no IncrementGameStat, nao no fim da cena)
  src/battle_setup.c         apos ScriptGiveMon(...) em CB2_GiveStarter
                             -> Achievements_OnStarterChosen()
  src/battle_util.c          apos gBattleStruct->megaUsed[side] = TRUE
                             -> Achievements_OnFirstMega() (so lado jogador)
  src/battle_anim_throw.c    dentro de if (isShiny) em TryShinyAnimation
                             -> Achievements_OnShinyEncounter() (so lado
                             oponente -- o inicial e sempre shiny neste hack,
                             entao contar o inicial esvaziaria a conquista)
  src/battle_script_commands.c apos o if/else de Cmd_trysetcaughtmondexflags
                             -> Achievements_OnCatch(species, personality)
                             (cobre toda captura; Kyogre/Groudon/Rayquaza e
                             a pescaria sao decididos dentro de OnCatch)
  src/field_player_avatar.c  antes de BattleSetup_StartWildBattle() na tarefa
                             de pesca -> Achievements_OnFishingBattleStart()
  src/field_control_avatar.c apos IncrementGameStat(GAME_STAT_HATCHED_EGGS)
                             -> Achievements_OnEggHatched()
  src/pokemon.c              em CalculateMonStats, apos SetMonData(LEVEL):
                             se level >= MAX_LEVEL (100) E o mon esta em
                             gPlayerParty[0..PARTY_SIZE) -> OnLevel100().
                             A guarda exclui inimigos (que tambem passam por
                             CalculateMonStats) e mons criados fora da party
                             (ex.: Adm vai para as caixas via CreateBoxMonAt,
                             que nao chama CalculateMonStats).
  src/contest.c              em SaveContestWinner, apos o retorno do museu:
                             rank == CONTEST_RANK_MASTER e o vencedor e o
                             jogador -> Achievements_OnContestMasterWin()
  src/overworld.c            CB2_Overworld: Achievements_Tick() (checagens
                             passivas a cada 30 frames + dreno do toast);
                             CB2_ReturnToField: Achievements_OnReturnToField()
                             (limpa a flag transiente de pesca);
                             CB2_ContinueSavedGame: apos UnlockPlayerFieldControls
                             -> Achievements_RetroactiveScan() (A-03: fora do
                             bloco guardado de load_save.c; roda 1x por save,
                             guardada por FLAG_ACHV_RETRO_DONE)

Cada arquivo tocado ganha #include "achievements.h" logo apos
#include "global.h".

Uso:
  python3 apply_conquistas_gatilhos_19.py [--repo DIR] [--check] [--dry-run]

Disciplina (padrao 1.7.2): fail-high (ancora fora do esperado aborta sem
escrever), idempotente (2a aplicacao = SKIP), marcador
EDU_CONQUISTAS_C1_GATILHOS_19 em src/overworld.c, round-trip antes de
escrever (o texto reconstruido tem que ser igual ao texto escrito).
"""

import argparse
import hashlib
import os
import sys

MARKER = "EDU_CONQUISTAS_C1_GATILHOS_19"
NUCLEO_MARKER = "EDU_CONQUISTAS_C1_NUCLEO_19"
INCLUDE_LINE = '#include "achievements.h"\n'
GLOBAL_INCLUDE = '#include "global.h"\n'

# (arquivo, ancora exata, substituicao exata, n. esperado da ancora)
# A substituicao inclui a ancora (insercao apos/antes dela).
EDITS = [
    ("src/evolution_scene.c",
     "            IncrementGameStat(GAME_STAT_EVOLVED_POKEMON);\n",
     "            IncrementGameStat(GAME_STAT_EVOLVED_POKEMON);\n"
     "            Achievements_OnFirstEvolution();\n",
     2),
    ("src/battle_setup.c",
     "    ScriptGiveMon(starterMon, 5, ITEM_NONE, 0, 0, 0);\n",
     "    ScriptGiveMon(starterMon, 5, ITEM_NONE, 0, 0, 0);\n"
     "    Achievements_OnStarterChosen();\n",
     1),
    ("src/battle_util.c",
     "            gBattleStruct->megaUsed[side] = TRUE;\n",
     "            gBattleStruct->megaUsed[side] = TRUE;\n"
     "            if (side == B_SIDE_PLAYER)\n"
     "                Achievements_OnFirstMega();\n",
     1),
    ("src/battle_anim_throw.c",
     "        if (isShiny)\n"
     "        {\n"
     "            if (GetSpriteTileStartByTag(ANIM_TAG_GOLD_STARS) == 0xFFFF)\n",
     "        if (isShiny)\n"
     "        {\n"
     "            if (GetBattlerSide(battler) == B_SIDE_OPPONENT)\n"
     "                Achievements_OnShinyEncounter();\n"
     "            if (GetSpriteTileStartByTag(ANIM_TAG_GOLD_STARS) == 0xFFFF)\n",
     1),
    ("src/battle_script_commands.c",
     "        gBattlescriptCurrInstr += 5;\n"
     "    }\n"
     "\n"
     "    if (species == SPECIES_UNOWN) // Check unown forms\n",
     "        gBattlescriptCurrInstr += 5;\n"
     "    }\n"
     "\n"
     "    Achievements_OnCatch(species, personality);\n"
     "\n"
     "    if (species == SPECIES_UNOWN) // Check unown forms\n",
     1),
    ("src/field_player_avatar.c",
     "        gPlayerAvatar.preventStep = FALSE;\n"
     "        UnlockPlayerFieldControls();\n"
     "        BattleSetup_StartWildBattle();\n",
     "        gPlayerAvatar.preventStep = FALSE;\n"
     "        UnlockPlayerFieldControls();\n"
     "        Achievements_OnFishingBattleStart();\n"
     "        BattleSetup_StartWildBattle();\n",
     1),
    ("src/field_control_avatar.c",
     "            IncrementGameStat(GAME_STAT_HATCHED_EGGS);\n",
     "            IncrementGameStat(GAME_STAT_HATCHED_EGGS);\n"
     "            Achievements_OnEggHatched();\n",
     1),
    ("src/pokemon.c",
     "    s32 level = GetLevelFromMonExp(mon);\n"
     "    s32 newMaxHP;\n"
     "\n"
     "    SetMonData(mon, MON_DATA_LEVEL, &level);\n",
     "    s32 level = GetLevelFromMonExp(mon);\n"
     "    s32 newMaxHP;\n"
     "\n"
     "    SetMonData(mon, MON_DATA_LEVEL, &level);\n"
     "    if (level >= MAX_LEVEL)\n"
     "    {\n"
     "        // Conquistas C1 (1.9): so a party do jogador conta -- inimigos\n"
     "        // e mons criados fora da party nao passam por aqui como membros\n"
     "        // da party (ex.: os mons do Adm vao para as caixas).\n"
     "        s32 i;\n"
     "        for (i = 0; i < PARTY_SIZE; i++)\n"
     "        {\n"
     "            if (&gPlayerParty[i] == mon)\n"
     "            {\n"
     "                Achievements_OnLevel100();\n"
     "                break;\n"
     "            }\n"
     "        }\n"
     "    }\n",
     1),
    ("src/contest.c",
     "    // Exit if attempting to save a Pokémon other than the player's to the museum\n"
     "    if (rank == CONTEST_SAVE_FOR_MUSEUM && i != gContestPlayerMonIndex)\n"
     "        return FALSE;\n",
     "    // Exit if attempting to save a Pokémon other than the player's to the museum\n"
     "    if (rank == CONTEST_SAVE_FOR_MUSEUM && i != gContestPlayerMonIndex)\n"
     "        return FALSE;\n"
     "\n"
     "    if (rank == CONTEST_RANK_MASTER && i == gContestPlayerMonIndex)\n"
     "        Achievements_OnContestMasterWin();\n",
     1),
    ("src/overworld.c",
     "void CB2_Overworld(void)\n"
     "{\n"
     "    bool32 fading = (gPaletteFade.active != 0);\n"
     "    u8 loops;\n",
     "void CB2_Overworld(void)\n"
     "{\n"
     "    bool32 fading = (gPaletteFade.active != 0);\n"
     "    u8 loops;\n"
     "\n"
     "    Achievements_Tick();\n",
     1),
    ("src/overworld.c",
     "    else\n"
     "    {\n"
     "        FieldClearVBlankHBlankCallbacks();\n"
     "        SetMainCallback2(CB2_ReturnToFieldLocal);\n",
     "    else\n"
     "    {\n"
     "        FieldClearVBlankHBlankCallbacks();\n"
     "        Achievements_OnReturnToField();\n"
     "        SetMainCallback2(CB2_ReturnToFieldLocal);\n",
     1),
    ("src/overworld.c",
     "    PlayTimeCounter_Start();\n"
     "    ScriptContext_Init();\n"
     "    UnlockPlayerFieldControls();\n"
     "    InitMatchCallCounters();\n",
     "    PlayTimeCounter_Start();\n"
     "    ScriptContext_Init();\n"
     "    UnlockPlayerFieldControls();\n"
     "    // " + MARKER + ": varredura retroativa (1x por save) + Tick + retorno ao campo.\n"
     "    Achievements_RetroactiveScan();\n"
     "    InitMatchCallCounters();\n",
     1),
]

# (arquivo, linha de chamada inserida, n. esperado depois de aplicado)
HOOK_CALLS = [
    ("src/evolution_scene.c", "Achievements_OnFirstEvolution();", 2),
    ("src/battle_setup.c", "Achievements_OnStarterChosen();", 1),
    ("src/battle_util.c", "Achievements_OnFirstMega();", 1),
    ("src/battle_anim_throw.c", "Achievements_OnShinyEncounter();", 1),
    ("src/battle_script_commands.c", "Achievements_OnCatch(species, personality);", 1),
    ("src/field_player_avatar.c", "Achievements_OnFishingBattleStart();", 1),
    ("src/field_control_avatar.c", "Achievements_OnEggHatched();", 1),
    ("src/pokemon.c", "Achievements_OnLevel100();", 1),
    ("src/contest.c", "Achievements_OnContestMasterWin();", 1),
    ("src/overworld.c", "Achievements_Tick();", 1),
    ("src/overworld.c", "Achievements_OnReturnToField();", 1),
    ("src/overworld.c", "Achievements_RetroactiveScan();", 1),
]

FILES = sorted({rel for rel, _a, _n, _c in EDITS})


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    if not os.path.exists(path):
        fail("arquivo nao existe: " + path)
    with open(path, "rb") as f:
        return f.read()


def sha256(path):
    return hashlib.sha256(read_bytes(path)).hexdigest()


def check_dependency(repo):
    header = os.path.join(repo, "include/achievements.h")
    if not os.path.exists(header):
        fail("pre-requisito ausente: rode o script 1 (nucleo) antes -- "
             "include/achievements.h nao existe")
    if NUCLEO_MARKER not in read_bytes(header).decode("utf-8", "replace"):
        fail("pre-requisito ausente: include/achievements.h sem o marcador "
             "do nucleo -- rode o script 1 antes")


def state(repo):
    """Devolve (aplicado, pendente, detalhe)."""
    texts = {}
    for rel in FILES:
        texts[rel] = read_bytes(os.path.join(repo, rel)).decode("utf-8")
    marker_n = texts["src/overworld.c"].count(MARKER)
    # Frente1: o fix D-19-023 (passo posterior) reescreve a chamada
    # OnCatch(species, personality) para ler o mon capturado via
    # GetMonData(&gEnemyParty[...gBattlerTarget]...). Aceitar as duas.
    def _hook_ok(rel, call, n):
        if texts[rel].count(call) == n:
            return True
        if call == "Achievements_OnReturnToField();" and n == 1:
            # D-19-012 (whiteout pescador) adiciona a 2a chamada,
            # assinada com o marcador dela na mesma linha.
            alt = ("Achievements_OnReturnToField(); "
                   "/* EDU_FIX_D19012_19:")
            return (texts[rel].count(call) == 2
                    and texts[rel].count(alt) == 1)
        if call == "Achievements_OnCatch(species, personality);":
            alt = ("Achievements_OnCatch(GetMonData(&gEnemyParty"
                   "[gBattlerPartyIndexes[gBattlerTarget]], "
                   "MON_DATA_SPECIES),")
            return texts[rel].count(alt) == n
        return False
    hooks_ok = all(_hook_ok(rel, call, n) for rel, call, n in HOOK_CALLS)
    hooks_zero = all(texts[rel].count(call) == 0 for rel, call, _n in HOOK_CALLS)
    includes_ok = all(texts[rel].count(INCLUDE_LINE) == 1 for rel in FILES)
    includes_zero = all(texts[rel].count(INCLUDE_LINE) == 0 for rel in FILES)
    anchors_ok = all(texts[rel].count(anchor) == n for rel, anchor, _n, n in EDITS)
    global_ok = all(texts[rel].count(GLOBAL_INCLUDE) == 1 for rel in FILES)
    applied = marker_n == 1 and hooks_ok and includes_ok
    pending = (marker_n == 0 and hooks_zero and includes_zero
               and anchors_ok and global_ok)
    detail = ("marcador=%d hooks_ok=%s hooks_zero=%s includes_ok=%s "
              "includes_zero=%s anchors_ok=%s global_ok=%s"
              % (marker_n, hooks_ok, hooks_zero, includes_ok,
                 includes_zero, anchors_ok, global_ok))
    return applied, pending, detail


def apply_text(text, rel):
    """Aplica as edicoes de um arquivo; fail-high se a ancora divergir."""
    for r, anchor, new, n in EDITS:
        if r != rel:
            continue
        found = text.count(anchor)
        if found != n:
            fail("%s: ancora %r encontrada %d vez(es), esperava %d"
                 % (rel, anchor[:60], found, n))
        text = text.replace(anchor, new, 1) if n == 1 else text.replace(anchor, new)
    if text.count(GLOBAL_INCLUDE) != 1:
        fail("%s: #include \"global.h\" encontrado %d vez(es), esperava 1"
             % (rel, text.count(GLOBAL_INCLUDE)))
    text = text.replace(GLOBAL_INCLUDE, GLOBAL_INCLUDE + INCLUDE_LINE, 1)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    check_dependency(repo)
    aplicado, pendente, detail = state(repo)

    if args.check:
        if aplicado:
            print("SKIP: gatilhos C1 ja aplicados (marcador presente, "
                  "13 chamadas + 10 includes)")
            return 0
        if pendente:
            print("CHECK: pendente (marcador ausente, 12 ancoras intactas)")
            return 1
        print("FAIL: estado parcial: " + detail, file=sys.stderr)
        return 1

    if aplicado:
        print("SKIP: gatilhos C1 ja aplicados (marcador presente, "
              "13 chamadas + 10 includes)")
        return 0
    if not pendente:
        print("FAIL: estado parcial: " + detail, file=sys.stderr)
        return 1

    before = {rel: sha256(os.path.join(repo, rel)) for rel in FILES}
    print("mudanca: 13 chamadas de hook em 10 arquivos + #include \"achievements.h\" em cada um")
    for rel in FILES:
        print("sha256 antes (%s): %s" % (rel, before[rel]))

    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    for rel in FILES:
        path = os.path.join(repo, rel)
        text = read_bytes(path).decode("utf-8")
        new_text = apply_text(text, rel)
        # Round-trip: reconstruir a partir do original tem que dar o mesmo.
        if apply_text(text, rel) != new_text:
            fail("%s: round-trip divergiu" % rel)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(new_text)

    for rel in FILES:
        print("sha256 depois (%s): %s" % (rel, sha256(os.path.join(repo, rel))))
    print("APLICADO: gatilhos C1 (13 chamadas, 10 arquivos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
