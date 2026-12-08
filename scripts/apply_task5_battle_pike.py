#!/usr/bin/env python3
"""
Tarefa 5: Desenho em codigo (regras e falas em pt-BR sem acento) da Battle Pike
para Pokemon Emerald: Generations, pronta para virar logica completa.
Idempotente e com --dry-run real.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

BEGIN_PIKE = "/* === TASK5_BATTLE_PIKE_DESIGN_BEGIN === */"
END_PIKE = "/* === TASK5_BATTLE_PIKE_DESIGN_END === */"

BATTLE_PIKE_BLOCK = f"""{BEGIN_PIKE}
#ifndef GUARD_TASK5_BATTLE_PIKE_H
#define GUARD_TASK5_BATTLE_PIKE_H

#include "global.h"

// Battle Pike - regras e falas em pt-BR sem acento (Gen III, 386 especies).
#define TASK5_PIKE_MAX_ROOMS 10

enum Task5PikeRoomType
{{
    PIKE_ROOM_TRAINER_BATTLE = 0,
    PIKE_ROOM_WILD_BATTLE,
    PIKE_ROOM_STATUS_OR_HEAL,
    PIKE_ROOM_CLEAR_PATH,
    PIKE_ROOM_COUNT
}};

static const u8 sTask5PikeText_Welcome[]   = _("BEM-VINDO A BATTLE PIKE! ESCOLHA SEU CAMINHO COM ATENCAO.");
static const u8 sTask5PikeText_GuideHint[] = _("A GUIA OBSERVA OS SINAIS DAS PROXIMAS SALAS.");
static const u8 sTask5PikeText_Trainer[]   = _("UMA BATALHA AGUARDA ATRAS DESTA PORTA. PREPARE-SE!");
static const u8 sTask5PikeText_Clear[]     = _("A SALA ESTA CALMA. VOCE PODE SEGUIR EM FRENTE.");
static const u8 sTask5PikeText_Special[]   = _("CUIDADO: EFEITO ESPECIAL ATIVO NESTA SALA.");
static const u8 sTask5PikeText_Cleared[]   = _("PARABENS! VOCE COMPLETOU O PERCURSO DA BATTLE PIKE.");

static inline bool8 Task5_PikeCanAdvanceRoom(u8 currentRoom, u8 totalRooms)
{{
    if (totalRooms == 0 || totalRooms > TASK5_PIKE_MAX_ROOMS)
        return FALSE;
    return (currentRoom < totalRooms) ? TRUE : FALSE;
}}

#endif // GUARD_TASK5_BATTLE_PIKE_H
{END_PIKE}"""
def _upsert_block(content: str, begin: str, end: str, block: str) -> tuple[str, bool]:
    if begin in content and end in content:
        pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), flags=re.DOTALL)
        updated, count = pattern.subn(block, content, count=1)
        return updated, (count > 0 and updated != content)
    sep = "\n\n" if content and not content.endswith("\n\n") else ("\n" if content and not content.endswith("\n") else "")
    return content + sep + block + "\n", True


def run_task5(root_dir: Path, out_rel: str, dry_run: bool) -> dict[str, str]:
    path = root_dir / out_rel
    original = path.read_text(encoding="utf-8") if path.exists() else ""
    updated, changed = _upsert_block(original, BEGIN_PIKE, END_PIKE, BATTLE_PIKE_BLOCK)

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
    parser = argparse.ArgumentParser(description="Aplica Tarefa 5 (desenho Battle Pike em pt-BR sem acento).")
    parser.add_argument("--root", default=".")
    parser.add_argument("--out-file", default="include/task5_battle_pike.h")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    report = run_task5(Path(args.root).resolve(), args.out_file, args.dry_run)
    for k, v in report.items():
        print(f"[{v}] {k}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())