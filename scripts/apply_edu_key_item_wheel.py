#!/usr/bin/env python3
"""Apply the ORAS-style key-item wheel (SELECT) to the pinned Modern Emerald source.

Up to 4 key items can be registered to SELECT, one per D-Pad direction
(UP/RIGHT/DOWN/LEFT). On the field, SELECT with 0 registered items shows
the vanilla "no item registered" message; with exactly 1 it uses that item
directly (vanilla behaviour, including stale slots: a registered item that
left the Bag keeps its slot but is skipped); with 2 or more it opens a
4-slot chooser window and the D-Pad direction picks the item, A uses it,
B/SELECT cancels.

Donor design: pokeemerald-expansion (RHH) key-item wheel config
(I_KEY_ITEM_WHEEL / I_MAX_REGISTERED_ITEMS 4, SaveBlock1
registeredItemsExtra[]), as shipped in PKMN-World
(evilchinesefood/PKMN-World, expansion 1.16.4 dev), whose
UseRegisteredKeyItemOnField / ItemMenu_Register / Task_KeyItemWheel in
src/swsh_item_menu.c and helpers in src/item.c were the reference. No
standalone licence was found for the wheel component itself; PKMN-World's
CREDITS.md asks to carry credits forward and credit RHH for the engine,
so credits are carried in docs/KEY_ITEM_WHEEL_V1.0.md.

Adaptations to Modern Emerald ff218fcf... (vanilla bag, not the SwSh bag):
- The wheel UI is rendered with vanilla windows (CreateWindowFromRect +
  standard frame + text rows with the direction icons) instead of the
  donor's sprite boxes, affine anims and HBlank palette trick. Same
  semantics (one item per D-Pad direction), no new sprite/VRAM machinery.
- The bag list shows one registered indicator per direction, using the
  donor's 4 direction icons (graphics/bag/swsh/select_button_{up,right,
  down,left}.png from PKMN-World's SwSh bag). They render correctly in
  the vanilla bag: the bag window palette 1 has the same colours at the
  indices the icons use (black 1, white 2, red 5, grey 6).
- All new UI strings are written directly in pt-BR without accents
  (this script runs after the v0.8 translation step, so the translation
  TSV never sees them): "Pressione uma direcao do {DPAD_NONE} para
  registrar neste espaco." The {DPAD_*} tokens render in vanilla
  (keypad_icons font, used by gText_PickOk etc.).

Save layout (declared break, v1.0 bump): SaveBlock1 gains
u16 registeredItemsExtra[3] right after registeredItem (slots 2-4),
shifting fields from pcItems down by 6 bytes (data); fields at
objectEvents (0xA30) and after gain 2 more bytes of alignment padding,
for +8 total; sizeof(SaveBlock1) goes from 0x3D88 to 0x3D90. Test saves
from v0.1-v0.9
will not load their registered item correctly; that is expected and
declared in docs/KEY_ITEM_WHEEL_V1.0.md. The struct still fits the
save sectors (STATIC_ASSERT in src/save.c is a <= check).

Code changes:
- include/global.h: MAX_REGISTERED_ITEMS 4 + registeredItemsExtra[3] in
  SaveBlock1; offset comments from pcItems down shifted by +6 (and +8 from objectEvents at 0xA30 on, where 4-byte alignment adds 2 padding bytes).
- include/item.h: Get/Set/RegisteredItemIndex/CountRegisteredItems decls.
- src/item.c: the 4 helpers + SwapRegisteredBike rewritten on top of them.
- src/strings.c + include/strings.h: gText_PressAnyDpadKey and the 4
  gText_WheelDir* direction-icon strings (+ externs).
- src/item_menu.c: direction icon INCBINs; bag list prints the direction
  icon of the slot an item is registered in; context menu REGISTER ->
  DESELECT uses RegisteredItemIndex; ItemMenu_Register gains the
  deselect / slot-0-no-prompt / D-Pad-prompt flow; UseRegisteredKeyItemOnField
  gains the count>1 wheel branch; new Task_KeyItemWheel window chooser.

Files patched: include/global.h, include/item.h, include/strings.h,
src/item.c, src/strings.c, src/item_menu.c, graphics/bag/*.png.
No title, starter, menu, translation or battle-background files touched.
"""

from __future__ import annotations

import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
PROJECT_ROOT = Path(__file__).resolve().parent.parent

ICONS_ZIP = PROJECT_ROOT / "assets" / "edu_key_item_wheel" / "KeyItemWheel_DirectionIcons.zip"
ICON_FILES = (
    "select_button_up.png",
    "select_button_right.png",
    "select_button_down.png",
    "select_button_left.png",
)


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


def replace_regex(content: str, pattern: str, repl: str, expected: int, label: str) -> str:
    new_content, count = re.subn(pattern, repl, content, count=0, flags=re.MULTILINE)
    if count != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} match(es), found {count}"
        )
    return new_content


def install_direction_icons() -> None:
    if not ICONS_ZIP.is_file():
        raise SystemExit(f"Key-item wheel icon pack not found: {ICONS_ZIP}")
    with zipfile.ZipFile(ICONS_ZIP, "r") as archive:
        if archive.testzip() is not None:
            raise SystemExit(f"Key-item wheel icon pack is corrupt: {ICONS_ZIP}")
        entries = set(archive.namelist())
        missing = sorted(name for name in ICON_FILES if name not in entries)
        if missing:
            raise SystemExit(
                "Key-item wheel icon pack is missing: " + ", ".join(missing)
            )
        destination = ROOT / "graphics" / "bag"
        for name in ICON_FILES:
            (destination / name).write_bytes(archive.read(name))
    print(f"Key-item wheel: installed {len(ICON_FILES)} direction icons into graphics/bag/.")


def _shift_offset_comment(match: "re.Match[str]") -> str:
    prefix, digits, suffix = match.group(1), match.group(2), match.group(3)
    value = int(digits, 16)
    if value < 0x498:
        return match.group(0)
    # pcItems (0x498) ate objectEvents (0xA30): +6 (so os 6 bytes do array).
    # De objectEvents em diante: +8, porque objectEvents comeca com
    # bitfields u32 (alinhamento 4) e o compilador insere 2 bytes de
    # padding depois do deslocamento de 6. O sizeof final (0x3D90) nao muda.
    shifted = value + (6 if value < 0xA30 else 8)
    if digits.isupper():
        new_digits = f"{shifted:0{len(digits)}X}"
    elif digits.islower():
        new_digits = f"{shifted:0{len(digits)}x}"
    else:
        new_digits = f"{shifted:0{len(digits)}X}"
    return f"{prefix}{new_digits}{suffix}"


def patch_saveblock1() -> None:
    path = "include/global.h"
    src = read_text(path)
    # (Cacada de bugs 2026-12-08, achado M-1.) Sem esta guarda a 2a execucao
    # abortava aqui com exit 1 — e, pior, o 1o replace_exact acima casaria
    # de novo e duplicaria o #define se a 2a checagem nao abortasse antes.
    if "registeredItemsExtra[MAX_REGISTERED_ITEMS - 1]" in src:
        print("global.h: SaveBlock1 already has registeredItemsExtra[3]; skipping (idempotente).")
        return
    src = replace_exact(
        src,
        """struct SaveBlock1
{""",
        """// Key-item wheel (v1.0): up to MAX_REGISTERED_ITEMS key items can be
// registered to SELECT, one per D-Pad direction. Slot 1 reuses
// registeredItem; slots 2-4 live in registeredItemsExtra[] below.
// Adding the array shifts later fields by 6 bytes (data); fields at
// objectEvents (0xA30) and after gain 2 more bytes of alignment padding,
// for +8 total. (Cacada de bugs 2026-12-08, achado F2.)
// and breaks old test saves (v1.0 bump).
#define MAX_REGISTERED_ITEMS 4

struct SaveBlock1
{""",
        1,
        "MAX_REGISTERED_ITEMS define before SaveBlock1",
    )
    src = replace_exact(
        src,
        """    /*0x496*/ u16 registeredItem; // registered for use with SELECT button
""",
        """    /*0x496*/ u16 registeredItem; // registered for use with SELECT button (key item wheel slot 1)
    u16 registeredItemsExtra[MAX_REGISTERED_ITEMS - 1]; // key item wheel slots 2-4 (starts at 0x498)
""",
        1,
        "registeredItemsExtra in SaveBlock1",
    )
    # Shift every /*0x...*/ offset comment at or after pcItems (0x498) by +6
    # before objectEvents (0xA30), +8 from there on (alignment padding),
    # inside the SaveBlock1 struct only. The struct ends at the sizeof comment.
    start = src.index("struct SaveBlock1\n{")
    end = src.index("    // sizeof: 0x3D88", start)
    block = src[start:end]
    shifted_block, count = re.subn(
        r"(/\*0x)([0-9A-Fa-f]+)(\*/)", _shift_offset_comment, block
    )
    if count == 0:
        raise SystemExit("Patch safety check failed for SaveBlock1 offset shift: no offset comments found")
    src = src[:start] + shifted_block + src[end:]
    src = replace_exact(
        src,
        "    // sizeof: 0x3D88",
        "    // sizeof: 0x3D90",
        1,
        "SaveBlock1 sizeof comment",
    )
    write_text(path, src)
    print(f"global.h: SaveBlock1 gained registeredItemsExtra[3]; {count} offset comments scanned, pcItems is now 0x49E.")


def patch_item_header() -> None:
    path = "include/item.h"
    src = read_text(path)
    # (M-1.) A ancora abaixo sobrevive a 1a execucao (o texto novo a
    # re-inclui), entao sem esta guarda a 2a execucao duplicaria as
    # declaracoes antes de patch_item_c falhar alto.
    if "u16 GetRegisteredItem(u32 slot);" in src:
        print("item.h: registered-item helper declarations already present; skipping (idempotente).")
        return
    src = replace_exact(
        src,
        """void SwapRegisteredBike(void);
""",
        """void SwapRegisteredBike(void);
u16 GetRegisteredItem(u32 slot);
void SetRegisteredItem(u32 slot, u16 item);
s32 RegisteredItemIndex(u16 item);
u32 CountRegisteredItems(void);
""",
        1,
        "registered-item helper declarations in item.h",
    )
    write_text(path, src)
    print("item.h: registered-item helper declarations added.")


def patch_item_c() -> None:
    path = "src/item.c"
    src = read_text(path)
    # (M-1.) Guarda propria: sem ela a 2a execucao falharia alto aqui
    # (a ancora some na 1a execucao), depois de patch_item_header ja ter
    # duplicado as declaracoes em item.h.
    if "u16 GetRegisteredItem(u32 slot)\n{" in src:
        print("item.c: registered-item helpers already present; skipping (idempotente).")
        return
    src = replace_exact(
        src,
        """void SwapRegisteredBike(void)
{
    switch (gSaveBlock1Ptr->registeredItem)
    {
    case ITEM_MACH_BIKE:
        gSaveBlock1Ptr->registeredItem = ITEM_ACRO_BIKE;
        break;
    case ITEM_ACRO_BIKE:
        gSaveBlock1Ptr->registeredItem = ITEM_MACH_BIKE;
        break;
    }
}
""",
        """u16 GetRegisteredItem(u32 slot)
{
    if (slot == 0)
        return gSaveBlock1Ptr->registeredItem;
    return gSaveBlock1Ptr->registeredItemsExtra[slot - 1];
}

void SetRegisteredItem(u32 slot, u16 item)
{
    if (slot == 0)
        gSaveBlock1Ptr->registeredItem = item;
    else
        gSaveBlock1Ptr->registeredItemsExtra[slot - 1] = item;
}

s32 RegisteredItemIndex(u16 item)
{
    s32 i;
    for (i = 0; i < MAX_REGISTERED_ITEMS; i++)
    {
        u16 regItem = GetRegisteredItem(i);
        if (regItem != ITEM_NONE && (item == ITEM_NONE || regItem == item))
            return i;
    }
    return -1;
}

u32 CountRegisteredItems(void)
{
    u32 i;
    u32 count = 0;
    for (i = 0; i < MAX_REGISTERED_ITEMS; i++)
    {
        u16 regItem = GetRegisteredItem(i);
        if (regItem == ITEM_NONE)
            continue;
        if (!CheckBagHasItem(regItem, 1))
            continue;
        count++;
    }
    return count;
}

void SwapRegisteredBike(void)
{
    s32 index;
    if ((index = RegisteredItemIndex(ITEM_ACRO_BIKE)) >= 0)
        SetRegisteredItem(index, ITEM_MACH_BIKE);
    else if ((index = RegisteredItemIndex(ITEM_MACH_BIKE)) >= 0)
        SetRegisteredItem(index, ITEM_ACRO_BIKE);
}
""",
        1,
        "registered-item helpers + SwapRegisteredBike in item.c",
    )
    write_text(path, src)
    print("item.c: Get/Set/RegisteredItemIndex/CountRegisteredItems added; SwapRegisteredBike rewritten on top of them.")


def patch_strings() -> None:
    path = "src/strings.c"
    src = read_text(path)
    # (M-1.) A ancora regex casa de novo na 2a execucao (a linha
    # gText_Register sobrevive), entao sem esta guarda as 5 strings
    # seriam duplicadas antes de qualquer falha alta.
    if "gText_PressAnyDpadKey" in src:
        print("strings.c: key-item wheel strings already present; skipping (idempotente).")
        return
    # Anchor on the gText_Register line by identifier: the v0.8 translation
    # (which runs before this script in the workflow) already changed its
    # text to REGISTRAR, so an exact-text anchor would fail on the CI tree.
    src = replace_regex(
        src,
        r'^(const u8 gText_Register\[\] = _\(".*"\);)$',
        r'''\1
const u8 gText_PressAnyDpadKey[] = _("Pressione uma direcao do {DPAD_NONE}\\npara registrar neste espaco.");
const u8 gText_WheelDirUp[] = _("{DPAD_UP}");
const u8 gText_WheelDirRight[] = _("{DPAD_RIGHT}");
const u8 gText_WheelDirDown[] = _("{DPAD_DOWN}");
const u8 gText_WheelDirLeft[] = _("{DPAD_LEFT}");''',
        1,
        "key-item wheel strings after gText_Register",
    )
    write_text(path, src)
    print("strings.c: gText_PressAnyDpadKey + 4 wheel direction strings added (pt-BR, no accents).")


def patch_strings_header() -> None:
    path = "include/strings.h"
    src = read_text(path)
    # (M-1.) Mesma razao de patch_strings: a ancora sobrevive a 1a
    # execucao e os externs seriam duplicados na 2a.
    if "extern const u8 gText_PressAnyDpadKey[];" in src:
        print("strings.h: key-item wheel string externs already present; skipping (idempotente).")
        return
    src = replace_exact(
        src,
        """extern const u8 gText_Register[];
""",
        """extern const u8 gText_Register[];
extern const u8 gText_PressAnyDpadKey[];
extern const u8 gText_WheelDirUp[];
extern const u8 gText_WheelDirRight[];
extern const u8 gText_WheelDirDown[];
extern const u8 gText_WheelDirLeft[];
""",
        1,
        "key-item wheel string externs in strings.h",
    )
    write_text(path, src)
    print("strings.h: key-item wheel string externs added.")


def patch_item_menu() -> None:
    path = "src/item_menu.c"
    src = read_text(path)
    # (M-1.) Os tres primeiros replaces desta funcao casariam de novo na
    # 2a execucao (as ancoras sobrevivem) e duplicariam includes e
    # prototipos antes do 4o replace falhar alto; a guarda evita isso.
    if "static const u8 sRegisterUp_Gfx[]" in src:
        print("item_menu.c: key-item wheel already applied; skipping (idempotente).")
        return

    # --- includes for the wheel window helpers. -----------------------
    src = replace_exact(
        src,
        '#include "event_object_movement.h"\n',
        '#include "event_object_movement.h"\n#include "event_object_lock.h"\n',
        1,
        "event_object_lock.h include",
    )
    src = replace_exact(
        src,
        '#include "script.h"\n',
        '#include "script.h"\n#include "script_menu.h"\n',
        1,
        "script_menu.h include",
    )

    # --- forward declarations for the register flow. ------------------
    src = replace_exact(
        src,
        """static void ItemMenu_Register(u8);
""",
        """static void ItemMenu_Register(u8);
static void Task_RegisterUsingDpad(u8);
static void RefreshBagAfterRegister(u8);
""",
        1,
        "register-flow prototypes",
    )

    # --- direction icon bitmaps + table. -------------------------------
    # The vanilla single SELECT icon (sRegisteredSelect_Gfx) is dropped:
    # its only use site is replaced by the per-direction icons below.
    src = replace_exact(
        src,
        """static const u8 sRegisteredSelect_Gfx[] = INCBIN_U8("graphics/bag/select_button.4bpp");
""",
        """// Key-item wheel (v1.0): one registered indicator per D-Pad direction.
// The icons render correctly in the vanilla bag: bag window palette 1
// has the same colours at the indices they use (black 1, white 2,
// red 5, grey 6).
static const u8 sRegisterUp_Gfx[]    = INCBIN_U8("graphics/bag/select_button_up.4bpp");
static const u8 sRegisterRight_Gfx[] = INCBIN_U8("graphics/bag/select_button_right.4bpp");
static const u8 sRegisterDown_Gfx[]  = INCBIN_U8("graphics/bag/select_button_down.4bpp");
static const u8 sRegisterLeft_Gfx[]  = INCBIN_U8("graphics/bag/select_button_left.4bpp");
static const u8 *const sRegisteredDir_Gfx[MAX_REGISTERED_ITEMS] = {sRegisterUp_Gfx, sRegisterRight_Gfx, sRegisterDown_Gfx, sRegisterLeft_Gfx};
""",
        1,
        "direction icon bitmaps",
    )

    # --- bag list: direction icon instead of the single SELECT icon. --
    src = replace_exact(
        src,
        """        else
        {
            // Print registered icon
            if (gSaveBlock1Ptr->registeredItem != ITEM_NONE && gSaveBlock1Ptr->registeredItem == itemId)
                BlitBitmapToWindow(windowId, sRegisteredSelect_Gfx, 96, y - 1, 24, 16);
        }
""",
        """        else
        {
            // Print registered icon (one per D-Pad direction, key-item wheel)
            s32 regSlot;
            if (itemId != ITEM_NONE && (regSlot = RegisteredItemIndex(itemId)) >= 0)
                BlitBitmapToWindow(windowId, sRegisteredDir_Gfx[regSlot], 96, y - 1, 24, 16);
        }
""",
        1,
        "bag list direction icon",
    )

    # --- context menu: REGISTER -> DESELECT for any registered slot. --
    src = replace_exact(
        src,
        """                if (gSaveBlock1Ptr->registeredItem == gSpecialVar_ItemId)
                    gBagMenu->contextMenuItemsBuffer[1] = ACTION_DESELECT;
""",
        """                if (RegisteredItemIndex(gSpecialVar_ItemId) >= 0)
                    gBagMenu->contextMenuItemsBuffer[1] = ACTION_DESELECT;
""",
        1,
        "context menu DESELECT check",
    )

    # --- register flow: deselect / slot 0 / D-Pad prompt. -------------
    src = replace_exact(
        src,
        """static void ItemMenu_Register(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    u16 *scrollPos = &gBagPosition.scrollPosition[gBagPosition.pocket];
    u16 *cursorPos = &gBagPosition.cursorPosition[gBagPosition.pocket];

    if (gSaveBlock1Ptr->registeredItem == gSpecialVar_ItemId)
        gSaveBlock1Ptr->registeredItem = ITEM_NONE;
    else
        gSaveBlock1Ptr->registeredItem = gSpecialVar_ItemId;
    DestroyListMenuTask(tListTaskId, scrollPos, cursorPos);
    LoadBagItemListBuffers(gBagPosition.pocket);
    tListTaskId = ListMenuInit(&gMultiuseListMenuTemplate, *scrollPos, *cursorPos);
    ScheduleBgCopyTilemapToVram(0);
    ItemMenu_Cancel(taskId);
}
""",
        """// Returns [1-4] based on D-Pad input, or 0 otherwise. If check, requires
// that slot to hold a key item still in the Bag.
static u32 DpadInputToRegisteredItemIndex(bool32 check)
{
    u32 i = 0;
    if (JOY_NEW(DPAD_UP))
        i = 1;
    else if (JOY_NEW(DPAD_RIGHT))
        i = 2;
    else if (JOY_NEW(DPAD_DOWN))
        i = 3;
    else if (JOY_NEW(DPAD_LEFT))
        i = 4;
    if (i && check)
    {
        u16 item = GetRegisteredItem(i - 1);
        if (item == ITEM_NONE || CheckBagHasItem(item, 1) != TRUE)
            i = 0;
    }
    return i;
}

static void RefreshBagAfterRegister(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    u16 *scrollPos = &gBagPosition.scrollPosition[gBagPosition.pocket];
    u16 *cursorPos = &gBagPosition.cursorPosition[gBagPosition.pocket];
    DestroyListMenuTask(tListTaskId, scrollPos, cursorPos);
    LoadBagItemListBuffers(gBagPosition.pocket);
    tListTaskId = ListMenuInit(&gMultiuseListMenuTemplate, *scrollPos, *cursorPos);
    ScheduleBgCopyTilemapToVram(0);
    ItemMenu_Cancel(taskId);
}

// Waits for a D-Pad direction, then registers gSpecialVar_ItemId to that slot.
static void Task_RegisterUsingDpad(u8 taskId)
{
    u32 i;
    if (JOY_NEW(B_BUTTON))
    {
        PlaySE(SE_SELECT);
        ItemMenu_Cancel(taskId);
        return;
    }
    i = DpadInputToRegisteredItemIndex(FALSE);
    if (i == 0)
        return;
    PlaySE(SE_SELECT);
    SetRegisteredItem(i - 1, gSpecialVar_ItemId);
    RefreshBagAfterRegister(taskId);
}

static void ItemMenu_Register(u8 taskId)
{
    s32 index = RegisteredItemIndex(gSpecialVar_ItemId);
    u32 count = CountRegisteredItems();

    // Already registered: deselect it.
    if (index >= 0)
    {
        SetRegisteredItem(index, ITEM_NONE);
        RefreshBagAfterRegister(taskId);
        return;
    }
    // Nothing registered yet: register to slot 0 with no prompt.
    if (count == 0)
    {
        SetRegisteredItem(0, gSpecialVar_ItemId);
        RefreshBagAfterRegister(taskId);
        return;
    }
    // Otherwise prompt for which slot (D-Pad direction). The action menu sits over the description.
    RemoveContextWindow();
    FillWindowPixelBuffer(WIN_DESCRIPTION, PIXEL_FILL(0));
    BagMenu_Print(WIN_DESCRIPTION, FONT_NORMAL, gText_PressAnyDpadKey, 3, 1, 0, 0, 0, COLORID_NORMAL);
    ScheduleBgCopyTilemapToVram(0);
    gTasks[taskId].func = Task_RegisterUsingDpad;
}
""",
        1,
        "ItemMenu_Register wheel flow",
    )

    # --- wheel chooser window + SELECT behaviour. ----------------------
    src = replace_exact(
        src,
        """#define tUsingRegisteredKeyItem data[3] // See usage in item_use.c

bool8 UseRegisteredKeyItemOnField(void)
{
    u8 taskId;

    if (InUnionRoom() == TRUE || InBattlePyramid() || InBattlePike() || InMultiPartnerRoom() == TRUE)
        return FALSE;
    HideMapNamePopUpWindow();
    ChangeBgY_ScreenOff(0, 0, BG_COORD_SET);
    if (gSaveBlock1Ptr->registeredItem != ITEM_NONE)
    {
        if (CheckBagHasItem(gSaveBlock1Ptr->registeredItem, 1) == TRUE)
        {
            LockPlayerFieldControls();
            FreezeObjectEvents();
            PlayerFreeze();
            StopPlayerAvatar();
            gSpecialVar_ItemId = gSaveBlock1Ptr->registeredItem;
            taskId = CreateTask(ItemId_GetFieldFunc(gSaveBlock1Ptr->registeredItem), 8);
            gTasks[taskId].tUsingRegisteredKeyItem = TRUE;
            return TRUE;
        }
        else
        {
            gSaveBlock1Ptr->registeredItem = ITEM_NONE;
        }
    }
    ScriptContext_SetupScript(EventScript_SelectWithoutRegisteredItem);
    return TRUE;
}

#undef tUsingRegisteredKeyItem
""",
        """#define tUsingRegisteredKeyItem data[3] // See usage in item_use.c

// Key-item wheel window (v1.0). ORAS-style SELECT wheel rendered with
// vanilla windows instead of the donor's sprite boxes: four rows, one
// per D-Pad direction, each with its direction icon and the registered
// key item's name. D-Pad moves the cursor to that slot, A uses the
// item, B/SELECT cancels.
#define KEY_ITEM_WHEEL_WIDTH  22
#define KEY_ITEM_WHEEL_HEIGHT 10
#define tWheelState  data[0]
#define tWheelWindow data[1]
#define tWheelCursor data[2]

static const u8 sKeyItemWheelEmpty[] = _("---");

static const u8 *const sKeyItemWheelDirText[MAX_REGISTERED_ITEMS] =
{
    gText_WheelDirUp,
    gText_WheelDirRight,
    gText_WheelDirDown,
    gText_WheelDirLeft,
};

static s32 KeyItemWheel_FirstUsableSlot(void)
{
    u32 i;
    for (i = 0; i < MAX_REGISTERED_ITEMS; i++)
    {
        u16 item = GetRegisteredItem(i);
        if (item != ITEM_NONE && CheckBagHasItem(item, 1) == TRUE)
            return i;
    }
    return 0;
}

static void KeyItemWheel_DrawRows(u8 windowId, s32 cursor)
{
    u32 i;
    FillWindowPixelBuffer(windowId, PIXEL_FILL(0));
    for (i = 0; i < MAX_REGISTERED_ITEMS; i++)
    {
        u16 item = GetRegisteredItem(i);
        u8 y = 8 + i * 16;
        if ((s32)i == cursor)
            AddTextPrinterParameterized(windowId, FONT_NORMAL, gText_SelectorArrow2, 8, y, TEXT_SKIP_DRAW, NULL);
        AddTextPrinterParameterized(windowId, FONT_NORMAL, sKeyItemWheelDirText[i], 20, y, TEXT_SKIP_DRAW, NULL);
        if (item != ITEM_NONE && CheckBagHasItem(item, 1) == TRUE)
        {
            CopyItemName(item, gStringVar1);
            AddTextPrinterParameterized(windowId, FONT_NORMAL, gStringVar1, 40, y, TEXT_SKIP_DRAW, NULL);
        }
        else
        {
            AddTextPrinterParameterized(windowId, FONT_NORMAL, sKeyItemWheelEmpty, 40, y, TEXT_SKIP_DRAW, NULL);
        }
    }
}

static void Task_KeyItemWheel(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    switch (tWheelState)
    {
    case 0:
        tWheelWindow = CreateWindowFromRect(3, 4, KEY_ITEM_WHEEL_WIDTH, KEY_ITEM_WHEEL_HEIGHT);
        SetStandardWindowBorderStyle(tWheelWindow, FALSE);
        tWheelCursor = KeyItemWheel_FirstUsableSlot();
        KeyItemWheel_DrawRows(tWheelWindow, tWheelCursor);
        CopyWindowToVram(tWheelWindow, COPYWIN_FULL);
        ScheduleBgCopyTilemapToVram(0);
        PlaySE(SE_WIN_OPEN);
        tWheelState = 1;
        break;
    case 1:
        if (JOY_NEW(B_BUTTON) || JOY_NEW(SELECT_BUTTON))
        {
            PlaySE(SE_SELECT);
            ClearToTransparentAndRemoveWindow(tWheelWindow);
            ScheduleBgCopyTilemapToVram(0);
            ScriptUnfreezeObjectEvents();
            UnlockPlayerFieldControls();
            DestroyTask(taskId);
            break;
        }
        if (JOY_NEW(A_BUTTON))
        {
            u8 newTaskId;
            u16 item = GetRegisteredItem(tWheelCursor);
            PlaySE(SE_SELECT);
            ClearToTransparentAndRemoveWindow(tWheelWindow);
            ScheduleBgCopyTilemapToVram(0);
            gSpecialVar_ItemId = item;
            newTaskId = CreateTask(ItemId_GetFieldFunc(item), 8);
            gTasks[newTaskId].tUsingRegisteredKeyItem = TRUE;
            DestroyTask(taskId);
            break;
        }
        {
            u32 i = DpadInputToRegisteredItemIndex(TRUE);
            if (i != 0 && (s32)(i - 1) != tWheelCursor)
            {
                tWheelCursor = i - 1;
                PlaySE(SE_SELECT);
                KeyItemWheel_DrawRows(tWheelWindow, tWheelCursor);
                CopyWindowToVram(tWheelWindow, COPYWIN_GFX);
            }
        }
        break;
    }
}

#undef tWheelState
#undef tWheelWindow
#undef tWheelCursor

bool8 UseRegisteredKeyItemOnField(void)
{
    u32 taskId;
    u32 count;

    if (InUnionRoom() == TRUE || InBattlePyramid() || InBattlePike() || InMultiPartnerRoom() == TRUE)
        return FALSE;
    HideMapNamePopUpWindow();
    ChangeBgY_ScreenOff(0, 0, BG_COORD_SET);
    count = CountRegisteredItems();
    if (count > 1)
    {
        LockPlayerFieldControls();
        FreezeObjectEvents();
        PlayerFreeze();
        StopPlayerAvatar();
        taskId = CreateTask(Task_KeyItemWheel, 8);
        gTasks[taskId].tUsingRegisteredKeyItem = TRUE;
        return TRUE;
    }
    else if (count == 1)
    {
        // The one counted item, not the first registered slot: a registered
        // key item that has left the Bag keeps its slot.
        u32 i;
        for (i = 0; i < MAX_REGISTERED_ITEMS; i++)
        {
            u16 regItem = GetRegisteredItem(i);
            if (regItem != ITEM_NONE && CheckBagHasItem(regItem, 1) == TRUE)
            {
                LockPlayerFieldControls();
                FreezeObjectEvents();
                PlayerFreeze();
                StopPlayerAvatar();
                gSpecialVar_ItemId = regItem;
                taskId = CreateTask(ItemId_GetFieldFunc(regItem), 8);
                gTasks[taskId].tUsingRegisteredKeyItem = TRUE;
                return TRUE;
            }
        }
    }
    ScriptContext_SetupScript(EventScript_SelectWithoutRegisteredItem);
    return TRUE;
}

#undef tUsingRegisteredKeyItem
""",
        1,
        "Task_KeyItemWheel + UseRegisteredKeyItemOnField wheel branch",
    )

    write_text(path, src)
    print("item_menu.c: direction icons, DESELECT check, register D-Pad flow, wheel window task, SELECT branch.")


def main() -> None:
    install_direction_icons()
    patch_saveblock1()
    patch_item_header()
    patch_item_c()
    patch_strings()
    patch_strings_header()
    patch_item_menu()
    print("Key-item wheel v1.0 applied.")


if __name__ == "__main__":
    main()
