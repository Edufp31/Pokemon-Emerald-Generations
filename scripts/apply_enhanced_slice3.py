#!/usr/bin/env python3
"""
Aplica a Fatia 3 do Enhanced Emerald (ingressos: INGRESSO EON, MAPA DO MAR ANTIGO,
INGRESSO MISTERIOSO, INGRESSO AURORA; e iniciais de Johto no pos-jogo com Prof. Birch)
de forma idempotente, com --dry-run real e sem inventar falas novas.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

MARKER_TICKETS_BEGIN = "/* === ENHANCED_FATIA3_TICKETS_BEGIN === */"
MARKER_TICKETS_END = "/* === ENHANCED_FATIA3_TICKETS_END === */"

MARKER_JOHTO_BEGIN = "/* === ENHANCED_FATIA3_JOHTO_STARTERS_BEGIN === */"
MARKER_JOHTO_END = "/* === ENHANCED_FATIA3_JOHTO_STARTERS_END === */"

TICKETS_HEADER_BLOCK = f"""{MARKER_TICKETS_BEGIN}
#ifndef GUARD_ENHANCED_FATIA3_TICKETS_H
#define GUARD_ENHANCED_FATIA3_TICKETS_H

#include "global.h"
#include "event_data.h"

// Escopo: 386 especies (Geracoes I a III), mecanicas de Gen III, sem acento.
// Nao altera formato de save e nao inventa falas novas. ATENCAO: os 6 extern
// gEnhancedTicketText_*[] / gEnhancedBirchText_*[] ainda nao tem definicao
// em lugar nenhum — antes de incluir este header em algum .c, alguem precisa
// criar essas falas (nao inventar) ou remover os ponteiros (ver ATENCAO
// (D2, pendente) abaixo).
enum
{{
    ENH_TICKET_EON = 0,          // Mae -> INGRESSO EON
    ENH_TICKET_OLD_SEA_MAP,      // Capitao Stern -> MAPA DO MAR ANTIGO
    ENH_TICKET_MYSTIC,           // Steven -> INGRESSO MISTERIOSO
    ENH_TICKET_AURORA,           // Centro Espacial -> INGRESSO AURORA
    ENH_TICKET_COUNT
}};

struct EnhancedTicketEventConfig
{{
    u8 ticketId;
    u16 itemId;
    u16 givenFlagId;
    const u8 *giverDialoguePtr; // Aponta para fala pronta (nao inventar fala nova)
}};

// Ponteiros externos a serem ligados as falas do projeto/ChatGPT quando
// existirem (hoje sem definicao — ver ATENCAO (D2, pendente) abaixo).
extern const u8 gEnhancedTicketText_MomEon[];
extern const u8 gEnhancedTicketText_SternOldSeaMap[];
extern const u8 gEnhancedTicketText_StevenMystic[];
extern const u8 gEnhancedTicketText_SpaceCenterAurora[];

// Tabela em escopo de arquivo (cacada de bugs 2026-12-08, achado D2):
// static const dentro de funcao e o padrao da #72; em escopo de
// arquivo ela vai para .rodata.
// ATENCAO (D2, pendente): os extern gEnhancedTicketText_*[] e
// gEnhancedBirchText_*[] ainda nao tem definicao em lugar nenhum;
// antes de incluir este header em algum .c, alguem precisa criar
// essas falas (nao inventar) ou remover os ponteiros.
static const struct EnhancedTicketEventConfig sTicketConfigs[ENH_TICKET_COUNT] =
{{
    [ENH_TICKET_EON] =
    {{
        .ticketId = ENH_TICKET_EON,
        .itemId = ITEM_EON_TICKET,
        .givenFlagId = FLAG_RECEIVED_EON_TICKET,
        .giverDialoguePtr = gEnhancedTicketText_MomEon,
    }},
    [ENH_TICKET_OLD_SEA_MAP] =
    {{
        .ticketId = ENH_TICKET_OLD_SEA_MAP,
        .itemId = ITEM_OLD_SEA_MAP,
        .givenFlagId = FLAG_ENABLE_SHIP_SOUTHERN_ISLAND,
        .giverDialoguePtr = gEnhancedTicketText_SternOldSeaMap,
    }},
    [ENH_TICKET_MYSTIC] =
    {{
        .ticketId = ENH_TICKET_MYSTIC,
        .itemId = ITEM_MYSTIC_TICKET,
        .givenFlagId = FLAG_ENABLE_SHIP_NAVEL_ROCK,
        .giverDialoguePtr = gEnhancedTicketText_StevenMystic,
    }},
    [ENH_TICKET_AURORA] =
    {{
        .ticketId = ENH_TICKET_AURORA,
        .itemId = ITEM_AURORA_TICKET,
        .givenFlagId = FLAG_ENABLE_SHIP_BIRTH_ISLAND,
        .giverDialoguePtr = gEnhancedTicketText_SpaceCenterAurora,
    }},
}};

static inline const struct EnhancedTicketEventConfig *EnhancedFat3_GetTicketConfig(u8 ticketId)
{{

    if (ticketId >= ENH_TICKET_COUNT)
        return NULL;
    return &sTicketConfigs[ticketId];
}}

static inline bool8 EnhancedFat3_CanGrantTicket(u8 ticketId)
{{
    const struct EnhancedTicketEventConfig *cfg = EnhancedFat3_GetTicketConfig(ticketId);
    if (cfg == NULL)
        return FALSE;
    return FlagGet(cfg->givenFlagId) ? FALSE : TRUE;
}}

#endif // GUARD_ENHANCED_FATIA3_TICKETS_H
{MARKER_TICKETS_END}"""

JOHTO_STARTERS_BLOCK = f"""{MARKER_JOHTO_BEGIN}
#include "global.h"
// Iniciais de Johto no pos-jogo (Prof. Birch): apenas especies Gen II (152..251),
// dentro do limite de 386 especies (Gen I-III), sem alterar formato de save.
#ifndef SPECIES_CHIKORITA
#define SPECIES_CHIKORITA 152
#endif
#ifndef SPECIES_CYNDAQUIL
#define SPECIES_CYNDAQUIL 155
#endif
#ifndef SPECIES_TOTODILE
#define SPECIES_TOTODILE 158
#endif

// Ponteiros externos a serem ligados as falas do Prof. Birch quando
// existirem (hoje sem definicao — ver ATENCAO (D2, pendente); nao
// inventar fala nova).
extern const u8 gEnhancedBirchText_JohtoOffer[];
extern const u8 gEnhancedBirchText_JohtoReceived[];

static inline u16 EnhancedFat3_GetJohtoStarterSpecies(u8 choiceIdx)
{{
    switch (choiceIdx)
    {{
    case 0:
        return SPECIES_CHIKORITA;
    case 1:
        return SPECIES_CYNDAQUIL;
    case 2:
    default:
        return SPECIES_TOTODILE;
    }}
}}

static inline bool8 EnhancedFat3_IsUnchosenJohtoStarter(u16 species, u16 chosenStarterSpecies)
{{
    if (species != SPECIES_CHIKORITA && species != SPECIES_CYNDAQUIL && species != SPECIES_TOTODILE)
        return FALSE;
    if (species == chosenStarterSpecies)
        return FALSE;
    return TRUE;
}}
{MARKER_JOHTO_END}"""


def _upsert_marked_block(content: str, begin: str, end: str, block: str) -> tuple[str, bool]:
    if begin in content and end in content:
        pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), flags=re.DOTALL)
        updated, count = pattern.subn(block, content, count=1)
        return updated, (count > 0 and updated != content)

    sep = (
        "\n\n"
        if content and not content.endswith("\n\n")
        else ("\n" if content and not content.endswith("\n") else "")
    )
    return content + sep + block + "\n", True
def apply_fatia3(
    root_dir: Path,
    tickets_rel: str,
    johto_rel: str,
    dry_run: bool,
) -> dict[str, str]:
    targets = [
        (root_dir / tickets_rel, MARKER_TICKETS_BEGIN, MARKER_TICKETS_END, TICKETS_HEADER_BLOCK),
        (root_dir / johto_rel, MARKER_JOHTO_BEGIN, MARKER_JOHTO_END, JOHTO_STARTERS_BLOCK),
    ]

    report: dict[str, str] = {}

    for path, begin, end, block in targets:
        original = path.read_text(encoding="utf-8") if path.exists() else ""
        updated, changed = _upsert_marked_block(original, begin, end, block)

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
        description="Aplica Fatia 3 do Enhanced Emerald (ingressos e iniciais de Johto) de forma idempotente."
    )
    parser.add_argument(
        "--root",
        default=".",
        help="Diretorio raiz do projeto (padrao: '.')",
    )
    parser.add_argument(
        "--tickets-file",
        default="include/enhanced_fatia3_tickets.h",
        help="Arquivo de saida para INGRESSO EON, MAPA DO MAR ANTIGO, INGRESSO MISTERIOSO e INGRESSO AURORA",
    )
    parser.add_argument(
        "--johto-file",
        default="src/enhanced_fatia3_johto_starters.c",
        help="Arquivo de saida para iniciais de Johto no pos-jogo com Prof. Birch",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Mostra o diff real sem gravar arquivos no disco",
    )
    args = parser.parse_args()

    root_path = Path(args.root).resolve()
    report = apply_fatia3(
        root_dir=root_path,
        tickets_rel=args.tickets_file,
        johto_rel=args.johto_file,
        dry_run=args.dry_run,
    )

    for file_path, status in report.items():
        print(f"[{status}] {file_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())