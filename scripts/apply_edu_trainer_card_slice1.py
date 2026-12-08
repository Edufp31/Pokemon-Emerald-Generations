#!/usr/bin/env python3
"""
Aplica a Fatia 1 (Cartao de Treinador estilo Sword/Shield - Hoenn expandido)
em src/trainer_card.c de forma idempotente, com suporte a --dry-run real.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

MARKER_BEGIN = "/* === SWSH_HOENN_TRAINER_CARD_BEGIN === */"
MARKER_END = "/* === SWSH_HOENN_TRAINER_CARD_END === */"

SWSH_STRINGS_BLOCK = f"""{MARKER_BEGIN}
// Textos sem acento para o estilo Sword/Shield (regiao unica: Hoenn expandido)
static const u8 sSwShText_NameLabel[]   = _("NOME");
static const u8 sSwShText_TimeLabel[]   = _("TEMPO");
static const u8 sSwShText_BadgesLabel[] = _("INSIGNIAS");
static const u8 sSwShText_SeenLabel[]   = _("POKEMON VISTOS");
static const u8 sSwShText_CaughtLabel[] = _("POKEMON CAPTURADOS");
static const u8 sSwShText_Slash[]       = _("/");
static const u8 sSwShText_SwShTag[]     = _("SWSH // HOENN");
{MARKER_END}"""


def _ensure_swsh_strings(source: str) -> tuple[str, bool]:
    if MARKER_BEGIN in source and MARKER_END in source:
        pattern = re.compile(
            re.escape(MARKER_BEGIN) + r".*?" + re.escape(MARKER_END),
            flags=re.DOTALL,
        )
        updated, count = pattern.subn(SWSH_STRINGS_BLOCK, source, count=1)
        return updated, (count > 0 and updated != source)

    anchor = "static const u8 sText_HofTime[]"
    if anchor in source:
        return source.replace(anchor, SWSH_STRINGS_BLOCK + "\n\n" + anchor, 1), True

    anchor_alt = "static const u8 sTrainerCardTextColors[]"
    if anchor_alt in source:
        return source.replace(anchor_alt, SWSH_STRINGS_BLOCK + "\n\n" + anchor_alt, 1), True

    return source + "\n\n" + SWSH_STRINGS_BLOCK + "\n", True


def _ensure_card_type_hoenn_only(source: str) -> tuple[str, bool]:
    changed = False

    # Garante regiao unica (Hoenn expandido) na selecao de tipo do cartao
    old_get_set = """static u8 GetSetCardType(void)
{
    if (sData == NULL)
    {
        if (gGameVersion == VERSION_FIRE_RED || gGameVersion == VERSION_LEAF_GREEN)
            return CARD_TYPE_FRLG;
        else if (gGameVersion == VERSION_EMERALD)
            return CARD_TYPE_EMERALD;
        else
            return CARD_TYPE_RS;
    }
    else
    {
        if (sData->trainerCard.version == VERSION_FIRE_RED || sData->trainerCard.version == VERSION_LEAF_GREEN)
        {
            sData->isHoenn = FALSE;
            return CARD_TYPE_FRLG;
        }
        else if (sData->trainerCard.version == VERSION_EMERALD)
        {
            sData->isHoenn = TRUE;
            return CARD_TYPE_EMERALD;
        }
        else
        {
            sData->isHoenn = TRUE;
            return CARD_TYPE_RS;
        }
    }
}"""

    new_get_set = """static u8 GetSetCardType(void)
{
    // Regiao unica: Hoenn expandido (sem alternancia Kanto/FRLG)
    if (sData != NULL)
        sData->isHoenn = TRUE;
    return CARD_TYPE_EMERALD;
}"""

    if old_get_set in source:
        source = source.replace(old_get_set, new_get_set, 1)
        changed = True

    old_ver_to_type = """static u8 VersionToCardType(u8 version)
{
    if (version == VERSION_FIRE_RED || version == VERSION_LEAF_GREEN)
        return CARD_TYPE_FRLG;
    else if (version == VERSION_EMERALD)
        return CARD_TYPE_EMERALD;
    else
        return CARD_TYPE_RS;
}"""

    new_ver_to_type = """static u8 VersionToCardType(u8 version)
{
    (void)version;
    return CARD_TYPE_EMERALD;
}"""

    if old_ver_to_type in source:
        source = source.replace(old_ver_to_type, new_ver_to_type, 1)
        changed = True

    return source, changed


def _ensure_seen_and_badges_helpers(source: str) -> tuple[str, bool]:
    helper_begin = "/* === SWSH_HOENN_STATS_HELPERS_BEGIN === */"
    helper_end = "/* === SWSH_HOENN_STATS_HELPERS_END === */"

    helper_block = f"""{helper_begin}
static u16 SwSh_GetSeenMonsCount(void)
{{
    if (IsNationalPokedexEnabled())
        return GetNationalPokedexCount(FLAG_GET_SEEN);
    return GetHoennPokedexCount(FLAG_GET_SEEN);
}}

static u16 SwSh_GetCaughtMonsCount(void)
{{
    return GetCaughtMonsCount();
}}

static u8 SwSh_GetEarnedBadgesCount(void)
{{
    u8 i;
    u8 count = 0;

    if (sData == NULL)
        return 0;
    for (i = 0; i < NUM_BADGES; i++)
    {{
        if (sData->badgeCount[i])
            count++;
    }}
    return count;
}}

static void SwSh_PrintFrontSwShStats(void)
{{
    u8 numBuf[16];
    u8 badgeBuf[16];
    s32 xRight;

    // Cabecalho estilo Sword/Shield (regiao Hoenn)
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_SMALL, 16, 18, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_SwShTag);

    // NOME
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 16, 33, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_NameLabel);
    StringCopy(numBuf, sData->trainerCard.playerName);
    ConvertInternationalString(numBuf, sData->language);
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 68, 33, sTrainerCardTextColors, TEXT_SKIP_DRAW, numBuf);

    // TEMPO (mantem colon blink via PrintTimeOnCard; imprime rotulo TEMPO)
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 16, 53, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_TimeLabel);

    // INSIGNIAS
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 16, 73, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_BadgesLabel);
    ConvertIntToDecimalStringN(badgeBuf, SwSh_GetEarnedBadgesCount(), STR_CONV_MODE_RIGHT_ALIGN, 2);
    xRight = GetStringRightAlignXOffset(FONT_NORMAL, badgeBuf, 136);
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, xRight, 73, sTrainerCardStatColors, TEXT_SKIP_DRAW, badgeBuf);

    // POKEMON VISTOS
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_SMALL, 16, 95, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_SeenLabel);
    ConvertIntToDecimalStringN(numBuf, SwSh_GetSeenMonsCount(), STR_CONV_MODE_RIGHT_ALIGN, 3);
    xRight = GetStringRightAlignXOffset(FONT_NORMAL, numBuf, 136);
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, xRight, 93, sTrainerCardTextColors, TEXT_SKIP_DRAW, numBuf);

    // POKEMON CAPTURADOS
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_SMALL, 16, 115, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_CaughtLabel);
    ConvertIntToDecimalStringN(numBuf, sData->trainerCard.caughtMonsCount, STR_CONV_MODE_RIGHT_ALIGN, 3);
    xRight = GetStringRightAlignXOffset(FONT_NORMAL, numBuf, 136);
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, xRight, 113, sTrainerCardStatColors, TEXT_SKIP_DRAW, numBuf);
}}
{helper_end}"""

    if helper_begin in source and helper_end in source:
        pattern = re.compile(
            re.escape(helper_begin) + r".*?" + re.escape(helper_end),
            flags=re.DOTALL,
        )
        updated, count = pattern.subn(helper_block, source, count=1)
        return updated, (count > 0 and updated != source)

    target = "static void PrintNameOnCardFront(void)"
    if target in source:
        return source.replace(target, helper_block + "\n\n" + target, 1), True

    return source + "\n\n" + helper_block + "\n", True
def _wire_into_print_flow(source: str) -> tuple[str, bool]:
    changed = False

    old_print_front = """static bool8 PrintAllOnCardFront(void)
{
    switch (sData->printState)
    {
    case 0:
        PrintNameOnCardFront();
        break;
    case 1:
        PrintIdOnCard();
        break;
    case 2:
        PrintMoneyOnCard();
        break;
    case 3:
        PrintPokedexOnCard();
        break;
    case 4:
        PrintTimeOnCard();
        break;
    case 5:
        PrintProfilePhraseOnCard();
        break;
    default:
        sData->printState = 0;
        return TRUE;
    }
    sData->printState++;
    return FALSE;
}"""

    new_print_front = """static bool8 PrintAllOnCardFront(void)
{
    switch (sData->printState)
    {
    case 0:
        SwSh_PrintFrontSwShStats();
        PrintIdOnCard();
        break;
    case 1:
        PrintTimeOnCard();
        break;
    default:
        sData->printState = 0;
        return TRUE;
    }
    sData->printState++;
    return FALSE;
}"""

    if old_print_front in source:
        source = source.replace(old_print_front, new_print_front, 1)
        changed = True

    # Ajusta rotulo de tempo na frente para usar sSwShText_TimeLabel sem duplicar em reexecucao
    old_time_label_line = (
        "        AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 16, 89, "
        "sTrainerCardTextColors, TEXT_SKIP_DRAW, gText_TrainerCardTime);"
    )
    new_time_label_line = (
        "        AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 16, 53, "
        "sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_TimeLabel);"
    )
    if old_time_label_line in source:
        source = source.replace(old_time_label_line, new_time_label_line, 1)
        changed = True

    old_time_xy = """    if (!sData->isHoenn)
    {
        x = 144;
        y = 88;
    }
    else
    {
        x = 128;
        y = 89;
    }"""

    new_time_xy = """    // Posicao alinhada ao estilo Sword/Shield (Hoenn expandido)
    x = 136;
    y = 53;"""

    if old_time_xy in source:
        source = source.replace(old_time_xy, new_time_xy, 1)
        changed = True

    return source, changed


def apply_changes(source: str) -> tuple[str, bool]:
    s1, c1 = _ensure_swsh_strings(source)
    s2, c2 = _ensure_card_type_hoenn_only(s1)
    s3, c3 = _ensure_seen_and_badges_helpers(s2)
    s4, c4 = _wire_into_print_flow(s3)
    return s4, (c1 or c2 or c3 or c4)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica Fatia 1 (Cartao de Treinador Sword/Shield - Hoenn) em trainer_card.c."
    )
    parser.add_argument(
        "--file",
        default="src/trainer_card.c",
        help="Caminho do arquivo C alvo (padrao: src/trainer_card.c)",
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