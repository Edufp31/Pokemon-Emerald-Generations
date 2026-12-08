#!/usr/bin/env python3
"""
Aplica a ligacao dos efeitos das 10 opcoes novas do menu de configuracoes
estilo Pokemon Journey (v1.3) no projeto Pokemon Emerald: Generations.

Opcoes ligadas (as 3 nativas - velocidade do texto, estilo de batalha e som -
ja sao salvas em SaveBlock2 pelo menu):
  - Corrida automatica: andar ja corre sem segurar B (apos as Running Shoes).
  - Texto instantaneo: dialogos aparecem inteiros de uma vez (v1.6, item 9:
    nao renderiza mais de forma sincrona dentro de AddTextPrinter, e sim na
    primeira chamada de RunTextPrinters, depois que a caixa de dialogo ja
    foi desenhada - a versao anterior apagava o texto).
  - Compartilhar EXP: toda a equipe ganha EXP (como o EXP. ALL).
  - Salvamento automatico: salva sozinho apos curar no Centro Pokemon.
  - Atalho de corrida: R no mapa liga/desliga a corrida automatica.
  - Chance de shiny: 1/4096 / 1/2048 / 1/1024 na criacao e na checagem.
  - Combo de captura: +5% de captura por captura seguida da mesma especie
    (cap +100%), +8 de chance de shiny a cada 10 de combo (cap +32);
    fugir, perder a batalha (whiteout) ou pegar outra especie zera o combo.
  - Velocidade do tempo: relogio interno anda x2 / x4 / x12.
  - Exigir insignia para progredir: com OFF, HMs funcionam sem insignia.
  - Dano de veneno fora da batalha: com OFF, nao ha dano ao caminhar.

Trava das opcoes (v1.6, item 10): as 10 opcoes novas sao escolhidas UMA VEZ
ao iniciar um novo jogo - depois da fala do Prof. Birch e da escolha do
nome, o menu de configuracoes abre uma vez antes de o jogo comecar - e
depois ficam travadas: no menu de opcoes elas aparecem apagadas, sem setas,
e nao mudam mais (nem pelo atalho R). So as 3 opcoes nativas (velocidade do
texto, estilo de batalha e som) continuam mudaveis. A trava usa o ultimo
byte livre do filler_90 (optionsExtraChosen, 0xA5); saves da v1.5 tem esse
byte em 0, entao as opcoes deles continuam editaveis ate o proximo novo jogo.

Persistencia (sem quebrar saves): as 10 opcoes vao para o `filler_90[0x8]`
de SaveBlock2 (padding nao usado), empacotadas em 2 bits cada, mais o
contador do combo e a trava da escolha unica. sizeof(SaveBlock2) nao muda
(0xF2C). Saves da v1.3 carregam normalmente e ganham os valores padrao. As
opcoes sao preferencias do jogador e passam para um novo jogo como valores
iniciais da tela de escolha unica; so o combo zera no novo jogo.

Pre-requisito: o script do menu de configuracoes (apply_edu_settings_menu.py,
marcador JOURNEY_OPTION_MENU_V1) ja aplicado. Rodar DEPOIS dele.

Uso:
  python3 apply_edu_settings_wiring.py --repo /caminho/do/repo --dry-run
  python3 apply_edu_settings_wiring.py --repo /caminho/do/repo
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

MARKER = "GEN_SETTINGS_WIRING_V1"
REQUIRED_MARKER = "JOURNEY_OPTION_MENU_V1"
INCLUDE_LINE = '#include "option_menu.h"'

# ---------------------------------------------------------------------------
# Novos blocos de codigo C
# ---------------------------------------------------------------------------

NEW_FUNCTIONS_OPTION_MENU_C = r"""// GEN_SETTINGS_WIRING_V1: persist the 10 extra QoL options in SaveBlock2 filler_90
// (8 bytes of unused padding, sizeof(SaveBlock2) unchanged). Combo data lives
// in the same area.
#define OPTIONS_EXTRA_MAGIC 0xA5

// Pack order (OPT_ID order, natives skipped): INSTANT_TEXT, AUTO_SAVE,
// TIME_SPEED, AUTO_RUN, RUN_SHORTCUT, REQUIRE_BADGES, OVERWORLD_POISON,
// EXP_SHARE, SHINY_ODDS, CATCH_COMBO.
static const u8 sExtraOptionIds[10] =
{
    OPT_ID_INSTANT_TEXT,
    OPT_ID_AUTO_SAVE,
    OPT_ID_TIME_SPEED,
    OPT_ID_AUTO_RUN,
    OPT_ID_RUN_SHORTCUT,
    OPT_ID_REQUIRE_BADGES,
    OPT_ID_OVERWORLD_POISON,
    OPT_ID_EXP_SHARE,
    OPT_ID_SHINY_ODDS,
    OPT_ID_CATCH_COMBO,
};

static const u8 sExtraOptionMaxValues[10] =
{
    1, // INSTANT_TEXT (bool)
    1, // AUTO_SAVE (bool)
    3, // TIME_SPEED (0-3)
    1, // AUTO_RUN (bool)
    1, // RUN_SHORTCUT (bool)
    1, // REQUIRE_BADGES (bool)
    1, // OVERWORLD_POISON (bool)
    1, // EXP_SHARE (bool)
    2, // SHINY_ODDS (0-2)
    1, // CATCH_COMBO (bool)
};

static void OptionsExtra_SaveToSave(void)
{
    u8 i;

    for (i = 0; i < 10; i++)
    {
        u8 byteIndex = i / 4;
        u8 bitIndex = (i % 4) * 2;
        gSaveBlock2Ptr->optionsExtraPacked[byteIndex] &= ~(0x3 << bitIndex);
        gSaveBlock2Ptr->optionsExtraPacked[byteIndex] |= (sExtraOptions.values[sExtraOptionIds[i]] & 0x3) << bitIndex;
    }
    gSaveBlock2Ptr->optionsExtraPacked[2] &= 0x0F; // spare bits stay 0
    gSaveBlock2Ptr->optionsExtraMagic = OPTIONS_EXTRA_MAGIC;
}

static bool8 OptionsExtra_LoadFromSave(void)
{
    u8 i;

    if (gSaveBlock2Ptr->optionsExtraMagic != OPTIONS_EXTRA_MAGIC)
        return FALSE;
    if (gSaveBlock2Ptr->optionsExtraPacked[2] & 0xF0)
        return FALSE;
    for (i = 0; i < 10; i++)
    {
        u8 byteIndex = i / 4;
        u8 bitIndex = (i % 4) * 2;
        u8 value = (gSaveBlock2Ptr->optionsExtraPacked[byteIndex] >> bitIndex) & 0x3;
        if (value > sExtraOptionMaxValues[i])
            return FALSE;
    }
    for (i = 0; i < 10; i++)
    {
        u8 byteIndex = i / 4;
        u8 bitIndex = (i % 4) * 2;
        sExtraOptions.values[sExtraOptionIds[i]] = (gSaveBlock2Ptr->optionsExtraPacked[byteIndex] >> bitIndex) & 0x3;
    }
    return TRUE;
}

// R-button shortcut in the field flips Auto Run and writes it through to the
// save block (still needs a normal game save to reach the flash).
void OptionMenu_ToggleAutoRun(void)
{
    Options_InitDefaultsIfNeeded();
    if (sExtraOptions.values[OPT_ID_AUTO_RUN] == OPT_BOOL_ON)
        sExtraOptions.values[OPT_ID_AUTO_RUN] = OPT_BOOL_OFF;
    else
        sExtraOptions.values[OPT_ID_AUTO_RUN] = OPT_BOOL_ON;
    OptionsExtra_SaveToSave();
}

u16 OptionMenu_GetCatchComboSpecies(void)
{
    return gSaveBlock2Ptr->catchComboSpecies;
}

u8 OptionMenu_GetCatchComboCount(void)
{
    return gSaveBlock2Ptr->catchComboCount;
}

void OptionMenu_SetCatchCombo(u16 species, u8 count)
{
    gSaveBlock2Ptr->catchComboSpecies = species;
    gSaveBlock2Ptr->catchComboCount = (count > 99) ? 99 : count;
}

void OptionMenu_NoteCaughtMon(u16 species)
{
    if (!OptionMenu_IsCatchComboEnabled())
        return;
    if (species == SPECIES_NONE || species >= NUM_SPECIES)
        return;
    if (gSaveBlock2Ptr->catchComboSpecies == species && gSaveBlock2Ptr->catchComboCount < 99)
        gSaveBlock2Ptr->catchComboCount++;
    else
    {
        gSaveBlock2Ptr->catchComboSpecies = species;
        gSaveBlock2Ptr->catchComboCount = 1;
    }
}

// GEN_SETTINGS_WIRING_V1 (item 10): one-time QoL choice. The new-game flow
// calls OptionMenu_BeginNewGameChoice() before opening the options menu;
// when that menu saves, the choice is marked in the save block and the 10
// QoL options become locked. The 3 native options (text speed, battle
// style, sound) stay editable. A v1.5 save has optionsExtraChosen == 0, so
// its options stay editable until the next new game.
void OptionMenu_BeginNewGameChoice(void)
{
    sNewGameChoiceActive = TRUE;
}

bool8 OptionMenu_AreExtraOptionsLocked(void)
{
    return gSaveBlock2Ptr->optionsExtraMagic == OPTIONS_EXTRA_MAGIC
        && gSaveBlock2Ptr->optionsExtraChosen == OPTIONS_EXTRA_CHOSEN;
}

// TRUE for the 10 QoL options that lock after the new-game choice; the 3
// native options are never locked.
static bool8 OptionIsLocked(u8 optionId)
{
    if (optionId == OPT_ID_TEXT_SPEED
        || optionId == OPT_ID_BATTLE_STYLE
        || optionId == OPT_ID_SOUND)
        return FALSE;
    return OptionMenu_AreExtraOptionsLocked();
}

"""

SHINY_HELPER_POKEMON_C = r"""// GEN_SETTINGS_WIRING_V1: shiny odds from the settings menu (1/4096 / 1/2048 /
// 1/1024), plus +8 threshold per 10 catch-combo steps (cap +32). Used for
// creation AND checks, so a mon never changes shiny status while the
// setting stays the same.
static u16 GetShinyOddsThreshold(void)
{
    u8 mode = OptionMenu_GetShinyOddsMode();
    u16 threshold;
    u8 comboSteps;

    if (mode > OPT_SHINY_1_1024)
        mode = OPT_SHINY_1_4096;
    threshold = SHINY_ODDS << (mode + 1);

    if (OptionMenu_IsCatchComboEnabled())
    {
        comboSteps = OptionMenu_GetCatchComboCount() / 10;
        if (comboSteps > 4)
            comboSteps = 4;
        threshold += 8 * comboSteps;
    }
    return threshold;
}

"""

TIME_SPEED_CLOCK_C = r"""// GEN_SETTINGS_WIRING_V1: Time Speed fast-forwards the in-game clock by
// shrinking localTimeOffset (gLocalTime = RTC - offset). The rate is measured
// with the VBlank counter so it does not depend on how often this function
// is called.
// NOTE (build #72): clock.c must not gain any initialized static data.
// The previous version had three "= 0 / = FALSE" file-scope statics plus a
// "static const" lookup table inside this function; the link then failed with
// "`.data' referenced in section `.text' of src/clock.o: defined in discarded
// section `.data'". Vanilla clock.c has no static data at all, and every other
// inserted block in this project uses uninitialized statics (tentative -> .bss)
// or file-scope "static const" (-> .rodata), which linked fine. So here the
// state is left uninitialized (the first call always takes the early-return
// branch below and sets all three before any read) and the table is replaced
// by a switch, so the patched clock.c contains no datum that can land in .data.
static u32 sTimeSpeedLastVblank;
static u32 sTimeSpeedRemainder;
static bool8 sTimeSpeedBaselineSet;

static void ApplyTimeSpeedOffset(void)
{
    u8 mode = OptionMenu_GetTimeSpeedMode();
    u8 extraPerSecond;
    u32 elapsed;
    u32 extraSeconds;
    s32 seconds;
    s32 minutes;
    s32 hours;
    s32 days;

    if (mode >= OPT_TIME_COUNT)
        mode = OPT_TIME_NORMAL;

    if (mode == OPT_TIME_NORMAL || !sTimeSpeedBaselineSet)
    {
        sTimeSpeedLastVblank = gMain.vblankCounter1;
        sTimeSpeedBaselineSet = TRUE;
        sTimeSpeedRemainder = 0;
        return;
    }

    elapsed = gMain.vblankCounter1 - sTimeSpeedLastVblank;
    sTimeSpeedLastVblank = gMain.vblankCounter1;
    if (elapsed > 60 * 60 * 10)
        elapsed = 60 * 60 * 10; // never fast-forward more than 10 real minutes at once
    if (elapsed == 0)
        return;

    // Extra seconds per real second: NORMAL 0, x2 1, x4 3, x12 11.
    // (Was a "static const" table; replaced by a switch so no initialized
    // static data is added to clock.c — see note above.)
    switch (mode)
    {
    case OPT_TIME_X2:
        extraPerSecond = 1;
        break;
    case OPT_TIME_X4:
        extraPerSecond = 3;
        break;
    case OPT_TIME_X12:
        extraPerSecond = 11;
        break;
    default:
        extraPerSecond = 0;
        break;
    }

    sTimeSpeedRemainder += elapsed * extraPerSecond;
    extraSeconds = sTimeSpeedRemainder / 60;
    sTimeSpeedRemainder %= 60;
    if (extraSeconds == 0)
        return;

    // Subtract extraSeconds from the offset, normalizing each field.
    seconds = (s32)gSaveBlock2Ptr->localTimeOffset.seconds - (s32)(extraSeconds % 60);
    minutes = (s32)gSaveBlock2Ptr->localTimeOffset.minutes - (s32)((extraSeconds / 60) % 60);
    hours = (s32)gSaveBlock2Ptr->localTimeOffset.hours - (s32)((extraSeconds / 3600) % 24);
    days = (s32)gSaveBlock2Ptr->localTimeOffset.days - (s32)(extraSeconds / 86400);
    while (seconds < 0)
    {
        seconds += 60;
        minutes--;
    }
    while (minutes < 0)
    {
        minutes += 60;
        hours--;
    }
    while (hours < 0)
    {
        hours += 24;
        days--;
    }
    gSaveBlock2Ptr->localTimeOffset.seconds = (s8)seconds;
    gSaveBlock2Ptr->localTimeOffset.minutes = (s8)minutes;
    gSaveBlock2Ptr->localTimeOffset.hours = (s8)hours;
    gSaveBlock2Ptr->localTimeOffset.days = (s16)days;
}

"""

# ---------------------------------------------------------------------------
# Replacements: (relative path, anchor, replacement, expected occurrences)
# ---------------------------------------------------------------------------

REPLACEMENTS = [
    # --- SaveBlock2: reuse the 8 unused filler_90 bytes (sizeof unchanged) ---
    (
        "include/global.h",
        "    /*0x90*/ u8 filler_90[0x8];",
        "    /*0x90*/ u8 optionsExtraMagic; // 0xA5 when Generations extra QoL options have been saved (GEN_SETTINGS_WIRING_V1)\n"
        "             u8 optionsExtraPacked[3]; // 10 extra QoL options, 2 bits each, in OPT_ID order (see option_menu.h)\n"
        "             u16 catchComboSpecies; // species of last caught mon for catch combo\n"
        "             u8 catchComboCount; // current catch combo (0-99)\n"
        "             u8 optionsExtraChosen; // 0xA5 when the one-time new-game QoL choice was made (item 10, v1.6)",
        1,
    ),
    # --- option_menu.h: new public functions ---
    (
        "include/option_menu.h",
        "bool8 OptionMenu_IsOverworldPoisonEnabled(void);\n\n#endif // GUARD_OPTION_MENU_H",
        "bool8 OptionMenu_IsOverworldPoisonEnabled(void);\n"
        "// GEN_SETTINGS_WIRING_V1: extra QoL option accessors (implemented in option_menu.c)\n"
        "void OptionMenu_ToggleAutoRun(void);\n"
        "u16 OptionMenu_GetCatchComboSpecies(void);\n"
        "u8 OptionMenu_GetCatchComboCount(void);\n"
        "void OptionMenu_SetCatchCombo(u16 species, u8 count);\n"
        "void OptionMenu_NoteCaughtMon(u16 species);\n"
        "// GEN_SETTINGS_WIRING_V1 (item 10): one-time new-game QoL choice and lock.\n"
        "void OptionMenu_BeginNewGameChoice(void);\n"
        "bool8 OptionMenu_AreExtraOptionsLocked(void);\n\n"
        "#endif // GUARD_OPTION_MENU_H",
        1,
    ),
    # --- option_menu.c: forward declarations ---
    (
        "src/option_menu.c",
        "static void Options_InitDefaultsIfNeeded(void);\n"
        "static void Options_LoadToTask(u8 taskId);\n"
        "static void Options_SaveFromTask(u8 taskId);",
        "static void Options_InitDefaultsIfNeeded(void);\n"
        "static void Options_LoadToTask(u8 taskId);\n"
        "static void Options_SaveFromTask(u8 taskId);\n"
        "static bool8 OptionsExtra_LoadFromSave(void);\n"
        "static void OptionsExtra_SaveToSave(void);\n"
        "// GEN_SETTINGS_WIRING_V1 (item 10): 0xA5 in optionsExtraChosen marks the one-time new-game QoL choice.\n"
        "#define OPTIONS_EXTRA_CHOSEN 0xA5\n"
        "// GEN_SETTINGS_WIRING_V1 (item 10): TRUE while the new-game choice menu is open; cleared when it saves.\n"
        "EWRAM_DATA static bool8 sNewGameChoiceActive = FALSE;",
        1,
    ),
    # --- option_menu.c: load saved values on first use, else defaults ---
    (
        "src/option_menu.c",
        "static void Options_InitDefaultsIfNeeded(void)\n"
        "{\n"
        "    if (sExtraOptions.initialized)\n"
        "        return;\n"
        "\n"
        "    sExtraOptions.initialized = TRUE;\n"
        "    sExtraOptions.values[OPT_ID_INSTANT_TEXT]     = OPT_BOOL_OFF;",
        "static void Options_InitDefaultsIfNeeded(void)\n"
        "{\n"
        "    if (sExtraOptions.initialized)\n"
        "        return;\n"
        "\n"
        "    sExtraOptions.initialized = TRUE;\n"
        "    if (OptionsExtra_LoadFromSave())\n"
        "        return;\n"
        "    sExtraOptions.values[OPT_ID_INSTANT_TEXT]     = OPT_BOOL_OFF;",
        1,
    ),
    # --- option_menu.c: persist extra options when the menu saves ---
    (
        "src/option_menu.c",
        "    gSaveBlock2Ptr->optionsTextSpeed   = gTasks[taskId].data[tOptBase + OPT_ID_TEXT_SPEED];\n"
        "    gSaveBlock2Ptr->optionsBattleStyle = gTasks[taskId].data[tOptBase + OPT_ID_BATTLE_STYLE];\n"
        "    gSaveBlock2Ptr->optionsSound       = gTasks[taskId].data[tOptBase + OPT_ID_SOUND];\n"
        "    SetPokemonCryStereo(gSaveBlock2Ptr->optionsSound);\n"
        "}",
        "    gSaveBlock2Ptr->optionsTextSpeed   = gTasks[taskId].data[tOptBase + OPT_ID_TEXT_SPEED];\n"
        "    gSaveBlock2Ptr->optionsBattleStyle = gTasks[taskId].data[tOptBase + OPT_ID_BATTLE_STYLE];\n"
        "    gSaveBlock2Ptr->optionsSound       = gTasks[taskId].data[tOptBase + OPT_ID_SOUND];\n"
        "    SetPokemonCryStereo(gSaveBlock2Ptr->optionsSound);\n"
        "    OptionsExtra_SaveToSave();\n"
        "    // GEN_SETTINGS_WIRING_V1 (item 10): mark the one-time new-game QoL choice.\n"
        "    // Only the new-game flow sets sNewGameChoiceActive, so an ordinary\n"
        "    // options save (title screen or Start menu) never locks anything.\n"
        "    if (sNewGameChoiceActive)\n"
        "    {\n"
        "        gSaveBlock2Ptr->optionsExtraChosen = OPTIONS_EXTRA_CHOSEN;\n"
        "        sNewGameChoiceActive = FALSE;\n"
        "    }\n"
        "}",
        1,
    ),
    # --- option_menu.c: new persistence + toggle + combo functions ---
    (
        "src/option_menu.c",
        "static void MainCB2(void)\n{",
        NEW_FUNCTIONS_OPTION_MENU_C + "static void MainCB2(void)\n{",
        1,
    ),
    # --- option_menu.c: Run Shortcut help now names the R button ---
    (
        "src/option_menu.c",
        'static const u8 sHelp_RunShortcut1[]     = _("Permite ligar ou desligar a");\n'
        'static const u8 sHelp_RunShortcut2[]     = _("corrida rapida com um atalho.");',
        'static const u8 sHelp_RunShortcut1[]     = _("Aperte R no mapa para ligar ou");\n'
        'static const u8 sHelp_RunShortcut2[]     = _("desligar a corrida automatica.");',
        1,
    ),
    # --- option_menu.c: help lines shown for a locked QoL option (item 10) ---
    (
        "src/option_menu.c",
        'static const u8 sText_HelpFinish1[]     = _("Salva todas as configuracoes");\n'
        'static const u8 sText_HelpFinish2[]     = _("e retorna para o jogo.");',
        'static const u8 sText_HelpFinish1[]     = _("Salva todas as configuracoes");\n'
        'static const u8 sText_HelpFinish2[]     = _("e retorna para o jogo.");\n'
        '\n'
        '// GEN_SETTINGS_WIRING_V1 (item 10): help shown for a locked QoL option.\n'
        'static const u8 sText_HelpLocked1[]     = _("Opcao travada: foi escolhida");\n'
        'static const u8 sText_HelpLocked2[]     = _("no inicio do jogo e nao muda mais.");',
        1,
    ),
    # --- option_menu.c: locked QoL options draw muted, without arrows (item 10) ---
    (
        "src/option_menu.c",
        "        const struct OptionDef *opt = &tab->options[i];\n"
        "        u8 val = gTasks[taskId].data[tOptBase + opt->id];\n"
        "        bool8 isSelected = (i == selection);\n"
        "        u8 rowY = i * 16;\n"
        "        u8 rowBg = isSelected ? 6 : ((i & 1) ? 5 : 4);\n"
        "        const u8 *valStr = opt->choices[val];\n"
        "        s32 valOffset = GetStringCenterAlignXOffset(FONT_SMALL, valStr, 54);\n"
        "        u8 arrowColor = isSelected ? 7 : 15;\n"
        "\n"
        "        FillWindowPixelRect(WIN_OPTIONS, rowBg, 0, rowY, 224, 15);\n"
        "        FillWindowPixelRect(WIN_OPTIONS, 10, 0, rowY + 15, 224, 1);\n"
        "\n"
        "        if (isSelected)\n"
        "            FillWindowPixelRect(WIN_OPTIONS, 7, 0, rowY, 3, 15);\n"
        "\n"
        "        AddTextPrinterParameterized3(WIN_OPTIONS, FONT_SMALL, 6, rowY + 2, sColorDarkText, TEXT_SKIP_DRAW, opt->name);\n"
        "\n"
        "        // Valor a direita com setas\n"
        "        DrawLeftArrow(WIN_OPTIONS, 150, rowY + 4, arrowColor);\n"
        "        AddTextPrinterParameterized3(\n"
        "            WIN_OPTIONS,\n"
        "            FONT_SMALL,\n"
        "            156 + valOffset,\n"
        "            rowY + 2,\n"
        "            isSelected ? sColorAccentText : sColorDarkText,\n"
        "            TEXT_SKIP_DRAW,\n"
        "            valStr\n"
        "        );\n"
        "        DrawRightArrow(WIN_OPTIONS, 212, rowY + 4, arrowColor);",
        "        const struct OptionDef *opt = &tab->options[i];\n"
        "        u8 val = gTasks[taskId].data[tOptBase + opt->id];\n"
        "        bool8 isSelected = (i == selection);\n"
        "        // GEN_SETTINGS_WIRING_V1 (item 10): locked QoL options are drawn muted, without arrows.\n"
        "        bool8 isLocked = OptionIsLocked(opt->id);\n"
        "        const u8 *nameColor = isLocked ? sColorMutedText : sColorDarkText;\n"
        "        const u8 *valColor = isLocked ? sColorMutedText : (isSelected ? sColorAccentText : sColorDarkText);\n"
        "        u8 rowY = i * 16;\n"
        "        u8 rowBg = isSelected ? 6 : ((i & 1) ? 5 : 4);\n"
        "        const u8 *valStr = opt->choices[val];\n"
        "        s32 valOffset = GetStringCenterAlignXOffset(FONT_SMALL, valStr, 54);\n"
        "        u8 arrowColor = isSelected ? 7 : 15;\n"
        "\n"
        "        FillWindowPixelRect(WIN_OPTIONS, rowBg, 0, rowY, 224, 15);\n"
        "        FillWindowPixelRect(WIN_OPTIONS, 10, 0, rowY + 15, 224, 1);\n"
        "\n"
        "        if (isSelected)\n"
        "            FillWindowPixelRect(WIN_OPTIONS, 7, 0, rowY, 3, 15);\n"
        "\n"
        "        AddTextPrinterParameterized3(WIN_OPTIONS, FONT_SMALL, 6, rowY + 2, nameColor, TEXT_SKIP_DRAW, opt->name);\n"
        "\n"
        "        // Valor a direita com setas (sem setas quando a opcao esta travada)\n"
        "        if (!isLocked)\n"
        "            DrawLeftArrow(WIN_OPTIONS, 150, rowY + 4, arrowColor);\n"
        "        AddTextPrinterParameterized3(\n"
        "            WIN_OPTIONS,\n"
        "            FONT_SMALL,\n"
        "            156 + valOffset,\n"
        "            rowY + 2,\n"
        "            valColor,\n"
        "            TEXT_SKIP_DRAW,\n"
        "            valStr\n"
        "        );\n"
        "        if (!isLocked)\n"
        "            DrawRightArrow(WIN_OPTIONS, 212, rowY + 4, arrowColor);",
        1,
    ),
    # --- option_menu.c: help footer explains the lock (item 10) ---
    (
        "src/option_menu.c",
        "    if (selection < tab->optionCount)\n"
        "    {\n"
        "        line1 = tab->options[selection].helpLine1;\n"
        "        line2 = tab->options[selection].helpLine2;\n"
        "    }\n"
        "    else if (activeTab < OPT_TAB_COUNT - 1)",
        "    // GEN_SETTINGS_WIRING_V1 (item 10): a locked QoL option explains the lock instead of its normal help.\n"
        "    if (selection < tab->optionCount && OptionIsLocked(tab->options[selection].id))\n"
        "    {\n"
        "        line1 = sText_HelpLocked1;\n"
        "        line2 = sText_HelpLocked2;\n"
        "    }\n"
        "    else if (selection < tab->optionCount)\n"
        "    {\n"
        "        line1 = tab->options[selection].helpLine1;\n"
        "        line2 = tab->options[selection].helpLine2;\n"
        "    }\n"
        "    else if (activeTab < OPT_TAB_COUNT - 1)",
        1,
    ),
    # --- option_menu.c: locked QoL options ignore value changes (item 10) ---
    (
        "src/option_menu.c",
        "    if (JOY_NEW(DPAD_RIGHT | A_BUTTON) || JOY_NEW(DPAD_LEFT))\n"
        "    {\n"
        "        const struct OptionDef *opt = &tab->options[selection];\n"
        "        s16 currentVal = gTasks[taskId].data[tOptBase + opt->id];",
        "    if (JOY_NEW(DPAD_RIGHT | A_BUTTON) || JOY_NEW(DPAD_LEFT))\n"
        "    {\n"
        "        const struct OptionDef *opt = &tab->options[selection];\n"
        "        s16 currentVal = gTasks[taskId].data[tOptBase + opt->id];\n"
        "\n"
        "        // GEN_SETTINGS_WIRING_V1 (item 10): locked QoL options cannot be changed here.\n"
        "        if (OptionIsLocked(opt->id))\n"
        "            return;",
        1,
    ),
    # --- field_player_avatar.c: Auto Run ---
    (
        "src/field_player_avatar.c",
        "    if (!(gPlayerAvatar.flags & PLAYER_AVATAR_FLAG_UNDERWATER) && (heldKeys & B_BUTTON) && FlagGet(FLAG_SYS_B_DASH)\n"
        "     && IsRunningDisallowed(gObjectEvents[gPlayerAvatar.objectEventId].currentMetatileBehavior) == 0)",
        "    // GEN_SETTINGS_WIRING_V1: Auto Run acts as if B is held.\n"
        "    if (!(gPlayerAvatar.flags & PLAYER_AVATAR_FLAG_UNDERWATER) && (heldKeys & B_BUTTON || OptionMenu_IsAutoRunEnabled()) && FlagGet(FLAG_SYS_B_DASH)\n"
        "     && IsRunningDisallowed(gObjectEvents[gPlayerAvatar.objectEventId].currentMetatileBehavior) == 0)",
        1,
    ),
    # --- gflib/text.c: Instant Text (item 9, v1.6) ---
    # Root cause (verified against upstream gflib/text.c, src/menu.c and
    # src/field_message_box.c): the v1.5 code forced speed = 0 here, which
    # takes the synchronous render-all branch of AddTextPrinter. But the
    # field message box draws its frame AFTER AddTextPrinter returns
    # (Task_DrawFieldMessage states 0-1 call DrawDialogueFrame, which refills
    # the window pixel buffer with PIXEL_FILL(1)), so the synchronously
    # rendered glyphs were wiped before ever being seen: empty white box.
    # The vanilla ScrCmd_messageinstant does it the other way round (frame
    # first, then speed 0) and works. Fix: with Instant Text on, register
    # the printer on the normal async path with textSpeed 0 (no per-char
    # delay); RenderText then draws the whole page on the first
    # RunTextPrinters frame, after the frame exists. Callers that already
    # pass speed 0 (messageinstant, battle sub-windows) keep the vanilla
    # synchronous behaviour, and TEXT_SKIP_DRAW callers are untouched.
    (
        "gflib/text.c",
        "    GenerateFontHalfRowLookupTable(printerTemplate->fgColor, printerTemplate->bgColor, printerTemplate->shadowColor);\n"
        "    if (speed != TEXT_SKIP_DRAW && speed != 0)\n"
        "    {\n"
        "        --sTempTextPrinter.textSpeed;\n"
        "        sTextPrinters[printerTemplate->windowId] = sTempTextPrinter;\n"
        "    }",
        "    GenerateFontHalfRowLookupTable(printerTemplate->fgColor, printerTemplate->bgColor, printerTemplate->shadowColor);\n"
        "    if (OptionMenu_IsInstantTextEnabled() && speed != TEXT_SKIP_DRAW && speed != 0)\n"
        "    {\n"
        "        // GEN_SETTINGS_WIRING_V1 (item 9): Instant Text shows the whole text at\n"
        "        // once, but it must NOT render synchronously here. The field message\n"
        "        // box task draws the dialogue frame (DrawDialogueFrame refills the\n"
        "        // window pixel buffer) AFTER AddTextPrinter returns, so text rendered\n"
        "        // here would be wiped before it is ever displayed (empty message\n"
        "        // box). Register the printer normally with no per-char delay instead;\n"
        "        // RenderText draws the whole page on the first RunTextPrinters frame,\n"
        "        // after the frame exists (see the repeats change below).\n"
        "        sTempTextPrinter.textSpeed = 0;\n"
        "        sTextPrinters[printerTemplate->windowId] = sTempTextPrinter;\n"
        "    }\n"
        "    else if (speed != TEXT_SKIP_DRAW && speed != 0)\n"
        "    {\n"
        "        --sTempTextPrinter.textSpeed;\n"
        "        sTextPrinters[printerTemplate->windowId] = sTempTextPrinter;\n"
        "    }",
        1,
    ),
    # --- gflib/text.c: RenderText renders a whole page per call (item 9) ---
    # With textSpeed 0 the per-char delay is already skipped; the only thing
    # still spreading the text over frames is `repeats` (1-2 glyphs per call,
    # from GetPlayerTextSpeed). Render the whole page in one call instead.
    # Wait/scroll/clear/pause states still return RENDER_UPDATE, so a
    # multi-page message still pauses for input at each prompt.
    (
        "gflib/text.c",
        "\t\tswitch (GetPlayerTextSpeed())\n"
        "\t\t{\n"
        "\t\t\tcase OPTIONS_TEXT_SPEED_SLOW:\n"
        "\t\t\t\trepeats = 1;\n"
        "\t\t\t\tbreak;\n"
        "\t\t\tcase OPTIONS_TEXT_SPEED_MID:\n"
        "\t\t\t\trepeats = 1;\n"
        "\t\t\t\tbreak;\n"
        "\t\t\tcase OPTIONS_TEXT_SPEED_FAST:\n"
        "\t\t\t\trepeats = 2;\n"
        "\t\t\t\tbreak;\n"
        "        }",
        "\t\tswitch (GetPlayerTextSpeed())\n"
        "\t\t{\n"
        "\t\t\tcase OPTIONS_TEXT_SPEED_SLOW:\n"
        "\t\t\t\trepeats = 1;\n"
        "\t\t\t\tbreak;\n"
        "\t\t\tcase OPTIONS_TEXT_SPEED_MID:\n"
        "\t\t\t\trepeats = 1;\n"
        "\t\t\t\tbreak;\n"
        "\t\t\tcase OPTIONS_TEXT_SPEED_FAST:\n"
        "\t\t\t\trepeats = 2;\n"
        "\t\t\t\tbreak;\n"
        "        }\n"
        "\t\t// GEN_SETTINGS_WIRING_V1 (item 9): with Instant Text on, render as\n"
        "\t\t// many glyphs as fit in one call, so the whole page appears on the\n"
        "\t\t// first RunTextPrinters frame instead of one or two letters per\n"
        "\t\t// frame. A registered printer only has textSpeed 0 through the\n"
        "\t\t// Instant Text branch of AddTextPrinter above.\n"
        "\t\tif (textPrinter->textSpeed == 0 && OptionMenu_IsInstantTextEnabled())\n"
        "\t\t\trepeats = 0xFF;",
        1,
    ),
    # --- battle_script_commands.c: Exp Share toggle ---
    (
        "src/battle_script_commands.c",
        "            bool8 expAllOn = FlagGet(FLAG_EXP_ALL);",
        "            bool8 expAllOn = FlagGet(FLAG_EXP_ALL) || OptionMenu_IsExpShareEnabled(); // GEN_SETTINGS_WIRING_V1",
        1,
    ),
    # --- battle_script_commands.c: Catch Combo bonus on catch odds ---
    (
        "src/battle_script_commands.c",
        "        if (odds > 254) // mon caught",
        "        // GEN_SETTINGS_WIRING_V1: Catch Combo bonus (+5% per step, cap +100%) on the same species.\n"
        "        if (OptionMenu_IsCatchComboEnabled() && gBattleMons[gBattlerTarget].species == OptionMenu_GetCatchComboSpecies())\n"
        "        {\n"
        "            u16 comboBonus = OptionMenu_GetCatchComboCount() * 5;\n"
        "            if (comboBonus > 100)\n"
        "                comboBonus = 100;\n"
        "            odds = (odds * (100 + comboBonus)) / 100;\n"
        "        }\n"
        "\n"
        "        if (odds > 254) // mon caught",
        1,
    ),
    # --- battle_script_commands.c: update combo on a successful catch ---
    (
        "src/battle_script_commands.c",
        "    gBattleResults.caughtMonSpecies = GetMonData(&gEnemyParty[gBattlerPartyIndexes[BATTLE_OPPOSITE(gBattlerAttacker)]], MON_DATA_SPECIES, NULL);\n"
        "    GetMonData(&gEnemyParty[gBattlerPartyIndexes[BATTLE_OPPOSITE(gBattlerAttacker)]], MON_DATA_NICKNAME, gBattleResults.caughtMonNick);",
        "    gBattleResults.caughtMonSpecies = GetMonData(&gEnemyParty[gBattlerPartyIndexes[BATTLE_OPPOSITE(gBattlerAttacker)]], MON_DATA_SPECIES, NULL);\n"
        "    OptionMenu_NoteCaughtMon(gBattleResults.caughtMonSpecies); // GEN_SETTINGS_WIRING_V1\n"
        "    GetMonData(&gEnemyParty[gBattlerPartyIndexes[BATTLE_OPPOSITE(gBattlerAttacker)]], MON_DATA_NICKNAME, gBattleResults.caughtMonNick);",
        1,
    ),
    # --- battle_util.c: fleeing breaks the catch combo ---
    (
        "src/battle_util.c",
        "    if (effect != 0)\n"
        "    {\n"
        "        gCurrentTurnActionNumber = gBattlersCount;\n"
        "        gBattleOutcome = B_OUTCOME_RAN;\n"
        "    }\n"
        "\n"
        "    return effect;\n"
        "}",
        "    if (effect != 0)\n"
        "    {\n"
        "        gCurrentTurnActionNumber = gBattlersCount;\n"
        "        gBattleOutcome = B_OUTCOME_RAN;\n"
        "    }\n"
        "\n"
        "    // GEN_SETTINGS_WIRING_V1: fleeing breaks the catch combo.\n"
        "    if (effect && OptionMenu_IsCatchComboEnabled())\n"
        "        OptionMenu_SetCatchCombo(SPECIES_NONE, 0);\n"
        "\n"
        "    return effect;\n"
        "}",
        1,
    ),
    # --- overworld.c: whiteout breaks the catch combo ---
    (
        "src/overworld.c",
        "    HealPlayerParty();\n"
        "    Overworld_ResetStateAfterWhiteOut();",
        "    HealPlayerParty();\n"
        "    // GEN_SETTINGS_WIRING_V1: whiteout breaks the catch combo.\n"
        "    if (OptionMenu_IsCatchComboEnabled())\n"
        "        OptionMenu_SetCatchCombo(SPECIES_NONE, 0);\n"
        "    Overworld_ResetStateAfterWhiteOut();",
        1,
    ),
    # --- pokemon.c: shiny threshold helper before CreateBoxMon ---
    (
        "src/pokemon.c",
        "void CreateBoxMon(struct BoxPokemon *boxMon, u16 species, u8 level, u8 fixedIV, u8 hasFixedPersonality, u32 fixedPersonality, u8 otIdType, u32 fixedOtId)\n{",
        SHINY_HELPER_POKEMON_C
        + "void CreateBoxMon(struct BoxPokemon *boxMon, u16 species, u8 level, u8 fixedIV, u8 hasFixedPersonality, u32 fixedPersonality, u8 otIdType, u32 fixedOtId)\n{",
        1,
    ),
    # --- pokemon.c: shiny check sites (3x) ---
    (
        "src/pokemon.c",
        "if (shinyValue < SHINY_ODDS)",
        "if (shinyValue < GetShinyOddsThreshold())",
        3,
    ),
    # --- pokemon.c: no-shiny OT re-roll ---
    (
        "src/pokemon.c",
        "            } while (shinyValue < SHINY_ODDS);",
        "            } while (shinyValue < GetShinyOddsThreshold());",
        1,
    ),
    # --- pokemon.c: forced-shiny personality roll ---
    (
        "src/pokemon.c",
        "personality = ((((Random() % SHINY_ODDS) ^ (HIHALF(value) ^ LOHALF(value))) ^ LOHALF(personality)) << 16) | LOHALF(personality);",
        "personality = ((((Random() % GetShinyOddsThreshold()) ^ (HIHALF(value) ^ LOHALF(value))) ^ LOHALF(personality)) << 16) | LOHALF(personality);",
        1,
    ),
    # --- pokemon.c: Shiny Charm re-roll ---
    (
        "src/pokemon.c",
        "                } while (shinyValue >= SHINY_ODDS && rolls < I_SHINY_CHARM_REROLLS);",
        "                } while (shinyValue >= GetShinyOddsThreshold() && rolls < I_SHINY_CHARM_REROLLS);",
        1,
    ),
    # --- party_menu.c: badge requirement gate ---
    (
        "src/party_menu.c",
        "        if (fieldMove <= FIELD_MOVE_WATERFALL && FlagGet(FLAG_BADGE01_GET + fieldMove) != TRUE)",
        "        // GEN_SETTINGS_WIRING_V1: with \"Exigir insignia\" off, HMs work without badges.\n"
        "        if (OptionMenu_IsBadgeRequiredForProgress() && fieldMove <= FIELD_MOVE_WATERFALL && FlagGet(FLAG_BADGE01_GET + fieldMove) != TRUE)",
        1,
    ),
    # --- field_control_avatar.c: overworld poison damage toggle ---
    (
        "src/field_control_avatar.c",
        "static bool8 UpdatePoisonStepCounter(void)\n"
        "{\n"
        "    u16 *ptr;\n"
        "\n"
        "    if (gMapHeader.mapType != MAP_TYPE_SECRET_BASE)",
        "static bool8 UpdatePoisonStepCounter(void)\n"
        "{\n"
        "    u16 *ptr;\n"
        "\n"
        "    // GEN_SETTINGS_WIRING_V1: with overworld poison damage off, no HP loss while walking.\n"
        "    if (!OptionMenu_IsOverworldPoisonEnabled())\n"
        "        return FALSE;\n"
        "\n"
        "    if (gMapHeader.mapType != MAP_TYPE_SECRET_BASE)",
        1,
    ),
    # --- field_control_avatar.c: R toggles Auto Run ---
    (
        "src/field_control_avatar.c",
        "        else\n"
        "        {\n"
        "            gPlayerAvatar.flags -= PLAYER_AVATAR_FLAG_ACRO_BIKE;\n"
        "            gPlayerAvatar.flags += PLAYER_AVATAR_FLAG_MACH_BIKE;\n"
        "            SetPlayerAvatarTransitionFlags(PLAYER_AVATAR_FLAG_MACH_BIKE);\n"
        "            PlaySE(SE_BIKE_BELL);\n"
        "        }\n"
        "    }",
        "        else\n"
        "        {\n"
        "            gPlayerAvatar.flags -= PLAYER_AVATAR_FLAG_ACRO_BIKE;\n"
        "            gPlayerAvatar.flags += PLAYER_AVATAR_FLAG_MACH_BIKE;\n"
        "            SetPlayerAvatarTransitionFlags(PLAYER_AVATAR_FLAG_MACH_BIKE);\n"
        "            PlaySE(SE_BIKE_BELL);\n"
        "        }\n"
        "    }\n"
        "\n"
        "    // GEN_SETTINGS_WIRING_V1: R toggles Auto Run when the Run Shortcut option is on (not on a bike).\n"
        "    // With the QoL options locked (item 10, v1.6), R no longer changes Auto Run.\n"
        "    if (input->pressedRButton && !TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_MACH_BIKE | PLAYER_AVATAR_FLAG_ACRO_BIKE) && OptionMenu_IsRunShortcutEnabled() && !OptionMenu_AreExtraOptionsLocked())\n"
        "    {\n"
        "        OptionMenu_ToggleAutoRun();\n"
        "        PlaySE(SE_SELECT);\n"
        "    }",
        1,
    ),
    # --- script_pokemon_util.c: Auto Save after a Pokemon Center heal ---
    (
        "src/script_pokemon_util.c",
        "        // since status is u32, the four 0 assignments here are probably for safety to prevent undefined data from reaching SetMonData.\n"
        "        arg[0] = 0;\n"
        "        arg[1] = 0;\n"
        "        arg[2] = 0;\n"
        "        arg[3] = 0;\n"
        "        SetMonData(&gPlayerParty[i], MON_DATA_STATUS, arg);\n"
        "    }\n"
        "}",
        "        // since status is u32, the four 0 assignments here are probably for safety to prevent undefined data from reaching SetMonData.\n"
        "        arg[0] = 0;\n"
        "        arg[1] = 0;\n"
        "        arg[2] = 0;\n"
        "        arg[3] = 0;\n"
        "        SetMonData(&gPlayerParty[i], MON_DATA_STATUS, arg);\n"
        "    }\n"
        "\n"
        "    // GEN_SETTINGS_WIRING_V1: Auto Save writes the save after a Pokemon Center heal.\n"
        "    if (OptionMenu_IsAutoSaveEnabled() && InPokemonCenter())\n"
        "        TrySavingData(SAVE_NORMAL);\n"
        "}",
        1,
    ),
    # --- clock.c: Time Speed fast-forward ---
    (
        "src/clock.c",
        "void DoTimeBasedEvents(void)\n"
        "{\n"
        "    if (FlagGet(FLAG_SYS_CLOCK_SET) && !InPokemonCenter())\n"
        "    {\n"
        "        RtcCalcLocalTime();\n"
        "        UpdatePerDay(&gLocalTime);\n"
        "        UpdatePerMinute(&gLocalTime);\n"
        "    }\n"
        "}",
        TIME_SPEED_CLOCK_C
        + "void DoTimeBasedEvents(void)\n"
        "{\n"
        "    if (FlagGet(FLAG_SYS_CLOCK_SET) && !InPokemonCenter())\n"
        "    {\n"
        "        ApplyTimeSpeedOffset();\n"
        "        RtcCalcLocalTime();\n"
        "        UpdatePerDay(&gLocalTime);\n"
        "        UpdatePerMinute(&gLocalTime);\n"
        "    }\n"
        "}",
        1,
    ),
    # --- new_game.c: catch combo does not carry over to a new game ---
    (
        "src/new_game.c",
        "    ResetContestLinkResults();\n"
        "    nuzlockePrev ? FlagSet(FLAG_NUZLOCKE) : FlagClear(FLAG_NUZLOCKE);",
        "    ResetContestLinkResults();\n"
        "    // GEN_SETTINGS_WIRING_V1: catch combo does not carry over to a new game (options do).\n"
        "    gSaveBlock2Ptr->catchComboSpecies = SPECIES_NONE;\n"
        "    gSaveBlock2Ptr->catchComboCount = 0;\n"
        "    nuzlockePrev ? FlagSet(FLAG_NUZLOCKE) : FlagClear(FLAG_NUZLOCKE);",
        1,
    ),
    # --- main_menu.c: one-time QoL choice at new game (item 10, v1.6) ---
    # There was no settings screen in the new-game flow: the options menu
    # was only reachable from the title screen (ACTION_OPTION) and the Start
    # menu. After the Birch speech and the naming screen, the game went
    # straight to CB2_NewGame. Hook that single handoff: open the options
    # menu once (full menu, all 13 options) and return to CB2_NewGame when
    # it closes. Saving that menu marks the choice (see Options_SaveFromTask)
    # and locks the 10 QoL options from then on.
    (
        "src/main_menu.c",
        "static void Task_NewGameBirchSpeech_Cleanup(u8 taskId)\n"
        "{\n"
        "    if (!gPaletteFade.active)\n"
        "    {\n"
        "        FreeAllWindowBuffers();\n"
        "        FreeAndDestroyMonPicSprite(gTasks[taskId].tLotadSpriteId);\n"
        "        ResetAllPicSprites();\n"
        "        SetMainCallback2(CB2_NewGame);\n"
        "        DestroyTask(taskId);\n"
        "    }\n"
        "}",
        "static void Task_NewGameBirchSpeech_Cleanup(u8 taskId)\n"
        "{\n"
        "    if (!gPaletteFade.active)\n"
        "    {\n"
        "        FreeAllWindowBuffers();\n"
        "        FreeAndDestroyMonPicSprite(gTasks[taskId].tLotadSpriteId);\n"
        "        ResetAllPicSprites();\n"
        "        // GEN_SETTINGS_WIRING_V1 (item 10): one-time QoL choice. After the\n"
        "        // Birch speech and naming, open the options menu once so the player\n"
        "        // chooses the 10 QoL options (Shiny Rate, Catch Combo, Time Speed,\n"
        "        // Exp Share, Auto Run, Instant Text, Auto Save, Run Shortcut,\n"
        "        // Require Badge, Poison Damage) before the game starts. Saving that\n"
        "        // menu marks the choice; from then on those options are locked and\n"
        "        // only the 3 native options stay editable. Returns here via\n"
        "        // gMain.savedCallback when the menu closes. (B saves at once, so\n"
        "        // the player can keep the defaults with a single press.)\n"
        "        OptionMenu_BeginNewGameChoice();\n"
        "        gMain.savedCallback = CB2_NewGame;\n"
        "        SetMainCallback2(CB2_InitOptionMenu);\n"
        "        DestroyTask(taskId);\n"
        "    }\n"
        "}",
        1,
    ),
]

# ---------------------------------------------------------------------------
# Include additions: (relative path, anchor include line, new include line)
# ---------------------------------------------------------------------------

INCLUDE_ADDITIONS = [
    ("src/field_player_avatar.c", '#include "menu.h"', INCLUDE_LINE),
    ("gflib/text.c", '#include "menu.h"', INCLUDE_LINE),
    ("src/battle_script_commands.c", '#include "event_data.h"', INCLUDE_LINE),
    ("src/battle_util.c", '#include "event_data.h"', INCLUDE_LINE),
    ("src/overworld.c", '#include "menu.h"', INCLUDE_LINE),
    ("src/pokemon.c", '#include "main.h"', INCLUDE_LINE),
    ("src/party_menu.c", '#include "menu.h"', INCLUDE_LINE),
    ("src/field_control_avatar.c", '#include "overworld.h"', INCLUDE_LINE),
    ("src/script_pokemon_util.c", '#include "menu.h"', INCLUDE_LINE),
    ("src/script_pokemon_util.c", '#include "event_data.h"', '#include "field_specials.h"'),
    ("src/script_pokemon_util.c", '#include "random.h"', '#include "save.h"'),
    ("src/clock.c", '#include "main.h"', INCLUDE_LINE),
]


def apply_replacements(text: str, rel: str) -> tuple[str, list[str]]:
    notes = []
    for path, anchor, replacement, expected in REPLACEMENTS:
        if path != rel:
            continue
        found = text.count(anchor)
        if found != expected:
            raise ValueError(
                f"{rel}: anchor esperado {expected}x, encontrado {found}x: {anchor[:80]!r}"
            )
        text = text.replace(anchor, replacement)
        notes.append(f"  - substituido {expected}x: {anchor[:60]!r}")
    return text, notes


def apply_includes(text: str, rel: str) -> tuple[str, list[str]]:
    notes = []
    for path, anchor, new_include in INCLUDE_ADDITIONS:
        if path != rel:
            continue
        if new_include in text:
            notes.append(f"  - include ja presente: {new_include}")
            continue
        found = text.count(anchor)
        if found != 1:
            raise ValueError(
                f"{rel}: include ancora esperado 1x, encontrado {found}x: {anchor!r}"
            )
        text = text.replace(anchor, anchor + "\n" + new_include, 1)
        notes.append(f"  - include adicionado apos {anchor}: {new_include}")
    return text, notes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Liga os efeitos das 10 opcoes novas do menu de configuracoes."
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("."),
        help="Raiz do repositorio pokeemerald (padrao: diretorio atual).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula as alteracoes e mostra o diff sem gravar arquivos.",
    )
    args = parser.parse_args()

    repo = args.repo.resolve()
    targets = sorted({path for path, _, _, _ in REPLACEMENTS} | {path for path, _, _ in INCLUDE_ADDITIONS})

    originals: dict[str, str] = {}
    for rel in targets:
        path = repo / rel
        if not path.is_file():
            print(f"[ERRO] Arquivo nao encontrado: {path}", file=sys.stderr)
            return 1
        originals[rel] = path.read_text(encoding="utf-8")

    # Pre-requisito: menu de configuracoes Journey aplicado.
    for rel in ("include/option_menu.h", "src/option_menu.c"):
        if REQUIRED_MARKER not in originals[rel]:
            print(
                f"[ERRO] {rel} nao tem o marcador '{REQUIRED_MARKER}'. "
                "Aplique primeiro o script do menu de configuracoes (apply_edu_settings_menu.py).",
                file=sys.stderr,
            )
            return 1

    applied = [rel for rel in targets if MARKER in originals[rel]]
    if applied and len(applied) != len(targets):
        print(
            "[ERRO] Estado parcial detectado: estes arquivos ja tem o marcador "
            f"'{MARKER}' e outros nao: {applied}. Restaure os arquivos para a "
            "versao limpa (com o menu v1.3 aplicado) antes de rodar novamente.",
            file=sys.stderr,
        )
        return 1

    if len(applied) == len(targets):
        print(
            f"[SKIP] Todos os {len(targets)} arquivos ja possuem '{MARKER}' aplicado. "
            "Nenhuma duplicacao realizada."
        )
        return 0

    results: dict[str, tuple[str, str]] = {}
    try:
        for rel in targets:
            text, notes1 = apply_replacements(originals[rel], rel)
            text, notes2 = apply_includes(text, rel)
            if MARKER not in text:
                raise ValueError(f"{rel}: marcador '{MARKER}' nao aparece apos as substituicoes")
            results[rel] = (text, "\n".join(notes1 + notes2))
    except ValueError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    for rel in targets:
        print(f"Arquivo alvo: {rel}")
        print(results[rel][1])

    if args.dry_run:
        print("\n[DRY-RUN] Nenhuma alteracao foi gravada em disco. Preview do diff:")
        for rel in targets:
            diff_lines = difflib.unified_diff(
                originals[rel].splitlines(keepends=True),
                results[rel][0].splitlines(keepends=True),
                fromfile=f"a/{rel}",
                tofile=f"b/{rel}",
                n=2,
            )
            sys.stdout.writelines(diff_lines)
        return 0

    for rel in targets:
        (repo / rel).write_text(results[rel][0], encoding="utf-8")
        print(f"[OK] Gravado: {rel}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
