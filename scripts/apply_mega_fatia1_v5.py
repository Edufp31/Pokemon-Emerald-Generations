#!/usr/bin/env python3
"""
apply_mega_fatia1_v5.py - Fatia 1 (v5) do sistema de Mega Evolucao (Dados + Prova de Conceito).

Correcao da v5 (CI 1.7, passo 132 Compile, run 48431069533): a descricao
sBlazikeniteDesc era gravada com um LF literal dentro do literal de string C
(a string Python tinha \n de verdade), e o agbcc rejeita com
"unexpected character U+A in UTF-8 string" em src/item.c. A v5 grava o escape
\\n, igual as outras 36 descricoes de Mega Stones e igual a Fatia 3 (linha 524).
Nenhuma outra linha do script muda; a v4 fica intacta ao lado.

Correcoes da v4 (base 1.6.5, bugs M1 + M2 da Etapa 1 do polimento da 1.8):
1. Ancoras adaptadas a base 1.6.5 (cadeia completa, pin ff218fc + passos 5-80):
   - include/constants/items.h: ITEM_DEXNAV 378 ja existe (GEN_DEXNAV_V1); Blazikenite vira 379, ITEMS_COUNT 380.
   - src/data/items.h: entrada EXP_ALL traduzida ("EXP. TODOS"); Blazikenite entra depois de [ITEM_DEXNAV].
   - src/data/item_icon_table.h: linha DexNav (placeholder ITEMFINDER) ja existe; Blazikenite entra depois dela.
2. Pre-validacao atomica (M2): build_all_checks() confere TODAS as ancoras/marcadores/arquivos/assets
   ANTES de escrever qualquer coisa; qualquer falha aborta sem tocar na arvore (exit 1).
3. Modo --check: roda so a pre-validacao e reporta OK/FAIL sem escrever nada.
Especie Mega Blaziken continua 416; HOLD_EFFECT_MEGA_STONE continua 68.
Heranca da v3 (revisao de compilacao do Muzi):
- Dex map em src/pokemon.c usa [SPECIES_BLAZIKEN_MEGA - 1] = NATIONAL_DEX_BLAZIKEN, diretamente (sem macro SPECIES_TO_NATIONAL).
- Paleta do icone gItemIconPalette_Blazikenite usa const u32 / INCBIN_U32 em src/data/graphics/items.h e extern const u32 em include/graphics.h.
- Descricao sBlazikeniteDesc em src/data/text/item_descriptions.h declarada como static const u8.
- Docstring alinhada ao que o script realmente aplica nas tabelas de sprite (front/back/pal/shiny).

Nota honesta: na Fatia 1 apenas os dados, assets e a funcao de validacao
GetMegaEvolutionTargetSpecies(u16 species, u16 heldItem) existem; o gatilho em batalha entra na Fatia 2.
Suporta --dry-run / --check, fail-high em ancoras ausentes/duplicadas e idempotencia (SKIP se ja aplicado).
"""

import argparse
import base64
import os
import sys

BLAZIKENITE_PNG_B64 = "iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAMAAADXqc3KAAADAFBMVEV7apwYGCH/////jFLeQimMIRj/5nPv7/cAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA6pKfXAAAAeklEQVR4nK2RURYAEQwDlVbuf+OV6j6161M+Z4SilPuRyB9Xpn1U4NpGsiEHyHtvmgzXAyDvqir7RlMohaSCV2ZhVWSeS+HcsuA8L8+iLWFZBAecLxF8CNgmaJQbTbFuKM5dIBVYUS+YUeyPFfPYzv3ZNfDhR04fdSMPMFEDuljFa8AAAAAASUVORK5CYII="
BLAZIKENITE_PAL_B64 = "SkFTQy1QQUwKMDEwMAoxNgoxMjMgMTA2IDE1NgoyNCAyNCAzMwoyNTUgMjU1IDI1NQoyNTUgMTQwIDgyCjIyMiA2NiA0MQoxNDAgMzMgMjQKMjU1IDIzMCAxMTUKMjM5IDIzOSAyNDcKMCAwIDAKMCAwIDAKMCAwIDAKMCAwIDAKMCAwIDAKMCAwIDAKMCAwIDAKMCAwIDAK"


# Ancoras da base 1.6.5 (cadeia completa). As tres diferem do pin pristino por causa
# do DexNav (fatia 1, v1.6) e da traducao "EXP. TODOS".
ITEMS_CONST_ANCHOR_165 = '#define ITEM_EXP_ALL 377\n\n// GEN_DEXNAV_V1: DexNav (fatia 1, v1.6).\n#define ITEM_DEXNAV 378\n\n#define ITEMS_COUNT 379'

ICON_TABLE_ANCHOR_165 = '    [ITEM_EXP_ALL] = {gItemIcon_ExpShare, gItemIconPalette_ExpShare},\n    // GEN_DEXNAV_V1: icone reutilizado do ITEMFINDER (placeholder;\n    // arte propria do DexNav fica para fatia futura).\n    [ITEM_DEXNAV] = {gItemIcon_Itemfinder, gItemIconPalette_Itemfinder},\n    // Return to field arrow'

BLAZIKEN_ANCHOR = """    [SPECIES_BLAZIKEN] =
    {
        .baseHP        = 80,
        .baseAttack    = 120,
        .baseDefense   = 70,
        .baseSpeed     = 85,
        .baseSpAttack  = 110,
        .baseSpDefense = 70,
        .types = { TYPE_FIRE, TYPE_FIGHTING },
        .catchRate = 45,
        .expYield = 209,
        .evYield_HP        = 0,
        .evYield_Attack    = 3,
        .evYield_Defense   = 0,
        .evYield_Speed     = 0,
        .evYield_SpAttack  = 0,
        .evYield_SpDefense = 0,
        .itemCommon = ITEM_NONE,
        .itemRare   = ITEM_NONE,
        .genderRatio = PERCENT_FEMALE(12.5),
        .eggCycles = 15,
        .friendship = STANDARD_FRIENDSHIP,
        .growthRate = GROWTH_MEDIUM_SLOW,
        .eggGroups = { EGG_GROUP_FIELD, EGG_GROUP_FIELD },
        .abilities = {ABILITY_BLAZE, ABILITY_NONE},
        .safariZoneFleeRate = 0,
        .bodyColor = BODY_COLOR_RED,
        .noFlip = FALSE,
    },"""

TMHM_ANCHOR = """    [SPECIES_BLAZIKEN] = { .learnset = {
        .FOCUS_PUNCH = TRUE,
        .ROAR = TRUE,
        .TOXIC = TRUE,
        .BULK_UP = TRUE,
        .HIDDEN_POWER = TRUE,
        .SUNNY_DAY = TRUE,
        .HYPER_BEAM = TRUE,
        .PROTECT = TRUE,
        .FRUSTRATION = TRUE,
        .EARTHQUAKE = TRUE,
        .RETURN = TRUE,
        .DIG = TRUE,
        .BRICK_BREAK = TRUE,
        .DOUBLE_TEAM = TRUE,
        .FLAMETHROWER = TRUE,
        .FIRE_BLAST = TRUE,
        .ROCK_TOMB = TRUE,
        .AERIAL_ACE = TRUE,
        .FACADE = TRUE,
        .SECRET_POWER = TRUE,
        .REST = TRUE,
        .ATTRACT = TRUE,
        .OVERHEAT = TRUE,
        .CUT = TRUE,
        .STRENGTH = TRUE,
        .FLASH = TRUE,
        .ROCK_SMASH = TRUE,
    } },"""

EXP_ALL_ANCHOR_165 = """    [ITEM_EXP_ALL] =
    {
        .name = _("EXP. TODOS"),
        .itemId = ITEM_EXP_ALL,
        .price = 0,
        .importance = 1,
        .registrability = TRUE,
        .description = sExpAllDesc,
        .pocket = POCKET_KEY_ITEMS,
        .type = ITEM_USE_FIELD,
        .fieldUseFunc = ItemUseOutOfBattle_ExpAll,
    },"""


def patch_file(path, marker, anchor, replacement, dry_run=False, count_expected=1):
    if not os.path.exists(path):
        print(f"[FAIL] Arquivo nao encontrado: {path}", file=sys.stderr)
        sys.exit(1)

    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    if marker in content:
        print(f"[SKIP] {path} (ja aplicado: {marker})")
        return False

    occurrences = content.count(anchor)
    if occurrences != count_expected:
        print(
            f"[FAIL] Ancora em {path} encontrada {occurrences} vez(es), esperado {count_expected}.\n"
            f"Ancora:\n{anchor}",
            file=sys.stderr,
        )
        sys.exit(1)

    new_content = content.replace(anchor, replacement, 1)
    if dry_run:
        print(f"[DRY-RUN] {path}: aplicaria patch ({marker})")
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"[OK] {path}: aplicado ({marker})")
    return True


def append_before_endif_or_eof(path, marker, block, dry_run=False):
    if not os.path.exists(path):
        print(f"[FAIL] Arquivo nao encontrado: {path}", file=sys.stderr)
        sys.exit(1)

    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    if marker in content:
        print(f"[SKIP] {path} (ja aplicado: {marker})")
        return False

    idx = content.rfind("#endif")
    if idx != -1:
        new_content = content[:idx] + block + "\n" + content[idx:]
    else:
        new_content = content.rstrip() + "\n" + block + "\n"

    if dry_run:
        print(f"[DRY-RUN] {path}: aplicaria patch ({marker})")
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"[OK] {path}: aplicado ({marker})")
    return True


def write_binary_asset(path, data_bytes, dry_run=False):
    if os.path.exists(path):
        with open(path, "rb") as f:
            if f.read() == data_bytes:
                print(f"[SKIP] {path} (ja existe com mesmo conteudo)")
                return False
    if dry_run:
        print(f"[DRY-RUN] {path}: gravaria {len(data_bytes)} bytes")
    else:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data_bytes)
        print(f"[OK] {path}: gravado ({len(data_bytes)} bytes)")
    return True


def verify_anchor_or_marker(path, marker, anchor, expected_count=1):
    """Retorna None se OK (marcador ja presente = aplicado, ou ancora com contagem exata);
    senao retorna a string de erro. Nao escreve nada."""
    if not os.path.exists(path):
        return f"[FAIL] Arquivo nao encontrado: {path}"
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    if marker in content:
        return None
    occ = content.count(anchor)
    if occ != expected_count:
        return f"[FAIL] Ancora em {path} ({marker}) encontrada {occ} vez(es), esperado {expected_count}."
    return None


def verify_file_exists(path):
    if not os.path.exists(path):
        return f"[FAIL] Arquivo nao encontrado: {path}"
    return None


def verify_asset_or_absent(path, data_bytes):
    """Asset: OK se ausente (sera gravado) ou se ja existe com o mesmo conteudo (SKIP).
    FAIL se existe com conteudo diferente (nao sobrescrever as cegas)."""
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        if f.read() == data_bytes:
            return None
    return f"[FAIL] Asset ja existe com conteudo diferente: {path}"


def build_all_checks():
    """Pre-validacao atomica (M2): confere TODAS as ancoras/marcadores/arquivos/assets
    antes de qualquer escrita. Retorna a lista de erros (vazia = tudo OK)."""
    checks = [
        # 0. Assets do icone da Blazikenite
        verify_asset_or_absent("graphics/items/icons/blazikenite.png", base64.b64decode(BLAZIKENITE_PNG_B64)),
        verify_asset_or_absent("graphics/items/icon_palettes/blazikenite.pal", base64.b64decode(BLAZIKENITE_PAL_B64)),
        # 1. species.h
        verify_anchor_or_marker("include/constants/species.h", "SPECIES_BLAZIKEN_MEGA",
                                "#define SPECIES_EGG 415\n\n#define NUM_SPECIES SPECIES_EGG"),
        # 2. hold_effects.h
        verify_anchor_or_marker("include/constants/hold_effects.h", "HOLD_EFFECT_MEGA_STONE",
                                "#define HOLD_EFFECT_BRICK_PIECE    67\n\n#endif // GUARD_HOLD_EFFECTS_H"),
        # 3. items.h (constantes) - base 1.6.5: DexNav 378 ja existe
        verify_anchor_or_marker("include/constants/items.h", "ITEM_BLAZIKENITE", ITEMS_CONST_ANCHOR_165),
        # 4. species_info.h (Blaziken)
        verify_anchor_or_marker("src/data/pokemon/species_info.h", "[SPECIES_BLAZIKEN_MEGA]", BLAZIKEN_ANCHOR),
        # 5. level_up_learnset_pointers.h
        verify_anchor_or_marker("src/data/pokemon/level_up_learnset_pointers.h", "[SPECIES_BLAZIKEN_MEGA]",
                                "    [SPECIES_BLAZIKEN] = sBlazikenLevelUpLearnset,"),
        # 6. tmhm_learnsets.h (Blaziken)
        verify_anchor_or_marker("src/data/pokemon/tmhm_learnsets.h", "[SPECIES_BLAZIKEN_MEGA]", TMHM_ANCHOR),
        # 7. item_descriptions.h (append; so precisa existir)
        verify_file_exists("src/data/text/item_descriptions.h"),
        # 8. items.h (dados) - base 1.6.5: "EXP. TODOS"
        verify_anchor_or_marker("src/data/items.h", "[ITEM_BLAZIKENITE]", EXP_ALL_ANCHOR_165),
        # 9. graphics/items.h, include/graphics.h (append; so precisam existir)
        verify_file_exists("src/data/graphics/items.h"),
        verify_file_exists("include/graphics.h"),
        # 9b. item_icon_table.h - base 1.6.5: linha DexNav ja existe
        verify_anchor_or_marker("src/data/item_icon_table.h", "[ITEM_BLAZIKENITE]", ICON_TABLE_ANCHOR_165),
        # 10. pokemon.h / pokemon.c
        verify_anchor_or_marker("include/pokemon.h", "GetMegaEvolutionTargetSpecies", "#endif // GUARD_POKEMON_H"),
        verify_anchor_or_marker("src/pokemon.c", "[SPECIES_BLAZIKEN_MEGA - 1] = NATIONAL_DEX_BLAZIKEN,",
                                "    SPECIES_TO_NATIONAL(CHIMECHO),"),
        verify_anchor_or_marker("src/pokemon.c", "gMegaEvolutionTable", "u16 GetEvolutionTargetSpecies("),
        # 11. tabelas de sprite reserva (4 arquivos precisam existir)
        verify_file_exists("src/data/pokemon_graphics/front_pic_table.h"),
        verify_file_exists("src/data/pokemon_graphics/back_pic_table.h"),
        verify_file_exists("src/data/pokemon_graphics/palette_table.h"),
        verify_file_exists("src/data/pokemon_graphics/shiny_palette_table.h"),
        verify_anchor_or_marker("src/data/pokemon_graphics/front_pic_table.h", "BLAZIKEN_MEGA",
                                "    SPECIES_SPRITE(BLAZIKEN, gMonFrontPic_Blaziken),"),
        verify_anchor_or_marker("src/data/pokemon_graphics/back_pic_table.h", "BLAZIKEN_MEGA",
                                "    SPECIES_SPRITE(BLAZIKEN, gMonBackPic_Blaziken),"),
        verify_anchor_or_marker("src/data/pokemon_graphics/palette_table.h", "BLAZIKEN_MEGA",
                                "    SPECIES_PAL(BLAZIKEN, gMonPalette_Blaziken),"),
        verify_anchor_or_marker("src/data/pokemon_graphics/shiny_palette_table.h", "BLAZIKEN_MEGA",
                                "    SPECIES_SHINY_PAL(BLAZIKEN, gMonShinyPalette_Blaziken),"),
    ]
    return [c for c in checks if c is not None]


def main():
    parser = argparse.ArgumentParser(description="Aplica Fatia 1 (v4) da Mega Evolucao.")
    parser.add_argument("--dry-run", action="store_true", help="Simula as alteracoes sem gravar arquivos.")
    parser.add_argument("--check", action="store_true", help="So roda a pre-validacao atomica, sem gravar nada.")
    args = parser.parse_args()

    # Pre-validacao atomica (M2): valida TODAS as ancoras, os arquivos e os assets
    # ANTES de escrever qualquer coisa; qualquer falha aborta sem tocar na arvore.
    errors = build_all_checks()
    if args.check:
        if errors:
            for err in errors:
                print(err, file=sys.stderr)
            print("[CHECK-FAIL] Pre-validacao falhou.", file=sys.stderr)
            sys.exit(1)
        print("[CHECK-OK] Todas as ancoras conferem (ou ja aplicadas).")
        sys.exit(0)
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        print("[ABORT] Falha na pre-validacao: nenhum arquivo ou asset foi gravado.", file=sys.stderr)
        sys.exit(1)

    # 0. Assets do icone da Blazikenite
    write_binary_asset(
        "graphics/items/icons/blazikenite.png",
        base64.b64decode(BLAZIKENITE_PNG_B64),
        dry_run=args.dry_run,
    )
    write_binary_asset(
        "graphics/items/icon_palettes/blazikenite.pal",
        base64.b64decode(BLAZIKENITE_PAL_B64),
        dry_run=args.dry_run,
    )

    # 1. include/constants/species.h
    patch_file(
        "include/constants/species.h",
        "SPECIES_BLAZIKEN_MEGA",
        "#define SPECIES_EGG 415\n\n#define NUM_SPECIES SPECIES_EGG",
        "#define SPECIES_EGG 415\n#define SPECIES_BLAZIKEN_MEGA 416\n\n#define NUM_SPECIES SPECIES_BLAZIKEN_MEGA",
        dry_run=args.dry_run,
    )

    # 2. include/constants/hold_effects.h
    patch_file(
        "include/constants/hold_effects.h",
        "HOLD_EFFECT_MEGA_STONE",
        "#define HOLD_EFFECT_BRICK_PIECE    67\n\n#endif // GUARD_HOLD_EFFECTS_H",
        "#define HOLD_EFFECT_BRICK_PIECE    67\n#define HOLD_EFFECT_MEGA_STONE     68\n\n#endif // GUARD_HOLD_EFFECTS_H",
        dry_run=args.dry_run,
    )

    # 3. include/constants/items.h
    patch_file(
        "include/constants/items.h",
        "ITEM_BLAZIKENITE",
        ITEMS_CONST_ANCHOR_165,
        "#define ITEM_EXP_ALL 377\n\n// GEN_DEXNAV_V1: DexNav (fatia 1, v1.6).\n#define ITEM_DEXNAV 378\n#define ITEM_BLAZIKENITE 379\n\n#define ITEMS_COUNT 380",
        dry_run=args.dry_run,
    )

    # 4. src/data/pokemon/species_info.h
    blaziken_mega_entry = BLAZIKEN_ANCHOR + """

    [SPECIES_BLAZIKEN_MEGA] =
    {
        .baseHP        = 80,
        .baseAttack    = 160,
        .baseDefense   = 80,
        .baseSpeed     = 100,
        .baseSpAttack  = 130,
        .baseSpDefense = 80,
        .types = { TYPE_FIRE, TYPE_FIGHTING },
        .catchRate = 45,
        .expYield = 209,
        .evYield_HP        = 0,
        .evYield_Attack    = 3,
        .evYield_Defense   = 0,
        .evYield_Speed     = 0,
        .evYield_SpAttack  = 0,
        .evYield_SpDefense = 0,
        .itemCommon = ITEM_NONE,
        .itemRare   = ITEM_NONE,
        .genderRatio = PERCENT_FEMALE(12.5),
        .eggCycles = 15,
        .friendship = STANDARD_FRIENDSHIP,
        .growthRate = GROWTH_MEDIUM_SLOW,
        .eggGroups = { EGG_GROUP_FIELD, EGG_GROUP_FIELD },
        .abilities = {ABILITY_SPEED_BOOST, ABILITY_NONE},
        .safariZoneFleeRate = 0,
        .bodyColor = BODY_COLOR_RED,
        .noFlip = FALSE,
    },"""

    patch_file(
        "src/data/pokemon/species_info.h",
        "[SPECIES_BLAZIKEN_MEGA]",
        BLAZIKEN_ANCHOR,
        blaziken_mega_entry,
        dry_run=args.dry_run,
    )

    # 5. src/data/pokemon/level_up_learnset_pointers.h
    patch_file(
        "src/data/pokemon/level_up_learnset_pointers.h",
        "[SPECIES_BLAZIKEN_MEGA]",
        "    [SPECIES_BLAZIKEN] = sBlazikenLevelUpLearnset,",
        "    [SPECIES_BLAZIKEN] = sBlazikenLevelUpLearnset,\n    [SPECIES_BLAZIKEN_MEGA] = sBlazikenLevelUpLearnset,",
        dry_run=args.dry_run,
    )

    # 6. src/data/pokemon/tmhm_learnsets.h
    tmhm_mega = TMHM_ANCHOR + "\n\n" + TMHM_ANCHOR.replace("[SPECIES_BLAZIKEN]", "[SPECIES_BLAZIKEN_MEGA]")
    patch_file(
        "src/data/pokemon/tmhm_learnsets.h",
        "[SPECIES_BLAZIKEN_MEGA]",
        TMHM_ANCHOR,
        tmhm_mega,
        dry_run=args.dry_run,
    )

    # 7. src/data/text/item_descriptions.h (static const u8, igual as outras do arquivo)
    append_before_endif_or_eof(
        "src/data/text/item_descriptions.h",
        "static const u8 sBlazikeniteDesc[]",
        'static const u8 sBlazikeniteDesc[] = _("Uma das misteriosas Mega Stones.\\nPermite Blaziken megaevoluir em batalha.");',
        dry_run=args.dry_run,
    )

    # 8. src/data/items.h
    blazikenite_entry = EXP_ALL_ANCHOR_165 + """

    [ITEM_BLAZIKENITE] =
    {
        .name = _("BLAZIKENITE"),
        .itemId = ITEM_BLAZIKENITE,
        .price = 0,
        .holdEffect = HOLD_EFFECT_MEGA_STONE,
        .description = sBlazikeniteDesc,
        .pocket = POCKET_ITEMS,
        .type = ITEM_USE_BAG_MENU,
        .fieldUseFunc = ItemUseOutOfBattle_CannotUse,
    },"""

    patch_file(
        "src/data/items.h",
        "[ITEM_BLAZIKENITE]",
        EXP_ALL_ANCHOR_165,
        blazikenite_entry,
        dry_run=args.dry_run,
    )

    # 9. src/data/graphics/items.h & include/graphics.h & src/data/item_icon_table.h
    append_before_endif_or_eof(
        "src/data/graphics/items.h",
        "gItemIcon_Blazikenite",
        'const u32 gItemIcon_Blazikenite[] = INCBIN_U32("graphics/items/icons/blazikenite.4bpp.lz");\nconst u32 gItemIconPalette_Blazikenite[] = INCBIN_U32("graphics/items/icon_palettes/blazikenite.gbapal.lz");',
        dry_run=args.dry_run,
    )

    append_before_endif_or_eof(
        "include/graphics.h",
        "gItemIcon_Blazikenite",
        "extern const u32 gItemIcon_Blazikenite[];\nextern const u32 gItemIconPalette_Blazikenite[];",
        dry_run=args.dry_run,
    )

    patch_file(
        "src/data/item_icon_table.h",
        "[ITEM_BLAZIKENITE]",
        ICON_TABLE_ANCHOR_165,
        "    [ITEM_EXP_ALL] = {gItemIcon_ExpShare, gItemIconPalette_ExpShare},\n    // GEN_DEXNAV_V1: icone reutilizado do ITEMFINDER (placeholder;\n    // arte propria do DexNav fica para fatia futura).\n    [ITEM_DEXNAV] = {gItemIcon_Itemfinder, gItemIconPalette_Itemfinder},\n    [ITEM_BLAZIKENITE] = {gItemIcon_Blazikenite, gItemIconPalette_Blazikenite},\n    // Return to field arrow",
        dry_run=args.dry_run,
    )

    # 10. include/pokemon.h e src/pokemon.c (dex map direto + tabela pedra -> (base, mega) + validacao)
    patch_file(
        "include/pokemon.h",
        "GetMegaEvolutionTargetSpecies",
        "#endif // GUARD_POKEMON_H",
        """struct MegaEvolution
{
    u16 item;
    u16 baseSpecies;
    u16 megaSpecies;
};

u16 GetMegaEvolutionTargetSpecies(u16 species, u16 heldItem);

#endif // GUARD_POKEMON_H""",
        dry_run=args.dry_run,
    )

    patch_file(
        "src/pokemon.c",
        "[SPECIES_BLAZIKEN_MEGA - 1] = NATIONAL_DEX_BLAZIKEN,",
        "    SPECIES_TO_NATIONAL(CHIMECHO),",
        "    SPECIES_TO_NATIONAL(CHIMECHO),\n    [SPECIES_BLAZIKEN_MEGA - 1] = NATIONAL_DEX_BLAZIKEN,",
        dry_run=args.dry_run,
    )

    patch_file(
        "src/pokemon.c",
        "gMegaEvolutionTable",
        "u16 GetEvolutionTargetSpecies(",
        """static const struct MegaEvolution gMegaEvolutionTable[] =
{
    { ITEM_BLAZIKENITE, SPECIES_BLAZIKEN, SPECIES_BLAZIKEN_MEGA },
};

u16 GetMegaEvolutionTargetSpecies(u16 species, u16 heldItem)
{
    u32 i;
    if (heldItem == ITEM_NONE)
        return SPECIES_NONE;
    for (i = 0; i < ARRAY_COUNT(gMegaEvolutionTable); i++)
    {
        if (gMegaEvolutionTable[i].item == heldItem && gMegaEvolutionTable[i].baseSpecies == species)
            return gMegaEvolutionTable[i].megaSpecies;
    }
    return SPECIES_NONE;
}

u16 GetEvolutionTargetSpecies(""",
        dry_run=args.dry_run,
    )

    # 11. Tabelas de sprite reserva para SPECIES_BLAZIKEN_MEGA (apontando para Blaziken base)
    sprite_tables = [
        ("src/data/pokemon_graphics/front_pic_table.h", "    SPECIES_SPRITE(BLAZIKEN, gMonFrontPic_Blaziken),", "    SPECIES_SPRITE(BLAZIKEN_MEGA, gMonFrontPic_Blaziken),"),
        ("src/data/pokemon_graphics/back_pic_table.h", "    SPECIES_SPRITE(BLAZIKEN, gMonBackPic_Blaziken),", "    SPECIES_SPRITE(BLAZIKEN_MEGA, gMonBackPic_Blaziken),"),
        ("src/data/pokemon_graphics/palette_table.h", "    SPECIES_PAL(BLAZIKEN, gMonPalette_Blaziken),", "    SPECIES_PAL(BLAZIKEN_MEGA, gMonPalette_Blaziken),"),
        ("src/data/pokemon_graphics/shiny_palette_table.h", "    SPECIES_SHINY_PAL(BLAZIKEN, gMonShinyPalette_Blaziken),", "    SPECIES_SHINY_PAL(BLAZIKEN_MEGA, gMonShinyPalette_Blaziken),"),
    ]
    for path, anchor_line, add_line in sprite_tables:
        if os.path.exists(path):
            patch_file(
                path,
                "BLAZIKEN_MEGA",
                anchor_line,
                anchor_line + "\n" + add_line,
                dry_run=args.dry_run,
            )


if __name__ == "__main__":
    main()
