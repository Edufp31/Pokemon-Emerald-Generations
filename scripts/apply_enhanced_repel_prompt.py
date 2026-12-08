#!/usr/bin/env python3
"""
Aplica a pergunta de reutilizacao do Repelente ao acabar o efeito
em src/wild_encounter.c (Pokemon Emerald: Generations - Enhanced Fatia 1).

Uso:
  python3 apply_enhanced_repel_prompt.py --repo /caminho/do/repo --dry-run
  python3 apply_enhanced_repel_prompt.py --repo /caminho/do/repo
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

MARKER = "/* ENHANCED_REPEL_PROMPT_V1 */"

REPEL_INCLUDES_OLD = """#include "constants/items.h"
#include "constants/layouts.h"
#include "constants/weather.h" """.rstrip()

REPEL_INCLUDES_NEW = """#include "event_object_lock.h"
#include "event_object_movement.h"
#include "item.h"
#include "item_menu.h"
#include "menu.h"
#include "sound.h"
#include "strings.h"
#include "string_util.h"
#include "task.h"
#include "text.h"
#include "constants/items.h"
#include "constants/layouts.h"
#include "constants/songs.h"
#include "constants/weather.h"
#include "constants/wild_encounter.h" """.rstrip()

REPEL_FUNC_OLD = """bool8 UpdateRepelCounter(void)
{
    u16 steps;

    if (InBattlePike() || InBattlePyramid())
        return FALSE;
    if (InUnionRoom() == TRUE)
        return FALSE;

    steps = VarGet(VAR_REPEL_STEP_COUNT);

    if (steps != 0)
    {
        steps--;
        VarSet(VAR_REPEL_STEP_COUNT, steps);
        if (steps == 0)
        {
            ScriptContext_SetupScript(EventScript_RepelWoreOff);
            return TRUE;
        }
    }
    return FALSE;
}"""

REPEL_FUNC_NEW = """/* ENHANCED_REPEL_PROMPT_V1 */
EWRAM_DATA static u16 sRepelPromptItemId = ITEM_NONE;

static const u8 sText_RepelWoreOffAskAnother[] = _("O efeito do REPELENTE acabou.\\nDeseja usar outro?");

static u16 GetNextAvailableRepelItem(void)
{
    u16 lastUsed = VarGet(VAR_REPEL_LAST_USED);

    if ((lastUsed == ITEM_REPEL || lastUsed == ITEM_SUPER_REPEL || lastUsed == ITEM_MAX_REPEL)
     && CheckBagHasItem(lastUsed, 1))
        return lastUsed;

    if (CheckBagHasItem(ITEM_REPEL, 1))
        return ITEM_REPEL;
    if (CheckBagHasItem(ITEM_SUPER_REPEL, 1))
        return ITEM_SUPER_REPEL;
    if (CheckBagHasItem(ITEM_MAX_REPEL, 1))
        return ITEM_MAX_REPEL;

    return ITEM_NONE;
}

static void Task_CloseRepelPromptMessage(u8 taskId)
{
    sRepelPromptItemId = ITEM_NONE;
    ClearDialogWindowAndFrame(0, TRUE);
    ScriptUnfreezeObjectEvents();
    UnlockPlayerFieldControls();
    DestroyTask(taskId);
}

static void Task_HandleRepelYesNoInput(u8 taskId)
{
    s8 selection = Menu_ProcessInputNoWrapClearOnChoose();

    if (selection == 0)
    {
        u16 itemId = sRepelPromptItemId;

        if (itemId != ITEM_NONE && CheckBagHasItem(itemId, 1))
        {
            PlaySE(SE_REPEL);
            VarSet(VAR_REPEL_STEP_COUNT, ItemId_GetHoldEffectParam(itemId));
            VarSet(VAR_REPEL_LAST_USED, itemId);
            RemoveBagItem(itemId, 1);
            DespawnAllOverworldWildEncounters(OWE_GENERATED, WILD_CHECK_REPEL);
            CopyItemName(itemId, gStringVar2);
            StringExpandPlaceholders(gStringVar4, gText_PlayerUsedVar2);
            sRepelPromptItemId = ITEM_NONE;
            DisplayItemMessageOnField(taskId, gStringVar4, Task_CloseRepelPromptMessage);
        }
        else
        {
            Task_CloseRepelPromptMessage(taskId);
        }
    }
    else if (selection == 1 || selection == MENU_B_PRESSED)
    {
        Task_CloseRepelPromptMessage(taskId);
    }
}

static void Task_WaitRepelAskTextAndShowYesNo(u8 taskId)
{
    if (!RunTextPrintersRetIsActive(0))
    {
        DisplayYesNoMenuDefaultYes();
        gTasks[taskId].func = Task_HandleRepelYesNoInput;
    }
}

bool8 UpdateRepelCounter(void)
{
    u16 steps;

    if (InBattlePike() || InBattlePyramid())
        return FALSE;
    if (InUnionRoom() == TRUE)
        return FALSE;

    steps = VarGet(VAR_REPEL_STEP_COUNT);

    if (steps != 0)
    {
        steps--;
        VarSet(VAR_REPEL_STEP_COUNT, steps);
        if (steps == 0)
        {
            u16 nextRepel = GetNextAvailableRepelItem();

            if (nextRepel != ITEM_NONE)
            {
                sRepelPromptItemId = nextRepel;
                LockPlayerFieldControls();
                FreezeObjectEvents();
                LoadMessageBoxAndBorderGfx();
                DrawDialogueFrame(0, FALSE);
                gTextFlags.canABSpeedUpPrint = TRUE;
                AddTextPrinterParameterized2(0, FONT_NORMAL, sText_RepelWoreOffAskAnother, GetPlayerTextSpeedDelay(), NULL, TEXT_COLOR_DARK_GRAY, TEXT_COLOR_WHITE, TEXT_COLOR_LIGHT_GRAY);
                ScheduleBgCopyTilemapToVram(0);
                CreateTask(Task_WaitRepelAskTextAndShowYesNo, 8);
            }
            else
            {
                ScriptContext_SetupScript(EventScript_RepelWoreOff);
            }
            return TRUE;
        }
    }
    return FALSE;
}"""


def resolve_target(repo_dir: Path, explicit_file: Path | None) -> Path:
    if explicit_file is not None:
        if explicit_file.is_file():
            return explicit_file
        raise FileNotFoundError(f"Arquivo especificado nao encontrado: {explicit_file}")

    candidates = [
        repo_dir / "src" / "wild_encounter.c",
        repo_dir / "src-wild_encounter.c",
    ]
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError(
        f"Nao foi possivel encontrar src/wild_encounter.c (nem src-wild_encounter.c) em: {repo_dir}"
    )


def apply_patch(original: str) -> str:
    replacements = [
        ("Includes para prompt do Repelente", REPEL_INCLUDES_OLD, REPEL_INCLUDES_NEW),
        ("Pergunta de novo Repelente em UpdateRepelCounter", REPEL_FUNC_OLD, REPEL_FUNC_NEW),
    ]

    updated = original
    for label, old_snippet, new_snippet in replacements:
        count = updated.count(old_snippet)
        if count != 1:
            raise ValueError(
                f"Ancora invalida para '{label}': esperava 1 ocorrencia, encontrou {count}."
            )
        updated = updated.replace(old_snippet, new_snippet)
    return updated


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica o prompt de novo Repelente em src/wild_encounter.c."
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("."),
        help="Raiz do repositorio pokeemerald (padrao: diretorio atual).",
    )
    parser.add_argument(
        "--file",
        type=Path,
        default=None,
        help="Caminho direto opcional para wild_encounter.c.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula as alteracoes e mostra o diff sem modificar arquivos.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Retorna 0 se ja estiver aplicado, 2 se pendente.",
    )
    args = parser.parse_args()

    try:
        target_path = resolve_target(args.repo.resolve(), args.file.resolve() if args.file else None)
    except FileNotFoundError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    original_text = target_path.read_text(encoding="utf-8")

    if MARKER in original_text:
        print(f"[SKIP] {target_path} ja possui '{MARKER}' aplicado. Nenhuma duplicacao feita.")
        return 0

    if args.check:
        print(f"[PENDENTE] {target_path} ainda nao possui o patch de Repel.")
        return 2

    try:
        patched_text = apply_patch(original_text)
    except ValueError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    print(f"Arquivo alvo: {target_path}")
    print("Alteracoes prontas: 2 blocos (includes + fluxo de reutilizacao em UpdateRepelCounter)")

    if args.dry_run:
        print("\n[DRY-RUN] Nenhuma alteracao foi gravada em disco. Preview do diff:")
        diff_lines = difflib.unified_diff(
            original_text.splitlines(keepends=True),
            patched_text.splitlines(keepends=True),
            fromfile=f"a/{target_path.name}",
            tofile=f"b/{target_path.name}",
            n=2,
        )
        sys.stdout.writelines(diff_lines)
        return 0

    target_path.write_text(patched_text, encoding="utf-8", newline="\n")
    print(f"\n[OK] Patch gravado com sucesso em {target_path}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())