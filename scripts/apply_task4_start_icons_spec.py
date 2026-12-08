#!/usr/bin/env python3
"""
Tarefa 4: Especificacao e manifesto idempotente dos 8 icones 32x32 estilo
Sword/Shield em PNG transparente para o menu Start:
DEX, PKMN, BOLSA, POKENAV, TREIN., SALVAR, OPCOES e SAIR.
Com --dry-run real e textos sem acento.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

BEGIN_ICONS = "/* === TASK4_START_MENU_ICONS_32X32_BEGIN === */"
END_ICONS = "/* === TASK4_START_MENU_ICONS_32X32_END === */"

START_MENU_ICONS = [
    ("DEX",     "graphics/start_menu_swsh/icon_dex_32x32.png",     "Icone de Pokedex estilo Sword/Shield, 32x32, fundo transparente"),
    ("PKMN",    "graphics/start_menu_swsh/icon_pkmn_32x32.png",    "Icone de equipe Pokemon estilo Sword/Shield, 32x32, fundo transparente"),
    ("BOLSA",   "graphics/start_menu_swsh/icon_bag_32x32.png",     "Icone de mochila/bolsa estilo Sword/Shield, 32x32, fundo transparente"),
    ("POKENAV", "graphics/start_menu_swsh/icon_pokenav_32x32.png", "Icone de PokeNav estilo Sword/Shield, 32x32, fundo transparente"),
    ("TREIN.",  "graphics/start_menu_swsh/icon_trainer_32x32.png", "Icone de cartao de treinador estilo Sword/Shield, 32x32, fundo transparente"),
    ("SALVAR",  "graphics/start_menu_swsh/icon_save_32x32.png",    "Icone de salvar jogo estilo Sword/Shield, 32x32, fundo transparente"),
    ("OPCOES",  "graphics/start_menu_swsh/icon_options_32x32.png", "Icone de opcoes/engrenagem estilo Sword/Shield, 32x32, fundo transparente"),
    ("SAIR",    "graphics/start_menu_swsh/icon_exit_32x32.png",    "Icone de sair/porta estilo Sword/Shield, 32x32, fundo transparente"),
]


def build_icons_header() -> str:
    entries = []
    for idx, (label, asset_path, _) in enumerate(START_MENU_ICONS):
        entries.append(
            f'    [{idx}] = {{ .label = _("{label}"), .assetPath = "{asset_path}", .width = 32, .height = 32, .transparentPng = TRUE }},'
        )
    body = "\n".join(entries)
    return (
        f"{BEGIN_ICONS}\n"
        "#ifndef GUARD_TASK4_START_MENU_ICONS_H\n"
        "#define GUARD_TASK4_START_MENU_ICONS_H\n\n"
        '#include "global.h"\n\n'
        "// 8 icones 32x32 PNG transparente estilo Sword/Shield (sem acento).\n"
        "#define TASK4_START_ICON_WIDTH  32\n"
        "#define TASK4_START_ICON_HEIGHT 32\n"
        "#define TASK4_START_ICON_COUNT  8\n\n"
        "struct Task4StartMenuIconEntry\n"
        "{\n"
        "    const u8 *label;\n"
        "    const char *assetPath;\n"
        "    u8 width;\n"
        "    u8 height;\n"
        "    bool8 transparentPng;\n"
        "};\n\n"
        "// Tabela em escopo de arquivo (cacada de bugs 2026-12-08, achado D6):\n"
        "// static const dentro de funcao e o padrao da #72; em escopo de\n"
        "// arquivo ela vai para .rodata.\n"
        "static const struct Task4StartMenuIconEntry sIcons[TASK4_START_ICON_COUNT] =\n"
        "{\n"
        f"{body}\n"
        "};\n\n"
        "static inline const struct Task4StartMenuIconEntry *Task4_GetStartMenuIcons(void)\n"
        "{\n"
        "    return sIcons;\n"
        "}\n\n"
        "#endif // GUARD_TASK4_START_MENU_ICONS_H\n"
        f"{END_ICONS}"
    )
def _upsert_block(content: str, begin: str, end: str, block: str) -> tuple[str, bool]:
    clean_block = block.strip("\r\n")
    if begin in content and end in content:
        pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), flags=re.DOTALL)
        updated, count = pattern.subn(lambda _: clean_block, content, count=1)
        return updated, (count > 0 and updated != content)
    if not content:
        return clean_block + "\n", True
    prefix = content if content.endswith("\n\n") else (content + "\n" if content.endswith("\n") else content + "\n\n")
    return prefix + clean_block + "\n", True


def run_task4(root_dir: Path, out_rel: str, dry_run: bool) -> dict[str, str]:
    path = root_dir / out_rel
    original = path.read_text(encoding="utf-8") if path.exists() else ""
    updated, changed = _upsert_block(original, BEGIN_ICONS, END_ICONS, build_icons_header())

    if not changed:
        return {str(path): "UNCHANGED (idempotente)"}

    if dry_run:
        diff = "".join(
            difflib.unified_diff(
                original.splitlines(keepends=True),
                updated.splitlines(keepends=True),
                fromfile=f"a/{path.as_posix()}",
                tofile=f"b/{path.as_posix()}",
            )
        )
        print(diff)
        return {str(path): "DRY-RUN (pendente)"}

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(updated, encoding="utf-8")
    return {str(path): "UPDATED"}


def main() -> int:
    parser = argparse.ArgumentParser(description="Aplica Tarefa 4 (especificacao dos 8 icones 32x32).")
    parser.add_argument("--root", default=".")
    parser.add_argument("--out-file", default="include/task4_start_menu_icons.h")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    report = run_task4(Path(args.root).resolve(), args.out_file, args.dry_run)
    for k, v in report.items():
        print(f"[{v}] {k}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())