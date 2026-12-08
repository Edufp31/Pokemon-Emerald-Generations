#!/usr/bin/env python3
"""
Tarefa 1: Evolucoes offline (sem troca) e uso de Surf/Fly sem ensinar HM
nem manter escravo de HM na equipe em Pokemon Emerald: Generations.
Idempotente, com --dry-run real e textos sem acento.

Correcao cacada-bugs 2026-12-08 (BUG-ENH-01): ELECTABUZZ e MAGMAR nao sao
especies de evolucao por troca na Gen III (nao evoluem; as evolucoes sao
Gen IV). A versao anterior os listava em Task1_IsTradeEvolutionSpecies e
fazia Task1_GetOfflineTradeEvolutionTarget devolver a propria especie, o
que fazia Task1_CanEvolveOffline devolver TRUE para "evoluir para si
mesmo". Agora: fora da lista de troca e alvo SPECIES_NONE.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

BEGIN_EVO = "/* === TASK1_OFFLINE_EVOLUTIONS_BEGIN === */"
END_EVO = "/* === TASK1_OFFLINE_EVOLUTIONS_END === */"

BEGIN_HM_FREE = "/* === TASK1_FREE_SURF_FLY_BEGIN === */"
END_HM_FREE = "/* === TASK1_FREE_SURF_FLY_END === */"

OFFLINE_EVO_BLOCK = f"""{BEGIN_EVO}
#ifndef GUARD_TASK1_OFFLINE_EVOLUTIONS_H
#define GUARD_TASK1_OFFLINE_EVOLUTIONS_H

#include "global.h"
#include "constants/items.h" // ITEM_* (global.h nao inclui constants/items.h)

// Escopo estrito: 386 especies (Geracoes I a III), mecanicas de Gen III.
// Permite evoluir especies de troca sem necessidade de troca fisica/link.
static inline bool8 Task1_IsTradeEvolutionSpecies(u16 species)
{{
    switch (species)
    {{
    case SPECIES_KADABRA:
    case SPECIES_MACHOKE:
    case SPECIES_GRAVELER:
    case SPECIES_HAUNTER:
    case SPECIES_POLIWHIRL:
    case SPECIES_SLOWPOKE:
    case SPECIES_ONIX:
    case SPECIES_RHYDON:
    case SPECIES_SEADRA:
    case SPECIES_SCYTHER:
    case SPECIES_PORYGON:
    case SPECIES_CLAMPERL:
        return TRUE;
    default:
        return FALSE;
    }}
}}

static inline u16 Task1_GetOfflineTradeEvolutionTarget(u16 species, u16 heldItem)
{{
    switch (species)
    {{
    case SPECIES_KADABRA:
        return SPECIES_ALAKAZAM;
    case SPECIES_MACHOKE:
        return SPECIES_MACHAMP;
    case SPECIES_GRAVELER:
        return SPECIES_GOLEM;
    case SPECIES_HAUNTER:
        return SPECIES_GENGAR;
    case SPECIES_POLIWHIRL:
        return (heldItem == ITEM_KINGS_ROCK) ? SPECIES_POLITOED : SPECIES_NONE;
    case SPECIES_SLOWPOKE:
        return (heldItem == ITEM_KINGS_ROCK) ? SPECIES_SLOWKING : SPECIES_NONE;
    case SPECIES_ONIX:
        return (heldItem == ITEM_METAL_COAT) ? SPECIES_STEELIX : SPECIES_NONE;
    case SPECIES_RHYDON:
        return SPECIES_NONE; // Gen III estrito: Rhydon nao evolui (sem Protector na Gen III)
    case SPECIES_SEADRA:
        return (heldItem == ITEM_DRAGON_SCALE) ? SPECIES_KINGDRA : SPECIES_NONE;
    case SPECIES_SCYTHER:
        return (heldItem == ITEM_METAL_COAT) ? SPECIES_SCIZOR : SPECIES_NONE;
    case SPECIES_ELECTABUZZ:
    case SPECIES_MAGMAR:
        return SPECIES_NONE; // Gen III estrito: nao evoluem (sem Gen IV)
    case SPECIES_PORYGON:
        return (heldItem == ITEM_UP_GRADE) ? SPECIES_PORYGON2 : SPECIES_NONE;
    case SPECIES_CLAMPERL:
        if (heldItem == ITEM_DEEP_SEA_TOOTH)
            return SPECIES_HUNTAIL;
        if (heldItem == ITEM_DEEP_SEA_SCALE)
            return SPECIES_GOREBYSS;
        return SPECIES_NONE;
    default:
        return SPECIES_NONE;
    }}
}}

static inline bool8 Task1_CanEvolveOffline(u16 species, u8 level, u16 heldItem)
{{
    if (!Task1_IsTradeEvolutionSpecies(species))
        return FALSE;
    if (level < 30)
        return FALSE;
    return (Task1_GetOfflineTradeEvolutionTarget(species, heldItem) != SPECIES_NONE) ? TRUE : FALSE;
}}

#endif // GUARD_TASK1_OFFLINE_EVOLUTIONS_H
{END_EVO}"""

FREE_SURF_FLY_BLOCK = f"""{BEGIN_HM_FREE}
#include "global.h"
// Permite usar Surf e Fly no proprio Pokemon sem exigir o golpe HM ensinado
// e sem precisar manter um Pokemon escravo de HM na equipe.
static inline bool8 Task1_SpeciesCanSurfWithoutHm(u16 species)
{{
    switch (species)
    {{
    case SPECIES_SQUIRTLE:
    case SPECIES_WARTORTLE:
    case SPECIES_BLASTOISE:
    case SPECIES_PSYDUCK:
    case SPECIES_GOLDUCK:
    case SPECIES_POLIWAG:
    case SPECIES_POLIWHIRL:
    case SPECIES_POLIWRATH:
    case SPECIES_POLITOED:
    case SPECIES_TENTACOOL:
    case SPECIES_TENTACRUEL:
    case SPECIES_SLOWPOKE:
    case SPECIES_SLOWBRO:
    case SPECIES_SLOWKING:
    case SPECIES_SEEL:
    case SPECIES_DEWGONG:
    case SPECIES_SHELLDER:
    case SPECIES_CLOYSTER:
    case SPECIES_KRABBY:
    case SPECIES_KINGLER:
    case SPECIES_HORSEA:
    case SPECIES_SEADRA:
    case SPECIES_KINGDRA:
    case SPECIES_GOLDEEN:
    case SPECIES_SEAKING:
    case SPECIES_STARYU:
    case SPECIES_STARMIE:
    case SPECIES_LAPRAS:
    case SPECIES_VAPOREON:
    case SPECIES_OMANYTE:
    case SPECIES_OMASTAR:
    case SPECIES_KABUTO:
    case SPECIES_KABUTOPS:
    case SPECIES_TOTODILE:
    case SPECIES_CROCONAW:
    case SPECIES_FERALIGATR:
    case SPECIES_CHINCHOU:
    case SPECIES_LANTURN:
    case SPECIES_MARILL:
    case SPECIES_AZUMARILL:
    case SPECIES_WOOPER:
    case SPECIES_QUAGSIRE:
    case SPECIES_QWILFISH:
    case SPECIES_CORSOLA:
    case SPECIES_REMORAID:
    case SPECIES_OCTILLERY:
    case SPECIES_MANTINE:
    case SPECIES_SUICUNE:
    case SPECIES_MUDKIP:
    case SPECIES_MARSHTOMP:
    case SPECIES_SWAMPERT:
    case SPECIES_LOMBRE:
    case SPECIES_LUDICOLO:
    case SPECIES_WINGULL:
    case SPECIES_PELIPPER:
    case SPECIES_CARVANHA:
    case SPECIES_SHARPEDO:
    case SPECIES_WAILMER:
    case SPECIES_WAILORD:
    case SPECIES_BARBOACH:
    case SPECIES_WHISCASH:
    case SPECIES_CORPHISH:
    case SPECIES_CRAWDAUNT:
    case SPECIES_FEEBAS:
    case SPECIES_MILOTIC:
    case SPECIES_SPHEAL:
    case SPECIES_SEALEO:
    case SPECIES_WALREIN:
    case SPECIES_CLAMPERL:
    case SPECIES_HUNTAIL:
    case SPECIES_GOREBYSS:
    case SPECIES_RELICANTH:
    case SPECIES_LUVDISC:
    case SPECIES_KYOGRE:
        return TRUE;
    default:
        return FALSE;
    }}
}}

static inline bool8 Task1_SpeciesCanFlyWithoutHm(u16 species)
{{
    switch (species)
    {{
    case SPECIES_CHARIZARD:
    case SPECIES_PIDGEY:
    case SPECIES_PIDGEOTTO:
    case SPECIES_PIDGEOT:
    case SPECIES_SPEAROW:
    case SPECIES_FEAROW:
    case SPECIES_FARFETCHD:
    case SPECIES_DODUO:
    case SPECIES_DODRIO:
    case SPECIES_AERODACTYL:
    case SPECIES_ARTICUNO:
    case SPECIES_ZAPDOS:
    case SPECIES_MOLTRES:
    case SPECIES_DRAGONITE:
    case SPECIES_MEW:
    case SPECIES_HOOTHOOT:
    case SPECIES_NOCTOWL:
    case SPECIES_NATU:
    case SPECIES_XATU:
    case SPECIES_CROBAT:
    case SPECIES_DELIBIRD:
    case SPECIES_SKARMORY:
    case SPECIES_LUGIA:
    case SPECIES_HO_OH:
    case SPECIES_TAILLOW:
    case SPECIES_SWELLOW:
    case SPECIES_WINGULL:
    case SPECIES_PELIPPER:
    case SPECIES_NINJASK:
    case SPECIES_TROPIUS:
    case SPECIES_ALTARIA:
    case SPECIES_SOLROCK:
    case SPECIES_LUNATONE:
    case SPECIES_CLAYDOL:
    case SPECIES_SALAMENCE:
    case SPECIES_LATIAS:
    case SPECIES_LATIOS:
    case SPECIES_RAYQUAZA:
        return TRUE;
    default:
        return FALSE;
    }}
}}

static inline bool8 Task1_PartyHasFreeSurf(void)
{{
    u8 i;
    for (i = 0; i < PARTY_SIZE; i++)
    {{
        u16 species = GetMonData(&gPlayerParty[i], MON_DATA_SPECIES);
        if (species != SPECIES_NONE && !GetMonData(&gPlayerParty[i], MON_DATA_IS_EGG))
        {{
            if (Task1_SpeciesCanSurfWithoutHm(species))
                return TRUE;
        }}
    }}
    return FALSE;
}}

static inline bool8 Task1_PartyHasFreeFly(void)
{{
    u8 i;
    for (i = 0; i < PARTY_SIZE; i++)
    {{
        u16 species = GetMonData(&gPlayerParty[i], MON_DATA_SPECIES);
        if (species != SPECIES_NONE && !GetMonData(&gPlayerParty[i], MON_DATA_IS_EGG))
        {{
            if (Task1_SpeciesCanFlyWithoutHm(species))
                return TRUE;
        }}
    }}
    return FALSE;
}}
{END_HM_FREE}"""


def _upsert_block(content: str, begin: str, end: str, block: str) -> tuple[str, bool]:
    if begin in content and end in content:
        pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), flags=re.DOTALL)
        updated, count = pattern.subn(block, content, count=1)
        return updated, (count > 0 and updated != content)
    sep = "\n\n" if content and not content.endswith("\n\n") else ("\n" if content and not content.endswith("\n") else "")
    return content + sep + block + "\n", True
def run_task1(root_dir: Path, evo_rel: str, hm_free_rel: str, dry_run: bool) -> dict[str, str]:
    targets = [
        (root_dir / evo_rel, BEGIN_EVO, END_EVO, OFFLINE_EVO_BLOCK),
        (root_dir / hm_free_rel, BEGIN_HM_FREE, END_HM_FREE, FREE_SURF_FLY_BLOCK),
    ]
    report: dict[str, str] = {}

    for path, begin, end, block in targets:
        original = path.read_text(encoding="utf-8") if path.exists() else ""
        updated, changed = _upsert_block(original, begin, end, block)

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
    parser = argparse.ArgumentParser(description="Aplica Tarefa 1 (evolucoes offline e Surf/Fly sem HM).")
    parser.add_argument("--root", default=".", help="Diretorio raiz do projeto")
    parser.add_argument("--evo-file", default="include/task1_offline_evolutions.h")
    parser.add_argument("--hm-free-file", default="src/task1_free_surf_fly.c")
    parser.add_argument("--dry-run", action="store_true", help="Mostra diff sem gravar")
    args = parser.parse_args()

    report = run_task1(Path(args.root).resolve(), args.evo_file, args.hm_free_file, args.dry_run)
    for k, v in report.items():
        print(f"[{v}] {k}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())