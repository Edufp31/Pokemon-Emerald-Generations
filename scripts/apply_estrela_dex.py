#!/usr/bin/env python3
"""Estrela dourada shiny na Pokedex (lista HGSS) -- Generations.

Guarda 386 bits shiny-por-especie (numero nacional 1..386) no FIM do
SaveBlock1: u32 shinyDexMagic + u8 shinyDexFlags[49].
SaveBlock1 tinha 0x3D90 de 0x3E00 (4 setores x 0xF80): 112 bytes livres.
Novo tamanho 0x3DC8, dentro do setor, sem deslocar nenhum campo antigo
=> save da 1.9/1.9.1/1.9.2 carrega igual. Na primeira vez (magic ausente,
save antigo ou jogo novo), os flags sao zerados e preenchidos varrendo
grupo + PC atras de shinies atuais; depois disso, captura marca na hora
(Achievements_OnCatch) e abrir a Dex faz merge da varredura (cobre
ovo/evolucao/troca da sessao). Estrela substitui a bolinha de capturado
na lista quando a especie ja foi obtida shiny (estrela implica capturado).

Padrao da cadeia: ancoras exatas com contagem, tudo em memoria antes de
escrever, marcador EDU_ESTRELA_DEX_V1, 2a execucao SKIPPED, estado
parcial/desconhecido = ERRO sem escrever. --check / --dry-run nao escrevem.
"""
import argparse, os, sys

MARKER = "EDU_ESTRELA_DEX_V1"

# Grade da estrela 8x16 (mesma caixa da bolinha de capturado).
# '.' transparente, 'G' dourado (indice 14 da paleta da lista HGSS:
# (192,176,64) em default/national/search_results, claro e escuro),
# 'K' contorno (indice 15, preto).
STAR_GRID = [
    "........",
    "........",
    "........",
    "...KK...",
    "...GG...",
    "...GG...",
    "..KGGK..",
    ".KGGGGK.",
    "KGGGGGGK",
    ".KGGGGK.",
    "..KGGK..",
    "...GG...",
    "...GG...",
    "...KK...",
    "........",
    "........",
]

def star_bytes():
    idx = {'.': 0, 'G': 14, 'K': 15}
    out = []
    for row in STAR_GRID:
        for i in range(0, 8, 2):
            out.append(idx[row[i]] | (idx[row[i + 1]] << 4))
    return out

def star_c_array():
    b = star_bytes()
    lines = []
    for r in range(16):
        lines.append("    " + ", ".join("0x%02X" % v for v in b[r * 4:(r + 1) * 4]) + ",")
    return "\n".join(lines)

PATCHES = []  # (arquivo, ancora, substituicao, contagem esperada)

PATCHES.append((
    "include/global.h",
    "    /*0x3D78*/ struct WaldaPhrase waldaPhrase;\n    // sizeof: 0x3D90\n};",
    "    /*0x3D78*/ struct WaldaPhrase waldaPhrase;\n"
    "    /*0x3D90*/ u32 shinyDexMagic; // EDU_ESTRELA_DEX_V1: 0x53484458 quando shinyDexFlags vale\n"
    "    /*0x3D94*/ u8 shinyDexFlags[49]; // 386 bits shiny-por-especie (numero nacional - 1)\n"
    "    // sizeof: 0x3DC8 (setor comporta 0x3E00; nenhum campo antigo deslocado)\n};",
    1,
))

PATCHES.append((
    "include/pokedex.h",
    "s8 GetSetPokedexFlag(u16 nationalNum, u8 caseId);",
    "s8 GetSetPokedexFlag(u16 nationalNum, u8 caseId);\n"
    "// EDU_ESTRELA_DEX_V1: estrela dourada shiny na Pokedex\n"
    "void PokedexShinyDexEnsureInit(void);\n"
    "void PokedexShinyDexMarkSpecies(u16 species);\n"
    "bool8 PokedexShinyDexIsShiny(u16 nationalNum);",
    1,
))

HELPERS = r'''
// EDU_ESTRELA_DEX_V1: 386 bits shiny-por-especie no fim do SaveBlock1
// (shinyDexMagic + shinyDexFlags[49], numero nacional - 1). Save antigo
// (1.9/1.9.1/1.9.2) nao tem o magic: zera e preenche varrendo grupo + PC.
// Depois disso a varredura vira merge (nunca apaga bit): cobre ovo,
// evolucao e troca da sessao; captura marca na hora via OnCatch.
#define SHINY_DEX_MAGIC 0x53484458 // 'SHDX'

static void PokedexShinyDexMarkDexNum(u16 nationalNum)
{
    if (nationalNum >= 1 && nationalNum <= NATIONAL_DEX_COUNT)
        gSaveBlock1Ptr->shinyDexFlags[(nationalNum - 1) >> 3] |= 1 << ((nationalNum - 1) & 7);
}

void PokedexShinyDexMarkSpecies(u16 species)
{
    PokedexShinyDexEnsureInit();
    PokedexShinyDexMarkDexNum(SpeciesToNationalPokedexNum(species));
}

bool8 PokedexShinyDexIsShiny(u16 nationalNum)
{
    if (nationalNum < 1 || nationalNum > NATIONAL_DEX_COUNT)
        return FALSE;
    if (gSaveBlock1Ptr->shinyDexMagic != SHINY_DEX_MAGIC)
        return FALSE;
    return (gSaveBlock1Ptr->shinyDexFlags[(nationalNum - 1) >> 3] >> ((nationalNum - 1) & 7)) & 1;
}

void PokedexShinyDexEnsureInit(void)
{
    u8 i, j;

    if (gSaveBlock1Ptr->shinyDexMagic != SHINY_DEX_MAGIC)
    {
        memset(gSaveBlock1Ptr->shinyDexFlags, 0, sizeof(gSaveBlock1Ptr->shinyDexFlags));
        gSaveBlock1Ptr->shinyDexMagic = SHINY_DEX_MAGIC;
    }
    for (i = 0; i < PARTY_SIZE; i++)
    {
        if (GetMonData(&gPlayerParty[i], MON_DATA_SANITY_HAS_SPECIES)
         && !GetMonData(&gPlayerParty[i], MON_DATA_IS_EGG)
         && IsMonShiny(&gPlayerParty[i]))
            PokedexShinyDexMarkDexNum(SpeciesToNationalPokedexNum(GetMonData(&gPlayerParty[i], MON_DATA_SPECIES)));
    }
    for (i = 0; i < TOTAL_BOXES_COUNT; i++)
    {
        for (j = 0; j < IN_BOX_COUNT; j++)
        {
            struct BoxPokemon *boxMon = &gPokemonStoragePtr->boxes[i][j];

            if (GetBoxMonData(boxMon, MON_DATA_SANITY_HAS_SPECIES)
             && !GetBoxMonData(boxMon, MON_DATA_IS_EGG)
             && IsShinyOtIdPersonality(GetBoxMonData(boxMon, MON_DATA_OT_ID), GetBoxMonData(boxMon, MON_DATA_PERSONALITY)))
                PokedexShinyDexMarkDexNum(SpeciesToNationalPokedexNum(GetBoxMonData(boxMon, MON_DATA_SPECIES)));
        }
    }
}
'''

PATCHES.append((
    "src/pokedex.c",
    '#include "pokemon_icon.h"',
    '#include "pokemon.h"\n#include "pokemon_icon.h"\n#include "pokemon_storage_system.h"',
    1,
))

# Helpers logo depois de GetSetPokedexFlag: ancora no fim da funcao e
# fragil; ancora no inicio da proxima definicao conhecida via busca
# separada abaixo (PATCHES especiais).
SPECIAL = []

PATCHES.append((
    "src/achievements.c",
    """    if (IsShinyOtIdPersonality(T1_READ_32(gSaveBlock2Ptr->playerTrainerId), personality))
    {
        if (gSaveBlock2Ptr->achvShiniesCaught < 0xFFFF)
            gSaveBlock2Ptr->achvShiniesCaught++;
    }""",
    """    if (IsShinyOtIdPersonality(T1_READ_32(gSaveBlock2Ptr->playerTrainerId), personality))
    {
        if (gSaveBlock2Ptr->achvShiniesCaught < 0xFFFF)
            gSaveBlock2Ptr->achvShiniesCaught++;
        PokedexShinyDexMarkSpecies(species); // EDU_ESTRELA_DEX_V1
    }""",
    1,
))

STAR_C = (
    "// EDU_ESTRELA_DEX_V1: estrela dourada 8x16 (indice 14 = dourado da\n"
    "// paleta da lista HGSS, 15 = contorno), mesma caixa da bolinha.\n"
    "static const u8 sShinyStar_Gfx[] =\n{\n" + star_c_array() + "\n};\n"
)

PATCHES.append((
    "src/pokedex_plus_hgss.c",
    'static const u8 sCaughtBall_Gfx[] = INCBIN_U8("graphics/pokedex/caught_ball.4bpp");',
    'static const u8 sCaughtBall_Gfx[] = INCBIN_U8("graphics/pokedex/caught_ball.4bpp");\n' + STAR_C.rstrip("\n"),
    1,
))

PATCHES.append((
    "src/pokedex_plus_hgss.c",
    """static void CreateCaughtBall(bool16 owned, u8 x, u8 y, u16 unused)
{
    if (owned)
        BlitBitmapToWindow(0, sCaughtBall_Gfx, x * 8, y * 8, 8, 16);
    else
        FillWindowPixelRect(0, PIXEL_FILL(0), x * 8, y * 8, 8, 16);
}""",
    """static void CreateCaughtBall(bool16 owned, u8 x, u8 y, u16 dexNum)
{
    // EDU_ESTRELA_DEX_V1: especie ja obtida shiny ganha estrela dourada
    // no lugar da bolinha (estrela implica capturado).
    if (owned && PokedexShinyDexIsShiny(dexNum))
        BlitBitmapToWindow(0, sShinyStar_Gfx, x * 8, y * 8, 8, 16);
    else if (owned)
        BlitBitmapToWindow(0, sCaughtBall_Gfx, x * 8, y * 8, 8, 16);
    else
        FillWindowPixelRect(0, PIXEL_FILL(0), x * 8, y * 8, 8, 16);
}""",
    1,
))

# Sitios de chamada: passar o dexNum da entrada em vez de `ignored`.
CALL_SITES = [
    ("CreateCaughtBall(sPokedexView->pokedexList[entryNum].owned, MON_LIST_X, i * 2, ignored);",
     "CreateCaughtBall(sPokedexView->pokedexList[entryNum].owned, MON_LIST_X, i * 2, sPokedexView->pokedexList[entryNum].dexNum);", 1),
    ("CreateCaughtBall(sPokedexView->pokedexList[entryNum].owned, MON_LIST_X, sPokedexView->listVOffset * 2, ignored);",
     "CreateCaughtBall(sPokedexView->pokedexList[entryNum].owned, MON_LIST_X, sPokedexView->listVOffset * 2, sPokedexView->pokedexList[entryNum].dexNum);", 1),
    ("CreateCaughtBall(sPokedexView->pokedexList[entryNum].owned, MON_LIST_X, vOffset * 2, ignored);",
     "CreateCaughtBall(sPokedexView->pokedexList[entryNum].owned, MON_LIST_X, vOffset * 2, sPokedexView->pokedexList[entryNum].dexNum);", 1),
]
for old, new, n in CALL_SITES:
    PATCHES.append(("src/pokedex_plus_hgss.c", old, new, n))

# Merge da varredura ao montar a lista (abrir a Dex / trocar ordem).
PATCHES.append((
    "src/pokedex_plus_hgss.c",
    "    sPokedexView->pokemonListCount = 0;",
    "    sPokedexView->pokemonListCount = 0;\n    PokedexShinyDexEnsureInit(); // EDU_ESTRELA_DEX_V1 (depois das declaracoes: agbcc C89)",
    1,
))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    files = sorted({p[0] for p in PATCHES} | {"src/pokedex.c"})
    contents = {}
    for f in files:
        path = os.path.join(repo, f)
        if not os.path.isfile(path):
            print("ERRO: arquivo nao encontrado: %s" % f)
            return 1
        with open(path, "r", encoding="utf-8", errors="strict") as fh:
            contents[f] = fh.read()

    marked = [f for f in files if MARKER in contents[f]]
    if len(marked) == len(files):
        print("SKIPPED: estrela da Dex ja aplicada (%d arquivos)" % len(files))
        return 0
    if marked:
        print("ERRO: estado parcial, marcador so em: %s" % ", ".join(marked))
        return 1

    # Preflight de espaco no save: SaveBlock1 0x3D90 + 53 <= 0x3E00.
    if "    // sizeof: 0x3D90\n};" not in contents["include/global.h"]:
        print("ERRO: SaveBlock1 nao esta em 0x3D90; rever espaco livre")
        return 1

    new_contents = dict(contents)
    for f, old, new, expected in PATCHES:
        count = new_contents[f].count(old)
        if count != expected:
            print("ERRO: ancora em %s: esperado %d, achei %d\n---\n%s" % (f, expected, count, old[:200]))
            return 1
        new_contents[f] = new_contents[f].replace(old, new)

    # Helpers em src/pokedex.c: inserir antes de GetSetPokedexFlag.
    anchor = "s8 GetSetPokedexFlag(u16 nationalDexNo, u8 caseID)\n{"
    if new_contents["src/pokedex.c"].count(anchor) != 1:
        print("ERRO: definicao de GetSetPokedexFlag nao encontrada 1x em src/pokedex.c")
        return 1
    new_contents["src/pokedex.c"] = new_contents["src/pokedex.c"].replace(
        anchor, HELPERS.strip("\n") + "\n\n" + anchor)

    if args.check or args.dry_run:
        print("OK (check): %d patches em %d arquivos, nada escrito" % (len(PATCHES) + 1, len(files)))
        return 0

    for f in files:
        with open(os.path.join(repo, f), "w", encoding="utf-8") as fh:
            fh.write(new_contents[f])
    print("APLICADO: estrela shiny na Pokedex (%d arquivos)" % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
