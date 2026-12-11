#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fix battle message box (1.7.3 -> 1.7.4): two items from Eduardo's
mGBA test of the 1.7.3 build (2026-12-10 21:54 BRT).

ITEM 1 -- BUG: the "What will {PKMN} do?" prompt is cut off.
    gText_WhatWillPkmnDo (src/battle_message.c) has 3 explicit lines
    ("O que" / "{B_ACTIVE_NAME_WITH_PREFIX}" / "vai fazer?") -- the PT
    translation expanded the 2 vanilla lines to 3. The string is printed
    by BattlePutTextOnWindow(gDisplayedStringBattle, B_WIN_ACTION_PROMPT)
    (src/battle_controller_player.c:2657-2658) into a 14x4-tile window
    (src/battle_bg.c:174): 4 tiles tall = 2 text lines (FONT_NORMAL,
    16 px/line, text at y=1). Line 3 renders below the visible tilemap
    and never appears. The mGBA screenshots show only "O que / TORCHIC"
    with the action menu already open -- a real cut, not mid-print.
    Fix: rewrite to 2 lines ("O que {B_ACTIVE_NAME_WITH_PREFIX}" /
    "vai fazer?"). Worst case measured with the tree's real glyph table:
    "O que WIGGLYTUFF" (10-char name) = 90 px, "vai fazer?" = 54 px,
    both far below the ~192 px text area.

ITEM 2 -- the battle message box background is ugly.
    The box (B_WIN_MSG 26x4 + B_WIN_ACTION_PROMPT 14x4, both paletteNum 0
    on BG0) ships the vanilla textbox: teal fill (palette 0 index 15)
    with an orange-red border (index 13) and a dark-mauve outline
    (index 9). Eduardo wants ONLY this background changed to the game's
    SwSh standard: white fill, green border -- like the field message
    boxes (graphics/text_window/message_box.gbapal) and the intro.
    Fix: recolor palette 0 of the battle textbox
    (graphics/battle_interface/textbox_0.pal):
        15 teal    (106,164,164) -> white        (255,255,255)
        13 orange  (213, 74, 57) -> bright green (  0,248,152)
         9 mauve   ( 74, 65, 82) -> medium green ( 32,152,  8)
        14 mauve   (156, 74, 98) -> teal-green   (  0,200,184)
        11 mauve   (106, 65, 90) -> medium green ( 32,152,  8)
        12 tan     (172,106, 98) -> light green  (144,240,144)
        10 gray    (131,139,139) -> kept (neutral bevel highlight)
    The greens are copied from the SwSh field box palette
    (message_box.gbapal indices 13/6/14/7). All values are exact on
    the GBA (15-bit: every channel survives >>3 except white, which
    renders as 248,248,248 -- the same white the SwSh boxes use).
    The white text (fgColor 1) would vanish on a white fill, so the
    text colors of B_WIN_MSG and B_WIN_ACTION_PROMPT change in BOTH
    text-info structs (Normal and Arena) in src/battle_message.c:
    fgColor 1 -> 0 (black), shadowColor 6 -> 7 (light gray
    (213,205,213)); bgColor stays 15 (now white), fill 0xF stays.

    NOT touched: the battle menu (B_WIN_ACTION_MENU, palette 5, white
    with purple border), the move windows (palette 5), the HP boxes
    (sprites, own palettes), the terrain (palette slots 2-4),
    textbox_1.pal (palette 1 paints the menu frame, baked in
    textbox_map.bin rows 34-39/54-59), the tilemap and the tiles.

Stdlib-only, fail-high, idempotent: a second run prints SKIP and
exits 0. --dry-run verifies anchors and measurements and writes
nothing. Nothing is written unless every precondition passes.

Chain-order correction (latent failure found after CI #121, same
class as CI #118): textbox.4bpp is a BUILD PRODUCT (gbagfx generates
it from textbox.png at make time, step 159) and does not exist in
the pin, so at step 150 the "untouched files" check cannot require
it on disk. The check is state-aware: if textbox.4bpp exists, hash
it exactly as before; if it does not, derive the 4bpp bytes from
textbox.png in memory (stdlib PNG decode + 8x8 tile packing, the
same deterministic conversion gbagfx performs -- measured: the
derived bytes hash to the expected 4d33e7b1...) and hash those.
Either way the tiles must match the expected SHA, so a textbox.png
altered by an earlier step still fails high.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import struct
import sys
import zlib
from pathlib import Path

MARKER = "EDU_FIX_BATTLE_MSGBOX_173"

BATTLE_MESSAGE = "src/battle_message.c"
BATTLE_BG = "src/battle_bg.c"
BATTLE_CTRL_PLAYER = "src/battle_controller_player.c"
PAL0_REL = "graphics/battle_interface/textbox_0.pal"
PAL1_REL = "graphics/battle_interface/textbox_1.pal"
TILEMAP_REL = "graphics/battle_interface/textbox_map.bin"
TILES_REL = "graphics/battle_interface/textbox.4bpp"
TILES_PNG_REL = "graphics/battle_interface/textbox.png"
CHARMAP_REL = "charmap.txt"
FONTS_REL = "src/fonts.c"

# Width limit per line (px, FONT_NORMAL): the same 146 px bound the
# Fly fix used -- the old line 1 proven visible in the 1.7.3 video.
# The prompt window's text area is ~14 tiles (112 px) minus the
# frame, i.e. ~96 px usable; the worst measured line is 90 px.
MAX_LINE_PX = 96

OLD_SPAN = (
    "const u8 gText_WhatWillPkmnDo[] = _(\n"
    '    "O que\\n"\n'
    '    "{B_ACTIVE_NAME_WITH_PREFIX}\\n"\n'
    '    "vai fazer?");'
)
OLD_SPAN_SHA256 = (
    "c7e1ef3e44fdc61a3a97d3219c8c89113f4de91be97d237ca667c74449c39517"
)

NEW_LINES = [
    "O que {B_ACTIVE_NAME_WITH_PREFIX}",
    "vai fazer?",
]

NEW_SPAN = (
    "const u8 gText_WhatWillPkmnDo[] = _(\n"
    '    "O que {B_ACTIVE_NAME_WITH_PREFIX}\\n"\n'
    '    "vai fazer?");'
)

# Worst case for the placeholder: longest species/nickname (10 chars).
# KANGASKHAN and WIGGLYTUFF are both 10 glyphs and the widest names.
WORST_CASE_LINE1 = "O que WIGGLYTUFF"

# Sibling prompt strings (2 lines each, correct): prove by SHA that
# this script does not touch them.
DO_NOT_TOUCH = {
    "gText_WhatWillPkmnDo2":
        "e49570ea1f76919a07ab9ca3341bc2ced6c1a40235fca479b7a803c81bfb65ed",
    "gText_WhatWillWallyDo":
        "9ba20a98b1184b53ffdeccc0315cabcc72963ff2c94a4ed98e80fe8a41a53f4e",
}

# --- window templates (src/battle_bg.c, read-only anchors) ------------
WIN_MSG_ANCHOR = (
    "    [B_WIN_MSG] = {\n"
    "        .bg = 0,\n"
    "        .tilemapLeft = 2,\n"
    "        .tilemapTop = 15,\n"
    "        .width = 26,\n"
    "        .height = 4,\n"
    "        .paletteNum = 0,\n"
    "        .baseBlock = 0x0090,\n"
    "    },"
)
WIN_PROMPT_ANCHOR = (
    "    [B_WIN_ACTION_PROMPT] = {\n"
    "        .bg = 0,\n"
    "        .tilemapLeft = 1,\n"
    "        .tilemapTop = 35,\n"
    "        .width = 14,\n"
    "        .height = 4,\n"
    "        .paletteNum = 0,\n"
    "        .baseBlock = 0x01c0,\n"
    "    },"
)

# --- text colors (src/battle_message.c, 2 occurrences each: Normal + Arena)
OLD_MSG_INFO = (
    "    [B_WIN_MSG] = {\n"
    "        .fillValue = PIXEL_FILL(0xF),\n"
    "        .fontId = FONT_NORMAL,\n"
    "        .x = 0,\n"
    "        .y = 1,\n"
    "        .speed = 1,\n"
    "        .fgColor = 1,\n"
    "        .bgColor = 15,\n"
    "        .shadowColor = 6,\n"
    "    },"
)
NEW_MSG_INFO = OLD_MSG_INFO.replace(
    "        .fgColor = 1,\n", "        .fgColor = 0,\n"
).replace(
    "        .shadowColor = 6,\n", "        .shadowColor = 7,\n"
)
OLD_PROMPT_INFO = (
    "    [B_WIN_ACTION_PROMPT] = {\n"
    "        .fillValue = PIXEL_FILL(0xF),\n"
    "        .fontId = FONT_NORMAL,\n"
    "        .x = 1,\n"
    "        .y = 1,\n"
    "        .speed = 0,\n"
    "        .fgColor = 1,\n"
    "        .bgColor = 15,\n"
    "        .shadowColor = 6,\n"
    "    },"
)
NEW_PROMPT_INFO = OLD_PROMPT_INFO.replace(
    "        .fgColor = 1,\n", "        .fgColor = 0,\n"
).replace(
    "        .shadowColor = 6,\n", "        .shadowColor = 7,\n"
)

# --- palette 0 (graphics/battle_interface/textbox_0.pal, JASC-PAL) ----
OLD_PAL = (
    "JASC-PAL\n"
    "0100\n"
    "16\n"
    "0 0 0\n"
    "255 255 255\n"
    "255 0 0\n"
    "82 98 156\n"
    "106 139 189\n"
    "255 255 255\n"
    "106 90 115\n"
    "213 205 213\n"
    "65 74 123\n"
    "74 65 82\n"
    "131 139 139\n"
    "106 65 90\n"
    "172 106 98\n"
    "213 74 57\n"
    "156 74 98\n"
    "106 164 164\n"
)
OLD_PAL_SHA256 = (
    "14a5bb6e874cbed8ed04c018eb2c0358966a553cd0222fb981bb84c6a2c9e5a4"
)
# indices 9,11 -> (32,152,8); 12 -> (144,240,144);
# 13 -> (0,248,152); 14 -> (0,200,184); 15 -> (255,255,255).
NEW_PAL = (
    "JASC-PAL\n"
    "0100\n"
    "16\n"
    "0 0 0\n"
    "255 255 255\n"
    "255 0 0\n"
    "82 98 156\n"
    "106 139 189\n"
    "255 255 255\n"
    "106 90 115\n"
    "213 205 213\n"
    "65 74 123\n"
    "32 152 8\n"
    "131 139 139\n"
    "32 152 8\n"
    "144 240 144\n"
    "0 248 152\n"
    "0 200 184\n"
    "255 255 255\n"
)
NEW_PAL_SHA256 = hashlib.sha256(
    NEW_PAL.replace("\n", "\r\n").encode("utf-8")).hexdigest()
NEW_PAL_CRLF = NEW_PAL.replace("\n", "\r\n")
OLD_PAL_CRLF = OLD_PAL.replace("\n", "\r\n")

# Files that must stay byte-identical (prove the fix is scoped).
UNTOUCHED = {
    PAL1_REL:
        "b403ca41fd1b4479d555bfc24aa4b4bafbfad049950695aa1a9e9c5430bb47aa",
    TILEMAP_REL:
        "469a866fe10af029afea67a23f5ab0c0102c675d6a16115089712d1717550d2d",
    TILES_REL:
        "4d33e7b1b602978117aec11f95fe43f22bc5ac0ed833abba64d4c388fe5448eb",
}

SPAN_RE_TMPL = r"const u8 {ident}\[\] = _\(\s*((?:\"(?:[^\"\\]|\\.)*\"\s*)+)\);"
CHARMAP_RE = re.compile(r"^'(.)'\s*=\s*([0-9A-Fa-f]{2})")
WIDTHS_RE = re.compile(r"gFontNormalLatinGlyphWidths\[\] = \{([^}]*)\};", re.S)


def fail(msg: str) -> None:
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        fail(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def read_bytes(root: Path, relative: str) -> bytes:
    path = root / relative
    if not path.is_file():
        fail(f"Required file not found: {path}")
    return path.read_bytes()


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def write_bytes(root: Path, relative: str, data: bytes) -> None:
    (root / relative).write_bytes(data)


def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def extract_span(text: str, ident: str) -> str | None:
    m = re.search(SPAN_RE_TMPL.format(ident=re.escape(ident)), text, re.S)
    return m.group(0) if m else None


def load_widths(root: Path):
    """Glyph widths from the tree: charmap.txt + src/fonts.c.
    Returns width(str) -> px (same sum the FONT_NORMAL printer uses)."""
    try:
        charmap_text = (root / CHARMAP_REL).read_text(encoding="utf-8")
    except OSError:
        fail("charmap.txt nao existe na arvore")
    charmap: dict[str, int] = {}
    for line in charmap_text.splitlines():
        s = line.strip()
        if s.startswith("'\\''"):
            m2 = re.match(r"^'\\''\s*=\s*([0-9A-Fa-f]{2})", s)
            if m2:
                charmap["'"] = int(m2.group(1), 16)
            continue
        m = CHARMAP_RE.match(s)
        if m:
            charmap[m.group(1)] = int(m.group(2), 16)
    try:
        fonts_text = (root / FONTS_REL).read_text(encoding="utf-8")
    except OSError:
        fail("src/fonts.c nao existe na arvore")
    m = WIDTHS_RE.search(fonts_text)
    if not m:
        fail("gFontNormalLatinGlyphWidths nao encontrada em src/fonts.c")
    widths = [int(x) for x in re.findall(r"\d+", m.group(1))]
    if len(widths) < 256:
        fail("tabela de larguras com %d entradas (esperava >= 256)"
             % len(widths))

    def width(s: str) -> int:
        total = 0
        for ch in s:
            if ch not in charmap:
                fail("caractere %r sem entrada no charmap.txt" % ch)
            code = charmap[ch]
            if code >= len(widths):
                fail("codigo %#x fora da tabela de larguras" % code)
            total += widths[code]
        return total

    return width


def parse_pal(pal_text: str) -> list[tuple[int, int, int]]:
    lines = pal_text.splitlines()
    if len(lines) < 4 or lines[0] != "JASC-PAL" or lines[1] != "0100":
        fail("paleta nao e JASC-PAL 0100")
    try:
        n = int(lines[2])
    except ValueError:
        fail("contagem de cores invalida na paleta")
    if n != 16 or len(lines) != 3 + n:
        fail(f"paleta com {n} cores / {len(lines)} linhas (esperava 16)")
    colors = []
    for line in lines[3:]:
        parts = line.split()
        if len(parts) != 3:
            fail(f"linha de cor invalida na paleta: {line!r}")
        try:
            colors.append(tuple(int(p) for p in parts))
        except ValueError:
            fail(f"linha de cor invalida na paleta: {line!r}")
    return colors


def png_to_4bpp(data: bytes) -> bytes:
    """Derive the gbagfx 4bpp bytes of an indexed 4-bit PNG in memory
    (stdlib only): unfilter the scanlines, then pack 8x8 tiles
    row-major, low nibble = left pixel -- the deterministic
    conversion `make` performs when generating the .4bpp."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        fail(f"{TILES_PNG_REL} is not a PNG")
    pos = 8
    ihdr = None
    idat = b""
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if len(chunk) != length:
            fail(f"{TILES_PNG_REL}: truncated {kind!r} chunk")
        if kind == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", chunk)
        elif kind == b"IDAT":
            idat += chunk
        pos += 12 + length
    if ihdr is None or not idat:
        fail(f"{TILES_PNG_REL}: missing IHDR or IDAT chunk")
    width, height, bit_depth, color_type, _comp, _filt, interlace = ihdr
    if bit_depth != 4 or color_type != 3 or interlace != 0:
        fail(f"{TILES_PNG_REL}: expected indexed 4-bit non-interlaced "
             f"PNG, got bit depth {bit_depth}, color type {color_type}, "
             f"interlace {interlace}")
    if width % 8 or height % 8:
        fail(f"{TILES_PNG_REL}: {width}x{height} is not a multiple of 8")
    try:
        raw = zlib.decompress(idat)
    except zlib.error as exc:
        fail(f"{TILES_PNG_REL}: IDAT does not decompress ({exc})")
    stride = (width * bit_depth + 7) // 8
    if len(raw) != height * (stride + 1):
        fail(f"{TILES_PNG_REL}: decompressed {len(raw)} bytes, expected "
             f"{height * (stride + 1)}")
    rows = []
    prev = bytearray(stride)
    i = 0
    for _y in range(height):
        filt = raw[i]
        i += 1
        cur = bytearray(raw[i:i + stride])
        i += stride
        for x in range(stride):
            a = cur[x - 1] if x >= 1 else 0
            b = prev[x]
            c = prev[x - 1] if x >= 1 else 0
            if filt == 1:
                cur[x] = (cur[x] + a) & 0xFF
            elif filt == 2:
                cur[x] = (cur[x] + b) & 0xFF
            elif filt == 3:
                cur[x] = (cur[x] + (a + b) // 2) & 0xFF
            elif filt == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if (pa <= pb and pa <= pc) else (b if pb <= pc
                                                           else c)
                cur[x] = (cur[x] + pred) & 0xFF
            elif filt != 0:
                fail(f"{TILES_PNG_REL}: unknown PNG filter {filt}")
        rows.append(bytes(cur))
        prev = cur

    def px(x: int, y: int) -> int:
        byte = rows[y][x // 2]
        return (byte >> 4) if x % 2 == 0 else (byte & 0xF)

    out = bytearray()
    for ty in range(height // 8):
        for tx in range(width // 8):
            for y in range(8):
                for xb in range(4):
                    lo = px(tx * 8 + xb * 2, ty * 8 + y)
                    hi = px(tx * 8 + xb * 2 + 1, ty * 8 + y)
                    out.append(lo | (hi << 4))
    return bytes(out)


def check_untouched(root: Path) -> None:
    tiles_source = TILES_REL
    for rel, expected in UNTOUCHED.items():
        if rel == TILES_REL and not (root / rel).is_file():
            # textbox.4bpp is build-generated (make, step 159) and does
            # not exist yet at step 150: derive the same bytes from
            # the committed textbox.png instead of requiring the file.
            png_path = root / TILES_PNG_REL
            if not png_path.is_file():
                fail(f"Required file not found: {root / rel} "
                     f"(nor its source {png_path})")
            tiles_source = f"{TILES_PNG_REL} (derived 4bpp in memory; " \
                           "the .4bpp is build-generated and not " \
                           "present yet)"
            actual = sha256_bytes(png_to_4bpp(png_path.read_bytes()))
        else:
            actual = sha256_bytes(read_bytes(root, rel))
        if actual != expected:
            fail(f"Untouched file changed: {rel} (sha256 {actual[:16]}..., "
                 f"expected {expected[:16]}...) -- the tree is not in the "
                 "expected state")
    print("[OK] Untouched files byte-identical: textbox_1.pal, "
          f"textbox_map.bin, textbox tiles (read from {tiles_source})")


def patch(root: Path, dry_run: bool) -> str:
    content = read_text(root, BATTLE_MESSAGE)
    battle_bg = read_text(root, BATTLE_BG)
    ctrl_player = read_text(root, BATTLE_CTRL_PLAYER)
    # The .pal files are CRLF on disk (JASC-PAL); keep them that way.
    pal_bytes = read_bytes(root, PAL0_REL)
    pal_text = pal_bytes.decode("utf-8")

    # --- preconditions: window geometry ---------------------------------
    if WIN_MSG_ANCHOR not in battle_bg:
        fail("Precondition failed: B_WIN_MSG template (26x4 tiles, "
             "palette 0) not found in src/battle_bg.c")
    if WIN_PROMPT_ANCHOR not in battle_bg:
        fail("Precondition failed: B_WIN_ACTION_PROMPT template (14x4 "
             "tiles, palette 0) not found in src/battle_bg.c")
    print("[OK] B_WIN_MSG is 26x4 tiles, palette 0; B_WIN_ACTION_PROMPT "
          "is 14x4 tiles, palette 0 (both 4 tiles tall = 2 text lines)")
    if ctrl_player.count(
            "BattleStringExpandPlaceholdersToDisplayedString"
            "(gText_WhatWillPkmnDo);") != 1:
        fail("Precondition failed: expected exactly one use of "
             "gText_WhatWillPkmnDo (battle_controller_player.c, the "
             "player action prompt)")
    print("[OK] gText_WhatWillPkmnDo is used exactly once "
          "(battle_controller_player.c, PlayerHandleChooseAction)")

    # --- already applied / partial state --------------------------------
    if MARKER in content:
        pal_now = read_bytes(root, PAL0_REL)
        if (content.count(NEW_SPAN) == 1 and OLD_SPAN not in content
                and content.count(NEW_MSG_INFO) == 2
                and OLD_MSG_INFO not in content
                and content.count(NEW_PROMPT_INFO) == 2
                and OLD_PROMPT_INFO not in content
                and sha256_bytes(pal_now) == NEW_PAL_SHA256):
            print("SKIP: battle message box fix already applied "
                  f"({MARKER} present, 2-line string + dark text on "
                  "white/green palette in place)")
            return "SKIPPED"
        fail("Partial/corrupt state: marker " + MARKER + " present but "
             "the new string, text colors or palette are not in place "
             "-- restore the tree and re-apply from a clean state")

    # --- anchor: exact old string span, by SHA --------------------------
    span = extract_span(content, "gText_WhatWillPkmnDo")
    if span is None:
        fail("Patch safety check failed: gText_WhatWillPkmnDo not found "
             f"in {BATTLE_MESSAGE}")
    if sha256_text(span) != OLD_SPAN_SHA256 or span != OLD_SPAN:
        fail("Patch safety check failed: gText_WhatWillPkmnDo span "
             "differs from the expected 3-line state "
             f"(sha256 {sha256_text(span)[:16]}..., expected "
             f"{OLD_SPAN_SHA256[:16]}...) -- the tree is not in the "
             "expected state")
    print("[OK] Old 3-line span matches exactly (sha256 "
          f"{OLD_SPAN_SHA256[:16]}...)")

    # --- anchor: text colors (2 occurrences each: Normal + Arena) -------
    if content.count(OLD_MSG_INFO) != 2:
        fail("Precondition failed: expected exactly 2 B_WIN_MSG text "
             f"entries (Normal + Arena) in {BATTLE_MESSAGE}, found "
             f"{content.count(OLD_MSG_INFO)}")
    if content.count(OLD_PROMPT_INFO) != 2:
        fail("Precondition failed: expected exactly 2 "
             "B_WIN_ACTION_PROMPT text entries (Normal + Arena) in "
             f"{BATTLE_MESSAGE}, found {content.count(OLD_PROMPT_INFO)}")
    print("[OK] Text colors anchored: B_WIN_MSG and B_WIN_ACTION_PROMPT "
          "are fg 1 / bg 15 / shadow 6 in both Normal and Arena structs")

    # --- anchor: palette 0 (raw bytes: the file is CRLF on disk) -------
    if (sha256_bytes(pal_bytes) != OLD_PAL_SHA256
            or pal_text != OLD_PAL_CRLF):
        fail("Patch safety check failed: textbox_0.pal differs from the "
             "expected vanilla palette "
             f"(sha256 {sha256_bytes(pal_bytes)[:16]}..., expected "
             f"{OLD_PAL_SHA256[:16]}...) -- the tree is not in the "
             "expected state")
    old_colors = parse_pal(pal_text)
    print("[OK] textbox_0.pal is the vanilla palette (sha256 "
          f"{OLD_PAL_SHA256[:16]}...): fill idx 15 teal "
          f"{old_colors[15]}, border idx 13 {old_colors[13]}, "
          f"outline idx 9 {old_colors[9]}")
    check_untouched(root)

    # --- battery: measure the new lines with the tree's font table ------
    width = load_widths(root)
    if len(NEW_LINES) != 2:
        fail("New message must have exactly 2 lines for the 14x4 "
             f"prompt window, has {len(NEW_LINES)}")
    # Line 1 contains the placeholder; measure the worst case (a
    # 10-char name -- the longest species/nickname the game allows).
    w_worst = width(WORST_CASE_LINE1)
    print(f"[OK] {w_worst:3d} px (<= {MAX_LINE_PX} px): worst-case line 1 "
          f"{WORST_CASE_LINE1!r}")
    if w_worst > MAX_LINE_PX:
        fail(f"Worst-case line 1 {WORST_CASE_LINE1!r} measures "
             f"{w_worst} px, over the {MAX_LINE_PX} px limit of the "
             "prompt window's text area")
    w_line2 = width(NEW_LINES[1])
    print(f"[OK] {w_line2:3d} px (<= {MAX_LINE_PX} px): line 2 "
          f"{NEW_LINES[1]!r}")
    if w_line2 > MAX_LINE_PX:
        fail(f"New line 2 measures {w_line2} px, over the "
             f"{MAX_LINE_PX} px limit")
    print("[INFO] Old lines measured: 'O que' "
          f"{width('O que')} px, 'vai fazer?' {w_line2} px "
          "(line 3 of the old string was the name line; the prompt "
          "window shows only 2 lines, so the 3rd line never appeared)")

    # --- battery: validate the new palette ------------------------------
    new_colors = parse_pal(NEW_PAL)
    changed = {i for i in range(16) if old_colors[i] != new_colors[i]}
    if changed != {9, 11, 12, 13, 14, 15}:
        fail(f"New palette changes indices {sorted(changed)}, expected "
             "[9, 11, 12, 13, 14, 15]")
    for idx, rgb in ((9, (32, 152, 8)), (11, (32, 152, 8)),
                     (12, (144, 240, 144)), (13, (0, 248, 152)),
                     (14, (0, 200, 184)), (15, (255, 255, 255))):
        if new_colors[idx] != rgb:
            fail(f"New palette index {idx} is {new_colors[idx]}, "
                 f"expected {rgb}")
    # Every new channel survives the GBA 15-bit conversion (>>3, *8)
    # except white, which renders as 248 -- the SwSh boxes' white.
    for idx in sorted(changed):
        r, g, b = new_colors[idx]
        if (r >> 3 << 3, g >> 3 << 3, b >> 3 << 3) not in (
                (r, g, b), (248, 248, 248)):
            fail(f"New palette index {idx} {(r, g, b)} would shift on "
                 "the GBA 15-bit palette")
    print("[OK] New palette 0 validated: indices 9/11/12/13/14/15 "
          "recolored, the other 10 indices untouched, all values exact "
          "on the GBA (white renders 248,248,248 like the SwSh boxes)")

    # --- compute all replacements in memory -----------------------------
    patched = content.replace(OLD_SPAN, NEW_SPAN, 1)
    patched = patched.replace(OLD_MSG_INFO, NEW_MSG_INFO)
    patched = patched.replace(OLD_PROMPT_INFO, NEW_PROMPT_INFO)

    # --- post-conditions (battle_message.c) ------------------------------
    if patched.count(NEW_SPAN) != 1 or OLD_SPAN in patched:
        fail("Post-condition failed: new 2-line span must occur exactly "
             "once and the old 3-line span must be gone")
    if patched.count(NEW_MSG_INFO) != 2 or OLD_MSG_INFO in patched:
        fail("Post-condition failed: B_WIN_MSG text colors must be "
             "fg 0 / shadow 7 in both structs")
    if patched.count(NEW_PROMPT_INFO) != 2 or OLD_PROMPT_INFO in patched:
        fail("Post-condition failed: B_WIN_ACTION_PROMPT text colors "
             "must be fg 0 / shadow 7 in both structs")
    if patched.count(MARKER) != 0:
        fail("Post-condition failed: marker must not appear yet "
             "(it is added by this patch below)")
    patched = patched.replace(
        NEW_SPAN,
        NEW_SPAN + "\n// [" + MARKER + "] 2 linhas (era 3): a janela "
        "B_WIN_ACTION_PROMPT tem 4 tiles de altura = 2 linhas; a 3a "
        "linha da traducao antiga nunca aparecia e a mensagem parava "
        "em \"O que / TORCHIC\".",
        1)
    if patched.count(MARKER) != 1:
        fail("Post-condition failed: fix marker must occur exactly "
             f"once, found {patched.count(MARKER)}")
    for ident, expected_sha in DO_NOT_TOUCH.items():
        other = extract_span(patched, ident)
        if other is None or sha256_text(other) != expected_sha:
            fail("Post-condition failed: sibling string "
                 f"{ident} changed or vanished -- this script must "
                 "not touch it")
    print("[OK] Sibling 2-line prompt strings untouched "
          "(gText_WhatWillPkmnDo2, gText_WhatWillWallyDo)")
    if patched.count("gText_WhatWillPkmnDo") != 2:
        fail("Post-condition failed: gText_WhatWillPkmnDo must occur "
             "exactly 2 times in battle_message.c (definition + the "
             "gText_WhatWillPkmnDo2 sibling sharing the prefix)")
    print("[OK] New 2-line span in place, old 3-line span gone; text "
          "colors fg 0 / bg 15 / shadow 7 in all 4 entries")

    if dry_run:
        print("DRY-RUN OK: anchors + measurements + palette pass; "
              "nothing was written")
        return "DRY-RUN OK"

    write_text(root, BATTLE_MESSAGE, patched)
    write_bytes(root, PAL0_REL, NEW_PAL_CRLF.encode("utf-8"))
    print("Applied battle message box fix (1.7.3): 2 files -- "
          "src/battle_message.c (string 3 lines -> 2 lines, text "
          "colors fg 0 / shadow 7) and graphics/battle_interface/"
          "textbox_0.pal (teal fill -> white, red border -> green)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fix battle message box (1.7.3): the 'What will "
                    "{PKMN} do?' prompt is cut to 2 lines because the "
                    "PT string has 3 lines, and the battle message box "
                    "background changes from vanilla teal/red to the "
                    "game's SwSh white/green standard.")
    parser.add_argument("--repo", default=".",
                        help="path to the tree (default: .)")
    parser.add_argument("--dry-run", action="store_true",
                        help="verify anchors and measure, write nothing")
    args = parser.parse_args(argv)
    result = patch(Path(args.repo), args.dry_run)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
