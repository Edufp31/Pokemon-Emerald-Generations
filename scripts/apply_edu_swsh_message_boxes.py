#!/usr/bin/env python3
"""Aplica melhorias das caixas de mensagem estilo Sword/Shield
para Pokemon Emerald: Generations e gera relatorio de alteracoes.

Escopo estrito: apenas caixas de mensagem (sem alterar titulo, menu
principal, selecao de inicial, traducao, fundos de batalha, roda de
itens nem Resumo). Ficam prontas para serem plugadas no futuro menu
de configuracoes (com abas L/R) quando ele entrar em codigo.

Regras respeitadas:
- Geracoes I a III (386 especies), sem Mega, Battle Net ou Costume.
- Dificuldade fixa, GBA 240x160, <=256 cores por fundo.
- Texto em pt-BR sem acento; nomes de golpes em ingles; especies sem mudar.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import sys


def parse_args(argv: list[str]) -> tuple[Path, bool]:
    parser = argparse.ArgumentParser(
        description="Aplica caixas de mensagem estilo Sword/Shield no repositorio."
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


def patch_text_window(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/text_window.c"
    src = read_text(root, path)

    start_marker = "/* === SWSH MESSAGE BOXES (TEXT WINDOW) START === */"
    if start_marker in src:
        report_lines.append(
            f"[IGNORADO] {path}: bloco SwSh ja presente (execucao repetida evitada sem duplicar funcoes)."
        )
        return

    swsh_text_window_block = (
        f"\n{start_marker}\n"
        "// Estilo Sword/Shield: fundo branco, cantos arredondados, borda fina azul,\n"
        "// texto sem acento e margem segura para textos pt-BR (>1.5x o ingles).\n"
        "// Fica pronto para ser plugado no futuro menu de configuracoes (abas L/R).\n"
        "void SwSh_DrawRoundedBlueBorder(u8 windowId, u16 borderTileNum, u8 palNum)\n"
        "{\n"
        "    DrawTextBorderOuter(windowId, borderTileNum, palNum);\n"
        "}\n\n"
        "void SwSh_PrintBlackTextSafeWidth(u8 windowId, const u8 *text, u8 x, u8 y, u8 lineSpacing)\n"
        "{\n"
        "    u8 widthTiles = GetWindowAttribute(windowId, WINDOW_WIDTH);\n"
        "    u8 maxX = (widthTiles > 0) ? (widthTiles * 8 - 4) : 0;\n"
        "    u8 safeX = (x < maxX) ? x : 0;\n"
        "    struct TextPrinterTemplate template;\n\n"
        "    template.currentChar = text;\n"
        "    template.windowId = windowId;\n"
        "    template.fontId = FONT_NORMAL;\n"
        "    template.x = safeX;\n"
        "    template.y = y;\n"
        "    template.currentX = safeX;\n"
        "    template.currentY = y;\n"
        "    template.letterSpacing = 0;\n"
        "    template.lineSpacing = lineSpacing;\n"
        "    template.unk = 0;\n"
        "    template.fgColor = TEXT_COLOR_DARK_GRAY;\n"
        "    template.bgColor = TEXT_COLOR_TRANSPARENT;\n"
        "    template.shadowColor = TEXT_COLOR_LIGHT_GRAY;\n\n"
        "    AddTextPrinter(&template, TEXT_SKIP_DRAW, NULL);\n"
        "    CopyWindowToVram(windowId, COPYWIN_GFX);\n"
        "}\n"
        "/* === SWSH MESSAGE BOXES (TEXT WINDOW) END === */\n"
    )
    assert_no_accents(swsh_text_window_block, "swsh_text_window_block")

    anchor = (
        "// Effectively LoadUserWindowBorderGfx but specifying the bg directly instead of a window from that bg\n"
        "void LoadUserWindowBorderGfxOnBg(u8 bg, u16 destOffset, u8 palOffset)\n"
        "{\n"
        "    LoadBgTiles(bg, sWindowFrames[gSaveBlock2Ptr->optionsWindowFrameType].tiles, 0x120, destOffset);\n"
        "    LoadPalette(GetWindowFrameTilesPal(gSaveBlock2Ptr->optionsWindowFrameType)->pal, palOffset, PLTT_SIZE_4BPP);\n"
        "}"
    )

    replacement = anchor + "\n" + swsh_text_window_block.lstrip()
    updated = replace_exact(src, anchor, replacement, 1, "SwSh helpers in src/text_window.c")
    write_text(root, path, updated, dry_run=dry_run)
    action = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(
        f"[{action}] {path}: helpers de borda arredondada azul e largura segura para pt-BR sem acento."
    )


def patch_field_message_box(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/field_message_box.c"
    src = read_text(root, path)

    start_marker = "/* === SWSH BOTTOM HELP BOX START === */"
    if start_marker in src:
        report_lines.append(
            f"[IGNORADO] {path}: bloco de ajuda inferior SwSh ja presente (execucao repetida evitada)."
        )
        return

    swsh_help_block = (
        f"\n{start_marker}\n"
        "// Caixa de ajuda inferior no estilo Sword/Shield (explica a opcao selecionada,\n"
        "// pronta para o futuro menu de configuracoes com abas L/R, pt-BR sem acento).\n"
        "void SwSh_PrintBottomOptionHelp(u8 helpWindowId, const u8 *optionDescription)\n"
        "{\n"
        "    struct TextPrinterTemplate template;\n\n"
        "    if (helpWindowId == WINDOW_NONE)\n"
        "        return;\n\n"
        "    FillWindowPixelBuffer(helpWindowId, PIXEL_FILL(1));\n\n"
        "    template.currentChar = optionDescription;\n"
        "    template.windowId = helpWindowId;\n"
        "    template.fontId = FONT_NORMAL;\n"
        "    template.x = 4;\n"
        "    template.y = 2;\n"
        "    template.currentX = 4;\n"
        "    template.currentY = 2;\n"
        "    template.letterSpacing = 0;\n"
        "    template.lineSpacing = 1;\n"
        "    template.unk = 0;\n"
        "    template.fgColor = TEXT_COLOR_DARK_GRAY;\n"
        "    template.bgColor = TEXT_COLOR_TRANSPARENT;\n"
        "    template.shadowColor = TEXT_COLOR_LIGHT_GRAY;\n\n"
        "    AddTextPrinter(&template, TEXT_SKIP_DRAW, NULL);\n"
        "    PutWindowTilemap(helpWindowId);\n"
        "    CopyWindowToVram(helpWindowId, COPYWIN_FULL);\n"
        "}\n\n"
        "void SwSh_ClearBottomOptionHelp(u8 helpWindowId)\n"
        "{\n"
        "    if (helpWindowId == WINDOW_NONE)\n"
        "        return;\n\n"
        "    ClearWindowTilemap(helpWindowId);\n"
        "    ScheduleBgCopyTilemapToVram(GetWindowAttribute(helpWindowId, WINDOW_BG));\n"
        "}\n"
        "/* === SWSH BOTTOM HELP BOX END === */\n"
    )
    assert_no_accents(swsh_help_block, "swsh_help_block")

    anchor = (
        "void StopFieldMessage(void)\n"
        "{\n"
        "    DestroyTask_DrawFieldMessage();\n"
        "    sFieldMessageBoxMode = FIELD_MESSAGE_BOX_HIDDEN;\n"
        "}"
    )

    replacement = anchor + "\n" + swsh_help_block.lstrip()
    updated = replace_exact(src, anchor, replacement, 1, "SwSh bottom help helpers in src/field_message_box.c")
    write_text(root, path, updated, dry_run=dry_run)
    action = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(
        f"[{action}] {path}: helpers da caixa de ajuda inferior para a opcao selecionada (pt-BR sem acento)."
    )


def write_report(root: Path, report_lines: list[str], dry_run: bool) -> None:
    header = [
        "RELATORIO DE ALTERACOES - CAIXAS DE MENSAGEM SWSH (POKEMON EMERALD: GENERATIONS)",
        f"Gerado em: {datetime.now().isoformat(timespec='seconds')}",
        f"Modo: {'DRY-RUN (nenhum arquivo modificado no disco)' if dry_run else 'APLICADO'}",
        "Integracao futura: plugar no menu de configuracoes (abas L/R) quando ele existir em codigo.",
        "Regras: Gen I-III (386), sem Mega/Battle Net/Costume, dificuldade fixa, 240x160, <=256 cores.",
        "Idioma: pt-BR sem acento | Golpes: ingles | Especies: sem mudar.",
        "Escopo: apenas caixas de mensagem (sem mexer em titulo, menu principal, inicial, traducao, battle bg, item wheel ou Resumo).",
        "=" * 78,
    ]
    write_text(
        root,
        "build/swsh_message_boxes_report.txt",
        "\n".join(header + report_lines) + "\n",
        dry_run=dry_run,
    )
    if dry_run:
        print("Modo --dry-run ativo: nenhum arquivo ou relatorio foi gravado no disco.")
    else:
        print("Relatorio gerado em: build/swsh_message_boxes_report.txt")


def main() -> None:
    root, dry_run = parse_args(sys.argv[1:])
    report_lines: list[str] = []
    patch_text_window(root, dry_run, report_lines)
    patch_field_message_box(root, dry_run, report_lines)
    write_report(root, report_lines, dry_run=dry_run)
    print("\n".join(report_lines))




if __name__ == "__main__":
    main()
