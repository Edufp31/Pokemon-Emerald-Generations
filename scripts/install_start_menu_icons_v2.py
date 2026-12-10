#!/usr/bin/env python3
"""Install the 9 SwSh Start-menu icons (32x32, 16 colours, transparent) into
the built tree at the paths the Task 4 manifest names
(include/task4_start_menu_icons.h).

This step places FILES ONLY. Nothing in the engine draws the icons yet: the
fixed Start-menu script draws labels only, and the Task 4 header is a
spec/manifest that nothing includes. A later wiring step must add the sprite
loading/drawing code to src/start_menu.c before the icons appear in-game.
Do NOT claim the icons show in-game from this step alone.

Source: assets/edu_start_menu_icons/icone_*.png (committed 16-colour PNGs).
Destination: <upstream>/graphics/start_menu_swsh/icon_*_32x32.png, renamed to
the manifest's names (bolsa -> bag, trein -> trainer, salvar -> save,
opcoes -> options, sair -> exit).

Idempotent: a destination file with identical bytes is SKIPPED, never
rewritten. --dry-run reports without writing. No Pillow needed (PNG size is
read from the IHDR chunk with struct).

Usage:
  python3 install_start_menu_icons_v2.py [--root <upstream>] [--assets <assets/edu_start_menu_icons>] [--dry-run]
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

ICONS = [
    ("icone_dex.png", "icon_dex_32x32.png"),
    ("icone_pkmn.png", "icon_pkmn_32x32.png"),
    ("icone_bolsa.png", "icon_bag_32x32.png"),
    ("icone_pokenav.png", "icon_pokenav_32x32.png"),
    ("icone_trein.png", "icon_trainer_32x32.png"),
    ("icone_salvar.png", "icon_save_32x32.png"),
    ("icone_opcoes.png", "icon_options_32x32.png"),
    ("icone_sair.png", "icon_exit_32x32.png"),
    ("icone_historia.png", "icon_story_32x32.png"),
]

# v2: 9o icone, HISTORIA (Bug 01 da 1.7). A v1 instalava 8; a v2 instala 9.
# O PNG icone_historia.png (livro aberto, 12 cores) vai para
# graphics/start_menu_swsh/icon_story_32x32.png.

DEST_SUBDIR = Path("graphics/start_menu_swsh")


def png_size(data: bytes) -> tuple[int, int]:
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Install Start-menu icons into the built tree (files only, no drawing code)."
    )
    ap.add_argument("--root", type=Path, default=Path("."),
                    help="Upstream pokeemerald root (default: current directory).")
    ap.add_argument("--assets", type=Path, default=None,
                    help="Assets dir (default: <repo>/assets/edu_start_menu_icons).")
    ap.add_argument("--dry-run", action="store_true",
                    help="Report what would change without writing.")
    args = ap.parse_args()

    assets = args.assets
    if assets is None:
        # Script lives in <repo>/scripts; assets live in <repo>/assets.
        assets = Path(__file__).resolve().parent.parent / "assets" / "edu_start_menu_icons"
    if not assets.is_dir():
        print(f"[ERRO] pasta de icones nao encontrada: {assets}", file=sys.stderr)
        return 1

    dest_dir = args.root / DEST_SUBDIR
    installed = 0
    skipped = 0
    for src_name, dest_name in ICONS:
        src = assets / src_name
        if not src.is_file():
            print(f"[ERRO] icone ausente: {src}", file=sys.stderr)
            return 1
        data = src.read_bytes()
        try:
            w, h = png_size(data)
        except ValueError:
            print(f"[ERRO] {src} nao e um PNG valido.", file=sys.stderr)
            return 1
        if (w, h) != (32, 32):
            print(f"[ERRO] {src} tem {w}x{h}, esperado 32x32.", file=sys.stderr)
            return 1
        dest = dest_dir / dest_name
        if dest.is_file() and dest.read_bytes() == data:
            print(f"[SKIP] {dest} ja instalado (identico).")
            skipped += 1
            continue
        if args.dry_run:
            print(f"[DRY-RUN] instalaria {dest} ({len(data)} bytes).")
            installed += 1
            continue
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        print(f"[OK] instalado {dest} ({len(data)} bytes).")
        installed += 1

    if args.dry_run:
        print(f"[DRY-RUN] {installed} icones seriam instalados, {skipped} ja instalados (SKIP).")
    else:
        print(f"[OK] {installed} icones instalados, {skipped} ja instalados (SKIP).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
