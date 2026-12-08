#!/usr/bin/env python3
"""
Aplica TMs reutilizaveis (sem consumo na Bolsa + mensagem informativa)
em src/party_menu.c sem conflitar com o patch Sword/Shield Party Menu.

Uso:
  python3 apply_enhanced_reusable_tms.py --repo /caminho/do/repo --dry-run
  python3 apply_enhanced_reusable_tms.py --repo /caminho/do/repo
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

MARKER = "/* ENHANCED_REUSABLE_TMS_V1 */"

TM_BLOCK_OLD = """void ItemUseCB_TMHM(u8 taskId, TaskFunc task)
{
    struct Pokemon *mon;
    s16 *move;
    u16 item;

    PlaySE(SE_SELECT);
    mon = &gPlayerParty[gPartyMenu.slotId];
    move = &gPartyMenu.data1;
    item = gSpecialVar_ItemId;
    GetMonNickname(mon, gStringVar1);
    move[0] = ItemIdToBattleMoveId(item);
    StringCopy(gStringVar2, gMoveNames[move[0]]);
    move[1] = 0;

    switch (CanMonLearnTMTutor(mon, item, 0))
    {
    case CANNOT_LEARN_MOVE:
        DisplayLearnMoveMessageAndClose(taskId, gText_PkmnCantLearnMove);
        return;
    case ALREADY_KNOWS_MOVE:
        DisplayLearnMoveMessageAndClose(taskId, gText_PkmnAlreadyKnows);
        return;
    }

    if (GiveMoveToMon(mon, move[0]) != MON_HAS_MAX_MOVES)
    {
        gTasks[taskId].func = Task_LearnedMove;
    }
    else
    {
        DisplayLearnMoveMessage(gText_PkmnNeedsToReplaceMove);
        gTasks[taskId].func = Task_ReplaceMoveYesNo;
    }
}

static void Task_LearnedMove(u8 taskId)
{
    struct Pokemon *mon = &gPlayerParty[gPartyMenu.slotId];
    s16 *move = &gPartyMenu.data1;
    u16 item = gSpecialVar_ItemId;

    if (move[1] == 0)
    {
        AdjustFriendship(mon, FRIENDSHIP_EVENT_LEARN_TMHM);
        if (item < ITEM_HM01)
            RemoveBagItem(item, 1);
    }
    GetMonNickname(mon, gStringVar1);
    StringCopy(gStringVar2, gMoveNames[move[0]]);
    StringExpandPlaceholders(gStringVar4, gText_PkmnLearnedMove3);
    DisplayPartyMenuMessage(gStringVar4, TRUE);
    ScheduleBgCopyTilemapToVram(2);
    gTasks[taskId].func = Task_DoLearnedMoveFanfareAfterText;
}

static void Task_DoLearnedMoveFanfareAfterText(u8 taskId)
{
    if (IsPartyMenuTextPrinterActive() != TRUE)
    {
        PlayFanfare(MUS_LEVEL_UP);
        gTasks[taskId].func = Task_LearnNextMoveOrClosePartyMenu;
    }
}

static void Task_LearnNextMoveOrClosePartyMenu(u8 taskId)
{
    if (IsFanfareTaskInactive() && ((JOY_NEW(A_BUTTON)) || (JOY_NEW(B_BUTTON))))
    {
        if (gPartyMenu.learnMoveState == 1)
            Task_TryLearningNextMove(taskId);
        else
        {
            if (gPartyMenu.learnMoveState == 2) // never occurs
                gSpecialVar_Result = TRUE;
            Task_ClosePartyMenu(taskId);
        }
    }
}"""

TM_BLOCK_NEW = """/* ENHANCED_REUSABLE_TMS_V1 */
static const u8 sText_TMNotConsumedReusable[] = _("A TM nao foi consumida.\\nVoce pode usa-la novamente!");

static void Task_WaitTMReusableMsgAndClose(u8 taskId)
{
    if (IsPartyMenuTextPrinterActive() != TRUE && ((JOY_NEW(A_BUTTON)) || (JOY_NEW(B_BUTTON))))
    {
        PlaySE(SE_SELECT);
        Task_ClosePartyMenu(taskId);
    }
}

void ItemUseCB_TMHM(u8 taskId, TaskFunc task)
{
    struct Pokemon *mon;
    s16 *move;
    u16 item;

    PlaySE(SE_SELECT);
    mon = &gPlayerParty[gPartyMenu.slotId];
    move = &gPartyMenu.data1;
    item = gSpecialVar_ItemId;
    GetMonNickname(mon, gStringVar1);
    move[0] = ItemIdToBattleMoveId(item);
    StringCopy(gStringVar2, gMoveNames[move[0]]);
    move[1] = 0;
    gPartyMenu.learnMoveState = 0;

    switch (CanMonLearnTMTutor(mon, item, 0))
    {
    case CANNOT_LEARN_MOVE:
        DisplayLearnMoveMessageAndClose(taskId, gText_PkmnCantLearnMove);
        return;
    case ALREADY_KNOWS_MOVE:
        DisplayLearnMoveMessageAndClose(taskId, gText_PkmnAlreadyKnows);
        return;
    }

    if (GiveMoveToMon(mon, move[0]) != MON_HAS_MAX_MOVES)
    {
        gTasks[taskId].func = Task_LearnedMove;
    }
    else
    {
        DisplayLearnMoveMessage(gText_PkmnNeedsToReplaceMove);
        gTasks[taskId].func = Task_ReplaceMoveYesNo;
    }
}

static void Task_LearnedMove(u8 taskId)
{
    struct Pokemon *mon = &gPlayerParty[gPartyMenu.slotId];
    s16 *move = &gPartyMenu.data1;

    if (move[1] == 0)
        AdjustFriendship(mon, FRIENDSHIP_EVENT_LEARN_TMHM);

    GetMonNickname(mon, gStringVar1);
    StringCopy(gStringVar2, gMoveNames[move[0]]);
    StringExpandPlaceholders(gStringVar4, gText_PkmnLearnedMove3);
    DisplayPartyMenuMessage(gStringVar4, TRUE);
    ScheduleBgCopyTilemapToVram(2);
    gTasks[taskId].func = Task_DoLearnedMoveFanfareAfterText;
}

static void Task_DoLearnedMoveFanfareAfterText(u8 taskId)
{
    if (IsPartyMenuTextPrinterActive() != TRUE)
    {
        PlayFanfare(MUS_LEVEL_UP);
        gTasks[taskId].func = Task_LearnNextMoveOrClosePartyMenu;
    }
}

static void Task_LearnNextMoveOrClosePartyMenu(u8 taskId)
{
    s16 *move = &gPartyMenu.data1;

    if (IsFanfareTaskInactive() && ((JOY_NEW(A_BUTTON)) || (JOY_NEW(B_BUTTON))))
    {
        if (gPartyMenu.learnMoveState == 1)
        {
            Task_TryLearningNextMove(taskId);
        }
        else if (gPartyMenu.learnMoveState == 0
              && move[1] == 0
              && gSpecialVar_ItemId >= ITEM_TM01
              && gSpecialVar_ItemId < ITEM_HM01)
        {
            PlaySE(SE_SELECT);
            DisplayPartyMenuMessage(sText_TMNotConsumedReusable, TRUE);
            ScheduleBgCopyTilemapToVram(2);
            gTasks[taskId].func = Task_WaitTMReusableMsgAndClose;
        }
        else
        {
            if (gPartyMenu.learnMoveState == 2) // never occurs
                gSpecialVar_Result = TRUE;
            Task_ClosePartyMenu(taskId);
        }
    }
}"""


def resolve_target(repo_dir: Path) -> Path:
    candidates = [
        repo_dir / "src" / "party_menu.c",
        repo_dir / "src-party_menu-swsh.c",
    ]
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError(
        f"Nao foi possivel encontrar src/party_menu.c (nem src-party_menu-swsh.c) em: {repo_dir}"
    )


def apply_patch(original: str) -> str:
    count = original.count(TM_BLOCK_OLD)
    if count != 1:
        raise ValueError(
            f"Ancora invalida para bloco TM/HM: esperava 1 ocorrencia, encontrou {count}."
        )
    return original.replace(TM_BLOCK_OLD, TM_BLOCK_NEW)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica TMs reutilizaveis em src/party_menu.c."
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("."),
        help="Raiz do repositorio pokeemerald (padrao: diretorio atual).",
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
        target_path = resolve_target(args.repo.resolve())
    except FileNotFoundError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    original_text = target_path.read_text(encoding="utf-8")

    if MARKER in original_text:
        print(f"[SKIP] {target_path} ja possui '{MARKER}' aplicado. Nenhuma duplicacao feita.")
        return 0

    if args.check:
        print(f"[PENDENTE] {target_path} ainda nao possui o patch de TMs reutilizaveis.")
        return 2

    try:
        patched_text = apply_patch(original_text)
    except ValueError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    print(f"Arquivo alvo: {target_path}")
    print("Alteracoes prontas: 1 bloco (ItemUseCB_TMHM + Task_LearnedMove + aviso reutilizavel)")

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