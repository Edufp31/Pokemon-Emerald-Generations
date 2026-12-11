#!/usr/bin/env python3
r"""Animacao de transformacao da Mega Evolucao na batalha (1.7.3).

Why: a Fatia 2 instalou um efeito de Mega (TryMegaEvolutionAnimation),
mas ele e invisivel na pratica. Ele cria dois Task_ShinyStars — que
esperam 60 frames antes da primeira estrela — e nao tem flash nenhum:
o sprite troca na hora (BattleLoad*MonSpriteGfx + StartSpriteAnim 0)
e o golpe comeca junto, sem nenhuma pausa. O Eduardo respondeu Sim
a "Mega Evoluir?" e nao viu transformacao nenhuma (2026-12-10
21:46 BRT); decisao dele: colocar uma animacao de Mega Evolucao.
Decisao original (2026-12-08 22:15 BRT): brilho e particulas, estilo
oficial, NA BATALHA, sem cortar para cena de evolucao; formato-base:
o efeito de entrada do shiny, ~1 s, funcionando nos 10 terrenos.

What it does (3 files)
----------------------
1. include/battle.h: um u8 a mais no BattleStruct,
   megaTransformTimer (0 = sem pausa; zerado por batalha, o struct
   e AllocZeroed em battle_util2.c).
2. src/battle_anim_throw.c: Task_MegaTransform (nova) + reescrita de
   TryMegaEvolutionAnimation, que passa a criar UMA task em vez de
   dois Task_ShinyStars:
   - frame 0: flash branco instantaneo na paleta OBJ do combatente
     (BlendPalettes, 0x10000 << paletteNum — idioma copiado de
     SpriteCB_Ball_Capture_Step, mesmo arquivo). O flash cobre a
     troca do sprite, que ja aconteceu no mesmo frame.
   - frame 8: BeginNormalPaletteFade de volta ao normal (16 passos
     de 1 frame; UpdatePaletteFade roda todo VBlank em batalha).
   - estrelas douradas IMEDIATAS (sem a espera de 60 frames do
     shiny): 16 estrelas, 1 a cada 3 frames ate o frame 47,
     alternando circulo/diagonal, reutilizando os templates e os
     callbacks do shiny (gWishStarSpriteTemplate,
     gMiniTwinklingStarSpriteTemplate, SpriteCB_ShinyStars_*).
   - termino: a task vira Task_MegaTransform_Wait no frame 48 e se
     destroi quando tNumStars chega a 0 (ultima estrela some ate
     ~frame 64). O caminho do shiny (TryShinyAnimation /
     Task_ShinyStars) nao e tocado.
3. src/battle_util.c, HandleAction_UseMove: a pausa da
   transformacao. RunTurnActionsFunctions re-invoca a action func a
   cada frame enquanto gCurrentActionFuncId nao avanca, entao o
   bloco da Mega arma megaTransformTimer = 1 e retorna sem avancar;
   o topo da funcao conta ate EDU_MEGA_TRANSFORM_STALL_FRAMES (70
   frames, ~1,17 s) e so entao deixa o resto rodar (escolha do golpe
   + script). O golpe comeca DEPOIS da transformacao.

Bug 02 — por que isto nao reintroduz o travamento
-----------------------------------------------
O revert da 1.7.2 trocou ANIMCMD_JUMP(0) por ANIMCMD_END nas 383
tabelas sAnim_*_1 porque WaitAnimEnd espera animEnded de uma
animacao em loop. Esta animacao NAO usa anim de sprite em loop nem
le animEnded em lugar nenhum: a task e um contador de frames puro,
cada estrela se autodestroi pelo proprio callback, e o stall tem
watchdog proprio no contador (70 frames) — mesmo que a task morra
antes da hora, o golpe comeca no maximo 70 frames depois. Nao ha
nenhum ponto de espera que dependa de sprite, de outra task ou de
flag de shiny. O stall so existe dentro do bloco da Mega (especie
valida + Mega ainda nao usada); sem pedra ou sem Sim, o timer nunca
e armado e o fluxo nao muda.

Generico por forma, nao por especie (adendo 2026-12-10 21:48 BRT)
----------------------------------------------------------------
O gatilho e o bloco generico de HandleAction_UseMove
(if megaSpecies != SPECIES_NONE && !megaUsed[side]): a animacao
dispara para qualquer uma das 41 formas (40 da gMegaEvolutionTable
+ Rayquaza via Dragon Ascent) sem nenhum if por especie. A bateria
de testes (test_mega_transform_anim_173.py) lista as 41 formas e
prova no codigo que nenhum caminho por especie existe.
Ressalva fora deste item: em 1.7.3 a IA nunca arma megaRequested
(nenhum codigo em battle_ai* / opponent controller toca no flag),
entao a Mega inimiga nao acontece — e, portanto, nao anima. Isso e
falta de arming da IA, nao da animacao: o dia em que a IA armar (ou
qualquer outro caminho armar), a animacao toca pelo mesmo bloco
generico. Link battle tem a mesma ressalva (o flag nao viaja no
buffer de acao).

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * A Mega Fatia 2 (v4) ja aplicada: TryMegaEvolutionAnimation em
    src/battle_anim_throw.c e a chamada em src/battle_util.c
    (HandleAction_UseMove), megaRequested em include/battle.h e
    GetMegaEvolutionTargetSpecies em src/pokemon.c.
  * O formato-base (Task_ShinyStars) presente e intacto.
  * Cada ancora ocorre exatamente uma vez. A ancora de
    include/battle.h e state-aware desde a correcao da CI #121:
    na cadeia real este passo (YAML 137) roda ANTES do A-01 v2
    (YAML 142), entao a linha do megaUsed ainda nao tem o
    comentario "// A-01: ..." -- as duas formas (com e sem o
    comentario) sao aceitas, preservando a forma encontrada; o
    A-01 v2 depois ancora na linha sem comentario e acrescenta o
    comentario normalmente. (O gate local original tinha o A-01
    ja aplicado, por isso a ancora so-com-comentario passava la
    e falhava na CI: "expected 1 occurrence(s), found 0".)
  * Todas as substituicoes sao calculadas em memoria primeiro;
    nada e escrito ate todas conferirem.

Usage: apply_mega_transform_anim_173.py [--dry-run] --repo <repo>
  --dry-run: verify anchors only, write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: cadeia 1.7.3, depois da Mega Fatia 2 (v4)
  (+ pergunta 1.7.3, quando presente — o gatilho nao depende dela:
  qualquer caminho que arme megaRequested passa pelo mesmo bloco).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "EDU_MEGA_TRANSFORM_ANIM_173"

FILE_BATTLE_H = "include/battle.h"
FILE_THROW = "src/battle_anim_throw.c"
FILE_UTIL = "src/battle_util.c"
FILE_POKEMON = "src/pokemon.c"
FILE_PLAYER = "src/battle_controller_player.c"

# ------------------------------------------------------------------
# New code: Task_MegaTransform + Task_MegaTransform_Wait
# (inserted right after Task_ShinyStars_Wait, reusing its t*/s*
# data macros, which are still #defined at that point).
# ------------------------------------------------------------------
NEW_TASK_CODE = r'''
/* === EDU_MEGA_TRANSFORM_ANIM_173 START === */
// Animacao de transformacao da Mega Evolucao (1.7.3, decisao do
// Eduardo 2026-12-10): flash branco + estrelas douradas sobre o
// sprite do combatente, ~1 s, sem cortar a cena (sem tela de
// evolucao) e sem depender de loop de anim de sprite (Bug 02).
// Formato-base: o efeito de entrada do shiny (Task_ShinyStars),
// mas SEM a espera de 60 frames dele: aqui as estrelas nascem no
// frame 0, junto com o flash, para a transformacao ter um instante
// visivel. O flash cobre a troca do sprite (o gfx novo ja foi
// carregado em HandleAction_UseMove) e o fade de volta revela a
// forma Mega. O golpe so comeca depois: HandleAction_UseMove
// segura a action em B_ACTION_USE_MOVE por
// EDU_MEGA_TRANSFORM_STALL_FRAMES frames (watchdog proprio, nao
// depende desta task). Termino garantido: a task e um contador de
// frames puro — cada estrela se autodestroi pelo proprio callback
// (SpriteCB_ShinyStars_*, herdado do shiny) e a task se destroi
// quando tNumStars chega a 0; nada aqui le animEnded nem espera
// outra task.
// Duracao total: spawn ate o frame 47 (16 estrelas, 1 a cada 3
// frames), ultima estrela some ate ~frame 64; o stall de 70 frames
// cobre tudo. Terreno-independente: so mexe em paleta de sprite
// (OBJ) e sprites de estrela — nenhum BG nem paleta de terreno.
#define EDU_MEGA_TRANSFORM_FLASH_HOLD 8
#define EDU_MEGA_TRANSFORM_SPAWN_END 48

static void Task_MegaTransform(u8 taskId)
{
    u8 battler;
    u8 x, y;
    u8 spriteId;
    u16 timer;

    timer = gTasks[taskId].tTimer++;
    battler = gTasks[taskId].tBattler;

    if (timer == 0)
    {
        // Flash branco instantaneo na paleta do sprite do
        // combatente. Idioma copiado de SpriteCB_Ball_Capture_Step
        // (mesmo arquivo): BlendPalettes com 0x10000 << paletteNum
        // atinge so a paleta OBJ do combatente.
        BlendPalettes(0x10000 << gSprites[gBattlerSpriteIds[battler]].oam.paletteNum, 16, RGB_WHITE);
    }
    else if (timer == EDU_MEGA_TRANSFORM_FLASH_HOLD)
    {
        // Volta do branco ao normal em 16 passos de 1 frame.
        BeginNormalPaletteFade(0x10000 << gSprites[gBattlerSpriteIds[battler]].oam.paletteNum, 1, 16, 0, RGB_WHITE);
    }

    // Estrelas imediatas, 1 a cada 3 frames, alternando circulo /
    // diagonal; a 1a e a estrela grande (gWishStarSpriteTemplate).
    if (timer < EDU_MEGA_TRANSFORM_SPAWN_END && timer % 3 == 0)
    {
        x = GetBattlerSpriteCoord(battler, BATTLER_COORD_X);
        y = GetBattlerSpriteCoord(battler, BATTLER_COORD_Y);

        if (gTasks[taskId].tStarIdx == 0)
        {
            spriteId = CreateSprite(&gWishStarSpriteTemplate, x, y, 5);
        }
        else if (gTasks[taskId].tStarIdx < 4)
        {
            spriteId = CreateSprite(&gMiniTwinklingStarSpriteTemplate, x, y, 5);
            if (spriteId != MAX_SPRITES)
                gSprites[spriteId].oam.tileNum += 4;
        }
        else
        {
            spriteId = CreateSprite(&gMiniTwinklingStarSpriteTemplate, x, y, 5);
            if (spriteId != MAX_SPRITES)
                gSprites[spriteId].oam.tileNum += 5;
        }

        if (spriteId != MAX_SPRITES)
        {
            if (gTasks[taskId].tStarIdx % 2 == 0)
            {
                gSprites[spriteId].callback = SpriteCB_ShinyStars_Encircle;
            }
            else
            {
                gSprites[spriteId].callback = SpriteCB_ShinyStars_Diagonal;
                gSprites[spriteId].x2 = -32;
                gSprites[spriteId].y2 = 32;
                gSprites[spriteId].invisible = TRUE;
            }

            gSprites[spriteId].sTaskId = taskId;
            gTasks[taskId].tNumStars++;
        }
        gTasks[taskId].tStarIdx++;
    }

    if (timer >= EDU_MEGA_TRANSFORM_SPAWN_END)
        gTasks[taskId].func = Task_MegaTransform_Wait;
}

static void Task_MegaTransform_Wait(u8 taskId)
{
    u8 battler;

    if (gTasks[taskId].tNumStars == 0)
    {
        // Mesma invariante do shiny: terminou, marca pronto.
        battler = gTasks[taskId].tBattler;
        gBattleSpritesDataPtr->healthBoxesData[battler].finishedShinyMonAnim = TRUE;
        DestroyTask(taskId);
    }
}
/* === EDU_MEGA_TRANSFORM_ANIM_173 END === */
'''

OLD_TRY_MEGA = """void TryMegaEvolutionAnimation(u8 battler)
{
    u8 taskCirc, taskDgnl;

    if (IsBattlerSpriteVisible(battler))
    {
        if (GetSpriteTileStartByTag(ANIM_TAG_GOLD_STARS) == 0xFFFF)
        {
            LoadCompressedSpriteSheetUsingHeap(&gBattleAnimPicTable[ANIM_TAG_GOLD_STARS - ANIM_SPRITES_START]);
            LoadCompressedSpritePaletteUsingHeap(&gBattleAnimPaletteTable[ANIM_TAG_GOLD_STARS - ANIM_SPRITES_START]);
        }

        taskCirc = CreateTask(Task_ShinyStars, 10);
        taskDgnl = CreateTask(Task_ShinyStars, 10);
        gTasks[taskCirc].tBattler = battler;
        gTasks[taskDgnl].tBattler = battler;
        gTasks[taskCirc].tStarMove = SHINY_STAR_ENCIRCLE;
        gTasks[taskDgnl].tStarMove = SHINY_STAR_DIAGONAL;
    }
}
"""

NEW_TRY_MEGA = """void TryMegaEvolutionAnimation(u8 battler)
{
    u8 taskId;

    if (IsBattlerSpriteVisible(battler))
    {
        if (GetSpriteTileStartByTag(ANIM_TAG_GOLD_STARS) == 0xFFFF)
        {
            LoadCompressedSpriteSheetUsingHeap(&gBattleAnimPicTable[ANIM_TAG_GOLD_STARS - ANIM_SPRITES_START]);
            LoadCompressedSpritePaletteUsingHeap(&gBattleAnimPaletteTable[ANIM_TAG_GOLD_STARS - ANIM_SPRITES_START]);
        }

        // EDU_MEGA_TRANSFORM_ANIM_173: uma unica task (flash +
        // estrelas imediatas). A versao anterior (Fatia 2) criava
        // dois Task_ShinyStars, que esperam 60 frames antes da
        // primeira estrela e nao tem flash — o sprite trocava na
        // hora e o golpe comecava junto, por isso o Eduardo nao
        // via transformacao nenhuma.
        taskId = CreateTask(Task_MegaTransform, 10);
        gTasks[taskId].tBattler = battler;
        gTasks[taskId].tStarTimer = 0;
        gTasks[taskId].tStarIdx = 0;
        gTasks[taskId].tNumStars = 0;
        gTasks[taskId].tTimer = 0;
    }
}
"""

OLD_SHINY_WAIT = """static void Task_ShinyStars_Wait(u8 taskId)
{
    u8 battler;

    if (gTasks[taskId].tNumStars == 0)
    {
        if (gTasks[taskId].tStarMove == SHINY_STAR_DIAGONAL)
        {
            battler = gTasks[taskId].tBattler;
            gBattleSpritesDataPtr->healthBoxesData[battler].finishedShinyMonAnim = TRUE;
        }

        DestroyTask(taskId);
    }
}
"""

# include/battle.h anchor, state-aware (CI #121): in the real chain
# this step (YAML 137) runs BEFORE the A-01 v2 (YAML 142) that adds
# the "// A-01: ..." comment to the megaUsed line, so both forms are
# accepted and the found form is preserved. The A-01 v2 later anchors
# on the bare line and adds its comment as usual.
BATTLE_H_ANCHOR_BARE = (
    "    u8 megaUsed[NUM_BATTLE_SIDES];\n"
    "    u8 megaRequested[MAX_BATTLERS_COUNT];\n"
)
BATTLE_H_ANCHOR_A01 = (
    "    u8 megaUsed[NUM_BATTLE_SIDES]; // A-01: flag por lado "
    "(nonzero = Mega ja usada na batalha); nao e bitmask por battler\n"
    "    u8 megaRequested[MAX_BATTLERS_COUNT];\n"
)
BATTLE_H_TIMER_LINE = (
    "    u8 megaTransformTimer; // EDU_MEGA_TRANSFORM_ANIM_173: "
    "contador da pausa da transformacao (0 = sem pausa); zerado "
    "por batalha (BattleStruct e AllocZeroed)\n"
)


def patch_battle_h(content: str) -> str:
    bare = content.count(BATTLE_H_ANCHOR_BARE)
    a01 = content.count(BATTLE_H_ANCHOR_A01)
    if bare + a01 != 1:
        raise SystemExit(
            "Patch safety check failed for BattleStruct: "
            "megaTransformTimer field: expected 1 occurrence(s) of "
            "the megaUsed/megaRequested pair (with or without the "
            f"A-01 comment), found {bare} bare + {a01} with comment")
    anchor = BATTLE_H_ANCHOR_BARE if bare else BATTLE_H_ANCHOR_A01
    form = "sem comentario A-01 (cadeia real, pre-142)" if bare \
        else "com comentario A-01 (pos-142)"
    print(f"[OK] BattleStruct: megaTransformTimer field "
          f"({FILE_BATTLE_H}, forma {form})")
    return content.replace(anchor, anchor + BATTLE_H_TIMER_LINE, 1)


# (file, old, new, expected_count, label) -- the battle.h edit is
# state-aware and handled by patch_battle_h() above.
PATCHES: list[tuple[str, str, str, int, str]] = [
    # --- src/battle_anim_throw.c: forward declarations --------------
    (
        FILE_THROW,
        "static void Task_ShinyStars(u8);\n",
        "static void Task_ShinyStars(u8);\n"
        "static void Task_MegaTransform(u8);\n"
        "static void Task_MegaTransform_Wait(u8);\n",
        1,
        "forward declarations Task_MegaTransform(_Wait)",
    ),
    # --- src/battle_anim_throw.c: rewrite TryMegaEvolutionAnimation -
    (
        FILE_THROW,
        OLD_TRY_MEGA,
        NEW_TRY_MEGA,
        1,
        "TryMegaEvolutionAnimation: single Task_MegaTransform",
    ),
    # --- src/battle_anim_throw.c: the new task, after shiny Wait ----
    (
        FILE_THROW,
        OLD_SHINY_WAIT,
        OLD_SHINY_WAIT + NEW_TASK_CODE,
        1,
        "Task_MegaTransform + Task_MegaTransform_Wait",
    ),
    # --- src/battle_util.c: stall constant, before UseMove ----------
    (
        FILE_UTIL,
        "void HandleAction_UseMove(void)\n"
        "{\n",
        "/* === EDU_MEGA_TRANSFORM_ANIM_173 START === */\n"
        "// Pausa da transformacao da Mega (ver TryMegaEvolutionAnimation):\n"
        "// HandleAction_UseMove e re-invocada a cada frame por\n"
        "// RunTurnActionsFunctions enquanto gCurrentActionFuncId nao\n"
        "// avanca, entao devolver sem avancar segura o turno. O\n"
        "// contador e o watchdog: mesmo que a task visual morra antes\n"
        "// da hora, o golpe comeca no maximo 70 frames depois — o\n"
        "// stall nao depende da task, de animEnded de sprite nem de\n"
        "// nenhuma outra task (Bug 02).\n"
        "#define EDU_MEGA_TRANSFORM_STALL_FRAMES 70\n"
        "/* === EDU_MEGA_TRANSFORM_ANIM_173 END === */\n"
        "\n"
        "void HandleAction_UseMove(void)\n"
        "{\n",
        1,
        "stall constant EDU_MEGA_TRANSFORM_STALL_FRAMES",
    ),
    # --- src/battle_util.c: the stall gate at the top of UseMove ----
    (
        FILE_UTIL,
        "    gBattlerAttacker = gBattlerByTurnOrder[gCurrentTurnActionNumber];\n"
        "\n"
        "    if (*(&gBattleStruct->absentBattlerFlags) & gBitTable[gBattlerAttacker])\n",
        "    gBattlerAttacker = gBattlerByTurnOrder[gCurrentTurnActionNumber];\n"
        "\n"
        "    // EDU_MEGA_TRANSFORM_ANIM_173: pausa da transformacao. O\n"
        "    // contador so e armado dentro do bloco da Mega (abaixo);\n"
        "    // fora dele este teste nunca dispara e o fluxo nao muda.\n"
        "    if (gBattleStruct->megaTransformTimer != 0)\n"
        "    {\n"
        "        if (++gBattleStruct->megaTransformTimer >= EDU_MEGA_TRANSFORM_STALL_FRAMES)\n"
        "            gBattleStruct->megaTransformTimer = 0;\n"
        "        else\n"
        "            return;\n"
        "    }\n"
        "\n"
        "    if (*(&gBattleStruct->absentBattlerFlags) & gBitTable[gBattlerAttacker])\n",
        1,
        "stall gate at the top of HandleAction_UseMove",
    ),
    # --- src/battle_util.c: arm the stall inside the Mega block -----
    (
        FILE_UTIL,
        "            TryMegaEvolutionAnimation(gBattlerAttacker);\n"
        "            PlaySE(SE_SHINY);\n",
        "            TryMegaEvolutionAnimation(gBattlerAttacker);\n"
        "            PlaySE(SE_SHINY);\n"
        "            // EDU_MEGA_TRANSFORM_ANIM_173: arma a pausa; o\n"
        "            // golpe (escolha do move + script) so roda\n"
        "            // depois dela.\n"
        "            gBattleStruct->megaTransformTimer = 1;\n"
        "            return;\n",
        1,
        "arm the stall inside the Mega block",
    ),
]


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int,
                  label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} "
            f"occurrence(s), found {found}")
    return content.replace(old, new)


def patch(root: Path, dry_run: bool) -> str:
    battle_h = read_text(root, FILE_BATTLE_H)
    throw = read_text(root, FILE_THROW)
    util = read_text(root, FILE_UTIL)
    pokemon = read_text(root, FILE_POKEMON)
    player = read_text(root, FILE_PLAYER)

    # --- already applied / partial state ---------------------------
    markers = {
        FILE_BATTLE_H: MARKER in battle_h,
        FILE_THROW: MARKER in throw,
        FILE_UTIL: MARKER in util,
    }
    if all(markers.values()):
        if "Task_MegaTransform(u8 taskId)" not in throw \
                or "megaTransformTimer = 1" not in util \
                or "megaTransformTimer;" not in battle_h:
            raise SystemExit(
                "Partial/corrupt state: marker "
                f"{MARKER} is present in all 3 files but the new code "
                "is incomplete -- restore the tree and re-apply from "
                "a clean state")
        print(f"SKIP: Mega transform animation already applied "
              f"({MARKER} present in all 3 files)")
        return "SKIPPED"
    if any(markers.values()):
        raise SystemExit(
            "Partial/corrupt state: marker "
            f"{MARKER} is present in some files and missing in others "
            f"({markers}) -- restore the tree and re-apply from a "
            "clean state")

    # --- chain order: Mega Fatia 2 (v4) must be applied ------------
    missing = []
    if "void TryMegaEvolutionAnimation(u8 battler)" not in throw:
        missing.append("TryMegaEvolutionAnimation in " + FILE_THROW)
    if "Task_ShinyStars" not in throw:
        missing.append("shiny format-base (Task_ShinyStars) in "
                       + FILE_THROW)
    if "TryMegaEvolutionAnimation(gBattlerAttacker);" not in util:
        missing.append("TryMegaEvolutionAnimation call in " + FILE_UTIL)
    if "megaRequested[MAX_BATTLERS_COUNT]" not in battle_h:
        missing.append("megaRequested field in " + FILE_BATTLE_H)
    if "u16 GetMegaEvolutionTargetSpecies(u16 species, u16 heldItem)" \
            not in pokemon:
        missing.append("GetMegaEvolutionTargetSpecies in " + FILE_POKEMON)
    if "megaRequested[gActiveBattler] ^= 1" not in player:
        missing.append("START toggle (megaRequested) in " + FILE_PLAYER)
    if missing:
        raise SystemExit(
            "Chain order check failed: the Mega Fatia 2 (v4) is not "
            "applied -- missing " + "; ".join(missing) +
            ". Apply the 1.7.2 Mega chain first; this script is a "
            "1.7.3 follow-up to it")
    print("[OK] Mega Fatia 2 (v4) present (chain order)")
    if "EDU_MEGA_QUESTION_173" not in player:
        print("[INFO] Mega question (1.7.3) NOT in this tree -- arming "
              "path here is the START toggle only; the hook does not "
              "depend on the question (any path arming megaRequested "
              "goes through the same UseMove block)")

    contents = {
        FILE_BATTLE_H: battle_h,
        FILE_THROW: throw,
        FILE_UTIL: util,
    }
    contents[FILE_BATTLE_H] = patch_battle_h(contents[FILE_BATTLE_H])
    for path, old, new, expected, label in PATCHES:
        contents[path] = replace_exact(contents[path], old, new,
                                       expected, label)
        print(f"[OK] {label} ({path})")

    if dry_run:
        print("DRY-RUN OK: 7/7 anchors match exactly once; "
              "nothing was written")
        return "DRY-RUN OK"

    for path, content in contents.items():
        write_text(root, path, content)
    print("Applied Mega transform animation (1.7.3): 3 files, 7 edits "
          "(BattleStruct field + 2 forward decls + TryMegaEvolution- "
          "Animation rewrite + Task_MegaTransform(_Wait) + stall "
          "constant + stall gate + stall arm)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Mega Evolution transform animation in battle "
                    "(flash + particles, ~1 s, no scene cut; 1.7.3, "
                    "runs after the Mega Fatia 2 (v4)).")
    parser.add_argument("--repo", default=".",
                        help="path to the upstream tree (default: .)")
    parser.add_argument("--dry-run", action="store_true",
                        help="verify anchors only, write nothing")
    args = parser.parse_args(argv)
    result = patch(Path(args.repo), args.dry_run)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
