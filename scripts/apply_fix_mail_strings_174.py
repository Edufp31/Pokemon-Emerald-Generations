#!/usr/bin/env python3
r"""Mail strings (1.7.4): the 3 sibling strings of the Fly message,
same defect, MAIL context.

Why: the Fly badge-gate message (``gText_CantUseUntilNewBadge``)
was cut off mid-sentence in the Party because the PT translation
had 4 lines and the Party message window (WIN_MSG, 26x4 tiles =
2 lines of text) only shows 2 (video of Eduardo, 2026-12-10
21:47 BRT; fixed by ``apply_fix_fly_msg_cortada_173.py`` for
1.7.4). The audit in
grafica-18/scratch-bugs-173/VERIFICACAO-FIX-FLY-MSG-173.md section 4
found 3 more ``gText_*`` literals passed to
``DisplayPartyMenuMessage`` with the same defect -- same window,
same cut -- in the MAIL context (giving MAIL in the Party):

  * ``gText_MailTransferredFromMailbox``      3 lines
  * ``gText_PkmnHoldingItemCantHoldMail``     3 lines
  * ``gText_RemoveMailBeforeItem``            4 lines

The printer (``AddTextPrinterParameterized2``, x=0, y=1) renders
lines 3-4 below the visible area of the 26x4 window and the
``{PAUSE_UNTIL_PRESS}`` at the end still waits for A -- the player
sees a sentence cut in half, presses A thinking the message is
over, and lines 3-4 never appear. There is no automatic
pagination for ``\n`` (that would need ``\p`` and change the UX
to 2 presses of A).

What it does (3 edits, 1 file)
------------------------------
``src/strings.c`` -- each string back to the vanilla 2-line shape,
meaning preserved, ``{PAUSE_UNTIL_PRESS}`` kept where the original
has it:

  gText_MailTransferredFromMailbox (was 3 lines):
      "A CARTA foi transferida\n"
      "da CAIXA DE CARTAS.{PAUSE_UNTIL_PRESS}"
      (123 / 102 px)

  gText_PkmnHoldingItemCantHoldMail (was 3 lines):
      "Ele esta segurando um item\n"
      "e nao pode segurar CARTA.{PAUSE_UNTIL_PRESS}"
      (139 / 133 px)

  gText_RemoveMailBeforeItem (was 4 lines):
      "A CARTA deve ser removida\n"
      "antes de segurar um item.{PAUSE_UNTIL_PRESS}"
      (134 / 131 px)

Widths measured at run time with the tree's own glyph table
(``charmap.txt`` + ``gFontNormalLatinGlyphWidths`` in
``src/fonts.c`` -- the same arithmetic as the FONT_NORMAL
printer), limit 146 px per line: the width of the old Fly line 1,
proven visible in the 1.7.3 video (and below the 153 px of the
vanilla Fly line 1). The window's text area is 26 tiles (208 px)
minus the frame, ~192 px, so the new lines keep 52 px of margin.
No re-wrap: no line comes near the limit, so nothing pushes
content out of the window.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * Each old span must match exactly (SHA-256) -- any difference
    aborts without writing. The spans are identical in the two
    trees checked (tree-fly-msg and the 19b composition tree used
    by the Fly fix: same short SHAs ``6794f924...``,
    ``34082dfe...``, ``56588935...``).
  * Each string is used exactly once in the tree, as
    ``DisplayPartyMenuMessage(<ident>, TRUE)`` in
    ``src/party_menu.c`` (the MAIL paths: give MAIL, give MAIL to
    a mon already holding an item, give an item to a mon holding
    MAIL).
  * The Party WIN_MSG window is 26x4 tiles (2 lines): the entry
    ``{ .bg = 2, .tilemapLeft = 2, .tilemapTop = 15, .width = 26,
    .height = 4, ... }`` is present in
    ``sGen16SinglePartyMenuWindowTemplate``.
  * The Fly string (``gText_CantUseUntilNewBadge``, fixed by the
    Fly script) is byte-identical after the edit -- this script
    must not touch it.
  * All replacements are computed in memory first; nothing is
    written until all of them check out.

Usage: apply_fix_mail_strings_174.py [--check | --dry-run |
       --apply] [--report PATH] --repo <repo>
  --check:   verify anchors and measure the new lines, write
             nothing.
  --dry-run: verify anchors, measure, and run all post-conditions
             in memory, write nothing.
  --apply:   apply the fix (also the default with no mode flag).
  --report:  write a short text report to PATH (default: none).
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: none -- an isolated fix in ``src/strings.c``,
  with no chain order against the other fixes (like the Fly fix).
  Target: **1.7.4**.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

MARKER = "EDU_FIX_MAIL_STRINGS_174"

TARGET = "src/strings.c"
PARTY_MENU = "src/party_menu.c"
CHARMAP_REL = "charmap.txt"
FONTS_REL = "src/fonts.c"

# Width limit per line (px, FONT_NORMAL): the old Fly line 1,
# proven visible in the 1.7.3 video (146 px). Below the 153 px of
# the vanilla Fly line 1, with 52 px of margin to the ~192 px text
# area of the 26-tile window.
MAX_LINE_PX = 146

# (identifier, old span, old span SHA-256, new lines)
STRINGS = [
    (
        "gText_MailTransferredFromMailbox",
        (
            "const u8 gText_MailTransferredFromMailbox[] = _(\n"
            '    "A CARTA foi transferida da\\n"\n'
            '    "CAIXA DE\\n"\n'
            '    "CARTAS.{PAUSE_UNTIL_PRESS}");'
        ),
        "6794f924f697633e289c7929e93833d466c84adfdcf7929802da66e814c0b6e5",
        [
            "A CARTA foi transferida",
            "da CAIXA DE CARTAS.",
        ],
    ),
    (
        "gText_PkmnHoldingItemCantHoldMail",
        (
            "const u8 gText_PkmnHoldingItemCantHoldMail[] = _(\n"
            '    "Este POKEMON esta segurando um\\n"\n'
            '    "item. Ele nao pode segurar\\n"\n'
            '    "CARTA.{PAUSE_UNTIL_PRESS}");'
        ),
        "34082dfe966c00be9f47df824cff2d76f8263358c89ded3f2514993563c9d008",
        [
            "Ele esta segurando um item",
            "e nao pode segurar CARTA.",
        ],
    ),
    (
        "gText_RemoveMailBeforeItem",
        (
            "const u8 gText_RemoveMailBeforeItem[] = _(\n"
            '    "A CARTA deve ser removida\\n"\n'
            '    "antes\\n"\n'
            '    "de segurar um\\n"\n'
            '    "item.{PAUSE_UNTIL_PRESS}");'
        ),
        "5658893596476e6d9e7ee44ffd26fa412d16779c2054f3d5d640f2891c221e1b",
        [
            "A CARTA deve ser removida",
            "antes de segurar um item.",
        ],
    ),
]

# The Fly string (fixed by apply_fix_fly_msg_cortada_173.py): must
# stay byte-identical. Full SHA-256 of its 2-line span.
FLY_SPAN_SHA256 = (
    "f0f0f8e2a4e7af738fb016bfd59a6f80c195721a69ea7971d027bed2740fe725"
)

SPAN_RE_TMPL = r"const u8 {ident}\[\] = _\(\s*((?:\"(?:[^\"\\]|\\.)*\"\s*)+)\);"
CHARMAP_RE = re.compile(r"^'(.)'\s*=\s*([0-9A-Fa-f]{2})")
WIDTHS_RE = re.compile(r"gFontNormalLatinGlyphWidths\[\] = \{([^}]*)\};", re.S)
WIN_MSG_ANCHOR = (
    "{ .bg = 2, .tilemapLeft = 2, .tilemapTop = 15, .width = 26, .height = 4, .paletteNum = 14, .baseBlock = 0x295 }"
)


def fail(msg: str) -> None:
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        fail(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def extract_span(text: str, ident: str) -> str | None:
    m = re.search(SPAN_RE_TMPL.format(ident=re.escape(ident)), text, re.S)
    return m.group(0) if m else None


def build_new_span(ident: str, lines: list[str]) -> str:
    # The lines already carry their own final punctuation (e.g. the
    # trailing "." of line 2); only {PAUSE_UNTIL_PRESS} is appended.
    body = "\\n\"\n    \"".join(lines)
    return (
        f"const u8 {ident}[] = _(\n"
        f'    "{body}{{PAUSE_UNTIL_PRESS}}");'
    )


def load_widths(root: Path):
    """Glyph widths from the tree: charmap.txt + src/fonts.c.
    Returns width(str) -> px (sum of glyph widths, the same
    arithmetic as the FONT_NORMAL printer)."""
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


def write_report(path: Path, result: str, lines: list[str]) -> None:
    path.write_text(
        "Mail strings -- Fly siblings, same 2-line window defect (1.7.4)\n"
        f"result: {result}\n"
        + "".join(line + "\n" for line in lines),
        encoding="utf-8", newline="\n")
    print(f"[OK] Report written to {path}")


def patch(root: Path, mode: str, report: str | None) -> str:
    content = read_text(root, TARGET)
    party_menu = read_text(root, PARTY_MENU)
    notes: list[str] = []

    # --- preconditions: window + single use ---------------------------
    if WIN_MSG_ANCHOR not in party_menu:
        fail(
            "Precondition failed: WIN_MSG template (26x4 tiles) not "
            f"found in {PARTY_MENU} -- the party message window is "
            "not 2 lines tall in this tree")
    for ident, _old, _sha, _lines in STRINGS:
        if party_menu.count(
                f"DisplayPartyMenuMessage({ident}, TRUE);") != 1:
            fail(
                "Precondition failed: expected exactly one use of "
                f"{ident} as DisplayPartyMenuMessage(..., TRUE) in "
                f"{PARTY_MENU}")
    print("[OK] WIN_MSG is 26x4 tiles (2 lines) and each MAIL "
          "string is used exactly once (Party MAIL paths)")

    # --- already applied / partial state ------------------------------
    new_spans = {ident: build_new_span(ident, lines)
                 for ident, _o, _s, lines in STRINGS}
    if MARKER in content:
        if all(content.count(new_spans[i]) == 1
               for i, _o, _s, _l in STRINGS) and all(
                old not in content for _i, old, _s, _l in STRINGS):
            print("SKIP: Mail strings fix already applied "
                  "(EDU_FIX_MAIL_STRINGS_174 present, 3 new 2-line "
                  "spans in place)")
            if report:
                write_report(Path(report), "SKIPPED",
                             ["marker present, 3 new 2-line spans in place"])
            return "SKIPPED"
        fail(
            "Partial/corrupt state: marker "
            f"{MARKER} present but the 3 new 2-line spans are not "
            "in place exactly once -- restore the tree and re-apply "
            "from a clean state")

    # --- anchors: exact old spans, by SHA ----------------------------
    for ident, old, sha, _lines in STRINGS:
        span = extract_span(content, ident)
        if span is None:
            fail("Patch safety check failed: "
                 f"{ident} not found in {TARGET}")
        if sha256_text(span) != sha or span != old:
            fail(
                "Patch safety check failed: "
                f"{ident} span differs from the expected state "
                f"(sha256 {sha256_text(span)[:16]}..., expected "
                f"{sha[:16]}...) -- the tree is not in the "
                "expected state")
        print(f"[OK] Old span matches exactly (sha256 {sha[:16]}...): "
              f"{ident}")

    # --- measure the new lines with the tree's font table ------------
    width = load_widths(root)
    for ident, _old, _sha, lines in STRINGS:
        if len(lines) != 2:
            fail(f"New message {ident} must have exactly 2 lines "
                 f"for the WIN_MSG window, has {len(lines)}")
        for line in lines:
            w = width(line)
            print(f"[OK] {w:3d} px (<= {MAX_LINE_PX} px): "
                  f"{ident}: {line!r}")
            if w > MAX_LINE_PX:
                fail(f"New line {line!r} ({ident}) measures {w} px, "
                     f"over the {MAX_LINE_PX} px limit proven "
                     "visible in the 1.7.3 video")
        notes.append(f"{ident}: " + " / ".join(
            f"{width(l)} px" for l in lines))

    if mode == "check":
        print("CHECK OK: anchors + measurements pass; nothing was "
              "written")
        if report:
            write_report(Path(report), "CHECK OK", notes)
        return "CHECK OK"

    patched = content
    for ident, old, _sha, _lines in STRINGS:
        patched = patched.replace(old, new_spans[ident], 1)

    # --- post-conditions ----------------------------------------------
    for ident, old, _sha, _lines in STRINGS:
        if patched.count(new_spans[ident]) != 1 or old in patched:
            fail("Post-condition failed: new span of "
                 f"{ident} must occur exactly once and the old "
                 "span must be gone")
    if patched.count(MARKER) != 0:
        fail("Post-condition failed: marker must not appear yet "
             "(it is added by this patch below)")
    for ident, _old, _sha, _lines in STRINGS:
        patched = patched.replace(
            new_spans[ident],
            new_spans[ident] + "\n// [" + MARKER + "] 2 linhas (era "
            + ("3" if ident != "gText_RemoveMailBeforeItem" else "4")
            + "): a janela WIN_MSG da Party tem 4 tiles de altura = "
            "2 linhas; as linhas 3-4 da traducao antiga nunca "
            "apareciam e a frase parava no meio.",
            1)
    if patched.count(MARKER) != 3:
        fail("Post-condition failed: fix marker must occur exactly "
             f"3x (one per string), found {patched.count(MARKER)}")
    fly_span = extract_span(patched, "gText_CantUseUntilNewBadge")
    if fly_span is None or sha256_text(fly_span) != FLY_SPAN_SHA256:
        fail("Post-condition failed: Fly string "
             "gText_CantUseUntilNewBadge changed or vanished -- "
             "this script must not touch it")
    print("[OK] Fly string untouched "
          f"(gText_CantUseUntilNewBadge sha256 {FLY_SPAN_SHA256[:16]}...)")
    for ident, _old, _sha, _lines in STRINGS:
        if patched.count(ident) != 1:
            fail("Post-condition failed: identifier "
                 f"{ident} must occur exactly once in strings.c "
                 "(the definition)")
    print("[OK] 3 new 2-line spans in place, old spans gone, "
          "marker x3")

    if mode == "dry-run":
        print("DRY-RUN OK: anchors + measurements + post-conditions "
              "pass; nothing was written")
        if report:
            write_report(Path(report), "DRY-RUN OK", notes)
        return "DRY-RUN OK"

    write_text(root, TARGET, patched)
    print("Applied Mail strings fix (1.7.4): 1 file, 3 strings "
          "(MailTransferredFromMailbox 3->2 lines, "
          "PkmnHoldingItemCantHoldMail 3->2, RemoveMailBeforeItem "
          "4->2)")
    if report:
        write_report(Path(report), "APPLIED", notes)
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fix the 3 MAIL strings (1.7.4): same defect as "
                    "the Fly message -- the PT strings have 3-4 "
                    "lines and the Party WIN_MSG window is 2 lines "
                    "tall, so the sentence is cut off mid-way.")
    parser.add_argument("--repo", default=".",
                        help="path to the tree (default: .)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true",
                      help="verify anchors and measure the new "
                           "lines, write nothing")
    mode.add_argument("--dry-run", action="store_true",
                      help="verify anchors, measure, and run "
                           "post-conditions in memory, write nothing")
    mode.add_argument("--apply", action="store_true",
                      help="apply the fix (also the default)")
    parser.add_argument("--report", default=None,
                        help="write a short text report to PATH")
    args = parser.parse_args(argv)
    run_mode = "check" if args.check else (
        "dry-run" if args.dry_run else "apply")
    result = patch(Path(args.repo), run_mode, args.report)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
