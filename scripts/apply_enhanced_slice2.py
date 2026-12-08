#!/usr/bin/env python3
"""
Aplica a Fatia 2 do Enhanced Emerald (encontros unificados 386 Gen I-III,
Feebas em pontos fixos sem dia/noite e HMs por insignia + Flash automatico)
de forma idempotente, com --dry-run real.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

MARKER_ENCOUNTERS_BEGIN = "/* === ENHANCED_FATIA2_ENCOUNTERS_BEGIN === */"
MARKER_ENCOUNTERS_END = "/* === ENHANCED_FATIA2_ENCOUNTERS_END === */"

MARKER_FEEBAS_BEGIN = "/* === ENHANCED_FATIA2_FEEBAS_BEGIN === */"
MARKER_FEEBAS_END = "/* === ENHANCED_FATIA2_FEEBAS_END === */"

MARKER_HM_BEGIN = "/* === ENHANCED_FATIA2_HM_BADGE_FLASH_BEGIN === */"
MARKER_HM_END = "/* === ENHANCED_FATIA2_HM_BADGE_FLASH_END === */"

ENCOUNTERS_HEADER_BLOCK = f"""{MARKER_ENCOUNTERS_BEGIN}
#ifndef GUARD_ENHANCED_FATIA2_ENCOUNTERS_H
#define GUARD_ENHANCED_FATIA2_ENCOUNTERS_H

#include "global.h"

// Escopo estrito: 386 especies (Geracoes I a III), mecanicas de Gen III.
// Nao altera dados de golpes nem formato de save.
#define GEN3_MAX_SPECIES 386
#define GEN3_UNIFIED_POOL_SLOTS 12

struct UnifiedEncounterEntry
{{
    u16 species;
    u8 minLevel;
    u8 maxLevel;
    u8 sourceMask; // bit0=Ruby, bit1=Sapphire, bit2=Emerald
}};

struct UnifiedEncounterPool
{{
    u16 mapGroup;
    u16 mapNum;
    u8 slotCount;
    struct UnifiedEncounterEntry entries[GEN3_UNIFIED_POOL_SLOTS];
}};

static inline bool8 EnhancedFat2_IsValidGen3Species(u16 species)
{{
    return (species != SPECIES_NONE && species <= GEN3_MAX_SPECIES);
}}

// Mescla entradas de Ruby, Sapphire e Emerald sem duplicar especies no mesmo pool.
static inline u8 EnhancedFat2_MergeEncounterPools(
    const struct UnifiedEncounterEntry *rubyEntries, u8 rubyCount,
    const struct UnifiedEncounterEntry *sapphireEntries, u8 sapphireCount,
    const struct UnifiedEncounterEntry *emeraldEntries, u8 emeraldCount,
    struct UnifiedEncounterEntry *outPool, u8 maxOut)
{{
    u8 outCount = 0;
    const struct UnifiedEncounterEntry *sources[3] = {{rubyEntries, sapphireEntries, emeraldEntries}};
    const u8 counts[3] = {{rubyCount, sapphireCount, emeraldCount}};
    const u8 masks[3] = {{1, 2, 4}};
    u8 s, i, k;

    if (outPool == NULL || maxOut == 0)
        return 0;

    for (s = 0; s < 3; s++)
    {{
        if (sources[s] == NULL)
            continue;
        for (i = 0; i < counts[s]; i++)
        {{
            u16 sp = sources[s][i].species;
            bool8 merged = FALSE;

            if (!EnhancedFat2_IsValidGen3Species(sp))
                continue;

            for (k = 0; k < outCount; k++)
            {{
                if (outPool[k].species == sp)
                {{
                    outPool[k].sourceMask |= masks[s];
                    if (sources[s][i].minLevel < outPool[k].minLevel)
                        outPool[k].minLevel = sources[s][i].minLevel;
                    if (sources[s][i].maxLevel > outPool[k].maxLevel)
                        outPool[k].maxLevel = sources[s][i].maxLevel;
                    merged = TRUE;
                    break;
                }}
            }}

            if (!merged && outCount < maxOut)
            {{
                outPool[outCount] = sources[s][i];
                outPool[outCount].sourceMask |= masks[s];
                outCount++;
            }}
        }}
    }}

    return outCount;
}}

#endif // GUARD_ENHANCED_FATIA2_ENCOUNTERS_H
{MARKER_ENCOUNTERS_END}"""

FEEBAS_BLOCK = f"""{MARKER_FEEBAS_BEGIN}
#include "global.h"
// Feebas em pontos fixos de pesca na rota padrao (sem depender de dia/noite).
#define ENHANCED_FATIA2_FEEBAS_FIXED_SPOT_COUNT 6

static const s16 sEnhancedFat2_FeebasFixedSpots[ENHANCED_FATIA2_FEEBAS_FIXED_SPOT_COUNT][2] =
{{
    {{  4,  8 }},
    {{ 10, 14 }},
    {{ 16, 22 }},
    {{ 21, 30 }},
    {{ 12, 38 }},
    {{  7, 45 }},
}};

static inline bool8 EnhancedFat2_IsFeebasFixedSpot(s16 x, s16 y)
{{
    u8 i;
    for (i = 0; i < ENHANCED_FATIA2_FEEBAS_FIXED_SPOT_COUNT; i++)
    {{
        if (sEnhancedFat2_FeebasFixedSpots[i][0] == x && sEnhancedFat2_FeebasFixedSpots[i][1] == y)
            return TRUE;
    }}
    return FALSE;
}}

static inline void EnhancedFat2_ApplyFixedFeebasSpots(u16 *outCoords, u8 maxCoords)
{{
    u8 i;
    u8 limit = (maxCoords < ENHANCED_FATIA2_FEEBAS_FIXED_SPOT_COUNT * 2)
        ? maxCoords
        : (u8)(ENHANCED_FATIA2_FEEBAS_FIXED_SPOT_COUNT * 2);

    if (outCoords == NULL)
        return;

    for (i = 0; i < limit; i++)
    {{
        u8 spotIdx = i / 2;
        u8 axis = i % 2;
        outCoords[i] = (u16)sEnhancedFat2_FeebasFixedSpots[spotIdx][axis];
    }}
}}
{MARKER_FEEBAS_END}"""

HM_BLOCK = f"""{MARKER_HM_BEGIN}
#include "global.h"
#include "event_data.h"
// HMs aprendidos por insignia e Flash automatico apos obter a insignia correspondente.
// Nao altera dados de golpes.
enum
{{
    ENH_HM_CUT = 0,
    ENH_HM_FLY,
    ENH_HM_SURF,
    ENH_HM_STRENGTH,
    ENH_HM_FLASH,
    ENH_HM_ROCK_SMASH,
    ENH_HM_WATERFALL,
    ENH_HM_DIVE,
    ENH_HM_COUNT
}};

static inline u16 EnhancedFat2_GetRequiredBadgeFlagForHm(u8 hmId)
{{
    switch (hmId)
    {{
    case ENH_HM_FLASH:
        return FLAG_BADGE02_GET; // Dewford / Brawly
    case ENH_HM_ROCK_SMASH:
        return FLAG_BADGE02_GET;
    case ENH_HM_CUT:
        return FLAG_BADGE03_GET; // Mauville / Wattson
    case ENH_HM_STRENGTH:
        return FLAG_BADGE04_GET; // Lavaridge / Flannery
    case ENH_HM_FLY:
        return FLAG_BADGE06_GET; // Fortree / Winona
    case ENH_HM_SURF:
        return FLAG_BADGE05_GET; // Petalburg / Norman
    case ENH_HM_WATERFALL:
    case ENH_HM_DIVE:
        return FLAG_BADGE08_GET; // Sootopolis / Wallace
    default:
        return FLAG_BADGE01_GET;
    }}
}}

static inline bool8 EnhancedFat2_CanLearnHmByBadge(u8 hmId)
{{
    u16 badgeFlag = EnhancedFat2_GetRequiredBadgeFlagForHm(hmId);
    return FlagGet(badgeFlag) ? TRUE : FALSE;
}}

static inline bool8 EnhancedFat2_ShouldAutoFlash(u8 currentMapLightLevel)
{{
    (void)currentMapLightLevel;
    return FlagGet(FLAG_BADGE02_GET) ? TRUE : FALSE;
}}
{MARKER_HM_END}"""


def _upsert_marked_block(
    content: str,
    begin: str,
    end: str,
    block: str,
    anchor: str | None = None,
) -> tuple[str, bool]:
    if begin in content and end in content:
        pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), flags=re.DOTALL)
        updated, count = pattern.subn(block, content, count=1)
        return updated, (count > 0 and updated != content)

    if anchor and anchor in content:
        return content.replace(anchor, block + "\n\n" + anchor, 1), True

    sep = "\n\n" if content and not content.endswith("\n\n") else ("\n" if content and not content.endswith("\n") else "")
    return content + sep + block + "\n", True
def apply_to_project(
    root_dir: Path,
    encounters_rel: str,
    feebas_rel: str,
    hm_rel: str,
    dry_run: bool,
) -> dict[str, str]:
    targets = [
        ("encounters", root_dir / encounters_rel, ENCOUNTERS_HEADER_BLOCK),
        ("feebas", root_dir / feebas_rel, FEEBAS_BLOCK),
        ("hm", root_dir / hm_rel, HM_BLOCK),
    ]

    report: dict[str, str] = {}

    for key, path, block in targets:
        if key == "encounters":
            begin, end, anchor = MARKER_ENCOUNTERS_BEGIN, MARKER_ENCOUNTERS_END, None
        elif key == "feebas":
            begin, end, anchor = MARKER_FEEBAS_BEGIN, MARKER_FEEBAS_END, None
        else:
            begin, end, anchor = MARKER_HM_BEGIN, MARKER_HM_END, None

        original = path.read_text(encoding="utf-8") if path.exists() else ""
        updated, changed = _upsert_marked_block(original, begin, end, block, anchor)

        if not changed:
            report[str(path)] = "UNCHANGED (idempotente)"
            continue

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
            report[str(path)] = "DRY-RUN (pendente)"
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(updated, encoding="utf-8")
            report[str(path)] = "UPDATED"

    return report


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica Fatia 2 do Enhanced Emerald (encontros, Feebas e HMs) de forma idempotente."
    )
    parser.add_argument(
        "--root",
        default=".",
        help="Diretorio raiz do projeto (padrao: '.')",
    )
    parser.add_argument(
        "--encounters-file",
        default="include/enhanced_fatia2_encounters.h",
        help="Arquivo de saida para encontros unificados (386 Gen I-III)",
    )
    parser.add_argument(
        "--feebas-file",
        default="src/enhanced_fatia2_feebas.c",
        help="Arquivo de saida para pontos fixos de pesca do Feebas",
    )
    parser.add_argument(
        "--hm-file",
        default="src/enhanced_fatia2_hm_flash.c",
        help="Arquivo de saida para HMs por insignia e Flash automatico",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Mostra o diff real sem gravar arquivos no disco",
    )
    args = parser.parse_args()

    root_path = Path(args.root).resolve()
    report = apply_to_project(
        root_dir=root_path,
        encounters_rel=args.encounters_file,
        feebas_rel=args.feebas_file,
        hm_rel=args.hm_file,
        dry_run=args.dry_run,
    )

    for file_path, status in report.items():
        print(f"[{status}] {file_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())