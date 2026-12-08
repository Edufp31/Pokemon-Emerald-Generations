#!/usr/bin/env python3
"""Fix the Birch intro Pokemon in Pokemon Emerald: Generations (v1.4).

Bug: on the Birch intro (new game), the Pokemon shown next to Birch is
a Lotad. Eduardo wants Charmander there instead.

Root cause (vanilla Modern Emerald code, unchanged by the v1.2 chain):
the intro mon is species-driven, in src/main_menu.c at exactly two
sites, both SPECIES_LOTAD:

- NewGameBirchSpeech_CreateLotadSprite (src/main_menu.c, upstream
  line 2008): CreateMonPicSprite_Affine(SPECIES_LOTAD, ...) builds the
  sprite that stands next to Birch on the platform.
- Task_NewGameBirchSpeechSub_InitPokeBall (src/main_menu.c, upstream
  line 1409): CreatePokeballSpriteToReleaseMon(..., SPECIES_LOTAD)
  stores the species in the sprite (sSpecies), which the ball-release
  task uses for the cry (src/pokeball.c, Task_PlayCryWhenReleasedFromBall).

Fix: change both sites to SPECIES_CHARMANDER and nothing else. The
Lotad-named identifiers (function name, tLotadSpriteId, task names)
are kept on purpose: renaming them would touch dozens of sites for no
behavioural gain. A marker comment records the change in the file.

Scope / safety:
- The intro mon is used only inside the Birch speech tasks in
  src/main_menu.c. It does not affect the rescue battle on Route 101
  (Modern Emerald: Birch is chased by a Zigzagoon object event; the
  battle uses the starter the player picks, via CB2_GiveStarter in
  src/battle_setup.c) and does not affect any wild encounter, the
  starter selection, or the save layout.
- Charmander's front sprite (40x40, y_offset 12) is almost the same
  size as Lotad's (48x40, y_offset 14), so it sits on the same spot
  next to Birch (created at 100, 0x4B). Confirm on mGBA.
- No accents in added strings; species names are unchanged.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

MARKER = "// EDUFIX_BIRCH_CHARMANDER"

BALL_OLD = (
    "    CreatePokeballSpriteToReleaseMon(spriteId, "
    "gSprites[spriteId].oam.paletteNum, 112, 58, 0, 0, 32, "
    "PALETTES_BG, SPECIES_LOTAD);"
)
BALL_NEW = (
    "    CreatePokeballSpriteToReleaseMon(spriteId, "
    "gSprites[spriteId].oam.paletteNum, 112, 58, 0, 0, 32, "
    "PALETTES_BG, SPECIES_CHARMANDER);"
)

SPRITE_OLD = """static u8 NewGameBirchSpeech_CreateLotadSprite(u8 x, u8 y)
{
    return CreateMonPicSprite_Affine(SPECIES_LOTAD, SHINY_ODDS, 0, MON_PIC_AFFINE_FRONT, x, y, 14, TAG_NONE);
}"""

SPRITE_NEW = """// EDUFIX_BIRCH_CHARMANDER: the Pokemon shown next to Birch in the
// intro is Charmander, not Lotad (Generations v1.4). Species-driven:
// this sprite and the Pokeball release below both use the species.
// The Lotad-named function/task identifiers are kept on purpose.
static u8 NewGameBirchSpeech_CreateLotadSprite(u8 x, u8 y)
{
    return CreateMonPicSprite_Affine(SPECIES_CHARMANDER, SHINY_ODDS, 0, MON_PIC_AFFINE_FRONT, x, y, 14, TAG_NONE);
}"""


def parse_args(argv: list[str]) -> tuple[Path, bool]:
    parser = argparse.ArgumentParser(
        description="Change the Birch intro Pokemon from Lotad to Charmander."
    )
    parser.add_argument(
        "--repo",
        default=None,
        help="Repository root (default: current directory)",
    )
    parser.add_argument(
        "repo_path",
        nargs="?",
        default=None,
        help="Repository root (positional, same as --repo)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would change without modifying any file",
    )
    args = parser.parse_args(argv)
    repo_arg = args.repo or args.repo_path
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


def replace_or_already_applied(
    content: str, old: str, new: str, label: str, report_lines: list[str]
) -> str:
    """Strict replace, except: if the new text is already there and the
    old text is gone, that site counts as already applied (re-run safe)
    instead of failing. Any other mismatch fails loudly."""
    found_old = content.count(old)
    if found_old == 1:
        report_lines.append(f"[OK] {label}: applied.")
        return content.replace(old, new)
    if found_old == 0 and content.count(new) == 1:
        report_lines.append(f"[SKIP] {label}: already applied.")
        return content
    raise SystemExit(
        f"Patch safety check failed for {label}: expected 1 occurrence of the "
        f"old text, found {found_old} (and {content.count(new)} of the new text)"
    )


def assert_no_accents(text: str, label: str) -> None:
    forbidden = set("áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇ")
    found = sorted(ch for ch in text if ch in forbidden)
    if found:
        raise SystemExit(f"Accent check failed for {label}: found {''.join(found)}")


def patch_birch_charmander(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/main_menu.c"
    src = read_text(root, path)

    if MARKER in src:
        report_lines.append(
            f"[SKIP] {path}: {MARKER} already present, nothing to do."
        )
        return

    assert_no_accents(SPRITE_NEW, "Charmander intro comment")
    src = replace_or_already_applied(
        src, BALL_OLD, BALL_NEW,
        "Pokeball release species Lotad -> Charmander",
        report_lines,
    )
    src = replace_or_already_applied(
        src, SPRITE_OLD, SPRITE_NEW,
        "Intro sprite species Lotad -> Charmander",
        report_lines,
    )
    write_text(root, path, src, dry_run)
    if dry_run:
        report_lines.append(
            f"[DRY-RUN] {path}: would change both SPECIES_LOTAD sites to SPECIES_CHARMANDER."
        )


def write_report(root: Path, report_lines: list[str], dry_run: bool) -> None:
    header = [
        "RELATORIO - BIRCH INTRO: LOTAD -> CHARMANDER (POKEMON EMERALD: GENERATIONS v1.4)",
        f"Gerado em: {datetime.now().isoformat(timespec='seconds')}",
        f"Modo: {'DRY-RUN (nenhum arquivo modificado no disco)' if dry_run else 'APLICADO'}",
        "Escopo: apenas src/main_menu.c, dois sites (sprite do intro e release da Pokebola).",
        "Sem mudanca em batalha de resgate (Route 101), selecao de inicial, encontros ou save.",
        "Idioma: pt-BR sem acento | Especies: sem mudar (apenas troca de especie do intro).",
        "=" * 78,
    ]
    write_text(
        root,
        "build/edu_fix_birch_charmander_report.txt",
        "\n".join(header + report_lines) + "\n",
        dry_run=dry_run,
    )
    if dry_run:
        print("Modo --dry-run ativo: nenhum arquivo ou relatorio foi gravado no disco.")
    else:
        print("Relatorio gerado em: build/edu_fix_birch_charmander_report.txt")


def main() -> None:
    root, dry_run = parse_args(sys.argv[1:])
    report_lines: list[str] = []
    patch_birch_charmander(root, dry_run, report_lines)
    write_report(root, report_lines, dry_run=dry_run)
    print("\n".join(report_lines))


if __name__ == "__main__":
    main()
