#!/usr/bin/env python3
"""Apply the FULL pt-BR translation (Jo5-K + ChatGPT batch 01 + approved
menu/starter table + in-house translation of the remaining strings) to
the pinned Modern Emerald source tree.

Usage:
    python3 apply_translation.py <path-to-upstream-tree> [--dry-run]
    [--tsv translations_ptbr_full.tsv]

The TSV (translations_ptbr_full.tsv, shipped beside this script) has one row
per translated string: file_path, identifier, english_text,
portuguese_text_final, source. v1.1 adds the 286 deferred review rows
(Jo5-K candidates, repaginated to the English \\p/\\l skeleton) and
the 26 data/event_scripts.s rows the export missed (14,259 rows total;
7 dead line_* rows excluded, see PREPARE_V11.md). The Portuguese text is already in final
ROM form: no accents, curly quotes kept (they are in charmap.txt),
control codes (\\n \\p \\l $) and placeholders ({PLAYER}, {KUN},
{STR_VAR_1}, ...) preserved, pagination (\\p / \\l counts) identical to
the English original.

Rules (Eduardo):
  - pt-BR WITHOUT accents; move names stay English; species names stay
    as-is. Pokedex entries ARE translated in the full TSV (386 species
    descriptions, concise).
  - The 21 menu / Birch strings that v0.7 already translated (commit
    68338687) are recognised as already-translated and skipped: the
    comparison ignores line wrapping and pagination, because v0.7 laid
    those lines out differently. The script is idempotent: running it
    twice is a no-op the second time.

How a row is applied (fail loudly if the tree is not the pinned one):
  - .inc files: the labelled block (Label: + its .string lines) is
    re-parsed, the joined current text must equal the expected English
    (or the already-translated Portuguese), then the block is rewritten
    with the Portuguese split into .string lines.
  - C / .h files: every _(...) literal in the file is parsed (adjacent
    literals concatenated, exactly as extract_strings.py did) and the
    identifier is re-derived with the same find_identifier() logic. The
    row is matched to the span with that identifier; if the identifier
    does not resolve, the span is found by content (the English text,
    unique in its file). The span is then replaced by _(...) with the
    Portuguese as adjacent literals, one per display line.

Display lines: the Portuguese is split at its own control codes, and any
line longer than MAX_LINE visible characters is wrapped at word
boundaries (inserting \\n). The GBA dialogue box is ~30 characters wide
(proportional font, so this is a conservative limit); wrapping only ever
adds \\n, never changes \\p / \\l pagination.

This script WRITES the tree. Do NOT run it without Eduardo's go-ahead:
the apply + build verification is the blocked step (see VERIFICATION.md).
--dry-run parses everything and reports what would change, without
writing any file.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT: Path = Path.cwd()  # set in main() from the positional argument

# Conservative display width (visible characters per .string / literal
# line). The GBA font is proportional, so most lines fit more than this;
# wrapping at 30 can only add line breaks, never overflow the box.
MAX_LINE = 30

# Rows v0.7 already translated (commit 68338687). They are in the TSV
# because the TSV is the complete v1 record, but on a tree that already
# has v0.7 they must be skipped, not re-applied. The generic
# already-translated check below handles them; this set only makes the
# log message name v0.7 explicitly.
V07_IDS = {
    "gText_MainMenuContinue", "gText_MainMenuNewGame", "gText_MainMenuOption",
    "gText_ContinueMenuPlayer", "gText_ContinueMenuTime",
    "gText_ContinueMenuPokedex", "gText_ContinueMenuBadges",
    "gText_SaveFileCorrupted", "gText_SaveFileErased", "gText_BatteryRunDry",
    "gText_Birch_Welcome", "gText_Birch_Pokemon", "gText_Birch_MainSpeech",
    "gText_Birch_AndYouAre", "gText_Birch_BoyOrGirl",
    "gText_BirchBoy", "gText_BirchGirl",
    "gText_Birch_WhatsYourName", "gText_Birch_SoItsPlayer",
    "gText_Birch_YourePlayer", "gText_Birch_AreYouReady",
}

LABEL_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*::?")
STRING_RE = re.compile(r'^\s*\.(?:string|braille)\s+"((?:[^"\\]|\\.)*)"\s*$')
LIT_RE = re.compile(r'"((?:[^"\\]|\\.)*)"')
CTRL_RE = re.compile(r"\\[npl]")  # \n, \p, \l (2-char control codes)


def read_text(relative: str) -> str:
    path = ROOT / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(relative: str, content: str) -> None:
    (ROOT / relative).write_text(content, encoding="utf-8", newline="\n")


# Note on the v0.7 pattern: that script patches fixed text with
# replace_exact anchors. This script does not use replace_exact, because
# applying a translation changes the NUMBER of .string lines / C
# literals, so there is no fixed old text to anchor on. The equivalent
# safety is the anchor check in check_current(): the current text in the
# tree must equal the expected English (or the already-applied
# Portuguese), and the script exits loudly on the first mismatch.


# ---------------------------------------------------------------- text utils

def norm_words(s: str) -> str:
    """Words only: control codes (\\n \\p \\l) and the $ terminator become
    spaces, and whitespace is collapsed. Two renderings of the same
    translation that differ only in line wrapping or pagination compare
    equal under this. Used only for the already-translated check, never
    for the English anchor check (which is exact).
    """
    s = s.replace('\\"', '"')
    s = re.sub(r"\\[npl]", " ", s)
    s = s.replace("$", " ")
    return " ".join(s.split())


def escape_for_literal(s: str) -> str:
    """Escape a Portuguese text for a C literal / .string line.

    The TSV's Portuguese only ever contains these backslashes: the
    control codes \\n \\p \\l (kept as-is). A straight double quote
    must NEVER reach here: the build's preproc has no charmap mapping
    for `"` (it errors "no mapping exists for double quote"), so
    quotes in the translation must be the curly quotes “ ” (which are
    in charmap.txt) — load_tsv rejects a straight quote loudly. Any
    other backslash would be a Jo5-K artifact and is a hard error,
    not silently dropped.
    """
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            nxt = s[i + 1] if i + 1 < len(s) else ""
            if nxt in ("n", "p", "l"):
                out.append(c + nxt)
                i += 2
                continue
            raise SystemExit(f"Unexpected backslash escape in PT text: ...{s[max(0, i-20):i+20]!r}...")
        if c == '"':
            raise SystemExit(f"Straight double quote in PT text (use curly quotes): ...{s[max(0, i-20):i+20]!r}...")
        out.append(c)
        i += 1
    return "".join(out)


def _brace_aware_words(s: str) -> list[str]:
    """Split a text into words, treating {...} control tokens as atomic.

    A space inside braces (e.g. the one in {PAUSE 0x0F} or
    {PLAY_SE SE_BALL_BOUNCE_1}) is NOT a word break. Splitting a token
    makes the build's preproc fail with "unexpected character '\\'
    within curly brackets" (CI Run #44, v0.8): the wrap inserted \\n
    inside the token. Consecutive spaces are preserved as empty words,
    as str.split(" ") would.
    """
    words: list[str] = []
    cur: list[str] = []
    depth = 0
    for ch in s:
        if ch == "{":
            depth += 1
            cur.append(ch)
        elif ch == "}":
            depth = max(0, depth - 1)
            cur.append(ch)
        elif ch == " " and depth == 0:
            words.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    words.append("".join(cur))
    return words


def split_display_lines(pt: str) -> list[tuple[str, str]]:
    """Split a final Portuguese text into (text, trailing_code) lines.

    Splits at the PT's own control codes (\\n, \\p, \\l), keeping the
    code at the end of its line. The final line carries no code (it may
    end with the $ terminator, which is part of its text). Any line
    longer than MAX_LINE visible characters is wrapped at word
    boundaries, inserting \\n (pagination \\p / \\l is never changed).
    """
    pieces: list[tuple[str, str]] = []
    rest = pt
    while True:
        m = CTRL_RE.search(rest)
        if not m:
            pieces.append((rest, ""))
            break
        pieces.append((rest[:m.start()], m.group(0)))
        rest = rest[m.end():]
    lines: list[tuple[str, str]] = []
    for text, code in pieces:
        # Preserve intentional leading spaces (sign indentation) across a wrap.
        lead = len(text) - len(text.lstrip(" "))
        body = text[lead:]
        words = _brace_aware_words(body)
        if len(text) <= MAX_LINE or len(words) == 1:
            lines.append((text, code))
            continue
        # Word-wrap this piece into <= MAX_LINE chunks.
        cur = words[0]
        for w in words[1:]:
            if len(cur) + 1 + len(w) <= MAX_LINE:
                cur += " " + w
            else:
                lines.append((" " * lead + cur, "\\n"))
                lead = 0
                cur = w
        lines.append((" " * lead + cur, code))
    return lines


# ---------------------------------------------------------------- .inc files

def parse_inc_blocks(content: str) -> dict[str, dict]:
    """Label -> {start_line, string_lines: [(lineno, directive, text)]}.

    A block runs from its label to the next label (or EOF). Only
    .string / .braille lines are text; comments and blank lines inside
    a block are ignored (and preserved by the line-based edit below).
    """
    lines = content.splitlines()
    blocks: dict[str, dict] = {}
    cur_label = None
    for idx, line in enumerate(lines):
        m = LABEL_RE.match(line)
        if m:
            cur_label = m.group(1)
            blocks[cur_label] = {"start_line": idx, "string_lines": []}
            continue
        m = STRING_RE.match(line)
        if m and cur_label is not None:
            directive = ".braille" if ".braille" in line else ".string"
            blocks[cur_label]["string_lines"].append((idx, directive, m.group(1)))
    return blocks


def apply_inc_file(relative: str, rows: list[dict], dry_run: bool, stats: dict) -> None:
    content = read_text(relative)
    lines = content.splitlines()
    blocks = parse_inc_blocks(content)
    edits: list[tuple[int, int, list[str]]] = []  # (first, last, new_lines)
    for row in rows:
        label = row["identifier"]
        if label not in blocks:
            raise SystemExit(
                f"{relative}: label {label} not found (upstream changed?)"
            )
        blk = blocks[label]
        if not blk["string_lines"]:
            raise SystemExit(f"{relative}: label {label} has no .string lines")
        current = "".join(t for _, _, t in blk["string_lines"])
        check_current(relative, row, current, stats)
        if stats["last_action"] == "skip":
            continue
        directive = blk["string_lines"][0][1]
        new_lines = [
            f'\t{directive} "{escape_for_literal(text)}{code}"'
            for text, code in split_display_lines(row["pt"])
        ]
        first = blk["string_lines"][0][0]
        last = blk["string_lines"][-1][0]
        edits.append((first, last, new_lines))
        stats["applied"] += 1
    if dry_run:
        return
    # Apply from the bottom up so earlier line numbers stay valid.
    for first, last, new_lines in sorted(edits, reverse=True):
        lines[first:last + 1] = new_lines
    write_text(relative, "\n".join(lines) + "\n")


# ---------------------------------------------------------------- C / .h files

def find_identifier(text: str, pos: int, lineno: int) -> str:
    """Attribute a _() call to the nearest variable / enum index / field.

    Ported verbatim from extract_strings.py so identifiers match the
    export that produced the TSV.
    """
    window = text[max(0, pos - 500):pos]
    enum_m = None
    for m in re.finditer(r"\[([A-Z][A-Z0-9_]+)[^\]]*\]\s*=", window):
        enum_m = m
    field_m = None
    for m in re.finditer(r"\.([A-Za-z_][A-Za-z0-9_]*)\s*=\s*$", window):
        field_m = m
    var_m = None
    for m in re.finditer(
        r"([A-Za-z_][A-Za-z0-9_]*)\s*(?:\[[^\]]*\])?\s*=\s*$", window
    ):
        var_m = m
    if enum_m and field_m:
        return f"{enum_m.group(1)}_{field_m.group(1)}"
    if var_m:
        return var_m.group(1)
    if enum_m:
        return enum_m.group(1)
    func_m = None
    for m in re.finditer(
        r"(?:^|\n)\s*(?:static\s+)?(?:void|u8|u16|u32|s8|s16|s32|bool|int)\s+"
        r"([A-Za-z_][A-Za-z0-9_]*)\s*\(",
        window,
    ):
        func_m = m
    if func_m:
        return f"{func_m.group(1)}_line_{lineno}"
    return f"line_{lineno}"


def parse_c_spans(content: str) -> list[dict]:
    """Every _(...) literal span: start/end offsets, joined text, identifier.

    Mirrors extract_strings.py's parse_c: adjacent string literals are
    concatenated; a _() with a non-literal argument is skipped.
    """
    spans = []
    i = 0
    n = len(content)
    while True:
        m = re.search(r"(?<!_)_\(", content[i:])
        if not m:
            break
        start = i + m.start()
        lineno = content.count("\n", 0, start) + 1
        j = i + m.end()
        parts = []
        ok = True
        while True:
            while j < n and content[j] in " \t\r\n":
                j += 1
            if j < n and content[j] == '"':
                lm = LIT_RE.match(content, j)
                if not lm:
                    ok = False
                    break
                parts.append(lm.group(1))
                j = lm.end()
                continue
            if j < n and content[j] == ")":
                j += 1
                break
            ok = False
            break
        i = j
        if not ok or not parts:
            continue
        joined = "".join(parts)
        if not joined:
            continue
        spans.append({
            "start": start,
            "end": j,
            "text": joined,
            "identifier": find_identifier(content, start, lineno),
        })
    return spans


def format_c_literal(pt: str) -> str:
    """_(\"...\") with the Portuguese as adjacent literals, one per line."""
    lines = split_display_lines(pt)
    if len(lines) == 1:
        text, code = lines[0]
        return f'_("{escape_for_literal(text)}{code}")'
    out = ["_("]
    for text, code in lines:
        out.append(f'    "{escape_for_literal(text)}{code}"')
    out[-1] += ")"
    return "\n".join(out)


_CHARMAP_CONSTANTS_CACHE = None


def _load_charmap_constants() -> dict:
    """NAME -> byte length for every charmap constant in charmap.txt.

    The build's preproc expands each identifier inside {...} through
    this table (tools/preproc/string_parser.cpp: ReadBracketedConstants)
    and appends 0xFF for _(). Most constants are 1-2 bytes, but some
    are longer ({POKEBLOCK} = 5 bytes, {TALL_PLUS} = 3), and a token
    can hold several parts ({COLOR RED} = 2 + 1 = 3). Counting every
    {...} as a flat 2 bytes undercounted {POKEBLOCK} by 3 and let
    "ESTOJO DE {POKEBLOCK}" (16 real bytes) pass a 14-byte field,
    which failed CI Run #46 (gItems[273].name, v0.8). Lines starting
    with @ in charmap.txt are comments (tools/preproc/charmap.cpp:
    RemoveComments), so only the hex bytes before @ count.
    """
    global _CHARMAP_CONSTANTS_CACHE
    if _CHARMAP_CONSTANTS_CACHE is not None:
        return _CHARMAP_CONSTANTS_CACHE
    consts: dict = {}
    try:
        text = (ROOT / "charmap.txt").read_text(encoding="utf-8", errors="ignore")
    except OSError:
        text = ""
    for line in text.splitlines():
        line = line.split("@")[0].strip()
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)$", line)
        if not m:
            continue
        rest = m.group(2).strip()
        if re.fullmatch(r"[0-9A-Fa-f ]+", rest):
            consts[m.group(1)] = len(rest.split())
    _CHARMAP_CONSTANTS_CACHE = consts
    return consts


_CHARMAP_CHARS_CACHE = None


def _load_charmap_chars() -> set:
    """Single characters the build's preproc can map (charmap.txt).

    Parses the `'X' = NN` entries of charmap.txt in the tree. The
    apostrophe entry is written escaped (`'\\'' = B4`); the
    `'\\n'` / `'\\p'` / `'\\l'` entries are escape sequences, not
    literal characters, and are skipped. A character with no entry
    makes the preproc fail with "unknown character U+...." (CI Run
    #47, v0.8: the backtick in `d`agua` in the Vaporeon and Linoone
    Pokedex entries — backtick has no charmap mapping, and the
    straight apostrophe ' (0xB4) is the mapped equivalent).
    """
    global _CHARMAP_CHARS_CACHE
    if _CHARMAP_CHARS_CACHE is not None:
        return _CHARMAP_CHARS_CACHE
    path = ROOT / "charmap.txt"
    if not path.is_file():
        raise SystemExit(f"charmap.txt not found in tree: {path}")
    chars: set = set()
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.split("@")[0].strip()
        if not line.startswith("'"):
            continue
        if line.startswith("'\\''"):
            chars.add("'")
            continue
        m = re.match(r"^'(.)'\s*=", line)
        if m:
            chars.add(m.group(1))
    _CHARMAP_CHARS_CACHE = chars
    return chars


def rendered_c_bytes(pt: str) -> int:
    """Byte length of a Portuguese text as a GBA string, +1 for the EOS.

    Mirrors the build's preproc (tools/preproc): visible characters are
    1 byte each (every single-char charmap entry is 1 byte); control
    codes (\\n \\p \\l) and the $ terminator are 1 byte each; each
    identifier inside {...} expands to its charmap constant length
    ({POKEBLOCK} = 5, {PKMN} = 2, {PLAYER} = 2, {LV} = 1) and each
    integer literal inside {...} is 1/2/4 bytes by value; _() appends
    0xFF. An unknown token still counts as 2 bytes (the old lower
    bound) so the guard never false-positives on a good string.
    """
    total = 1  # EOS 0xFF appended by the preproc for _()
    consts = _load_charmap_constants()
    i = 0
    while i < len(pt):
        c = pt[i]
        if c == "\\":
            total += 1
            i += 2
            continue
        if c == "{":
            j = pt.find("}", i)
            if j == -1:
                total += 1
                i += 1
            else:
                for tok in pt[i + 1:j].split():
                    if re.fullmatch(r"(0[xX][0-9A-Fa-f]+|\d+)", tok):
                        v = int(tok, 16) if tok.lower().startswith("0x") else int(tok, 10)
                        total += 1 if v <= 0xFF else (2 if v <= 0xFFFF else 4)
                    elif re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", tok):
                        total += consts.get(tok, 2)
                    else:
                        total += 1
                i = j + 1
            continue
        total += 1
        i += 1
    return total


# Fixed-size string tables that a translation can overflow. The 1D
# move-description labels are caught by the regex in
# check_fixed_array_size; the 2D tables are found by scanning the file
# for `u8 NAME[...][...] = { ... }` and resolving the second dimension
# through the tree's #defines (gTypeNames[][TYPE_NAME_LENGTH + 1] = 7
# bytes, gAbilityNames[][ABILITY_NAME_LENGTH + 1] = 13,
# gTrainerClassNames[][13] = 13). Struct fields (item names, Pokedex
# categories) cannot be found that way: their size lives in the struct
# definition in another header, so they are listed here explicitly.
# Resizing any of these fields would change struct/array layout (and
# save compatibility), so the fix is always to shorten the translation.
STRUCT_FIELD_LIMITS = {
    # (file, identifier suffix): max rendered bytes including the NUL.
    ("src/data/items.h", "_name"): 14,            # struct Item .name[ITEM_NAME_LENGTH]
    ("src/data/pokemon/pokedex_entries.h", "_categoryName"): 12,  # .categoryName[12]
    ("src/berry.c", "_name"): 7,                  # struct Berry .name[BERRY_NAME_LENGTH + 1], BERRY_NAME_LENGTH = 6 (CI Run #45, v0.8)
    ("src/data/decoration/header.h", "_name"): 16,  # struct Decoration .name[16] (CI Run #45 follow-up, v0.8)
    ("src/data/battle_frontier/trainer_hill.h", "_name"): 11,  # struct TrainerHillTrainer .name[TRAINER_NAME_LENGTH + 1]; not in TSV (proper nouns), guard only
}

_DEFINE_CACHE = None


def _load_defines() -> dict:
    """NAME -> int for every `#define NAME <number>` under include/."""
    global _DEFINE_CACHE
    if _DEFINE_CACHE is not None:
        return _DEFINE_CACHE
    defs: dict = {}
    for path in (ROOT / "include").rglob("*.h"):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for m in re.finditer(r"#define\s+([A-Za-z_][A-Za-z0-9_]*)\s+(\d+)\b", text):
            defs.setdefault(m.group(1), int(m.group(2)))
    _DEFINE_CACHE = defs
    return defs


def _resolve_dim(expr: str):
    """Resolve an array dimension: `13`, `SYM`, or `SYM + 1` -> int/None."""
    expr = expr.strip()
    if expr.isdigit():
        return int(expr)
    m = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)\s*\+\s*1", expr)
    if m:
        v = _load_defines().get(m.group(1))
        return v + 1 if v is not None else None
    return _load_defines().get(expr)


def _matching_brace_end(content: str, open_pos: int):
    """Index just past the `}` matching the `{` at open_pos, or None.

    Braces inside string literals (e.g. the {PKMN} tokens in trainer
    class names) do not count.
    """
    depth = 0
    i = open_pos
    n = len(content)
    in_str = False
    while i < n:
        c = content[i]
        if in_str:
            if c == "\\":
                i += 2
                continue
            if c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return None


def _scan_fixed_string_arrays(content: str) -> list:
    """(start, end, max_bytes, name) for 2D u8 string tables in a file.

    Matches `u8 NAME[dim1][dim2] = { ... }` where dim2 resolves to a
    number. Numeric 2D tables also match, but no translated _() span
    ever falls inside one, so they are harmless.
    """
    out = []
    for m in re.finditer(r"\bu8\s+([A-Za-z_][A-Za-z0-9_]*)\s*\[[^\]]*\]\s*\[([^\]]+)\]\s*=\s*\{", content):
        size = _resolve_dim(m.group(2))
        if size is None:
            continue
        end = _matching_brace_end(content, m.end() - 1)
        if end is None:
            continue
        out.append((m.start(), end, size, m.group(1)))
    return out


def check_fixed_array_size(relative: str, row: dict, content: str, span: dict, fixed_arrays=None) -> None:
    """Fail loudly if a translation overflows a fixed-size u8 array.

    Covers, in order: (1) struct fields with a fixed size
    (STRUCT_FIELD_LIMITS); (2) 2D string tables in this file
    (gTypeNames, gAbilityNames, gTrainerClassNames, ...), found by
    _scan_fixed_string_arrays; (3) 1D arrays declared immediately
    before the _() call (the move-description labels
    u8 *_desc[7] in src/battle_controller_player.c). An overflow
    compiles as "excess elements in array initializer" under -Werror
    (CI Runs #43/#44, v0.8), so catch it here at apply time with the
    file/identifier named.
    """
    need = rendered_c_bytes(row["pt"])
    # 1. Struct fields (size lives in another header).
    for (fname, suffix), size in STRUCT_FIELD_LIMITS.items():
        if relative == fname and row["identifier"].endswith(suffix):
            if need > size:
                raise SystemExit(
                    f"{relative}: {row['identifier']} translation needs {need} bytes "
                    f"but {suffix[1:]}[{size}] only holds {size} "
                    f"(PT: {row['pt']!r}). Shorten the translation."
                )
            return
    # 2. 2D string tables in this file.
    for start, end, size, name in (fixed_arrays or []):
        if start <= span["start"] < end:
            if need > size:
                raise SystemExit(
                    f"{relative}: {row['identifier']} translation needs {need} bytes "
                    f"but {name}[...][{size}] only holds {size} "
                    f"(PT: {row['pt']!r}). Shorten the translation."
                )
            return
    # 3. 1D fixed array declared immediately before the _() call.
    before = content[max(0, span["start"] - 200):span["start"]]
    # The declaration immediately before the _() call is the LAST
    # sized-array match in the window, not the first.
    matches = list(re.finditer(r"([A-Za-z_][A-Za-z0-9_]*)\[(\d+)\]\s*=\s*$", before))
    if not matches:
        return
    m = matches[-1]
    size = int(m.group(2))
    if need > size:
        raise SystemExit(
            f"{relative}: {row['identifier']} translation needs {need} bytes "
            f"but {m.group(1)}[{size}] only holds {size} "
            f"(PT: {row['pt']!r}). Shorten the translation."
        )


def apply_c_file(relative: str, rows: list[dict], dry_run: bool, stats: dict) -> None:
    content = read_text(relative)
    spans = parse_c_spans(content)
    fixed_arrays = _scan_fixed_string_arrays(content)
    by_ident: dict[str, list[dict]] = defaultdict(list)
    by_text: dict[str, list[dict]] = defaultdict(list)
    for sp in spans:
        by_ident[sp["identifier"]].append(sp)
        by_text[sp["text"]].append(sp)
    edits: list[tuple[int, int, str]] = []  # (start, end, replacement)
    for row in rows:
        ident = row["identifier"]
        cands = by_ident.get(ident, [])
        span = None
        if len(cands) == 1:
            span = cands[0]
        elif len(cands) > 1:
            # Same identifier twice: only safe if every copy is the
            # expected English (duplicate literal definitions).
            if all(sp["text"] == row["en"] for sp in cands):
                for sp in cands:
                    check_current(relative, row, sp["text"], stats)
                    if stats["last_action"] == "apply":
                        check_fixed_array_size(relative, row, content, sp, fixed_arrays)
                        edits.append((sp["start"], sp["end"], format_c_literal(row["pt"])))
                        stats["applied"] += 1
                continue
            # Idempotent re-run: every copy already holds this
            # translation (e.g. sText_NothingToSort, defined twice in
            # src/item_menu.c). Skip all copies instead of failing.
            if all(norm_words(sp["text"]) == norm_words(row["pt"]) for sp in cands):
                stats["skipped"] += len(cands)
                print(f"  skip (already translated): {relative} {ident} ({len(cands)} copies)")
                continue
            raise SystemExit(
                f"{relative}: identifier {ident} matches {len(cands)} spans with different text (ambiguous)"
            )
        else:
            # Identifier did not resolve (extraction named it differently):
            # fall back to a content search for the English text.
            by_content = by_text.get(row["en"], [])
            if len(by_content) == 1:
                span = by_content[0]
                stats["content_fallback"] += 1
            elif len(by_content) == 0:
                raise SystemExit(
                    f"{relative}: no _() span found for {ident} "
                    f"(neither the identifier nor the English text; upstream changed?)"
                )
            else:
                raise SystemExit(
                    f"{relative}: English text of {ident} occurs in {len(by_content)} spans (ambiguous)"
                )
        check_current(relative, row, span["text"], stats)
        if stats["last_action"] == "skip":
            continue
        check_fixed_array_size(relative, row, content, span, fixed_arrays)
        edits.append((span["start"], span["end"], format_c_literal(row["pt"])))
        stats["applied"] += 1
    if dry_run:
        return
    # Apply from the end backwards so earlier offsets stay valid.
    for start, end, repl in sorted(edits, reverse=True):
        content = content[:start] + repl + content[end:]
    write_text(relative, content)


# ---------------------------------------------------------------- row checking

def check_current(relative: str, row: dict, current: str, stats: dict) -> None:
    """Decide apply / skip / fail for one row, given its current text."""
    stats["last_action"] = None
    if current == row["en"]:
        stats["last_action"] = "apply"
        return
    if norm_words(current) == norm_words(row["pt"]):
        stats["last_action"] = "skip"
        stats["skipped"] += 1
        if row["identifier"] in V07_IDS:
            stats["skipped_v07"] += 1
            print(f"  skip (already translated by v0.7): {relative} {row['identifier']}")
        else:
            print(f"  skip (already translated): {relative} {row['identifier']}")
        return
    raise SystemExit(
        f"{relative}: {row['identifier']} anchor mismatch.\n"
        f"  expected English: {row['en'][:120]!r}\n"
        f"  found in tree:    {current[:120]!r}\n"
        f"  (upstream changed since the export, or this row was applied with different text)"
    )


# ---------------------------------------------------------------- driver

def load_tsv(path: Path) -> list[dict]:
    rows = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) != 5:
            raise SystemExit(f"{path}:{lineno}: expected 5 tab-separated fields, got {len(parts)}")
        file_path, ident, en, pt, src = parts
        if file_path == "file_path" and ident == "identifier":
            continue  # header, if present
        if not pt:
            raise SystemExit(f"{path}:{lineno}: empty Portuguese text for {file_path} {ident}")
        # A Portuguese text with unbalanced braces, or a backslash
        # inside braces, can never compile: the build's preproc only
        # allows identifiers/digits/whitespace inside {...} (CI Run
        # #44, v0.8). Catch it here instead of at compile time.
        if pt.count("{") != pt.count("}"):
            raise SystemExit(f"{path}:{lineno}: unbalanced braces in Portuguese text for {file_path} {ident}: {pt!r}")
        if re.search(r"\{[^}]*\\[^}]*\}", pt):
            raise SystemExit(f"{path}:{lineno}: backslash inside braces in Portuguese text for {file_path} {ident}: {pt!r}")
        # A straight double quote has no charmap mapping (the build's
        # preproc errors "no mapping exists for double quote"); quotes
        # must be the curly “ ” (CI Run #44 follow-up, v0.8).
        if '"' in pt:
            raise SystemExit(f"{path}:{lineno}: straight double quote in Portuguese text for {file_path} {ident}: {pt!r}")
        # Every other character must have a charmap mapping, or the
        # build's preproc fails with "unknown character U+...." (CI
        # Run #47, v0.8: backtick in `d`agua` in the Vaporeon and
        # Linoone Pokedex entries). {...} tokens and the \n \p \l
        # control codes are not literal characters.
        stripped = re.sub(r"\{[^}]*\}", "", pt)
        stripped = re.sub(r"\\[npl]", "", stripped)
        allowed_chars = _load_charmap_chars()
        for ch in stripped:
            if ch not in allowed_chars:
                raise SystemExit(
                    f"{path}:{lineno}: character U+{ord(ch):04X} {ch!r} has no charmap mapping "
                    f"in Portuguese text for {file_path} {ident}: {pt!r}"
                )
        rows.append({"file": file_path, "identifier": ident, "en": en, "pt": pt, "src": src})
    return rows


def main() -> int:
    global ROOT
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", help="path to the pinned upstream tree (e.g. upstream/)")
    ap.add_argument("--dry-run", action="store_true",
                    help="parse and report only; write nothing")
    ap.add_argument("--tsv", default=None,
                    help="translations TSV (default: beside this script)")
    args = ap.parse_args()
    ROOT = Path(args.root).resolve()
    if not (ROOT / "src" / "strings.c").is_file():
        raise SystemExit(f"Does not look like the Modern Emerald tree: {ROOT} (no src/strings.c)")

    tsv_path = Path(args.tsv) if args.tsv else Path(__file__).resolve().parent / "translations_ptbr_full.tsv"
    if not tsv_path.is_file():
        raise SystemExit(f"Translations TSV not found: {tsv_path}")
    rows = load_tsv(tsv_path)

    by_file: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_file[row["file"]].append(row)

    stats = {"applied": 0, "skipped": 0, "skipped_v07": 0, "content_fallback": 0, "last_action": None}
    for relative in sorted(by_file):
        file_rows = by_file[relative]
        print(f"{relative}: {len(file_rows)} row(s){' [dry-run]' if args.dry_run else ''}")
        if relative.endswith((".inc", ".s")):
            # .s files (data/event_scripts.s) are label + .string blocks,
            # exactly like .inc files; the C handler would look for _().
            apply_inc_file(relative, file_rows, args.dry_run, stats)
        else:
            apply_c_file(relative, file_rows, args.dry_run, stats)

    print()
    print(f"rows in TSV: {len(rows)}")
    verb = "would apply" if args.dry_run else "applied"
    print(f"{verb}: {stats['applied']}")
    print(f"skipped (already translated): {stats['skipped']} (of which v0.7: {stats['skipped_v07']})")
    print(f"identifier resolved by content search: {stats['content_fallback']}")
    if args.dry_run:
        print("dry-run: no files were written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
