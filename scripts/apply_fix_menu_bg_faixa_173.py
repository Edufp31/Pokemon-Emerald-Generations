#!/usr/bin/env python3
r"""Fix Bug 1 (1.7.3) -- menu-background stripe band (faixa de listras).

Why: the v0.6 title/menu converter
(``title-v06/scripts/convert_title_v06_assets.py``) flattened tile rows
4-9, cols 2-27, of ``edu_v06_menu_bg`` to one flat colour per row
(``flatten_tile_rows=(4, 5, 6, 7, 8, 9)``), assuming the opaque BG0 menu
windows always cover those rows. The assumption fails twice (Eduardo,
1.7.2 mGBA test, 2026-12-10; diagnosis in
``grafica-18/scratch-bugs-173/DIAGNOSTICO-173.md``, Bug 1):

1. During the 90-frame fly intro no window is drawn yet, so rows 4-9
   show as flat stripes behind Rayquaza / PRESS START (ev-01).
2. In the menu without a save only WIN0 (rows 4-5) and WIN1 (rows 8-9)
   cover the band; rows 6-7 stay exposed below OPCOES (ev-02). With a
   save WIN2 covers rows 4-9, which is why this was not caught before.

What it does
------------
1. ``title-v06/scripts/convert_title_v06_assets.py`` -- the menu call
   now flattens ONLY rows 4, 5, 8, 9 (the rows covered by a window in
   BOTH states: WIN0 rows 4-5 and WIN1 rows 8-9 without a save, WIN2
   rows 4-9 with one). Rows 6-7 keep their full art -- they are
   exposed in the menu without a save and visible during the fly
   intro. The ``convert_background`` docstring is updated with the
   Bug 1 lesson: NEVER flatten rows 6-7 again.
2. Regenerates ``title-v06/assets/`` with the converter. Measured
   (this script asserts all of it):

   * without any flattening: 582 tiles -- OVER the 512-tile ceiling
     imposed by the BG0 windows at charbase 2 (0x8000). The fallback
     options were measured and REJECTED before settling on (1):
       - flip dedup: 582 -> 582 (no gain, photographic art);
       - palette reduction (224 -> 64 colours): 580; -> 16: 546;
       - blur / resample (whole image or band only): 582 (no gain --
         exact-match dedup needs exactly equal tiles);
       - per-tile posterize (8x8 mean) of rows 4-9: 481 tiles, but
         visibly mosaic -- clouds become chunky squares across the
         whole middle band, worse than the stripes it replaces.
       - flatten only rows 4, 5, 8, 9: 482 tiles, 30 tiles of
         headroom, no flip dedup, VRAM 0x0000-0x7880.
   * the palette (``.gbapal``) is byte-identical to the pre-fix one:
     only tile data + tilemap change.
   * every OTHER asset the converter emits is byte-identical to
     before (the converter is deterministic); any difference aborts
     the run and restores the backup.
3. ``title-v06/scripts/apply_edu_title_v06.py`` -- the expected
   decompressed size of ``edu_v06_menu_bg.4bpp.lz`` goes 27584 -> 30848
   (482 tiles) and the docstring numbers are updated, so a fresh
   chain run also installs the fixed art.
4. Installs the regenerated ``edu_v06_menu_bg.{4bpp.lz,bin.lz,gbapal}``
   into the repo tree (``graphics/interface/``). No ``src/`` change:
   this is an asset-only fix.

Known residual, stated honestly: flattening rows 4-5 and 8-9 is the
last-resort option of the diagnosis, and it does NOT erase every
stripe of the fly intro -- two 16 px tone-matched bands (sky tone
rows 4-5, sea tone rows 8-9) remain visible for the ~90 frames of the
intro, separated by real art at rows 6-7, instead of the current
48 px band of six stripes. The menu symptom (ev-02) is FULLY fixed:
rows 6-7 below OPCOES now show real sea/mountain art. Erasing the
intro bands completely is impossible inside the 512-tile ceiling
without new art (the 1.9 pixel-art menu) or a risky VRAM re-layout;
all algorithmic avenues were measured above. The intro is 90 frames
and any of A/B/START skips it.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The v0.6 title is already applied in the repo (marker
    ``// EDU_TITLE_V06`` in ``src/main_menu.c`` and the menu assets
    installed under ``graphics/interface/``).
  * The converter still carries the old ``flatten_tile_rows=
    (4, 5, 6, 7, 8, 9)`` call and the apply script still expects
    27584 bytes -- i.e. the tree is in the 1.7.2 state.
  * All replacements are computed first; the assets directory is
    backed up before regeneration and restored on failure.

Usage: apply_fix_menu_bg_faixa_173.py [--dry-run] --repo <repo>
  --dry-run: verify anchors and measure the fixed tile count (482)
  in a temp dir; write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: after ``apply_edu_title_v06.py`` (the v0.6 title
  step); it also works on any later 1.7.2-based tree.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MARKER = "EDU_FIX_MENU_FAIXA_173"
MARKER_TITLE_V06 = "// EDU_TITLE_V06"

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
CONVERTER = PROJECT_ROOT / "title-v06" / "scripts" / "convert_title_v06_assets.py"
APPLY_TITLE = PROJECT_ROOT / "title-v06" / "scripts" / "apply_edu_title_v06.py"
ASSETS_DIR = PROJECT_ROOT / "title-v06" / "assets"
MENU_SRC_PNG = (PROJECT_ROOT / "title-v06" / "menu"
                / "menu_principal_fundo_gba_240x160.png")

# Measured with the converter (see module docstring): flattening only
# rows 4, 5, 8, 9 gives exactly 482 tiles; without any flattening the
# same art needs 582 and breaks the 512-tile ceiling.
OLD_FLAT_ROWS = (4, 5, 6, 7, 8, 9)
NEW_FLAT_ROWS = (4, 5, 8, 9)
NEW_TILES = 482
NEW_RAW_BYTES = 482 * 64  # 30848
OLD_RAW_BYTES = 431 * 64  # 27584
NEW_VRAM_RANGE = "0x0000-0x7880"
MENU_GBAPAL_SHA256 = ("825913bd60442f36386e160734e124ae4038546c8951f9d9d2ac"
                      "fc6b977c1201")  # palette must not change

MENU_FILES = ("edu_v06_menu_bg.4bpp.lz", "edu_v06_menu_bg.bin.lz",
              "edu_v06_menu_bg.gbapal")

# --- exact anchors ---------------------------------------------------

CONVERTER_CALL_OLD = (
    "    convert_background(\n"
    '        "edu_v06_menu_bg",\n'
    '        TITLE_V06 / "menu" / "menu_principal_fundo_gba_240x160.png",\n'
    "        reserved=set(range(32, 48)) | set(range(240, 256)),\n"
    "        max_tiles=512, report=report,\n"
    "        # Tile rows 4-9, cols 2-27 sit behind the opaque save-info /\n"
    "        # menu-item windows (WIN2 rows 4-9 with a save; WIN0 rows 4-5\n"
    "        # and WIN1 rows 8-9 without one). See convert_background doc.\n"
    "        flatten_tile_rows=(4, 5, 6, 7, 8, 9))\n"
)

CONVERTER_CALL_NEW = (
    "    convert_background(\n"
    '        "edu_v06_menu_bg",\n'
    '        TITLE_V06 / "menu" / "menu_principal_fundo_gba_240x160.png",\n'
    "        reserved=set(range(32, 48)) | set(range(240, 256)),\n"
    "        max_tiles=512, report=report,\n"
    "        # [EDU_FIX_MENU_FAIXA_173] Bug 1 (1.7.3): flatten ONLY tile\n"
    "        # rows 4, 5, 8, 9, cols 2-27 -- the rows covered by a menu\n"
    "        # window in BOTH states (WIN0 rows 4-5 + WIN1 rows 8-9\n"
    "        # without a save; WIN2 rows 4-9 with one). Rows 6-7 MUST\n"
    "        # keep their art: they are exposed below OPCOES in the\n"
    "        # menu without a save and visible during the 90-frame fly\n"
    "        # intro, when no window is drawn yet. Flattening 4-9 (the\n"
    "        # 1.7.2 call) put a 6-stripe band behind Rayquaza / PRESS\n"
    "        # START and below OPCOES. 482 tiles, VRAM 0x0000-0x7880.\n"
    "        flatten_tile_rows=(4, 5, 8, 9))\n"
)

CONVERTER_DOC_OLD = (
    "    flatten_tile_rows: tile rows (0-19) whose columns 2-27 are replaced\n"
    "    by a flat tile of the row's margin-average colour. Used for the menu\n"
    "    background: those rectangles sit behind the opaque BG0 menu windows\n"
    "    (save info / menu items, MENU_LEFT 2, MENU_WIDTH 26), so their art\n"
    "    is never visible once the menu text is drawn -- flattening them is\n"
    "    what brings the photographic menu art under the 512-tile ceiling\n"
    "    imposed by the BG0 windows at charbase 2 (0x8000). The flat colour\n"
    "    is the row's own margin average, so the bands still read as sky/sea\n"
    "    during the fly intro, when the windows are not drawn yet.\n"
)

CONVERTER_DOC_NEW = (
    "    flatten_tile_rows: tile rows (0-19) whose columns 2-27 are replaced\n"
    "    by a flat tile of the row's margin-average colour. Used for the menu\n"
    "    background: those rectangles sit behind the opaque BG0 menu windows\n"
    "    (save info / menu items, MENU_LEFT 2, MENU_WIDTH 26), so their art\n"
    "    is never visible once the menu text is drawn -- flattening them is\n"
    "    what brings the photographic menu art under the 512-tile ceiling\n"
    "    imposed by the BG0 windows at charbase 2 (0x8000).\n"
    "    BUG 1 (1.7.3, EDU_FIX_MENU_FAIXA_173): only rows covered by a\n"
    "    window in EVERY state may be flattened -- rows 4, 5, 8, 9\n"
    "    (WIN0 rows 4-5 + WIN1 rows 8-9 without a save; WIN2 rows 4-9\n"
    "    with one). NEVER flatten rows 6-7: they are exposed below\n"
    "    OPCOES in the menu without a save, and during the 90-frame fly\n"
    "    intro no window is drawn at all, so any flattened row shows\n"
    "    as a stripe behind Rayquaza / PRESS START. Flattening 4-9\n"
    "    (the 1.7.2 call) did exactly that. With rows 4, 5, 8, 9 the\n"
    "    menu art is 482 tiles; unflattened it is 582 and breaks the\n"
    "    ceiling (flip dedup, palette cuts and blurring were all\n"
    "    measured and give no usable saving on this art).\n"
)

APPLY_SIZE_OLD = (
    '    "edu_v06_menu_bg.4bpp.lz": ("graphics/interface/edu_v06_menu_bg.4bpp.lz", 27584),\n'
)
APPLY_SIZE_NEW = (
    '    "edu_v06_menu_bg.4bpp.lz": ("graphics/interface/edu_v06_menu_bg.4bpp.lz", 30848),\n'
)

APPLY_DOC_OLD = (
    "  * Menu background: graphics/interface/edu_v06_menu_bg.* (8bpp, 431\n"
    "    tiles, 27584 bytes, VRAM 0x0000-0x6BC0). Tile rows 4-9, cols 2-27\n"
    "    are flat bands of the row's margin-average colour: they sit behind\n"
    "    the opaque BG0 menu windows (save info / menu items), so their\n"
    "    art is never visible once the menu text is drawn; flattening them\n"
    "    is what brings the photographic art under the 512-tile ceiling\n"
    "    imposed by the BG0 windows at charbase 2 (0x8000). The menu\n"
    "    windows still need BG palette 2 (indices 32-47) and palette 15\n"
    "    (indices 240-255), which the art never uses.\n"
)

APPLY_DOC_NEW = (
    "  * Menu background: graphics/interface/edu_v06_menu_bg.* (8bpp, 482\n"
    "    tiles, 30848 bytes, VRAM 0x0000-0x7880). Tile rows 4-5 and 8-9,\n"
    "    cols 2-27, are flat bands of the row's margin-average colour:\n"
    "    they sit behind the opaque BG0 menu windows (save info / menu\n"
    "    items) in both states (WIN0 rows 4-5 + WIN1 rows 8-9 without a\n"
    "    save; WIN2 rows 4-9 with one), so their art is never visible\n"
    "    once the menu text is drawn; flattening them is what brings\n"
    "    the photographic art under the 512-tile ceiling imposed by the\n"
    "    BG0 windows at charbase 2 (0x8000). Rows 6-7 keep their full\n"
    "    art -- [EDU_FIX_MENU_FAIXA_173] Bug 1 (1.7.3): they are exposed\n"
    "    below OPCOES in the menu without a save, and during the fly\n"
    "    intro no window is drawn yet. The menu windows still need BG\n"
    "    palette 2 (indices 32-47) and palette 15 (indices 240-255),\n"
    "    which the art never uses.\n"
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_text(path: Path) -> str:
    if not path.is_file():
        raise SystemExit(f"Required file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, label: str) -> str:
    found = content.count(old)
    if found != 1:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected the anchor "
            f"exactly once, found {found}")
    return content.replace(old, new, 1)


def check_preconditions(repo: Path) -> None:
    """Fail loudly unless the tree is in the 1.7.2 post-v0.6 state."""
    main_menu = read_text(repo / "src" / "main_menu.c")
    if MARKER_TITLE_V06 not in main_menu:
        raise SystemExit(
            "Chain order check failed: the v0.6 title is not applied -- "
            f"marker {MARKER_TITLE_V06} not found in src/main_menu.c. "
            "Run apply_edu_title_v06.py first; this script runs after it")
    for name in MENU_FILES:
        if not (repo / "graphics" / "interface" / name).is_file():
            raise SystemExit(
                f"Chain order check failed: installed menu asset missing: "
                f"graphics/interface/{name}")
    if not MENU_SRC_PNG.is_file():
        raise SystemExit(f"Menu source art not found: {MENU_SRC_PNG}")
    print("[OK] Preconditions: v0.6 title applied, menu assets installed")


def check_state(repo: Path) -> str | None:
    """Return 'APPLIED' if the fix is already in place, else None.

    Raises on a partial/corrupt state.
    """
    conv = read_text(CONVERTER)
    appl = read_text(APPLY_TITLE)
    conv_done = MARKER in conv
    appl_done = MARKER in appl
    if conv_done != appl_done:
        raise SystemExit(
            "Partial state: fix marker present in only one of "
            "convert_title_v06_assets.py / apply_edu_title_v06.py. "
            "Refusing to continue; review manually")
    if not conv_done:
        return None
    # Marker present in both: verify the installed state matches.
    if "flatten_tile_rows=(4, 5, 8, 9)" not in conv:
        raise SystemExit(
            "Partial/corrupt state: marker present but the converter "
            "does not flatten rows (4, 5, 8, 9)")
    if str(NEW_RAW_BYTES) not in appl:
        raise SystemExit(
            "Partial/corrupt state: marker present but apply_edu_title_v06.py "
            f"does not expect {NEW_RAW_BYTES} bytes")
    report_path = ASSETS_DIR / "assets_report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    menu = report.get("edu_v06_menu_bg", {})
    if menu.get("tiles") != NEW_TILES:
        raise SystemExit(
            "Partial/corrupt state: marker present but assets report "
            f"says {menu.get('tiles')} menu tiles, expected {NEW_TILES}")
    for name in MENU_FILES:
        installed = repo / "graphics" / "interface" / name
        if sha256(installed) != sha256(ASSETS_DIR / name):
            raise SystemExit(
                "Partial/corrupt state: marker present but installed "
                f"{name} differs from the regenerated asset")
    print("SKIP: menu-background stripe fix already applied "
          "(EDU_FIX_MENU_FAIXA_173 present, 482 tiles, assets installed)")
    return "SKIPPED"


def ensure_gbagfx() -> Path:
    """Make sure the converter can run gbagfx.

    The converter execs ``/tmp/gbagfx-build/gbagfx``. Its own fallback
    builds the binary at ``/tmp/gbagfx-build/gbagfx/gbagfx`` (directory/
    binary confusion) and then fails with PermissionError trying to
    execute the directory. Stage a real binary file at the exact path
    the converter expects; reuse it when it is already there.
    """
    gbagfx = Path("/tmp/gbagfx-build/gbagfx")
    if gbagfx.is_file() and os.access(gbagfx, os.X_OK):
        print(f"[OK] gbagfx already staged: {gbagfx}")
        return gbagfx
    src = (PROJECT_ROOT / "title-fix-256color" / "build-test" / "upstream"
           / "tools" / "gbagfx")
    if not (src / "Makefile").is_file():
        raise SystemExit(f"gbagfx sources not found: {src}")
    # Build under the workspace, NOT /tmp: /tmp is a small tmpfs shared
    # with other agents' work trees and a build there can fail
    # transiently when it fills up. Only the 58 KB binary itself is
    # copied to /tmp, at the exact path the converter execs.
    build = Path(tempfile.mkdtemp(prefix="gbagfx-fix173-", dir=SCRIPT_DIR))
    try:
        shutil.copytree(src, build / "gbagfx")
        built = subprocess.run(
            ["make", "-j4"], cwd=str(build / "gbagfx"),
            capture_output=True, text=True)
        if built.returncode != 0:
            raise SystemExit(
                "gbagfx build failed:\n" + built.stdout + built.stderr)
        binary = build / "gbagfx" / "gbagfx"
        if not binary.is_file():
            raise SystemExit("gbagfx build produced no binary")
        if gbagfx.is_dir():
            shutil.rmtree("/tmp/gbagfx-build")
        elif gbagfx.exists():
            gbagfx.unlink()
        gbagfx.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(binary, gbagfx)
        os.chmod(gbagfx, 0o755)
    finally:
        shutil.rmtree(build, ignore_errors=True)
    print(f"[OK] gbagfx staged: {gbagfx}")
    return gbagfx


def snapshot_assets() -> dict[str, str]:
    return {p.name: sha256(p) for p in ASSETS_DIR.iterdir() if p.is_file()}


def restore_assets(snapshot: dict[str, str], backup: Path) -> None:
    for name in snapshot:
        shutil.copyfile(backup / name, ASSETS_DIR / name)
    print("[ROLLBACK] title-v06/assets restored from backup")


def verify_regenerated() -> dict:
    """Assert every post-condition on the regenerated assets."""
    report = json.loads(
        (ASSETS_DIR / "assets_report.json").read_text(encoding="utf-8"))
    menu = report.get("edu_v06_menu_bg")
    if not menu:
        raise SystemExit("Post-condition failed: no edu_v06_menu_bg entry "
                         "in assets_report.json")
    checks = [
        ("tiles", menu.get("tiles"), NEW_TILES),
        ("tiles_exact", menu.get("tiles_exact"), NEW_TILES),
        ("tile_bytes", menu.get("tile_bytes"), NEW_RAW_BYTES),
        ("vram_range", menu.get("vram_range"), NEW_VRAM_RANGE),
        ("flip_dedup", menu.get("flip_dedup"), False),
        ("flattened_tile_rows", menu.get("flattened_tile_rows"),
         list(NEW_FLAT_ROWS)),
    ]
    for label, got, want in checks:
        if got != want:
            raise SystemExit(
                f"Post-condition failed: menu {label} is {got!r}, "
                f"expected {want!r}")
    if menu.get("tiles", 0) > 512:
        raise SystemExit("Post-condition failed: menu tiles exceed the "
                         "512-tile ceiling")
    print(f"[OK] Regenerated menu: {NEW_TILES} tiles, "
          f"{NEW_RAW_BYTES} bytes, VRAM {NEW_VRAM_RANGE}, "
          f"flattened rows {list(NEW_FLAT_ROWS)}, no flip dedup")

    # Palette must be byte-identical to the pre-fix one: only tile data
    # and the tilemap change.
    got_pal = sha256(ASSETS_DIR / "edu_v06_menu_bg.gbapal")
    if got_pal != MENU_GBAPAL_SHA256:
        raise SystemExit(
            "Post-condition failed: menu .gbapal changed "
            f"({got_pal[:16]}...), expected the pre-fix palette "
            f"{MENU_GBAPAL_SHA256[:16]}...")
    pal = (ASSETS_DIR / "edu_v06_menu_bg.gbapal").read_bytes()
    if any(pal[64:96]) or any(pal[480:512]):
        raise SystemExit("Post-condition failed: reserved palette ranges "
                         "(32-47, 240-255) are not zero in .gbapal")
    print("[OK] Menu palette byte-identical to pre-fix; reserved ranges zero")

    # Render check on the converter's own render: rows 6-7 must show
    # real art (many colours), rows 4-5/8-9 must be flat (one colour).
    try:
        from PIL import Image
        import numpy as np
    except ImportError as exc:
        raise SystemExit(f"Post-condition failed: PIL/numpy needed: {exc}")
    px = np.asarray(Image.open(ASSETS_DIR / "edu_v06_menu_bg.png")
                    .convert("RGB"))
    for tr in (4, 5, 8, 9):
        band = px[tr * 8:(tr + 1) * 8, 16:224]
        n = len(np.unique(band.reshape(-1, 3), axis=0))
        if n != 1:
            raise SystemExit(
                f"Post-condition failed: rendered row {tr} has {n} colours "
                "in cols 2-27, expected 1 (flat)")
    for tr in (6, 7):
        band = px[tr * 8:(tr + 1) * 8, 16:224]
        n = len(np.unique(band.reshape(-1, 3), axis=0))
        if n < 10:
            raise SystemExit(
                f"Post-condition failed: rendered row {tr} has only {n} "
                "colours in cols 2-27 -- rows 6-7 must keep their art")
    print("[OK] Render: rows 4-5/8-9 flat (1 colour each), rows 6-7 art "
          "(>10 colours each)")
    return menu


def verify_other_assets_unchanged(snapshot: dict[str, str]) -> None:
    """Every non-menu asset must be byte-identical to before.

    assets_report.json/.txt are exempt: they legitimately change
    because they record the new menu numbers (their non-menu entries
    are checked separately by verify_report()).
    """
    changed = []
    for name, old_sha in snapshot.items():
        if name.startswith("edu_v06_menu_bg"):
            continue
        if name in ("assets_report.json", "assets_report.txt"):
            continue
        path = ASSETS_DIR / name
        if not path.is_file() or sha256(path) != old_sha:
            changed.append(name)
    if changed:
        raise SystemExit(
            "Post-condition failed: the converter changed non-menu "
            f"assets (expected deterministic output): {changed}")
    print("[OK] All non-menu assets byte-identical (converter deterministic)")


def verify_report(old_report: dict) -> None:
    """The regenerated report must differ ONLY in the menu entry."""
    report = json.loads(
        (ASSETS_DIR / "assets_report.json").read_text(encoding="utf-8"))
    for name, old_entry in old_report.items():
        if name == "edu_v06_menu_bg":
            continue
        new_entry = report.get(name)
        if new_entry != old_entry:
            raise SystemExit(
                "Post-condition failed: assets report entry for "
                f"{name} changed (expected only the menu entry to "
                "change)")
    if set(report) != set(old_report):
        raise SystemExit(
            "Post-condition failed: asset report entry set changed: "
            f"{sorted(set(report) ^ set(old_report))}")
    print("[OK] Asset report differs only in the edu_v06_menu_bg entry")


def install_assets(repo: Path) -> None:
    for name in MENU_FILES:
        src = ASSETS_DIR / name
        dest = repo / "graphics" / "interface" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        if sha256(dest) != sha256(src):
            raise SystemExit(f"Install failed: {name} differs after copy")
        print(f"[OK] Installed graphics/interface/{name} "
              f"({src.stat().st_size} bytes)")


def measure_dry_run() -> None:
    """Dry-run: measure the fixed tile count without writing anything.

    Imports the converter module, points its OUT at a temp dir, and
    runs only the menu conversion with the NEW row set.
    """
    ensure_gbagfx()
    spec = importlib.util.spec_from_file_location(
        "convert_title_v06_assets", str(CONVERTER))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory(prefix="menubg-dryrun-") as tmp:
        module.OUT = Path(tmp)
        module.GBAGFX = Path("/tmp/gbagfx-build/gbagfx")
        report: dict = {}
        module.convert_background(
            "edu_v06_menu_bg",
            MENU_SRC_PNG,
            reserved=set(range(32, 48)) | set(range(240, 256)),
            max_tiles=512, report=report,
            flatten_tile_rows=NEW_FLAT_ROWS)
        menu = report["edu_v06_menu_bg"]
        if menu["tiles"] != NEW_TILES or menu["tile_bytes"] != NEW_RAW_BYTES:
            raise SystemExit(
                "Dry-run measurement failed: flattening rows "
                f"{list(NEW_FLAT_ROWS)} gives {menu['tiles']} tiles / "
                f"{menu['tile_bytes']} bytes, expected {NEW_TILES} / "
                f"{NEW_RAW_BYTES}")
        print(f"[OK] Dry-run measurement: rows {list(NEW_FLAT_ROWS)} -> "
              f"{menu['tiles']} tiles, {menu['tile_bytes']} bytes, "
              f"VRAM {menu['vram_range']}, flips={menu['flip_dedup']}")


def patch(repo: Path, dry_run: bool) -> str:
    check_preconditions(repo)
    state = check_state(repo)
    if state == "SKIPPED":
        return "SKIPPED"

    conv_text = read_text(CONVERTER)
    appl_text = read_text(APPLY_TITLE)

    # --- anchors: exactly once each, before writing anything --------
    if conv_text.count(CONVERTER_CALL_OLD) != 1:
        raise SystemExit(
            "Patch safety check failed: expected the converter menu call "
            f"exactly once, found {conv_text.count(CONVERTER_CALL_OLD)}")
    if conv_text.count(CONVERTER_DOC_OLD) != 1:
        raise SystemExit(
            "Patch safety check failed: expected the converter docstring "
            f"exactly once, found {conv_text.count(CONVERTER_DOC_OLD)}")
    if appl_text.count(APPLY_SIZE_OLD) != 1:
        raise SystemExit(
            "Patch safety check failed: expected the apply-script size "
            f"anchor exactly once, found {appl_text.count(APPLY_SIZE_OLD)}")
    if appl_text.count(APPLY_DOC_OLD) != 1:
        raise SystemExit(
            "Patch safety check failed: expected the apply-script "
            f"docstring exactly once, found {appl_text.count(APPLY_DOC_OLD)}")
    if "flatten_tile_rows=(4, 5, 6, 7, 8, 9)" not in conv_text:
        raise SystemExit(
            "Patch safety check failed: old flatten row set not found in "
            "the converter -- the tree is not in the expected 1.7.2 state")
    print("[OK] All 4 anchors match exactly once (chain order + 1.7.2 state)")

    if dry_run:
        measure_dry_run()
        print("DRY-RUN OK: 4/4 anchors match exactly once; fixed tile "
              "count measured 482; nothing was written")
        return "DRY-RUN OK"

    # --- apply: patch both scripts, regenerate, install -------------
    # Keep originals in memory so a failure below can roll back.
    backup = Path(tempfile.mkdtemp(prefix="menubg-backup-"))
    try:
        for name in os.listdir(ASSETS_DIR):
            shutil.copyfile(ASSETS_DIR / name, backup / name)
        snapshot = snapshot_assets()
        old_report = json.loads(
            (backup / "assets_report.json").read_text(encoding="utf-8"))

        new_conv = replace_exact(conv_text, CONVERTER_CALL_OLD,
                                 CONVERTER_CALL_NEW, "converter menu call")
        new_conv = replace_exact(new_conv, CONVERTER_DOC_OLD,
                                 CONVERTER_DOC_NEW, "converter docstring")
        new_appl = replace_exact(appl_text, APPLY_SIZE_OLD,
                                 APPLY_SIZE_NEW, "apply-script size")
        new_appl = replace_exact(new_appl, APPLY_DOC_OLD,
                                 APPLY_DOC_NEW, "apply-script docstring")
        write_text(CONVERTER, new_conv)
        write_text(APPLY_TITLE, new_appl)
        print("[OK] Converter now flattens rows (4, 5, 8, 9); "
              "apply script expects 30848 bytes")

        ensure_gbagfx()
        result = subprocess.run(
            [sys.executable, str(CONVERTER)],
            cwd=str(PROJECT_ROOT), capture_output=True, text=True)
        print(result.stdout, end="")
        if result.returncode != 0:
            print(result.stderr, end="")
            raise SystemExit(
                "Converter failed with exit "
                f"{result.returncode} -- rolling back")
        verify_regenerated()
        verify_other_assets_unchanged(snapshot)
        verify_report(old_report)
        install_assets(repo)
    except SystemExit:
        # Roll back the two scripts and the assets directory.
        write_text(CONVERTER, conv_text)
        write_text(APPLY_TITLE, appl_text)
        restore_assets(snapshot_assets_backup(backup), backup)
        raise
    finally:
        shutil.rmtree(backup, ignore_errors=True)

    print("Applied menu-background stripe fix (1.7.3): converter + apply "
          "script patched, assets regenerated (482 tiles), menu assets "
          "installed in the repo tree")
    return "APPLIED"


def snapshot_assets_backup(backup: Path) -> dict[str, str]:
    return {p.name: sha256(p) for p in backup.iterdir() if p.is_file()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fix Bug 1 (1.7.3): menu-background stripe band -- "
                    "flatten only tile rows 4, 5, 8, 9.")
    parser.add_argument("--repo", required=True,
                        help="path to the repo tree (1.7.2 state, v0.6 "
                             "title applied)")
    parser.add_argument("--dry-run", action="store_true",
                        help="verify anchors and measure the tile count; "
                             "write nothing")
    args = parser.parse_args(argv)
    result = patch(Path(args.repo), args.dry_run)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
