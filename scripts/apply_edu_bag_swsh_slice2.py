#!/usr/bin/env python3
"""Aplica a Fatia 2 da Bolsa estilo Sword/Shield (descricao estilizada embaixo,
sprites/icones dos itens e alinhamento da mochila) para Pokemon Emerald: Generations.

Pre-requisito: Fatia 1 ja aplicada em src/item_menu.c.
Escopo estrito: apenas include/item_menu.h e src/item_menu.c (sem alterar titulo,
menu principal, selecao de inicial, traducao, fundos de batalha, roda de itens,
Resumo, caixas de mensagem nem menu inicial).

CORRECAO (2026-12-08): SwShBag_PositionBagSprite e
SwShBag_PositionItemIconSprite eram definidas no bloco da Fatia 2
(antes de PrintItemDescription, linha ~1070) mas chamadas em
SetupBagMenu (linha ~809) e BagMenu_MoveCursorCallback (linha ~996),
ANTES das definicoes: chamadas implicitas, erro com -Werror (mesma
classe do defeito do menu Start na CI run #62; a CI parou no
start_menu.o antes de chegar aqui, mas o item_menu.o falharia em
seguida). Agora ha declaracoes antecipadas junto as outras
declaracoes antecipadas do arquivo (depois de CompareItemsByType).

Regras respeitadas:
- Geracoes I a III (386 especies), sem Mega, Battle Net ou Costume.
- Dificuldade fixa, GBA 240x160, <=256 cores por fundo, <=16 cores por sprite.
- Texto em pt-BR sem acento; nomes de golpes em ingles; especies sem mudar.
- Ordem das abas, funcao dos itens e roda de itens no SELECT preservadas.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import sys


def parse_args(argv: list[str]) -> tuple[Path, bool]:
    parser = argparse.ArgumentParser(
        description="Aplica a Fatia 2 da Bolsa estilo Sword/Shield."
    )
    parser.add_argument(
        "repo_path",
        nargs="?",
        default=None,
        help="Caminho raiz do repositorio (padrao: diretorio atual)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula as alteracoes sem modificar arquivos no disco",
    )
    args, remaining = parser.parse_known_args(argv)
    repo_arg = args.repo_path
    for item in remaining:
        if not item.startswith("-") and repo_arg is None:
            repo_arg = item
    root = Path(repo_arg).resolve() if repo_arg else Path.cwd().resolve()
    return root, bool(args.dry_run)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str, dry_run: bool) -> None:
    if dry_run:
        return
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def assert_no_accents(text: str, label: str) -> None:
    forbidden = set("áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇ")
    found = sorted(ch for ch in text if ch in forbidden)
    if found:
        raise SystemExit(f"Accent check failed for {label}: found {''.join(found)}")


def patch_item_menu_header(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "include/item_menu.h"
    src = read_text(root, path)

    marker = "/* === SWSH BAG SLICE 2 HEADER START === */"
    if marker in src:
        report_lines.append(
            f"[IGNORADO] {path}: Fatia 2 SwSh ja presente no header (sem duplicacao)."
        )
        return

    addition = (
        marker + "\n"
        "#define SWSH_BAG_SPRITE_MAX_COLORS 16\n"
        "void SwShBag_RefreshDescriptionBox(const u8 *text);\n"
        "/* === SWSH BAG SLICE 2 HEADER END === */\n\n"
    )
    assert_no_accents(addition, "item_menu_header_slice2")

    anchor = "#endif //GUARD_ITEM_MENU_H"
    updated = replace_exact(src, anchor, addition + anchor, 1, "include/item_menu.h slice 2")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(
        f"[{tag}] {path}: declarada constante de 16 cores e SwShBag_RefreshDescriptionBox."
    )
def patch_item_menu_slice2_fwd_decl(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/item_menu.c"
    src = read_text(root, path)
    marker = "/* === SWSH BAG SLICE 2 FWD DECL START === */"
    if marker in src:
        report_lines.append(f"[IGNORADO] {path}: declaracoes antecipadas da Fatia 2 ja presentes.")
        return
    # SwShBag_PositionBagSprite e SwShBag_PositionItemIconSprite sao
    # definidas no bloco da Fatia 2 (antes de PrintItemDescription),
    # mas SetupBagMenu e BagMenu_MoveCursorCallback as chamam ANTES
    # das definicoes: sem declaracao antecipada o compilador trata
    # como chamadas implicitas e -Werror quebra a compilacao (mesma
    # classe do defeito do menu Start na CI run #62). A declaracao vai
    # junto as outras declaracoes antecipadas do arquivo, depois da
    # ultima delas (CompareItemsByType, do codigo de ordenacao).
    anchor = "static s8 CompareItemsByType(struct ItemSlot* itemSlot1, struct ItemSlot* itemSlot2);"
    addition = (
        f"\n{marker}\n"
        "// Fatia 2 SwSh: declaracoes antecipadas de\n"
        "// SwShBag_PositionBagSprite e SwShBag_PositionItemIconSprite\n"
        "// (definidas no bloco da Fatia 2, depois de SetupBagMenu e\n"
        "// BagMenu_MoveCursorCallback, que ja as chamam).\n"
        "static void SwShBag_PositionBagSprite(void);\n"
        "static void SwShBag_PositionItemIconSprite(u8 slot);\n"
        "/* === SWSH BAG SLICE 2 FWD DECL END === */\n"
    )
    assert_no_accents(addition, "item_menu_slice2_fwd_decl")
    updated = replace_exact(src, anchor, anchor + addition, 1, "item_menu.c slice 2 fwd decl")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: declaracoes antecipadas de SwShBag_PositionBagSprite e SwShBag_PositionItemIconSprite.")


def patch_item_menu_slice2(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/item_menu.c"
    src = read_text(root, path)

    slice1_marker = "/* === SWSH BAG SLICE 1 START === */"
    if slice1_marker not in src:
        raise SystemExit(
            "Pre-requisito ausente: aplique primeiro a Fatia 1 (scripts/apply_edu_bag_swsh_slice1.py)."
        )

    marker = "/* === SWSH BAG SLICE 2 START === */"
    if marker in src:
        report_lines.append(
            f"[IGNORADO] {path}: Fatia 2 SwSh ja aplicada anteriormente (sem duplicacao)."
        )
        return

    # 1) COLORID_DESCRIPTION na tabela de fontes
    old_color_enum = (
        "    COLORID_GRAY_CURSOR,\n"
        "    COLORID_UNUSED,\n"
        "    COLORID_TMHM_INFO,"
    )
    new_color_enum = (
        "    COLORID_GRAY_CURSOR,\n"
        "    COLORID_DESCRIPTION,\n"
        "    COLORID_TMHM_INFO,"
    )
    src = replace_exact(src, old_color_enum, new_color_enum, 1, "COLORID_DESCRIPTION enum")

    old_color_table = (
        "    [COLORID_GRAY_CURSOR] = {TEXT_COLOR_TRANSPARENT, TEXT_COLOR_LIGHT_GRAY, TEXT_COLOR_GREEN},\n"
        "    [COLORID_UNUSED]      = {TEXT_COLOR_DARK_GRAY,   TEXT_COLOR_WHITE,      TEXT_COLOR_LIGHT_GRAY},\n"
        "    [COLORID_TMHM_INFO]   = {TEXT_COLOR_TRANSPARENT, TEXT_DYNAMIC_COLOR_5,  TEXT_DYNAMIC_COLOR_1}"
    )
    new_color_table = (
        "    [COLORID_GRAY_CURSOR] = {TEXT_COLOR_TRANSPARENT, TEXT_COLOR_LIGHT_GRAY, TEXT_COLOR_GREEN},\n"
        "    [COLORID_DESCRIPTION] = {TEXT_COLOR_TRANSPARENT, TEXT_COLOR_DARK_GRAY,  TEXT_COLOR_LIGHT_GRAY},\n"
        "    [COLORID_TMHM_INFO]   = {TEXT_COLOR_TRANSPARENT, TEXT_DYNAMIC_COLOR_5,  TEXT_DYNAMIC_COLOR_1}"
    )
    src = replace_exact(src, old_color_table, new_color_table, 1, "sFontColorTable description")

    # 2) Paleta padrao (15) na janela de descricao para fundo claro + texto escuro
    old_desc_win = (
        "    [WIN_DESCRIPTION] = {\n"
        "        .bg = 0,\n"
        "        .tilemapLeft = 1,\n"
        "        .tilemapTop = 15,\n"
        "        .width = 24,\n"
        "        .height = 4,\n"
        "        .paletteNum = 1,\n"
        "        .baseBlock = 0x10B,\n"
        "    },"
    )
    new_desc_win = (
        "    [WIN_DESCRIPTION] = {\n"
        "        .bg = 0,\n"
        "        .tilemapLeft = 1,\n"
        "        .tilemapTop = 15,\n"
        "        .width = 24,\n"
        "        .height = 4,\n"
        "        .paletteNum = 15,\n"
        "        .baseBlock = 0x10B,\n"
        "    },"
    )
    src = replace_exact(src, old_desc_win, new_desc_win, 1, "WIN_DESCRIPTION paletteNum")

    # 3) Helpers da Fatia 2: descricao estilizada + posicao dos sprites (mochila e item)
    helpers_block = (
        marker + "\n"
        "// Fatia 2 SwSh: caixa de descricao clara com texto escuro sem acento\n"
        "// e posicionamento limpo do sprite da mochila e do icone 24x24 do item.\n"
        "static void SwShBag_PrepareDescriptionWindow(void)\n"
        "{\n"
        "    FillWindowPixelBuffer(WIN_DESCRIPTION, PIXEL_FILL(1));\n"
        "    FillWindowPixelRect(WIN_DESCRIPTION, PIXEL_FILL(3), 0, 0, 24 * 8, 1);\n"
        "}\n\n"
        "void SwShBag_RefreshDescriptionBox(const u8 *text)\n"
        "{\n"
        "    SwShBag_PrepareDescriptionWindow();\n"
        "    BagMenu_Print(WIN_DESCRIPTION, FONT_NORMAL, text, 4, 2, 0, 0, 0, COLORID_DESCRIPTION);\n"
        "}\n\n"
        "static void SwShBag_PositionBagSprite(void)\n"
        "{\n"
        "    u8 spriteId = gBagMenu->spriteIds[ITEMMENUSPRITE_BAG];\n"
        "    if (spriteId != SPRITE_NONE)\n"
        "    {\n"
        "        gSprites[spriteId].x = 40;\n"
        "        gSprites[spriteId].y = 68;\n"
        "    }\n"
        "}\n\n"
        "static void SwShBag_PositionItemIconSprite(u8 slot)\n"
        "{\n"
        "    u8 spriteId = gBagMenu->spriteIds[ITEMMENUSPRITE_ITEM + (slot & 1)];\n"
        "    if (spriteId != SPRITE_NONE)\n"
        "    {\n"
        "        gSprites[spriteId].x = 220;\n"
        "        gSprites[spriteId].y = 136;\n"
        "        gSprites[spriteId].oam.priority = 0;\n"
        "    }\n"
        "}\n"
        "/* === SWSH BAG SLICE 2 END === */\n\n"
    )
    assert_no_accents(helpers_block, "swsh_slice2_helpers")

    old_print_desc = (
        "static void PrintItemDescription(int itemIndex)\n"
        "{\n"
        "    const u8 *str;\n"
        "    if (itemIndex != LIST_CANCEL)\n"
        "    {\n"
        "        str = ItemId_GetDescription(BagGetItemIdByPocketPosition(gBagPosition.pocket + 1, itemIndex));\n"
        "    }\n"
        "    else\n"
        "    {\n"
        "        // Print 'Cancel' description\n"
        "        StringCopy(gStringVar1, gBagMenu_ReturnToStrings[gBagPosition.location]);\n"
        "        StringExpandPlaceholders(gStringVar4, gText_ReturnToVar1);\n"
        "        str = gStringVar4;\n"
        "    }\n"
        "    FillWindowPixelBuffer(WIN_DESCRIPTION, PIXEL_FILL(0));\n"
        "    BagMenu_Print(WIN_DESCRIPTION, FONT_NORMAL, str, 3, 1, 0, 0, 0, COLORID_NORMAL);\n"
        "}"
    )
    new_print_desc = (
        helpers_block +
        "static void PrintItemDescription(int itemIndex)\n"
        "{\n"
        "    const u8 *str;\n"
        "    if (itemIndex != LIST_CANCEL)\n"
        "    {\n"
        "        str = ItemId_GetDescription(BagGetItemIdByPocketPosition(gBagPosition.pocket + 1, itemIndex));\n"
        "    }\n"
        "    else\n"
        "    {\n"
        "        // Print 'Cancel' description\n"
        "        StringCopy(gStringVar1, gBagMenu_ReturnToStrings[gBagPosition.location]);\n"
        "        StringExpandPlaceholders(gStringVar4, gText_ReturnToVar1);\n"
        "        str = gStringVar4;\n"
        "    }\n"
        "    SwShBag_RefreshDescriptionBox(str);\n"
        "}"
    )
    src = replace_exact(src, old_print_desc, new_print_desc, 1, "PrintItemDescription")

    # 4) Posicionamento dos sprites (mochila + icone do item ativo)
    old_bag_sprite = (
        "    case 15:\n"
        "        AddBagVisualSprite(gBagPosition.pocket);\n"
        "        gMain.state++;\n"
        "        break;"
    )
    new_bag_sprite = (
        "    case 15:\n"
        "        AddBagVisualSprite(gBagPosition.pocket);\n"
        "        SwShBag_PositionBagSprite();\n"
        "        gMain.state++;\n"
        "        break;"
    )
    src = replace_exact(src, old_bag_sprite, new_bag_sprite, 1, "SetupBagMenu bag sprite pos")

    old_cursor_icon = (
        "        if (itemIndex != LIST_CANCEL)\n"
        "           AddBagItemIconSprite(BagGetItemIdByPocketPosition(gBagPosition.pocket + 1, itemIndex), gBagMenu->itemIconSlot);\n"
        "        else\n"
        "           AddBagItemIconSprite(ITEM_LIST_END, gBagMenu->itemIconSlot);\n"
        "        gBagMenu->itemIconSlot ^= 1;"
    )
    new_cursor_icon = (
        "        if (itemIndex != LIST_CANCEL)\n"
        "           AddBagItemIconSprite(BagGetItemIdByPocketPosition(gBagPosition.pocket + 1, itemIndex), gBagMenu->itemIconSlot);\n"
        "        else\n"
        "           AddBagItemIconSprite(ITEM_LIST_END, gBagMenu->itemIconSlot);\n"
        "        SwShBag_PositionItemIconSprite(gBagMenu->itemIconSlot);\n"
        "        gBagMenu->itemIconSlot ^= 1;"
    )
    src = replace_exact(src, old_cursor_icon, new_cursor_icon, 1, "BagMenu_MoveCursorCallback icon pos")

    # 5) Marcador visual na margem reservada (item_X = 20) para itens nao-HM
    old_hm_draw = (
        "        // Draw HM icon\n"
        "        if (itemId >= ITEM_HM01 && itemId <= ITEM_HM08)\n"
        "            BlitBitmapToWindow(windowId, gBagMenuHMIcon_Gfx, 2, y - 1, 16, 16);"
    )
    new_hm_draw = (
        "        // Draw HM icon or SwSh row marker in reserved left column\n"
        "        if (itemId >= ITEM_HM01 && itemId <= ITEM_HM08)\n"
        "            BlitBitmapToWindow(windowId, gBagMenuHMIcon_Gfx, 2, y - 1, 16, 16);\n"
        "        else\n"
        "            FillWindowPixelRect(windowId, PIXEL_FILL(1), 12, y + 5, 3, 3);"
    )
    src = replace_exact(src, old_hm_draw, new_hm_draw, 1, "BagMenu_ItemPrintCallback row marker")

    # 6) Ocultar/restaurar mochila ao abrir info de TM/HM e manter painel de descricao estilizado
    old_return_list = (
        "    ClearWindowTilemap(WIN_TMHM_INFO_ICONS);\n"
        "    ClearWindowTilemap(WIN_TMHM_INFO);\n"
        "    PutWindowTilemap(WIN_DESCRIPTION);"
    )
    new_return_list = (
        "    ClearWindowTilemap(WIN_TMHM_INFO_ICONS);\n"
        "    ClearWindowTilemap(WIN_TMHM_INFO);\n"
        "    if (gBagMenu->spriteIds[ITEMMENUSPRITE_BAG] != SPRITE_NONE)\n"
        "        gSprites[gBagMenu->spriteIds[ITEMMENUSPRITE_BAG]].invisible = FALSE;\n"
        "    PutWindowTilemap(WIN_DESCRIPTION);"
    )
    src = replace_exact(src, old_return_list, new_return_list, 1, "ReturnToItemList restore bag")

    old_swap_desc = (
        "    StringExpandPlaceholders(gStringVar4, gText_MoveVar1Where);\n"
        "    FillWindowPixelBuffer(WIN_DESCRIPTION, PIXEL_FILL(0));\n"
        "    BagMenu_Print(WIN_DESCRIPTION, FONT_NORMAL, gStringVar4, 3, 1, 0, 0, 0, COLORID_NORMAL);"
    )
    new_swap_desc = (
        "    StringExpandPlaceholders(gStringVar4, gText_MoveVar1Where);\n"
        "    SwShBag_RefreshDescriptionBox(gStringVar4);"
    )
    src = replace_exact(src, old_swap_desc, new_swap_desc, 1, "StartItemSwap desc")

    old_ctx_tm = (
        "    if (gBagPosition.pocket == TMHM_POCKET)\n"
        "    {\n"
        "        ClearWindowTilemap(WIN_DESCRIPTION);\n"
        "        PrintTMHMMoveData(gSpecialVar_ItemId);\n"
        "        PutWindowTilemap(WIN_TMHM_INFO_ICONS);\n"
        "        PutWindowTilemap(WIN_TMHM_INFO);\n"
        "        ScheduleBgCopyTilemapToVram(0);\n"
        "    }\n"
        "    else\n"
        "    {\n"
        "        CopyItemName(gSpecialVar_ItemId, gStringVar1);\n"
        "        if (ItemId_GetBattleUsage(gSpecialVar_ItemId) && FlagGet(FLAG_HARD) \n"
        "        && gBagPosition.pocket != BALLS_POCKET && gBagPosition.location == ITEMMENULOCATION_BATTLE)\n"
        "            StringExpandPlaceholders(gStringVar4, gText_CantUseHere);\n"
        "        else\n"
        "            StringExpandPlaceholders(gStringVar4, gText_Var1IsSelected);\n"
        "        FillWindowPixelBuffer(WIN_DESCRIPTION, PIXEL_FILL(0));\n"
        "        BagMenu_Print(WIN_DESCRIPTION, FONT_NORMAL, gStringVar4, 3, 1, 0, 0, 0, COLORID_NORMAL);\n"
        "    }"
    )
    new_ctx_tm = (
        "    if (gBagPosition.pocket == TMHM_POCKET)\n"
        "    {\n"
        "        ClearWindowTilemap(WIN_DESCRIPTION);\n"
        "        if (gBagMenu->spriteIds[ITEMMENUSPRITE_BAG] != SPRITE_NONE)\n"
        "            gSprites[gBagMenu->spriteIds[ITEMMENUSPRITE_BAG]].invisible = TRUE;\n"
        "        PrintTMHMMoveData(gSpecialVar_ItemId);\n"
        "        PutWindowTilemap(WIN_TMHM_INFO_ICONS);\n"
        "        PutWindowTilemap(WIN_TMHM_INFO);\n"
        "        ScheduleBgCopyTilemapToVram(0);\n"
        "    }\n"
        "    else\n"
        "    {\n"
        "        CopyItemName(gSpecialVar_ItemId, gStringVar1);\n"
        "        if (ItemId_GetBattleUsage(gSpecialVar_ItemId) && FlagGet(FLAG_HARD) \n"
        "        && gBagPosition.pocket != BALLS_POCKET && gBagPosition.location == ITEMMENULOCATION_BATTLE)\n"
        "            StringExpandPlaceholders(gStringVar4, gText_CantUseHere);\n"
        "        else\n"
        "            StringExpandPlaceholders(gStringVar4, gText_Var1IsSelected);\n"
        "        SwShBag_RefreshDescriptionBox(gStringVar4);\n"
        "    }"
    )
    src = replace_exact(src, old_ctx_tm, new_ctx_tm, 1, "OpenContextMenu desc and bag visibility")

    old_use_clear = (
        "            FillWindowPixelBuffer(WIN_DESCRIPTION, PIXEL_FILL(0));\n"
        "            ScheduleBgCopyTilemapToVram(0);"
    )
    new_use_clear = (
        "            SwShBag_PrepareDescriptionWindow();\n"
        "            ScheduleBgCopyTilemapToVram(0);"
    )
    src = replace_exact(src, old_use_clear, new_use_clear, 1, "ItemMenu_UseOutOfBattle clear")

    old_toss_how = (
        "        StringExpandPlaceholders(gStringVar4, gText_TossHowManyVar1s);\n"
        "        FillWindowPixelBuffer(WIN_DESCRIPTION, PIXEL_FILL(0));\n"
        "        BagMenu_Print(WIN_DESCRIPTION, FONT_NORMAL, gStringVar4, 3, 1, 0, 0, 0, COLORID_NORMAL);"
    )
    new_toss_how = (
        "        StringExpandPlaceholders(gStringVar4, gText_TossHowManyVar1s);\n"
        "        SwShBag_RefreshDescriptionBox(gStringVar4);"
    )
    src = replace_exact(src, old_toss_how, new_toss_how, 1, "ItemMenu_Toss desc")

    old_ask_toss = (
        "    StringExpandPlaceholders(gStringVar4, gText_ConfirmTossItems);\n"
        "    FillWindowPixelBuffer(WIN_DESCRIPTION, PIXEL_FILL(0));\n"
        "    BagMenu_Print(WIN_DESCRIPTION, FONT_NORMAL, gStringVar4, 3, 1, 0, 0, 0, COLORID_NORMAL);"
    )
    new_ask_toss = (
        "    StringExpandPlaceholders(gStringVar4, gText_ConfirmTossItems);\n"
        "    SwShBag_RefreshDescriptionBox(gStringVar4);"
    )
    src = replace_exact(src, old_ask_toss, new_ask_toss, 1, "AskTossItems desc")

    old_confirm_toss = (
        "    StringExpandPlaceholders(gStringVar4, gText_ThrewAwayVar2Var1s);\n"
        "    FillWindowPixelBuffer(WIN_DESCRIPTION, PIXEL_FILL(0));\n"
        "    BagMenu_Print(WIN_DESCRIPTION, FONT_NORMAL, gStringVar4, 3, 1, 0, 0, 0, COLORID_NORMAL);"
    )
    new_confirm_toss = (
        "    StringExpandPlaceholders(gStringVar4, gText_ThrewAwayVar2Var1s);\n"
        "    SwShBag_RefreshDescriptionBox(gStringVar4);"
    )
    src = replace_exact(src, old_confirm_toss, new_confirm_toss, 1, "ConfirmToss desc")

    old_deposit_how = (
        "        StringExpandPlaceholders(gStringVar4, gText_DepositHowManyVar1);\n"
        "        FillWindowPixelBuffer(WIN_DESCRIPTION, PIXEL_FILL(0));\n"
        "        BagMenu_Print(WIN_DESCRIPTION, FONT_NORMAL, gStringVar4, 3, 1, 0, 0, 0, COLORID_NORMAL);"
    )
    new_deposit_how = (
        "        StringExpandPlaceholders(gStringVar4, gText_DepositHowManyVar1);\n"
        "        SwShBag_RefreshDescriptionBox(gStringVar4);"
    )
    src = replace_exact(src, old_deposit_how, new_deposit_how, 1, "Task_ItemContext_Deposit desc")

    old_try_deposit = (
        "    FillWindowPixelBuffer(WIN_DESCRIPTION, PIXEL_FILL(0));\n"
        "    if (ItemId_GetImportance(gSpecialVar_ItemId))\n"
        "    {\n"
        "        // Can't deposit important items\n"
        "        BagMenu_Print(WIN_DESCRIPTION, FONT_NORMAL, gText_CantStoreImportantItems, 3, 1, 0, 0, 0, COLORID_NORMAL);\n"
        "        gTasks[taskId].func = WaitDepositErrorMessage;\n"
        "    }\n"
        "    else if (AddPCItem(gSpecialVar_ItemId, tItemCount) == TRUE)\n"
        "    {\n"
        "        // Successfully deposited\n"
        "        CopyItemName(gSpecialVar_ItemId, gStringVar1);\n"
        "        ConvertIntToDecimalStringN(gStringVar2, tItemCount, STR_CONV_MODE_LEFT_ALIGN, MAX_ITEM_DIGITS);\n"
        "        StringExpandPlaceholders(gStringVar4, gText_DepositedVar2Var1s);\n"
        "        BagMenu_Print(WIN_DESCRIPTION, FONT_NORMAL, gStringVar4, 3, 1, 0, 0, 0, COLORID_NORMAL);\n"
        "        gTasks[taskId].func = Task_RemoveItemFromBag;\n"
        "    }\n"
        "    else\n"
        "    {\n"
        "        // No room to deposit\n"
        "        BagMenu_Print(WIN_DESCRIPTION, FONT_NORMAL, gText_NoRoomForItems, 3, 1, 0, 0, 0, COLORID_NORMAL);\n"
        "        gTasks[taskId].func = WaitDepositErrorMessage;\n"
        "    }"
    )
    new_try_deposit = (
        "    if (ItemId_GetImportance(gSpecialVar_ItemId))\n"
        "    {\n"
        "        // Can't deposit important items\n"
        "        SwShBag_RefreshDescriptionBox(gText_CantStoreImportantItems);\n"
        "        gTasks[taskId].func = WaitDepositErrorMessage;\n"
        "    }\n"
        "    else if (AddPCItem(gSpecialVar_ItemId, tItemCount) == TRUE)\n"
        "    {\n"
        "        // Successfully deposited\n"
        "        CopyItemName(gSpecialVar_ItemId, gStringVar1);\n"
        "        ConvertIntToDecimalStringN(gStringVar2, tItemCount, STR_CONV_MODE_LEFT_ALIGN, MAX_ITEM_DIGITS);\n"
        "        StringExpandPlaceholders(gStringVar4, gText_DepositedVar2Var1s);\n"
        "        SwShBag_RefreshDescriptionBox(gStringVar4);\n"
        "        gTasks[taskId].func = Task_RemoveItemFromBag;\n"
        "    }\n"
        "    else\n"
        "    {\n"
        "        // No room to deposit\n"
        "        SwShBag_RefreshDescriptionBox(gText_NoRoomForItems);\n"
        "        gTasks[taskId].func = WaitDepositErrorMessage;\n"
        "    }"
    )
    src = replace_exact(src, old_try_deposit, new_try_deposit, 1, "TryDepositItem desc")

    old_sort_desc = (
        "    StringExpandPlaceholders(gStringVar4, sText_SortItemsHow);\n"
        "    FillWindowPixelBuffer(1, PIXEL_FILL(0));\n"
        "    BagMenu_Print(1, 1, gStringVar4, 3, 1, 0, 0, 0, 0);"
    )
    new_sort_desc = (
        "    StringExpandPlaceholders(gStringVar4, sText_SortItemsHow);\n"
        "    SwShBag_RefreshDescriptionBox(gStringVar4);"
    )
    src = replace_exact(src, old_sort_desc, new_sort_desc, 1, "AddBagSortSubMenu desc")

    old_load_wins = (
        "    for (i = 0; i <= WIN_POCKET_NAME; i++)\n"
        "    {\n"
        "        FillWindowPixelBuffer(i, PIXEL_FILL(0));\n"
        "        PutWindowTilemap(i);\n"
        "    }"
    )
    new_load_wins = (
        "    for (i = 0; i <= WIN_POCKET_NAME; i++)\n"
        "    {\n"
        "        FillWindowPixelBuffer(i, PIXEL_FILL(0));\n"
        "        PutWindowTilemap(i);\n"
        "    }\n"
        "    SwShBag_PrepareDescriptionWindow();"
    )
    src = replace_exact(src, old_load_wins, new_load_wins, 1, "LoadBagMenuTextWindows init desc")

    write_text(root, path, src, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(
        f"[{tag}] {path}: Fatia 2 SwSh aplicada (painel de descricao claro embaixo, posicao da mochila 64x64 e icone do item em 220x136)."
    )


def write_report(root: Path, report_lines: list[str], dry_run: bool) -> None:
    header = [
        "RELATORIO DE ALTERACOES - BOLSA SWSH FATIA 2 (POKEMON EMERALD: GENERATIONS)",
        f"Gerado em: {datetime.now().isoformat(timespec='seconds')}",
        f"Modo: {'DRY-RUN (nenhum arquivo modificado no disco)' if dry_run else 'APLICADO'}",
        "Fatia 2: painel inferior de descricao estilizado (fundo claro + texto escuro sem acento), posicao da mochila e icone do item.",
        "Assets referenciados: sprites de mochila 16 cores (JASC-PAL) + resolucao 240x160.",
        "Regras: Gen I-III (386), sem Mega/Battle Net/Costume, dificuldade fixa, pt-BR sem acento, golpes em ingles, especies sem mudar.",
        "Escopo: apenas include/item_menu.h e src/item_menu.c (sem mexer em titulo, menu principal, inicial, traducao, battle bg, roda de itens, Resumo, caixas de mensagem ou menu inicial).",
        "=" * 78,
    ]
    write_text(
        root,
        "build/bag_swsh_slice2_report.txt",
        "\n".join(header + report_lines) + "\n",
        dry_run=dry_run,
    )
    if dry_run:
        print("Modo --dry-run ativo: nenhum arquivo ou relatorio foi gravado no disco.")
    else:
        print("Relatorio gerado em: build/bag_swsh_slice2_report.txt")


def main() -> None:
    root, dry_run = parse_args(sys.argv[1:])
    report_lines: list[str] = []
    patch_item_menu_header(root, dry_run, report_lines)
    patch_item_menu_slice2_fwd_decl(root, dry_run, report_lines)
    patch_item_menu_slice2(root, dry_run, report_lines)
    write_report(root, report_lines, dry_run=dry_run)
    print("\n".join(report_lines))


if __name__ == "__main__":
    main()