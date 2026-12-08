#!/usr/bin/env python3
"""
Tarefa 3: Balanceamento progressivo dos chefes (Ginasios, Elite dos Quatro
e Campeao) para dificuldade fixa sem seletor, sem inflar niveis:
foco em melhores golpes (em ingles), habilidades e itens de Gen III.
Idempotente, com --dry-run real e textos sem acento.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

BEGIN_BOSS = "/* === TASK3_BOSS_BALANCE_BEGIN === */"
END_BOSS = "/* === TASK3_BOSS_BALANCE_END === */"

BOSS_BALANCE_BLOCK = f"""{BEGIN_BOSS}
#ifndef GUARD_TASK3_BOSS_BALANCE_H
#define GUARD_TASK3_BOSS_BALANCE_H

#include "global.h"

// Dificuldade fixa sem seletor (Gen III, 386 especies).
// Progressao por tier (0 = Ginasio 1 ... 7 = Ginasio 8, 8..11 = Elite dos Quatro, 12 = Campeao).
// Niveis permanecem contidos; o ganho vem de golpes (em ingles), habilidades e itens.
enum Task3BossTier
{{
    BOSS_TIER_GYM_1 = 0,
    BOSS_TIER_GYM_2,
    BOSS_TIER_GYM_3,
    BOSS_TIER_GYM_4,
    BOSS_TIER_GYM_5,
    BOSS_TIER_GYM_6,
    BOSS_TIER_GYM_7,
    BOSS_TIER_GYM_8,
    BOSS_TIER_E4_1,
    BOSS_TIER_E4_2,
    BOSS_TIER_E4_3,
    BOSS_TIER_E4_4,
    BOSS_TIER_CHAMPION,
    BOSS_TIER_COUNT
}};

struct Task3BossTuningProfile
{{
    u8 tier;
    s8 levelDeltaCap;        // Mantido baixo (0 a +2) para nao inflar niveis
    bool8 enforceOptimalAbility;
    bool8 enforceCompetitiveItem;
    bool8 enforceCoverageMoves;
}};

// Tabela em escopo de arquivo (cacada de bugs 2026-12-08, achado D5):
// static const dentro de funcao e o padrao da #72; em escopo de
// arquivo ela vai para .rodata.
static const struct Task3BossTuningProfile sProfiles[BOSS_TIER_COUNT] =
{{
    [BOSS_TIER_GYM_1]    = {{ BOSS_TIER_GYM_1,    0, TRUE,  TRUE,  TRUE }},
    [BOSS_TIER_GYM_2]    = {{ BOSS_TIER_GYM_2,    0, TRUE,  TRUE,  TRUE }},
    [BOSS_TIER_GYM_3]    = {{ BOSS_TIER_GYM_3,    1, TRUE,  TRUE,  TRUE }},
    [BOSS_TIER_GYM_4]    = {{ BOSS_TIER_GYM_4,    1, TRUE,  TRUE,  TRUE }},
    [BOSS_TIER_GYM_5]    = {{ BOSS_TIER_GYM_5,    1, TRUE,  TRUE,  TRUE }},
    [BOSS_TIER_GYM_6]    = {{ BOSS_TIER_GYM_6,    1, TRUE,  TRUE,  TRUE }},
    [BOSS_TIER_GYM_7]    = {{ BOSS_TIER_GYM_7,    2, TRUE,  TRUE,  TRUE }},
    [BOSS_TIER_GYM_8]    = {{ BOSS_TIER_GYM_8,    2, TRUE,  TRUE,  TRUE }},
    [BOSS_TIER_E4_1]     = {{ BOSS_TIER_E4_1,     2, TRUE,  TRUE,  TRUE }},
    [BOSS_TIER_E4_2]     = {{ BOSS_TIER_E4_2,     2, TRUE,  TRUE,  TRUE }},
    [BOSS_TIER_E4_3]     = {{ BOSS_TIER_E4_3,     2, TRUE,  TRUE,  TRUE }},
    [BOSS_TIER_E4_4]     = {{ BOSS_TIER_E4_4,     2, TRUE,  TRUE,  TRUE }},
    [BOSS_TIER_CHAMPION] = {{ BOSS_TIER_CHAMPION, 2, TRUE,  TRUE,  TRUE }},
}};

static inline const struct Task3BossTuningProfile *Task3_GetBossTuning(u8 tier)
{{

    if (tier >= BOSS_TIER_COUNT)
        return &sProfiles[BOSS_TIER_CHAMPION];
    return &sProfiles[tier];
}}

#endif // GUARD_TASK3_BOSS_BALANCE_H
{END_BOSS}"""

def _upsert_block(content: str, begin: str, end: str, block: str) -> tuple[str, bool]:
    if begin in content and end in content:
        pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), flags=re.DOTALL)
        updated, count = pattern.subn(block, content, count=1)
        return updated, (count > 0 and updated != content)
    sep = "\n\n" if content and not content.endswith("\n\n") else ("\n" if content and not content.endswith("\n") else "")
    return content + sep + block + "\n", True
def run_task3(root_dir: Path, out_rel: str, dry_run: bool) -> dict[str, str]:
    path = root_dir / out_rel
    original = path.read_text(encoding="utf-8") if path.exists() else ""
    updated, changed = _upsert_block(original, BEGIN_BOSS, END_BOSS, BOSS_BALANCE_BLOCK)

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
    parser = argparse.ArgumentParser(description="Aplica Tarefa 3 (balanceamento progressivo de chefes).")
    parser.add_argument("--root", default=".")
    parser.add_argument("--out-file", default="include/task3_boss_balance.h")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    report = run_task3(Path(args.root).resolve(), args.out_file, args.dry_run)
    for k, v in report.items():
        print(f"[{v}] {k}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())