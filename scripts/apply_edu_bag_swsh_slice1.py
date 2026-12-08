#!/usr/bin/env python3
"""Aplica a Fatia 1 da Bolsa estilo Sword/Shield (abas + layout da lista)
para Pokemon Emerald: Generations e gera relatorio de alteracoes.

Escopo estrito: apenas src/item_menu.c (sem alterar titulo, menu principal,
selecao de inicial, traducao, fundos de batalha, roda de itens, Resumo,
caixas de mensagem nem menu inicial).

Adaptacao v1.3 (Muzi): a ancora de BagMenu_ItemPrintCallback foi ajustada
para o item_menu.c pos-roda de itens v1.0 — o bloco do icone de registro
agora usa RegisteredItemIndex/sRegisteredDir_Gfx (um icone por direcao
do D-Pad) em vez do icone unico vanilla sRegisteredSelect_Gfx, que a
roda v1.0 removeu. O icone continua sendo desenhado, so muda a
posicao x (96 -> 128) por causa da lista mais larga.

Correcao de auditoria pre-commit (2026-12-08): os rotulos das abas
usavam COMPOUND_STRING, que nao existe neste codigo (0 ocorrencias no
upstream pinado) — o compilador trata como chamada implicita, que nao
e inicializador constante, e a CI falha. Rotulos agora sao arrays
nomeados com _(), o idioma do proprio codigo. O script tambem
substitui o bloco antigo se ele ja estiver aplicado numa arvore.

Regras respeitadas:
- Geracoes I a III (386 especies), sem Mega, Battle Net ou Costume.
- Dificuldade fixa, GBA 240x160, <=256 cores por fundo.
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
        description="Aplica a Fatia 1 da Bolsa estilo Sword/Shield em src/item_menu.c."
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


def patch_item_menu_slice1(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/item_menu.c"
    src = read_text(root, path)

    marker = "/* === SWSH BAG SLICE 1 START === */"
    end_marker = "/* === SWSH BAG SLICE 1 END === */"

    # 1) MAX_ITEMS_SHOWN + marcador/helpers de abas SwSh
    old_max_items = (
        "// Up to 8 item slots can be visible at a time\n"
        "#define MAX_ITEMS_SHOWN 8"
    )
    # Rotulos das abas como arrays nomeados com _(): COMPOUND_STRING nao
    # existe neste codigo (0 ocorrencias no upstream pinado) e, como
    # chamada implicita, nao e inicializador constante -> erro de
    # compilacao na CI (mesmo defeito do menu Start, run #59).
    # O array em si ainda nao e usado (as abas sao desenhadas por outro
    # caminho); mantido para uso futuro.
    new_max_items = (
        f"{marker}\n"
        "// Fatia 1 SwSh: ate 6 itens visiveis na area da lista (19x12 tiles),\n"
        "// preservando espaco para abas no topo e descricao larga embaixo.\n"
        "#define MAX_ITEMS_SHOWN 6\n\n"
        "static const u8 sSwShPocketTabLabel_Itens[] = _(\"ITENS\");\n"
        "static const u8 sSwShPocketTabLabel_ItensChave[] = _(\"ITENS CHAVE\");\n"
        "static const u8 sSwShPocketTabLabel_Pokebolas[] = _(\"POKEBOLAS\");\n"
        "static const u8 sSwShPocketTabLabel_TmHm[] = _(\"TM E HM\");\n"
        "static const u8 sSwShPocketTabLabel_Berries[] = _(\"BERRIES\");\n\n"
        "static const u8 *const sSwShPocketTabLabels[] = {\n"
        "    sSwShPocketTabLabel_Itens,\n"
        "    sSwShPocketTabLabel_ItensChave,\n"
        "    sSwShPocketTabLabel_Pokebolas,\n"
        "    sSwShPocketTabLabel_TmHm,\n"
        "    sSwShPocketTabLabel_Berries,\n"
        "};\n"
        "/* === SWSH BAG SLICE 1 END === */"
    )
    if marker in src and end_marker in src:
        old_block = src[src.index(marker):src.index(end_marker) + len(end_marker)]
        if "COMPOUND_STRING" in old_block:
            # Arvore com o bloco antigo: substitui so o cabecalho; os
            # passos 2-10 ja estao aplicados, entao nao continua.
            src = src[:src.index(marker)] + new_max_items + src[src.index(end_marker) + len(end_marker):]
            write_text(root, path, src, dry_run=dry_run)
            tag = "SIMULADO (--dry-run)" if dry_run else "OK"
            report_lines.append(f"[{tag}] {path}: bloco de abas antigo (COMPOUND_STRING) substituido pelo bloco corrigido.")
            return
        report_lines.append(
            f"[IGNORADO] {path}: Fatia 1 SwSh ja aplicada anteriormente (sem duplicacao)."
        )
        return
    assert_no_accents(new_max_items, "swsh_slice1_header_block")
    src = replace_exact(src, old_max_items, new_max_items, 1, "MAX_ITEMS_SHOWN")

    # 2) sItemListMenu: reserva margem esquerda para icone (Fatia 2) e padding
    old_list_template = (
        "static const struct ListMenuTemplate sItemListMenu =\n"
        "{\n"
        "    .items = NULL,\n"
        "    .moveCursorFunc = BagMenu_MoveCursorCallback,\n"
        "    .itemPrintFunc = BagMenu_ItemPrintCallback,\n"
        "    .totalItems = 0,\n"
        "    .maxShowed = 0,\n"
        "    .windowId = WIN_ITEM_LIST,\n"
        "    .header_X = 0,\n"
        "    .item_X = 8,\n"
        "    .cursor_X = 0,\n"
        "    .upText_Y = 1,\n"
        "    .cursorPal = 1,\n"
        "    .fillValue = 0,\n"
        "    .cursorShadowPal = 3,\n"
        "    .lettersSpacing = 0,\n"
        "    .itemVerticalPadding = 0,\n"
        "    .scrollMultiple = LIST_NO_MULTIPLE_SCROLL,\n"
        "    .fontId = FONT_NARROW,\n"
        "    .cursorKind = CURSOR_BLACK_ARROW\n"
        "};"
    )
    new_list_template = (
        "static const struct ListMenuTemplate sItemListMenu =\n"
        "{\n"
        "    .items = NULL,\n"
        "    .moveCursorFunc = BagMenu_MoveCursorCallback,\n"
        "    .itemPrintFunc = BagMenu_ItemPrintCallback,\n"
        "    .totalItems = 0,\n"
        "    .maxShowed = 0,\n"
        "    .windowId = WIN_ITEM_LIST,\n"
        "    .header_X = 0,\n"
        "    .item_X = 20,\n"
        "    .cursor_X = 0,\n"
        "    .upText_Y = 1,\n"
        "    .cursorPal = 1,\n"
        "    .fillValue = 0,\n"
        "    .cursorShadowPal = 3,\n"
        "    .lettersSpacing = 0,\n"
        "    .itemVerticalPadding = 2,\n"
        "    .scrollMultiple = LIST_NO_MULTIPLE_SCROLL,\n"
        "    .fontId = FONT_NARROW,\n"
        "    .cursorKind = CURSOR_BLACK_ARROW\n"
        "};"
    )
    src = replace_exact(src, old_list_template, new_list_template, 1, "sItemListMenu")

    # 3) sBagScrollArrowsTemplate: setas das abas alinhadas ao topo
    old_scroll_arrows = (
        "static const struct ScrollArrowsTemplate sBagScrollArrowsTemplate = {\n"
        "    .firstArrowType = SCROLL_ARROW_LEFT,\n"
        "    .firstX = 28,\n"
        "    .firstY = 16,\n"
        "    .secondArrowType = SCROLL_ARROW_RIGHT,\n"
        "    .secondX = 100,\n"
        "    .secondY = 16,\n"
        "    .fullyUpThreshold = -1,\n"
        "    .fullyDownThreshold = -1,\n"
        "    .tileTag = TAG_BAG_SCROLL_ARROW,\n"
        "    .palTag = TAG_BAG_SCROLL_ARROW,\n"
        "    .palNum = 0,\n"
        "};"
    )
    new_scroll_arrows = (
        "static const struct ScrollArrowsTemplate sBagScrollArrowsTemplate = {\n"
        "    .firstArrowType = SCROLL_ARROW_LEFT,\n"
        "    .firstX = 16,\n"
        "    .firstY = 12,\n"
        "    .secondArrowType = SCROLL_ARROW_RIGHT,\n"
        "    .secondX = 92,\n"
        "    .secondY = 12,\n"
        "    .fullyUpThreshold = -1,\n"
        "    .fullyDownThreshold = -1,\n"
        "    .tileTag = TAG_BAG_SCROLL_ARROW,\n"
        "    .palTag = TAG_BAG_SCROLL_ARROW,\n"
        "    .palNum = 0,\n"
        "};"
    )
    src = replace_exact(src, old_scroll_arrows, new_scroll_arrows, 1, "sBagScrollArrowsTemplate")
# 4) sDefaultBagWindows: layout SwSh preservando baseBlock exatos ate 0x1B1
    old_bag_windows = (
        "static const struct WindowTemplate sDefaultBagWindows[] =\n"
        "{\n"
        "    [WIN_ITEM_LIST] = {\n"
        "        .bg = 0,\n"
        "        .tilemapLeft = 14,\n"
        "        .tilemapTop = 2,\n"
        "        .width = 15,\n"
        "        .height = 16,\n"
        "        .paletteNum = 1,\n"
        "        .baseBlock = 0x27,\n"
        "    },\n"
        "    [WIN_DESCRIPTION] = {\n"
        "        .bg = 0,\n"
        "        .tilemapLeft = 0,\n"
        "        .tilemapTop = 13,\n"
        "        .width = 14,\n"
        "        .height = 6,\n"
        "        .paletteNum = 1,\n"
        "        .baseBlock = 0x117,\n"
        "    },\n"
        "    [WIN_POCKET_NAME] = {\n"
        "        .bg = 0,\n"
        "        .tilemapLeft = 4,\n"
        "        .tilemapTop = 1,\n"
        "        .width = 8,\n"
        "        .height = 2,\n"
        "        .paletteNum = 1,\n"
        "        .baseBlock = 0x1A1,\n"
        "    },\n"
        "    [WIN_TMHM_INFO_ICONS] = {\n"
        "        .bg = 0,\n"
        "        .tilemapLeft = 1,\n"
        "        .tilemapTop = 13,\n"
        "        .width = 5,\n"
        "        .height = 6,\n"
        "        .paletteNum = 12,\n"
        "        .baseBlock = 0x16B,\n"
        "    },\n"
        "    [WIN_TMHM_INFO] = {\n"
        "        .bg = 0,\n"
        "        .tilemapLeft = 7,\n"
        "        .tilemapTop = 13,\n"
        "        .width = 4,\n"
        "        .height = 6,\n"
        "        .paletteNum = 12,\n"
        "        .baseBlock = 0x189,\n"
        "    },"
    )
    new_bag_windows = (
        "static const struct WindowTemplate sDefaultBagWindows[] =\n"
        "{\n"
        "    [WIN_ITEM_LIST] = {\n"
        "        .bg = 0,\n"
        "        .tilemapLeft = 10,\n"
        "        .tilemapTop = 3,\n"
        "        .width = 19,\n"
        "        .height = 12,\n"
        "        .paletteNum = 1,\n"
        "        .baseBlock = 0x27,\n"
        "    },\n"
        "    [WIN_DESCRIPTION] = {\n"
        "        .bg = 0,\n"
        "        .tilemapLeft = 1,\n"
        "        .tilemapTop = 15,\n"
        "        .width = 24,\n"
        "        .height = 4,\n"
        "        .paletteNum = 1,\n"
        "        .baseBlock = 0x10B,\n"
        "    },\n"
        "    [WIN_POCKET_NAME] = {\n"
        "        .bg = 0,\n"
        "        .tilemapLeft = 3,\n"
        "        .tilemapTop = 0,\n"
        "        .width = 8,\n"
        "        .height = 2,\n"
        "        .paletteNum = 1,\n"
        "        .baseBlock = 0x1A1,\n"
        "    },\n"
        "    [WIN_TMHM_INFO_ICONS] = {\n"
        "        .bg = 0,\n"
        "        .tilemapLeft = 1,\n"
        "        .tilemapTop = 9,\n"
        "        .width = 5,\n"
        "        .height = 6,\n"
        "        .paletteNum = 12,\n"
        "        .baseBlock = 0x16B,\n"
        "    },\n"
        "    [WIN_TMHM_INFO] = {\n"
        "        .bg = 0,\n"
        "        .tilemapLeft = 6,\n"
        "        .tilemapTop = 9,\n"
        "        .width = 4,\n"
        "        .height = 6,\n"
        "        .paletteNum = 12,\n"
        "        .baseBlock = 0x189,\n"
        "    },"
    )
    src = replace_exact(src, old_bag_windows, new_bag_windows, 1, "sDefaultBagWindows")

    # 5) BagMenu_ItemPrintCallback: ajuste de coordenadas para lista 19 tiles + icone SELECT
    old_print_cb = (
        "        // Draw HM icon\n"
        "        if (itemId >= ITEM_HM01 && itemId <= ITEM_HM08)\n"
        "            BlitBitmapToWindow(windowId, gBagMenuHMIcon_Gfx, 8, y - 1, 16, 16);\n\n"
        "        if (gBagPosition.pocket == BERRIES_POCKET)\n"
        "        {\n"
        "            // Print berry quantity\n"
        "            ConvertIntToDecimalStringN(gStringVar1, itemQuantity, STR_CONV_MODE_RIGHT_ALIGN, BERRY_CAPACITY_DIGITS);\n"
        "            StringExpandPlaceholders(gStringVar4, gText_xVar1);\n"
        "            offset = GetStringRightAlignXOffset(FONT_NARROW, gStringVar4, 119);\n"
        "            BagMenu_Print(windowId, FONT_NARROW, gStringVar4, offset, y, 0, 0, TEXT_SKIP_DRAW, COLORID_NORMAL);\n"
        "        }\n"
        "        else if (gBagPosition.pocket != KEYITEMS_POCKET && ItemId_GetImportance(itemId) == FALSE)\n"
        "        {\n"
        "            // Print item quantity\n"
        "            ConvertIntToDecimalStringN(gStringVar1, itemQuantity, STR_CONV_MODE_RIGHT_ALIGN, BAG_ITEM_CAPACITY_DIGITS);\n"
        "            StringExpandPlaceholders(gStringVar4, gText_xVar1);\n"
        "            offset = GetStringRightAlignXOffset(FONT_NARROW, gStringVar4, 119);\n"
        "            BagMenu_Print(windowId, FONT_NARROW, gStringVar4, offset, y, 0, 0, TEXT_SKIP_DRAW, COLORID_NORMAL);\n"
        "        }\n"
        "        else\n"
        "        {\n"
        "            // Print registered icon (one per D-Pad direction, key-item wheel)\n"
        "            s32 regSlot;\n"
        "            if (itemId != ITEM_NONE && (regSlot = RegisteredItemIndex(itemId)) >= 0)\n"
        "                BlitBitmapToWindow(windowId, sRegisteredDir_Gfx[regSlot], 96, y - 1, 24, 16);\n"
        "        }"
    )
    new_print_cb = (
        "        // Draw HM icon\n"
        "        if (itemId >= ITEM_HM01 && itemId <= ITEM_HM08)\n"
        "            BlitBitmapToWindow(windowId, gBagMenuHMIcon_Gfx, 2, y - 1, 16, 16);\n\n"
        "        if (gBagPosition.pocket == BERRIES_POCKET)\n"
        "        {\n"
        "            // Print berry quantity\n"
        "            ConvertIntToDecimalStringN(gStringVar1, itemQuantity, STR_CONV_MODE_RIGHT_ALIGN, BERRY_CAPACITY_DIGITS);\n"
        "            StringExpandPlaceholders(gStringVar4, gText_xVar1);\n"
        "            offset = GetStringRightAlignXOffset(FONT_NARROW, gStringVar4, 151);\n"
        "            BagMenu_Print(windowId, FONT_NARROW, gStringVar4, offset, y, 0, 0, TEXT_SKIP_DRAW, COLORID_NORMAL);\n"
        "        }\n"
        "        else if (gBagPosition.pocket != KEYITEMS_POCKET && ItemId_GetImportance(itemId) == FALSE)\n"
        "        {\n"
        "            // Print item quantity\n"
        "            ConvertIntToDecimalStringN(gStringVar1, itemQuantity, STR_CONV_MODE_RIGHT_ALIGN, BAG_ITEM_CAPACITY_DIGITS);\n"
        "            StringExpandPlaceholders(gStringVar4, gText_xVar1);\n"
        "            offset = GetStringRightAlignXOffset(FONT_NARROW, gStringVar4, 151);\n"
        "            BagMenu_Print(windowId, FONT_NARROW, gStringVar4, offset, y, 0, 0, TEXT_SKIP_DRAW, COLORID_NORMAL);\n"
        "        }\n"
        "        else\n"
        "        {\n"
        "            // Print registered icon (one per D-Pad direction, key-item wheel)\n"
        "            s32 regSlot;\n"
        "            if (itemId != ITEM_NONE && (regSlot = RegisteredItemIndex(itemId)) >= 0)\n"
        "                BlitBitmapToWindow(windowId, sRegisteredDir_Gfx[regSlot], 128, y - 1, 24, 16);\n"
        "        }"
    )
    src = replace_exact(src, old_print_cb, new_print_cb, 1, "BagMenu_ItemPrintCallback")

    # 6) CreatePocketScrollArrowPair: setas cima/baixo da lista 19x12
    old_pocket_scroll = (
        "        gBagMenu->pocketScrollArrowsTask = AddScrollIndicatorArrowPairParameterized(\n"
        "            SCROLL_ARROW_UP,\n"
        "            172,\n"
        "            12,\n"
        "            148,"
    )
    new_pocket_scroll = (
        "        gBagMenu->pocketScrollArrowsTask = AddScrollIndicatorArrowPairParameterized(\n"
        "            SCROLL_ARROW_UP,\n"
        "            156,\n"
        "            20,\n"
        "            120,"
    )
    src = replace_exact(src, old_pocket_scroll, new_pocket_scroll, 1, "CreatePocketScrollArrowPair")

    # 7) Troca de aba, redesenho da lista e indicadores de abas no topo
    old_switch_fill = "    FillBgTilemapBufferRect_Palette0(2, 11, 14, 2, 15, 16);"
    new_switch_fill = "    FillBgTilemapBufferRect_Palette0(2, 11, 10, 3, 19, 12);"
    src = replace_exact(src, old_switch_fill, new_switch_fill, 1, "SwitchBagPocket fill")

    old_switch_row = "        DrawItemListBgRow(tPocketSwitchTimer);"
    new_switch_row = (
        "        if (tPocketSwitchTimer < 12)\n"
        "            DrawItemListBgRow(tPocketSwitchTimer);"
    )
    src = replace_exact(src, old_switch_row, new_switch_row, 1, "Task_SwitchBagPocket row guard")

    old_bg_row = (
        "static void DrawItemListBgRow(u8 y)\n"
        "{\n"
        "    FillBgTilemapBufferRect_Palette0(2, 17, 14, y + 2, 15, 1);\n"
        "    ScheduleBgCopyTilemapToVram(2);\n"
        "}"
    )
    new_bg_row = (
        "static void DrawItemListBgRow(u8 y)\n"
        "{\n"
        "    FillBgTilemapBufferRect_Palette0(2, 17, 10, y + 3, 19, 1);\n"
        "    ScheduleBgCopyTilemapToVram(2);\n"
        "}"
    )
    src = replace_exact(src, old_bg_row, new_bg_row, 1, "DrawItemListBgRow")

    old_indicator = (
        "static void DrawPocketIndicatorSquare(u8 x, bool8 isCurrentPocket)\n"
        "{\n"
        "    if (!isCurrentPocket)\n"
        "        FillBgTilemapBufferRect_Palette0(2, 0x1017, x + 5, 3, 1, 1);\n"
        "    else\n"
        "        FillBgTilemapBufferRect_Palette0(2, 0x102B, x + 5, 3, 1, 1);\n"
        "    ScheduleBgCopyTilemapToVram(2);\n"
        "}"
    )
    new_indicator = (
        "static void DrawPocketIndicatorSquare(u8 x, bool8 isCurrentPocket)\n"
        "{\n"
        "    u8 tabX = (x * 2) + 2;\n"
        "    if (!isCurrentPocket)\n"
        "        FillBgTilemapBufferRect_Palette0(2, 0x1017, tabX, 2, 1, 1);\n"
        "    else\n"
        "        FillBgTilemapBufferRect_Palette0(2, 0x102B, tabX, 2, 1, 1);\n"
        "    ScheduleBgCopyTilemapToVram(2);\n"
        "}"
    )
    src = replace_exact(src, old_indicator, new_indicator, 1, "DrawPocketIndicatorSquare")

    write_text(root, path, src, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(
        f"[{tag}] {path}: Fatia 1 SwSh aplicada (abas no topo + lista 19x12 com margem para icones + rodape 24x4 sem acento)."
    )


def write_report(root: Path, report_lines: list[str], dry_run: bool) -> None:
    header = [
        "RELATORIO DE ALTERACOES - BOLSA SWSH FATIA 1 (POKEMON EMERALD: GENERATIONS)",
        f"Gerado em: {datetime.now().isoformat(timespec='seconds')}",
        f"Modo: {'DRY-RUN (nenhum arquivo modificado no disco)' if dry_run else 'APLICADO'}",
        "Fatia 1: visual das abas no topo e layout da lista (preservando ordem das abas, funcoes dos itens e roda do SELECT).",
        "Pendente para Fatia 2: sprites/icones dos itens na lista, painel estilizado da descricao embaixo e graficos SwSh finais (240x160, <=256 cores).",
        "Regras: Gen I-III (386), sem Mega/Battle Net/Costume, dificuldade fixa, pt-BR sem acento, golpes em ingles, especies sem mudar.",
        "Escopo: apenas src/item_menu.c (sem mexer em titulo, menu principal, inicial, traducao, battle bg, roda de itens, Resumo, caixas de mensagem ou menu inicial).",
        "=" * 78,
    ]
    write_text(
        root,
        "build/bag_swsh_slice1_report.txt",
        "\n".join(header + report_lines) + "\n",
        dry_run=dry_run,
    )
    if dry_run:
        print("Modo --dry-run ativo: nenhum arquivo ou relatorio foi gravado no disco.")
    else:
        print("Relatorio gerado em: build/bag_swsh_slice1_report.txt")


def main() -> None:
    root, dry_run = parse_args(sys.argv[1:])
    report_lines: list[str] = []
    patch_item_menu_slice1(root, dry_run, report_lines)
    write_report(root, report_lines, dry_run=dry_run)
    print("\n".join(report_lines))


if __name__ == "__main__":
    main()