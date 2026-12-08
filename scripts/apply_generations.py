#!/usr/bin/env python3
"""Apply the first Pokémon Emerald: Generations gameplay changes to the pinned upstream source."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()


def read_text(relative: str) -> str:
    path = ROOT / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(relative: str, content: str) -> None:
    (ROOT / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def patch_starters() -> None:
    path = "src/starter_choose.c"
    src = read_text(path)

    src = replace_exact(
        src,
        "#define STARTER_MON_COUNT   3",
        "#define STARTER_MON_COUNT   9\n#define STARTER_PAGE_SIZE   3",
        1,
        "starter count",
    )
    src = replace_exact(
        src,
        "static const u8 sPokeballCoords[STARTER_MON_COUNT][2]",
        "static const u8 sPokeballCoords[STARTER_PAGE_SIZE][2]",
        1,
        "starter ball coordinate table size",
    )
    src = replace_exact(
        src,
        "static const u8 sStarterLabelCoords[STARTER_MON_COUNT][2]",
        "static const u8 sStarterLabelCoords[STARTER_PAGE_SIZE][2]",
        1,
        "starter label coordinate table size",
    )
    src = replace_exact(
        src,
        """static const u16 sStarterMon[STARTER_MON_COUNT] =
{
    SPECIES_TREECKO,
    SPECIES_TORCHIC,
    SPECIES_MUDKIP,
};""",
        """static const u16 sStarterMon[STARTER_MON_COUNT] =
{
    // Kanto
    SPECIES_BULBASAUR,
    SPECIES_CHARMANDER,
    SPECIES_SQUIRTLE,
    // Johto
    SPECIES_CHIKORITA,
    SPECIES_CYNDAQUIL,
    SPECIES_TOTODILE,
    // Hoenn
    SPECIES_TREECKO,
    SPECIES_TORCHIC,
    SPECIES_MUDKIP,
};

static const u8 sText_StarterKanto[] = _("KANTO - GEN I");
static const u8 sText_StarterJohto[] = _("JOHTO - GEN II");
static const u8 sText_StarterHoenn[] = _("HOENN - GEN III");

static const u8 sText_StarterControls[] = _("ESQ/DIR: INICIAL\\nCIMA/BAIXO: GERACAO");""",
        1,
        "nine starter species table",
    )
    src = replace_exact(
        src,
        "if (chosenStarterId > STARTER_MON_COUNT)",
        "if (chosenStarterId >= STARTER_MON_COUNT)",
        1,
        "starter bounds check",
    )
    src = replace_exact(
        src,
        "gTasks[taskId].tStarterSelection = 1;",
        "gTasks[taskId].tStarterSelection = 0;",
        1,
        "default starter selection",
    )
    src = replace_exact(
        src,
        "AddTextPrinterParameterized(0, FONT_NORMAL, gText_BirchInTrouble, 0, 1, 0, NULL);",
        "AddTextPrinterParameterized(0, FONT_NARROW, sText_StarterControls, 0, 1, 0, NULL);",
        1,
        "starter navigation hint",
    )

    old_input = """static void Task_HandleStarterChooseInput(u8 taskId)
{
    u8 selection = gTasks[taskId].tStarterSelection;

    if (JOY_NEW(A_BUTTON))
    {
        u8 spriteId;

        ClearStarterLabel();

        // Create white circle background
        spriteId = CreateSprite(&sSpriteTemplate_StarterCircle, sPokeballCoords[selection][0], sPokeballCoords[selection][1], 1);
        gTasks[taskId].tCircleSpriteId = spriteId;

        // Create Pokémon sprite
        spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), sPokeballCoords[selection][0], sPokeballCoords[selection][1]);
        gSprites[spriteId].affineAnims = &sAffineAnims_StarterPokemon;
        gSprites[spriteId].callback = SpriteCB_StarterPokemon;

        gTasks[taskId].tPkmnSpriteId = spriteId;
        gTasks[taskId].func = Task_WaitForStarterSprite;
    }
    else if (JOY_NEW(DPAD_LEFT) && selection > 0)
    {
        gTasks[taskId].tStarterSelection--;
        gTasks[taskId].func = Task_MoveStarterChooseCursor;
    }
    else if (JOY_NEW(DPAD_RIGHT) && selection < STARTER_MON_COUNT - 1)
    {
        gTasks[taskId].tStarterSelection++;
        gTasks[taskId].func = Task_MoveStarterChooseCursor;
    }
}"""
    new_input = """static void Task_HandleStarterChooseInput(u8 taskId)
{
    u8 selection = gTasks[taskId].tStarterSelection;
    u8 slot = selection % STARTER_PAGE_SIZE;

    if (JOY_NEW(A_BUTTON))
    {
        u8 spriteId;

        ClearStarterLabel();

        // Create white circle background
        spriteId = CreateSprite(&sSpriteTemplate_StarterCircle, sPokeballCoords[slot][0], sPokeballCoords[slot][1], 1);
        gTasks[taskId].tCircleSpriteId = spriteId;

        // Create Pokémon sprite
        spriteId = CreatePokemonFrontSprite(GetStarterPokemon(selection), sPokeballCoords[slot][0], sPokeballCoords[slot][1]);
        gSprites[spriteId].affineAnims = &sAffineAnims_StarterPokemon;
        gSprites[spriteId].callback = SpriteCB_StarterPokemon;

        gTasks[taskId].tPkmnSpriteId = spriteId;
        gTasks[taskId].func = Task_WaitForStarterSprite;
    }
    else if (JOY_NEW(DPAD_LEFT) && slot > 0)
    {
        gTasks[taskId].tStarterSelection--;
        gTasks[taskId].func = Task_MoveStarterChooseCursor;
    }
    else if (JOY_NEW(DPAD_RIGHT) && slot < STARTER_PAGE_SIZE - 1)
    {
        gTasks[taskId].tStarterSelection++;
        gTasks[taskId].func = Task_MoveStarterChooseCursor;
    }
    else if (JOY_NEW(DPAD_UP) && selection < STARTER_MON_COUNT - STARTER_PAGE_SIZE)
    {
        gTasks[taskId].tStarterSelection += STARTER_PAGE_SIZE;
        gTasks[taskId].func = Task_MoveStarterChooseCursor;
    }
    else if (JOY_NEW(DPAD_DOWN) && selection >= STARTER_PAGE_SIZE)
    {
        gTasks[taskId].tStarterSelection -= STARTER_PAGE_SIZE;
        gTasks[taskId].func = Task_MoveStarterChooseCursor;
    }
}"""
    src = replace_exact(src, old_input, new_input, 1, "three-page starter selection")

    # Starter label coordinates and cursor/ball animation use the selected slot within a generation.
    src = replace_exact(
        src,
        "winTemplate.tilemapLeft = sStarterLabelCoords[selection][0];\n    winTemplate.tilemapTop = sStarterLabelCoords[selection][1];",
        "winTemplate.tilemapLeft = sStarterLabelCoords[selection % STARTER_PAGE_SIZE][0];\n    winTemplate.tilemapTop = sStarterLabelCoords[selection % STARTER_PAGE_SIZE][1];",
        1,
        "starter label position",
    )
    src = replace_exact(
        src,
        "labelLeft = sStarterLabelCoords[selection][0] * 8 - 4;\n    labelRight = (sStarterLabelCoords[selection][0] + 13) * 8 + 4;\n    labelTop = sStarterLabelCoords[selection][1] * 8;\n    labelBottom = (sStarterLabelCoords[selection][1] + 4) * 8;",
        "labelLeft = sStarterLabelCoords[selection % STARTER_PAGE_SIZE][0] * 8 - 4;\n    labelRight = (sStarterLabelCoords[selection % STARTER_PAGE_SIZE][0] + 13) * 8 + 4;\n    labelTop = sStarterLabelCoords[selection % STARTER_PAGE_SIZE][1] * 8;\n    labelBottom = (sStarterLabelCoords[selection % STARTER_PAGE_SIZE][1] + 4) * 8;",
        1,
        "starter label clipping window",
    )
    src = replace_exact(
        src,
        "sprite->x = sCursorCoords[gTasks[sprite->data[0]].tStarterSelection][0];\n    sprite->y = sCursorCoords[gTasks[sprite->data[0]].tStarterSelection][1];",
        "sprite->x = sCursorCoords[gTasks[sprite->data[0]].tStarterSelection % STARTER_PAGE_SIZE][0];\n    sprite->y = sCursorCoords[gTasks[sprite->data[0]].tStarterSelection % STARTER_PAGE_SIZE][1];",
        1,
        "starter cursor slot",
    )
    src = replace_exact(
        src,
        "if (gTasks[sprite->sTaskId].tStarterSelection == sprite->sBallId)",
        "if (gTasks[sprite->sTaskId].tStarterSelection % STARTER_PAGE_SIZE == sprite->sBallId)",
        1,
        "starter ball selection animation",
    )

    label_old = """    u8 categoryText[32];
    struct WindowTemplate winTemplate;
    const u8 *speciesName;
    s32 width;
    u8 labelLeft, labelRight, labelTop, labelBottom;

    u16 species = GetStarterPokemon(selection);
    CopyMonCategoryText(SpeciesToNationalPokedexNum(species), categoryText);
    speciesName = gSpeciesNames[species];

    winTemplate = sWindowTemplate_StarterLabel;"""
    label_new = """    u8 categoryText[32];
    struct WindowTemplate winTemplate;
    const u8 *speciesName;
    const u8 *generationName;
    s32 width;
    u8 labelLeft, labelRight, labelTop, labelBottom;

    u16 species = GetStarterPokemon(selection);
    CopyMonCategoryText(SpeciesToNationalPokedexNum(species), categoryText);
    speciesName = gSpeciesNames[species];
    if (selection < STARTER_PAGE_SIZE)
        generationName = sText_StarterKanto;
    else if (selection < STARTER_PAGE_SIZE * 2)
        generationName = sText_StarterJohto;
    else
        generationName = sText_StarterHoenn;

    winTemplate = sWindowTemplate_StarterLabel;"""
    src = replace_exact(src, label_old, label_new, 1, "starter generation label data")
    label_render_old = """    width = GetStringCenterAlignXOffset(FONT_NARROW, categoryText, 0x68);
    AddTextPrinterParameterized3(sStarterLabelWindowId, FONT_NARROW, width, 1, sTextColors, 0, categoryText);

    width = GetStringCenterAlignXOffset(FONT_NORMAL, speciesName, 0x68);
    AddTextPrinterParameterized3(sStarterLabelWindowId, FONT_NORMAL, width, 17, sTextColors, 0, speciesName);"""
    label_render_new = """    width = GetStringCenterAlignXOffset(FONT_NARROW, generationName, 0x68);
    AddTextPrinterParameterized3(sStarterLabelWindowId, FONT_NARROW, width, 0, sTextColors, 0, generationName);

    width = GetStringCenterAlignXOffset(FONT_NARROW, categoryText, 0x68);
    AddTextPrinterParameterized3(sStarterLabelWindowId, FONT_NARROW, width, 9, sTextColors, 0, categoryText);

    width = GetStringCenterAlignXOffset(FONT_NORMAL, speciesName, 0x68);
    AddTextPrinterParameterized3(sStarterLabelWindowId, FONT_NORMAL, width, 17, sTextColors, 0, speciesName);"""
    src = replace_exact(src, label_render_old, label_render_new, 1, "starter generation label rendering")

    write_text(path, src)


def patch_single_normal_mode() -> None:
    path = "src/main_menu.c"
    src = read_text(path)
    old = """NewGameBirchSpeech_ClearGenderWindow(1, 1);
            gTasks[taskId].func = Task_NewGameBirchSpeech_Nuzlocke;"""
    new = """NewGameBirchSpeech_ClearGenderWindow(1, 1);
            // Generations has one fixed Normal ruleset; no challenge/difficulty picker.
            FlagClear(FLAG_HARD);
            FlagClear(FLAG_NUZLOCKE);
            gTasks[taskId].func = Task_NewGameBirchSpeech_WhatsYourName;"""
    src = replace_exact(src, old, new, 2, "fixed Normal ruleset")
    write_text(path, src)


BOSS_ITEMS = {
    "ROXANNE": ["ITEM_POTION", "ITEM_NONE", "ITEM_NONE", "ITEM_NONE"],
    "BRAWLY": ["ITEM_SUPER_POTION", "ITEM_NONE", "ITEM_NONE", "ITEM_NONE"],
    "WATTSON": ["ITEM_SUPER_POTION", "ITEM_SUPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "FLANNERY": ["ITEM_SUPER_POTION", "ITEM_SUPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "NORMAN": ["ITEM_HYPER_POTION", "ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "WINONA": ["ITEM_HYPER_POTION", "ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "TATE&LIZA": ["ITEM_HYPER_POTION", "ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "JUAN": ["ITEM_HYPER_POTION", "ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "SIDNEY": ["ITEM_FULL_RESTORE", "ITEM_FULL_RESTORE", "ITEM_NONE", "ITEM_NONE"],
    "PHOEBE": ["ITEM_FULL_RESTORE", "ITEM_FULL_RESTORE", "ITEM_NONE", "ITEM_NONE"],
    "GLACIA": ["ITEM_FULL_RESTORE", "ITEM_FULL_RESTORE", "ITEM_NONE", "ITEM_NONE"],
    "DRAKE": ["ITEM_FULL_RESTORE", "ITEM_FULL_RESTORE", "ITEM_NONE", "ITEM_NONE"],
    "WALLACE": ["ITEM_FULL_RESTORE", "ITEM_FULL_RESTORE", "ITEM_NONE", "ITEM_NONE"],
    "ARCHIE": ["ITEM_HYPER_POTION", "ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "MAXIE": ["ITEM_HYPER_POTION", "ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "MATT": ["ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE", "ITEM_NONE"],
    "SHELLY": ["ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE", "ITEM_NONE"],
}

BOSS_CLASSES = {
    "TRAINER_CLASS_LEADER",
    "TRAINER_CLASS_ELITE_FOUR",
    "TRAINER_CLASS_AQUA_LEADER",
    "TRAINER_CLASS_MAGMA_LEADER",
}
BOSS_AI_FLAGS = [
    "AI_SCRIPT_CHECK_BAD_MOVE",
    "AI_SCRIPT_TRY_TO_FAINT",
    "AI_SCRIPT_CHECK_VIABILITY",
    "AI_SCRIPT_HP_AWARE",
    "AI_SCRIPT_SETUP_FIRST_TURN",
]


def patch_trainers() -> None:
    path = "src/data/trainers.h"
    src = read_text(path)
    entry_re = re.compile(
        r"(?m)^    \[(TRAINER_[A-Z0-9_]+)\] =\n    \{\n(.*?)^    \},",
        re.DOTALL,
    )
    changed_items = set()
    changed_ai = 0

    def update_entry(match: re.Match[str]) -> str:
        nonlocal changed_ai
        trainer_id = match.group(1)
        block = match.group(2)

        name_match = re.search(r'\.trainerName\s*=\s*_\("([^"]+)"\)', block)
        trainer_name = name_match.group(1) if name_match else ""
        class_match = re.search(r"\.trainerClass\s*=\s*([A-Z0-9_]+)", block)
        trainer_class = class_match.group(1) if class_match else ""

        if trainer_class in BOSS_CLASSES or trainer_name in BOSS_ITEMS:
            ai_match = re.search(r"(\.aiFlags\s*=\s*)([^,]+)(,)", block)
            if ai_match:
                current = [flag.strip() for flag in ai_match.group(2).split("|")]
                for flag in BOSS_AI_FLAGS:
                    if flag not in current:
                        current.append(flag)
                replacement = ai_match.group(1) + " | ".join(current) + ai_match.group(3)
                block = block[:ai_match.start()] + replacement + block[ai_match.end():]
                changed_ai += 1

        if trainer_name in BOSS_ITEMS:
            items = ", ".join(BOSS_ITEMS[trainer_name])
            replacement = ".items = {" + items + "}"
            block, count = re.subn(r"\.items\s*=\s*\{[^}]*\}", replacement, block, count=1)
            if count != 1:
                raise SystemExit(f"Could not set trainer items for {trainer_id} ({trainer_name})")
            changed_items.add(trainer_name)

        return match.group(0).replace(match.group(2), block, 1)

    src = entry_re.sub(update_entry, src)
    missing = sorted(set(BOSS_ITEMS) - changed_items)
    if missing:
        raise SystemExit("Trainer item targets not found in this upstream revision: " + ", ".join(missing))
    if changed_ai < 8:
        raise SystemExit(f"Expected to upgrade at least 8 boss AI entries, upgraded {changed_ai}")
    write_text(path, src)
    print(f"Trainer pass: {len(changed_items)} boss groups receive item stocks; {changed_ai} boss AI entries upgraded.")


def main() -> None:
    patch_starters()
    patch_single_normal_mode()
    patch_trainers()
    print("Applied Pokémon Emerald: Generations gameplay baseline successfully.")


if __name__ == "__main__":
    main()
