#!/usr/bin/env python3
"""
Aplica a Fatia 2 (Pokedex: filtros de busca no estilo novo para 386 especies Gen I-III)
em src/pokedex.c de forma idempotente, com suporte a --dry-run real.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

BLOCK_FILTERS_BEGIN = "/* === GEN3_DEX_NEW_FILTERS_BEGIN === */"
BLOCK_FILTERS_END = "/* === GEN3_DEX_NEW_FILTERS_END === */"

BLOCK_SEARCH_BEGIN = "/* === GEN3_DEX_NEW_SEARCH_LOGIC_BEGIN === */"
BLOCK_SEARCH_END = "/* === GEN3_DEX_NEW_SEARCH_LOGIC_END === */"

NEW_FILTERS_BLOCK = f"""{BLOCK_FILTERS_BEGIN}
// Filtros de busca no estilo novo (386 especies Gen I-III, sem acento, sem alterar save)
#define GEN3_DEX_MAX_SPECIES_COUNT 386

enum
{{
    DEX_FILTER_STATUS_ALL = 0,
    DEX_FILTER_STATUS_SEEN,
    DEX_FILTER_STATUS_CAUGHT,
    DEX_FILTER_STATUS_COUNT,
}};

enum
{{
    DEX_FILTER_ERA_ALL = 0,
    DEX_FILTER_ERA_GEN1,
    DEX_FILTER_ERA_GEN2,
    DEX_FILTER_ERA_GEN3,
    DEX_FILTER_ERA_COUNT,
}};

static const u8 sDexFilterText_Empty[]          = _("");
static const u8 sDexFilterText_StatusAll[]      = _("TODOS");
static const u8 sDexFilterText_StatusSeen[]     = _("VISTOS");
static const u8 sDexFilterText_StatusCaught[]   = _("CAPTURADOS");
static const u8 sDexFilterText_StatusAllDesc[]  = _("Mostra todos os registros da Dex (Gen I-III).");
static const u8 sDexFilterText_StatusSeenDesc[] = _("Filtra apenas Pokemon ja vistos.");
static const u8 sDexFilterText_StatusCaughtDesc[] = _("Filtra apenas Pokemon capturados.");

static const u8 sDexFilterText_EraAll[]         = _("GEN I-III");
static const u8 sDexFilterText_EraGen1[]        = _("GEN I");
static const u8 sDexFilterText_EraGen2[]        = _("GEN II");
static const u8 sDexFilterText_EraGen3[]        = _("GEN III");
static const u8 sDexFilterText_EraAllDesc[]     = _("Inclui todas as 386 especies de Gen I a III.");
static const u8 sDexFilterText_EraGen1Desc[]    = _("Filtra especies da Geracao I (001-151).");
static const u8 sDexFilterText_EraGen2Desc[]    = _("Filtra especies da Geracao II (152-251).");
static const u8 sDexFilterText_EraGen3Desc[]    = _("Filtra especies da Geracao III (252-386).");

static const struct SearchOptionText sDexNewStatusFilterOptions[] =
{{
    {{sDexFilterText_StatusAllDesc,    sDexFilterText_StatusAll}},
    {{sDexFilterText_StatusSeenDesc,   sDexFilterText_StatusSeen}},
    {{sDexFilterText_StatusCaughtDesc, sDexFilterText_StatusCaught}},
    {{sDexFilterText_Empty,            NULL}},
}};

static const struct SearchOptionText sDexNewEraFilterOptions[] =
{{
    {{sDexFilterText_EraAllDesc,  sDexFilterText_EraAll}},
    {{sDexFilterText_EraGen1Desc, sDexFilterText_EraGen1}},
    {{sDexFilterText_EraGen2Desc, sDexFilterText_EraGen2}},
    {{sDexFilterText_EraGen3Desc, sDexFilterText_EraGen3}},
    {{sDexFilterText_Empty,       NULL}},
}};

static bool8 DexFilter_MatchesEra(u16 dexNum, u8 eraFilter)
{{
    if (dexNum == 0 || dexNum > GEN3_DEX_MAX_SPECIES_COUNT)
        return FALSE;

    switch (eraFilter)
    {{
    case DEX_FILTER_ERA_GEN1:
        return (dexNum >= 1 && dexNum <= 151);
    case DEX_FILTER_ERA_GEN2:
        return (dexNum >= 152 && dexNum <= 251);
    case DEX_FILTER_ERA_GEN3:
        return (dexNum >= 252 && dexNum <= 386);
    case DEX_FILTER_ERA_ALL:
    default:
        return TRUE;
    }}
}}

static bool8 DexFilter_MatchesStatus(bool8 seen, bool8 owned, u8 statusFilter)
{{
    switch (statusFilter)
    {{
    case DEX_FILTER_STATUS_SEEN:
        return seen ? TRUE : FALSE;
    case DEX_FILTER_STATUS_CAUGHT:
        return owned ? TRUE : FALSE;
    case DEX_FILTER_STATUS_ALL:
    default:
        return (seen || owned) ? TRUE : FALSE;
    }}
}}
{BLOCK_FILTERS_END}"""


def _upsert_block(source: str, begin: str, end: str, new_block: str, anchor: str) -> tuple[str, bool]:
    if begin in source and end in source:
        pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), flags=re.DOTALL)
        updated, count = pattern.subn(new_block, source, count=1)
        return updated, (count > 0 and updated != source)

    if anchor in source:
        return source.replace(anchor, new_block + "\n\n" + anchor, 1), True

    return source + "\n\n" + new_block + "\n", True
NEW_SEARCH_LOGIC_BLOCK = f"""{BLOCK_SEARCH_BEGIN}
static int DexFilter_ApplyNewFilters(u8 dexMode, u8 order, u8 abcGroup, u8 bodyColor, u8 type1, u8 type2)
{{
    u16 species;
    u16 i;
    u16 resultsCount;
    u8 types[2];
    const u8 statusFilter = DEX_FILTER_STATUS_ALL;
    const u8 eraFilter = DEX_FILTER_ERA_ALL;

    CreatePokedexList(dexMode, order);

    // Base: registros vistos/capturados dentro do limite de 386 especies (Gen I-III)
    for (i = 0, resultsCount = 0; i < NATIONAL_DEX_COUNT; i++)
    {{
        u16 dexNum = sPokedexView->pokedexList[i].dexNum;
        bool8 seen = sPokedexView->pokedexList[i].seen;
        bool8 owned = sPokedexView->pokedexList[i].owned;

        if (dexNum != 0xFFFF && dexNum <= GEN3_DEX_MAX_SPECIES_COUNT
            && DexFilter_MatchesEra(dexNum, eraFilter)
            && DexFilter_MatchesStatus(seen, owned, statusFilter))
        {{
            sPokedexView->pokedexList[resultsCount] = sPokedexView->pokedexList[i];
            resultsCount++;
        }}
    }}
    sPokedexView->pokemonListCount = resultsCount;

    // Filtro 1: letra inicial do nome
    if (abcGroup != 0xFF)
    {{
        for (i = 0, resultsCount = 0; i < sPokedexView->pokemonListCount; i++)
        {{
            u8 firstLetter;
            species = NationalPokedexNumToSpecies(sPokedexView->pokedexList[i].dexNum);
            firstLetter = gSpeciesNames[species][0];
            if (LETTER_IN_RANGE_UPPER(firstLetter, abcGroup) || LETTER_IN_RANGE_LOWER(firstLetter, abcGroup))
            {{
                sPokedexView->pokedexList[resultsCount] = sPokedexView->pokedexList[i];
                resultsCount++;
            }}
        }}
        sPokedexView->pokemonListCount = resultsCount;
    }}

    // Filtro 2: cor corporal
    if (bodyColor != 0xFF)
    {{
        for (i = 0, resultsCount = 0; i < sPokedexView->pokemonListCount; i++)
        {{
            species = NationalPokedexNumToSpecies(sPokedexView->pokedexList[i].dexNum);
            if (bodyColor == gSpeciesInfo[species].bodyColor)
            {{
                sPokedexView->pokedexList[resultsCount] = sPokedexView->pokedexList[i];
                resultsCount++;
            }}
        }}
        sPokedexView->pokemonListCount = resultsCount;
    }}

    // Filtro 3: tipos (1 ou 2 tipos; aceita visto ou capturado para nao ocultar registros)
    if (type1 != TYPE_NONE || type2 != TYPE_NONE)
    {{
        if (type1 == TYPE_NONE)
        {{
            type1 = type2;
            type2 = TYPE_NONE;
        }}

        if (type2 == TYPE_NONE)
        {{
            for (i = 0, resultsCount = 0; i < sPokedexView->pokemonListCount; i++)
            {{
                species = NationalPokedexNumToSpecies(sPokedexView->pokedexList[i].dexNum);
                types[0] = gSpeciesInfo[species].types[0];
                types[1] = gSpeciesInfo[species].types[1];
                if (types[0] == type1 || types[1] == type1)
                {{
                    sPokedexView->pokedexList[resultsCount] = sPokedexView->pokedexList[i];
                    resultsCount++;
                }}
            }}
        }}
        else
        {{
            for (i = 0, resultsCount = 0; i < sPokedexView->pokemonListCount; i++)
            {{
                species = NationalPokedexNumToSpecies(sPokedexView->pokedexList[i].dexNum);
                types[0] = gSpeciesInfo[species].types[0];
                types[1] = gSpeciesInfo[species].types[1];
                if ((types[0] == type1 && types[1] == type2) || (types[0] == type2 && types[1] == type1))
                {{
                    sPokedexView->pokedexList[resultsCount] = sPokedexView->pokedexList[i];
                    resultsCount++;
                }}
            }}
        }}
        sPokedexView->pokemonListCount = resultsCount;
    }}

    for (i = sPokedexView->pokemonListCount; i < NATIONAL_DEX_COUNT; i++)
    {{
        sPokedexView->pokedexList[i].dexNum = 0xFFFF;
        sPokedexView->pokedexList[i].seen = FALSE;
        sPokedexView->pokedexList[i].owned = FALSE;
    }}

    return sPokedexView->pokemonListCount;
}}
{BLOCK_SEARCH_END}"""


def _wire_search_call(source: str) -> tuple[str, bool]:
    target = "DoPokedexSearch(dexMode, order, abcGroup, bodyColor, type1, type2);"
    replacement = "DexFilter_ApplyNewFilters(dexMode, order, abcGroup, bodyColor, type1, type2);"
    if target in source:
        return source.replace(target, replacement, 1), True
    return source, False


def apply_changes(source: str) -> tuple[str, bool]:
    s1, c1 = _upsert_block(
        source,
        BLOCK_FILTERS_BEGIN,
        BLOCK_FILTERS_END,
        NEW_FILTERS_BLOCK,
        "static const struct SearchOptionText sDexModeOptions[]",
    )
    s2, c2 = _upsert_block(
        s1,
        BLOCK_SEARCH_BEGIN,
        BLOCK_SEARCH_END,
        NEW_SEARCH_LOGIC_BLOCK,
        "static int DoPokedexSearch(",
    )
    s3, c3 = _wire_search_call(s2)
    return s3, (c1 or c2 or c3)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica Fatia 2 (Pokedex: novos filtros Gen I-III) em pokedex.c."
    )
    parser.add_argument(
        "--file",
        default="src/pokedex.c",
        help="Caminho do arquivo C alvo (padrao: src/pokedex.c)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula e exibe o diff sem alterar o arquivo no disco",
    )
    args = parser.parse_args()

    target_path = Path(args.file)
    if not target_path.exists():
        print(f"[ERRO] Arquivo nao encontrado: {target_path}", file=sys.stderr)
        return 1

    original = target_path.read_text(encoding="utf-8")
    updated, changed = apply_changes(original)

    if not changed:
        print(f"[OK] Nenhuma mudanca necessaria em {target_path} (ja aplicado / idempotente).")
        return 0

    if args.dry_run:
        diff = difflib.unified_diff(
            original.splitlines(keepends=True),
            updated.splitlines(keepends=True),
            fromfile=f"a/{target_path}",
            tofile=f"b/{target_path}",
        )
        sys.stdout.writelines(diff)
        print(f"[DRY-RUN] Simulacao concluida para {target_path}; disco nao foi alterado.")
        return 0

    target_path.write_text(updated, encoding="utf-8")
    print(f"[OK] Alteracoes aplicadas com sucesso em {target_path}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())