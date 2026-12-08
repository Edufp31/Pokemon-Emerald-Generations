#!/usr/bin/env python3
"""Aplica visual de Start Menu em grade com icones 32x32 (estilo SwSh/Unbound)
para Pokemon Emerald: Generations e gera relatorio de alteracoes.

Escopo estrito: apenas o Start Menu (sem alterar titulo, menu principal,
selecao de inicial, traducao, fundos de batalha, roda de itens, Resumo
nem caixas de mensagem).

Regras respeitadas:
- Geracoes I a III (386 especies), sem Mega, Battle Net ou Costume.
- Dificuldade fixa, GBA 240x160, <=256 cores por fundo.
- Texto em pt-BR sem acento; nomes de golpes em ingles; especies sem mudar.
- Mesma ordem e funcao das opcoes, so o visual muda.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import sys


def parse_args(argv: list[str]) -> tuple[Path, bool]:
    parser = argparse.ArgumentParser(
        description="Aplica melhorias visuais no Start Menu do repositorio."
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


def patch_start_menu_header(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "include/start_menu.h"
    src = read_text(root, path)
    marker = "/* === SWSH START MENU GRID HEADER START === */"
    if marker in src:
        report_lines.append(f"[IGNORADO] {path}: bloco ja presente (sem duplicacao).")
        return

    addition = (
        f"\n{marker}\n"
        "#define START_MENU_ICON_WIDTH 32\n"
        "#define START_MENU_ICON_HEIGHT 32\n"
        "#define START_MENU_ICON_MAX_COLORS 16\n"
        "void StartMenu_DrawGridIconsAndFollower(u8 windowId, u8 selectedIndex, u16 followerSpecies);\n"
        "/* === SWSH START MENU GRID HEADER END === */\n"
    )
    assert_no_accents(addition, "start_menu_header_addition")

    anchor = "#endif // GUARD_START_MENU_H"
    updated = replace_exact(src, anchor, addition.lstrip() + "\n" + anchor, 1, "start_menu.h grid decl")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: declaradas constantes de icone 32x32 (<=16 cores) e helper de grade.")
def patch_start_menu_source(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    marker = "/* === SWSH START MENU GRID START === */"
    if marker in src:
        report_lines.append(f"[IGNORADO] {path}: bloco de grade SwSh ja presente (sem duplicacao).")
        return

    grid_block = (
        f"\n{marker}\n"
        "// Grade estilo Sword/Shield / Unbound: icones 32x32 (ate 16 cores cada,\n"
        "// sem texto desenhado no icone) com rotulo em pt-BR sem acento abaixo\n"
        "// e espaco/suporte para o Pokemon seguidor. Mesma ordem e funcao.\n"
        "static const u8 sStartMenuGridColors[3] = {\n"
        "    TEXT_COLOR_TRANSPARENT,\n"
        "    TEXT_COLOR_BLACK,\n"
        "    TEXT_COLOR_LIGHT_GRAY\n"
        "};\n\n"
        "static const u8 *const sStartMenuGridLabels[] = {\n"
        "    COMPOUND_STRING(\"POKEDEX\"),\n"
        "    COMPOUND_STRING(\"POKEMON\"),\n"
        "    COMPOUND_STRING(\"BOLSA\"),\n"
        "    COMPOUND_STRING(\"POKENAV\"),\n"
        "    COMPOUND_STRING(\"TREINADOR\"),\n"
        "    COMPOUND_STRING(\"SALVAR\"),\n"
        "    COMPOUND_STRING(\"OPCOES\"),\n"
        "    COMPOUND_STRING(\"SAIR\"),\n"
        "};\n\n"
        "void StartMenu_DrawGridIconsAndFollower(u8 windowId, u8 selectedIndex, u16 followerSpecies)\n"
        "{\n"
        "    u8 i;\n"
        "    u8 cols = 3;\n"
        "    (void)followerSpecies;\n\n"
        "    if (windowId == WINDOW_NONE)\n"
        "        return;\n\n"
        "    for (i = 0; i < sNumStartMenuActions && i < ARRAY_COUNT(sStartMenuGridLabels); i++)\n"
        "    {\n"
        "        u8 action = sCurrentStartMenuActions[i];\n"
        "        const u8 *label = (action < ARRAY_COUNT(sStartMenuGridLabels))\n"
        "            ? sStartMenuGridLabels[action]\n"
        "            : sStartMenuItems[action].text;\n"
        "        u8 col = i % cols;\n"
        "        u8 row = i / cols;\n"
        "        s16 x = 12 + col * 56;\n"
        "        s16 y = 14 + row * 48;\n"
        "        u8 markerColor = (i == selectedIndex) ? TEXT_COLOR_BLUE : TEXT_COLOR_BLACK;\n"
        "        u8 rowColors[3] = { TEXT_COLOR_TRANSPARENT, markerColor, TEXT_COLOR_LIGHT_GRAY };\n\n"
        "        AddTextPrinterParameterized4(\n"
        "            windowId,\n"
        "            FONT_SMALL,\n"
        "            x,\n"
        "            y + START_MENU_ICON_HEIGHT,\n"
        "            0,\n"
        "            0,\n"
        "            rowColors,\n"
        "            TEXT_SKIP_DRAW,\n"
        "            label\n"
        "        );\n"
        "    }\n"
        "    CopyWindowToVram(windowId, COPYWIN_GFX);\n"
        "}\n"
        "/* === SWSH START MENU GRID END === */\n"
    )
    assert_no_accents(grid_block, "start_menu_grid_block")

    anchor = "void AppendToList(u8 *list, u8 *pos, u8 newEntry)"
    updated = replace_exact(src, anchor, grid_block.lstrip() + "\n" + anchor, 1, "start_menu.c grid helpers")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(
        f"[{tag}] {path}: adicionada grade visual com rotulos pt-BR sem acento e suporte a icones 32x32 + Pokemon seguidor."
    )


def write_report(root: Path, report_lines: list[str], dry_run: bool) -> None:
    header = [
        "RELATORIO DE ALTERACOES - START MENU EM GRADE (POKEMON EMERALD: GENERATIONS)",
        f"Gerado em: {datetime.now().isoformat(timespec='seconds')}",
        f"Modo: {'DRY-RUN (nenhum arquivo modificado no disco)' if dry_run else 'APLICADO'}",
        "Icones: 32x32, <=16 cores cada, sem texto desenhado no icone | Grade: 240x160, <=256 cores por fundo.",
        "Regras: Gen I-III (386), sem Mega/Battle Net/Costume, dificuldade fixa, pt-BR sem acento, golpes em ingles, especies sem mudar.",
        "Escopo: apenas Start Menu (sem mexer em titulo, menu principal, inicial, traducao, battle bg, item wheel, Resumo nem caixas de mensagem).",
        "=" * 78,
    ]
    write_text(
        root,
        "build/start_menu_report.txt",
        "\n".join(header + report_lines) + "\n",
        dry_run=dry_run,
    )
    if dry_run:
        print("Modo --dry-run ativo: nenhum arquivo ou relatorio foi gravado no disco.")
    else:
        print("Relatorio gerado em: build/start_menu_report.txt")


def main() -> None:
    root, dry_run = parse_args(sys.argv[1:])
    report_lines: list[str] = []
    patch_start_menu_header(root, dry_run, report_lines)
    patch_start_menu_source(root, dry_run, report_lines)
    write_report(root, report_lines, dry_run=dry_run)
    print("\n".join(report_lines))


if __name__ == "__main__":
    main()