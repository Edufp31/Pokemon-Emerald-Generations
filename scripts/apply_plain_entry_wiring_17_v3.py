#!/usr/bin/env python3
"""Wiring da animacao de entrada do PLAIN (1.7, lote 8) — v3.

v3 (2026-12-09): corrige o passo 47, que a re-verificacao da cadeia 1.7
com 48 passos reprovou (RELATORIO-CADEIA-FINAL-17-ADM.md, §5 — FAIL
47/48). A v2 ligava os INCBINs e re-apontava a tabela, mas faltavam as
declaracoes `extern` dos anims do PLAIN em `include/graphics.h`:
`src/battle_bg.c:707-708` usava `gBattleTerrainAnimTiles_Plain` /
`gBattleTerrainAnimTilemap_Plain` sem nenhuma declaracao visivel
(`battle_bg.c` nao inclui `battle_terrain.h`, onde vivem as
definicoes) — 2 erros `undeclared`, erro duro em qualquer compilador
C, incluindo o agbcc da CI. A v3 acrescenta as 2 linhas `extern` em
`include/graphics.h`, junto as demais do PLAIN (:4088-4089), no mesmo
padrao das outras 10 linhas de anim dos demais terrenos (Tiles,
Tilemap, AnimTiles, AnimTilemap por terreno). Nenhuma outra mudanca de
comportamento: os 2 arquivos da v2 continuam com as mesmas ancoras e
os mesmos md5 ANTES/DEPOIS.

Versao anterior (v2, INTACTA, nao apagar):
`apply_plain_entry_wiring_17.py`, SHA-256
403c028252dc21d397ebc62b6c90a92d9f602b301089e7f28bab4ead0dd34d6c.
Esta v3 e o script a usar no passo 47 da cadeia (a v2 esta
incompleta e nao deve mais ser rodada na cadeia).

O QUE ESTE SCRIPT FAZ (somente 3 arquivos de codigo):
- src/data/graphics/battle_terrain.h: insere os 2 INCBINs do PLAIN
  (anim_tiles.4bpp.lz / anim_map.bin.lz) entre o bloco de anims do Cave
  e o do Building — mesma ordem do bloco principal do PLAIN no mesmo
  arquivo (:33-35, entre Cave e Building).
- src/battle_bg.c: no bloco [BATTLE_TERRAIN_PLAIN] (e SOMENTE nele),
  re-aponta .entryTileset/.entryTilemap de
  gBattleTerrainAnimTiles_Building / gBattleTerrainAnimTilemap_Building
  para gBattleTerrainAnimTiles_Plain / gBattleTerrainAnimTilemap_Plain.
  O bloco [BATTLE_TERRAIN_BUILDING] NAO muda.
- include/graphics.h (NOVO na v3): acrescenta as 2 declaracoes
  `extern const u32 gBattleTerrainAnimTiles_Plain[];` e
  `extern const u32 gBattleTerrainAnimTilemap_Plain[];` logo apos
  `gBattleTerrainTiles_Plain[]` / `gBattleTerrainTilemap_Plain[]`
  (:4088-4089), completando o grupo do PLAIN no mesmo padrao dos
  outros 10 terrenos (11 AnimTiles + 11 AnimTilemap no total).

Por que isso basta (medido no codigo, nao assumido):
- O caminho generico de entrada le a tabela:
  battle_bg.c:1313-1316, em DrawBattleEntryBackground(),
  `if (GetCurrentMapBattleScene() == MAP_BATTLE_SCENE_NORMAL)` carrega
  sBattleTerrainTable[gBattleTerrain].entryTileset/.entryTilemap. Ou
  seja, batalha selvagem/treinador normal em PLAIN passa a carregar a
  faixa propria do PLAIN.
- Os outros usos de gBattleTerrainAnimTiles_Building sao casos
  especiais intencionais e NAO mudam: Frontier/link/ereader (:1257-1258),
  lider/campeao/Steven (:1294-1295), cena de mapa nao-normal (ginásio,
  :1319-1320). Nenhum deles le a tabela.

PRE-CONDICOES (fail-high, sem escrever nada se falhar):
- A arvore tem que ser a cadeia 1.7 COM os 6 terrenos instalados
  (passo anterior: apply_plain_18.py / apply_terreno_plain_17.py), ou
  seja, graphics/battle_terrain/plain/anim_tiles.png (PNG indexado
  128x128, indices 0-15 — o PNG guarda os indices em 8 bits, o gbagfx
  empacota em 4bpp) e anim_map.bin (2048 bytes) tem que existir. Sem eles
  o INCBIN nao teria o que o build gerar (.4bpp.lz vem do .png).
- Cada arquivo-alvo tem que estar em exatamente um de dois estados
  conhecidos (ancora exata + md5): ANTES (cadeia 1.7, md5 em
  BEFORE_MD5) ou DEPOIS (md5 em AFTER_MD5). Qualquer outro estado
  (ancora corrompida, edicao manual, outra mudanca na cadeia) =
  fail-high, sem escrever nada. Estados parciais sao completados: se
  so um dos dois arquivos estiver aplicado, o script aplica so o
  outro.

Suporta:
  - --dry-run: mostra as mudancas planejadas sem escrever.
  - --check: exit 0 se os 3 arquivos estao no estado DEPOIS e os
    assets do PLAIN existem; exit 1 caso contrario.
  - Aplicacao padrao: pre-valida TUDO antes de escrever qualquer
    coisa; verifica o md5 pos-escrita de cada arquivo.
- Idempotente: segunda execucao e no-op (exit 0, "SKIPPED").
- Nao toca em assets, workflow, GitHub/CI, nem em nenhum outro
  arquivo fora dos 3 de codigo. Nao muda SaveBlock2 (nenhum struct
  de save e tocado).
- Ordem na cadeia: DEPOIS dos 6 scripts de instalacao dos terrenos.
"""

from __future__ import annotations

import argparse
import hashlib
import struct
import sys
from pathlib import Path

HEADER_PATH = "src/data/graphics/battle_terrain.h"
BATTLE_BG_PATH = "src/battle_bg.c"
GRAPHICS_PATH = "include/graphics.h"
ANIM_TILES = "graphics/battle_terrain/plain/anim_tiles.png"
ANIM_MAP = "graphics/battle_terrain/plain/anim_map.bin"

# md5 dos arquivos-alvo no estado ANTES (cadeia 1.7; medidos em
# scratch-fechamento18-semjim/inclusao165/work/ e conferidos identicos
# em terrenos/scratch-cadeia17-gpt/) e no estado DEPOIS (simulados pela
# substituicao exata abaixo e conferidos no primeiro apply).
# graphics.h (v3): ANTES medido na tree-48 da cadeia
# (scratch-cadeia-final-17-adm/tree/, md5 c2be120e... — inclui os 4
# externs do Rayquaza Mega do passo 39; os passos 47/48 nao o tocam,
# entao e o estado no passo 47 de uma reconstrucao da cadeia).
# A ancora do PLAIN (:4088-4089) e identica na tree-48 e no scratch
# GPT (md5 9f4883ec...), mas o md5 do arquivo inteiro difere (passo
# 39): a v3 so aceita o estado da cadeia completa. DEPOIS simulado
# pela substituicao exata abaixo sobre a tree-48 e conferido no
# primeiro apply da v3.
BEFORE_MD5: dict[str, str] = {
    HEADER_PATH: "29d12b72eced49159b4cd8fabc4843d8",
    BATTLE_BG_PATH: "553f01b7c6c0e68be5b6614d36cd6769",
    GRAPHICS_PATH: "c2be120efbde31aafdf489c61b9b75c7",
}
AFTER_MD5: dict[str, str] = {
    HEADER_PATH: "85a944a48efd7fb2483b16f0cbc11d84",
    BATTLE_BG_PATH: "fd16cc0dea03651286fabe9a2246af15",
    GRAPHICS_PATH: "629a23ddc826af1ddbc79bb1052c4f18",
}

HEADER_BEFORE = (
    'const u32 gBattleTerrainAnimTilemap_Cave[] = INCBIN_U32("graphics/battle_terrain/cave/anim_map.bin.lz");\n'
    '\n'
    'const u32 gBattleTerrainAnimTiles_Building[] = INCBIN_U32("graphics/battle_terrain/building/anim_tiles.4bpp.lz");\n'
)
HEADER_AFTER = (
    'const u32 gBattleTerrainAnimTilemap_Cave[] = INCBIN_U32("graphics/battle_terrain/cave/anim_map.bin.lz");\n'
    '\n'
    '// Generations (1.7, lote 8): anims proprios do PLAIN (a tabela apontava\n'
    '// para os anims do Building; ver src/battle_bg.c, BATTLE_TERRAIN_PLAIN).\n'
    'const u32 gBattleTerrainAnimTiles_Plain[] = INCBIN_U32("graphics/battle_terrain/plain/anim_tiles.4bpp.lz");\n'
    'const u32 gBattleTerrainAnimTilemap_Plain[] = INCBIN_U32("graphics/battle_terrain/plain/anim_map.bin.lz");\n'
    '\n'
    'const u32 gBattleTerrainAnimTiles_Building[] = INCBIN_U32("graphics/battle_terrain/building/anim_tiles.4bpp.lz");\n'
)

BG_BEFORE = (
    '    [BATTLE_TERRAIN_PLAIN] =\n'
    '    {\n'
    '        .tileset = gBattleTerrainTiles_Plain,\n'
    '        .tilemap = gBattleTerrainTilemap_Plain,\n'
    '        .entryTileset = gBattleTerrainAnimTiles_Building,\n'
    '        .entryTilemap = gBattleTerrainAnimTilemap_Building,\n'
    '        .palette = gBattleTerrainPalette_Plain,\n'
    '    },\n'
)
BG_AFTER = (
    '    [BATTLE_TERRAIN_PLAIN] =\n'
    '    {\n'
    '        .tileset = gBattleTerrainTiles_Plain,\n'
    '        .tilemap = gBattleTerrainTilemap_Plain,\n'
    '        .entryTileset = gBattleTerrainAnimTiles_Plain,\n'
    '        .entryTilemap = gBattleTerrainAnimTilemap_Plain,\n'
    '        .palette = gBattleTerrainPalette_Plain,\n'
    '    },\n'
)

# include/graphics.h (NOVO na v3): as 2 declaracoes extern dos anims do
# PLAIN, logo apos Tiles/Tilemap do PLAIN (:4088-4089) — mesmo padrao
# dos outros 10 terrenos (Tiles, Tilemap, AnimTiles, AnimTilemap).
GRAPHICS_BEFORE = (
    'extern const u32 gBattleTerrainTiles_Plain[];\n'
    'extern const u32 gBattleTerrainTilemap_Plain[];\n'
)
GRAPHICS_AFTER = (
    'extern const u32 gBattleTerrainTiles_Plain[];\n'
    'extern const u32 gBattleTerrainTilemap_Plain[];\n'
    'extern const u32 gBattleTerrainAnimTiles_Plain[];\n'
    'extern const u32 gBattleTerrainAnimTilemap_Plain[];\n'
)

# Bloco [BATTLE_TERRAIN_BUILDING] — guarda: tem que continuar byte-
# identico depois da aplicacao (o script nunca o toca).
BUILDING_BLOCK = (
    '    [BATTLE_TERRAIN_BUILDING] =\n'
    '    {\n'
    '        .tileset = gBattleTerrainTiles_Building,\n'
    '        .tilemap = gBattleTerrainTilemap_Building,\n'
    '        .entryTileset = gBattleTerrainAnimTiles_Building,\n'
    '        .entryTilemap = gBattleTerrainAnimTilemap_Building,\n'
    '        .palette = gBattleTerrainPalette_Building,\n'
    '    },\n'
)

EDITS: dict[str, tuple[str, str]] = {
    HEADER_PATH: (HEADER_BEFORE, HEADER_AFTER),
    BATTLE_BG_PATH: (BG_BEFORE, BG_AFTER),
    GRAPHICS_PATH: (GRAPHICS_BEFORE, GRAPHICS_AFTER),
}


def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def md5_text(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def read_png_indices(path: Path) -> tuple[int, int, int, list[int]]:
    """Decodifica um PNG indexado (stdlib-only): retorna
    (largura, altura, bit_depth, indices de paleta em ordem de varredura)."""
    import zlib

    raw = path.read_bytes()
    if len(raw) < 29 or raw[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path}: nao e um PNG valido")
    if raw[12:16] != b"IHDR":
        raise ValueError(f"{path}: primeiro chunk nao e IHDR")
    width, height = struct.unpack(">II", raw[16:24])
    depth, ctype = raw[24], raw[25]
    if ctype != 3:
        raise ValueError(f"{path}: color_type={ctype}, esperado 3 (indexado)")
    if depth not in (4, 8):
        raise ValueError(f"{path}: bit_depth={depth}, esperado 4 ou 8")
    # Concatena os IDATs e descomprime.
    pos, idat = 8, bytearray()
    while pos + 8 <= len(raw):
        length = struct.unpack(">I", raw[pos:pos + 4])[0]
        kind = raw[pos + 4:pos + 8]
        if kind == b"IDAT":
            idat.extend(raw[pos + 8:pos + 8 + length])
        elif kind == b"IEND":
            break
        pos += 8 + length + 4
    data = zlib.decompress(bytes(idat))
    # Desfiltra as scanlines (filtros 0-4 do PNG).
    bpp = 1  # 1 byte por pixel para depth 4 e 8 (depth 4 = 2 px/byte, tratado abaixo)
    row_bytes = (width * depth + 7) // 8
    stride = row_bytes + 1
    if len(data) < stride * height:
        raise ValueError(f"{path}: dados IDAT curtos para {width}x{height}")
    indices: list[int] = []
    prev = bytearray(row_bytes)
    for y in range(height):
        ftype = data[y * stride]
        row = bytearray(data[y * stride + 1:(y + 1) * stride])
        if ftype == 0:
            pass
        elif ftype == 1:
            for i in range(bpp, row_bytes):
                row[i] = (row[i] + row[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(row_bytes):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(row_bytes):
                a = row[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(row_bytes):
                a = row[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[i] = (row[i] + pr) & 0xFF
        else:
            raise ValueError(f"{path}: filtro PNG {ftype} desconhecido na linha {y}")
        if depth == 8:
            indices.extend(row)
        else:  # depth 4: 2 indices por byte, high nibble primeiro
            for byte in row:
                indices.append(byte >> 4)
                indices.append(byte & 0x0F)
        prev = row
    return width, height, depth, indices[:width * height]


def check_assets(root: Path) -> tuple[list[str], dict[str, str]]:
    """Pre-condicao dos assets do PLAIN. Retorna (erros, md5s)."""
    errors: list[str] = []
    md5s: dict[str, str] = {}
    tiles = root / ANIM_TILES
    if not tiles.is_file():
        errors.append(f"asset ausente: {ANIM_TILES} (rode o passo do terreno PLAIN antes)")
    else:
        try:
            w, h, depth, indices = read_png_indices(tiles)
        except ValueError as exc:
            errors.append(str(exc))
        else:
            if (w, h) != (128, 128):
                errors.append(f"{ANIM_TILES}: esperado 128x128, achado {w}x{h}")
            elif max(indices) > 15:
                errors.append(
                    f"{ANIM_TILES}: indices de paleta acima de 15 "
                    f"(max={max(indices)}); o gbagfx 4bpp nao aceita"
                )
        md5s[ANIM_TILES] = md5_bytes(tiles.read_bytes())
    amap = root / ANIM_MAP
    if not amap.is_file():
        errors.append(f"asset ausente: {ANIM_MAP} (rode o passo do terreno PLAIN antes)")
    else:
        if amap.stat().st_size != 2048:
            errors.append(f"{ANIM_MAP}: esperado 2048 bytes, achado {amap.stat().st_size}")
        md5s[ANIM_MAP] = md5_bytes(amap.read_bytes())
    return errors, md5s


def classify_file(root: Path, rel_path: str) -> tuple[str, str]:
    """Estado de um arquivo-alvo: BEFORE, AFTER ou UNKNOWN (motivo)."""
    before, after = EDITS[rel_path]
    path = root / rel_path
    if not path.is_file():
        return "UNKNOWN", f"arquivo ausente: {rel_path}"
    text = path.read_text(encoding="utf-8")
    digest = md5_text(text)
    n_before = text.count(before)
    n_after = text.count(after)
    # A ancora DEPOIS pode conter a ancora ANTES como substring (e o
    # caso de graphics.h na v3: AFTER = BEFORE + 2 linhas). O md5 e o
    # discriminador autoritativo; a ancora so confirma presenca.
    if digest == AFTER_MD5[rel_path] and n_after == 1:
        return "AFTER", ""
    if digest == BEFORE_MD5[rel_path] and n_before == 1 and n_after == 0:
        return "BEFORE", ""
    return (
        "UNKNOWN",
        f"{rel_path}: estado desconhecido "
        f"(ancora ANTES x{n_before}, ancora DEPOIS x{n_after}, "
        f"md5={digest}, esperado ANTES={BEFORE_MD5[rel_path]} "
        f"ou DEPOIS={AFTER_MD5[rel_path]})",
    )


def classify(root: Path) -> tuple[dict[str, str], list[str], dict[str, str]]:
    """Classifica os 3 arquivos + assets. Retorna (estados, erros, md5s)."""
    errors: list[str] = []
    states: dict[str, str] = {}
    for rel_path in EDITS:
        state, reason = classify_file(root, rel_path)
        states[rel_path] = state
        if state == "UNKNOWN":
            errors.append(reason)
    asset_errors, asset_md5s = check_assets(root)
    errors.extend(asset_errors)
    return states, errors, asset_md5s


def verify_after(root: Path) -> list[str]:
    """Verificacao pos-escrita: md5s, ancoras e guardas. Retorna erros."""
    errors: list[str] = []
    for rel_path, (_, after) in EDITS.items():
        path = root / rel_path
        text = path.read_text(encoding="utf-8")
        if md5_text(text) != AFTER_MD5[rel_path]:
            errors.append(f"{rel_path}: md5 pos-escrita diverge do esperado")
        if text.count(after) != 1:
            errors.append(f"{rel_path}: ancora DEPOIS nao encontrada exatamente 1x")
    header = (root / HEADER_PATH).read_text(encoding="utf-8")
    if header.count("gBattleTerrainAnimTiles_Plain") != 1:
        errors.append("header: gBattleTerrainAnimTiles_Plain deve aparecer exatamente 1x")
    if header.count("gBattleTerrainAnimTilemap_Plain") != 1:
        errors.append("header: gBattleTerrainAnimTilemap_Plain deve aparecer exatamente 1x")
    bg = (root / BATTLE_BG_PATH).read_text(encoding="utf-8")
    if bg.count(".entryTileset = gBattleTerrainAnimTiles_Plain,") != 1:
        errors.append("battle_bg.c: entryTileset do PLAIN deve aparecer exatamente 1x")
    if bg.count(".entryTilemap = gBattleTerrainAnimTilemap_Plain,") != 1:
        errors.append("battle_bg.c: entryTilemap do PLAIN deve aparecer exatamente 1x")
    if bg.count(BUILDING_BLOCK) != 1:
        errors.append("battle_bg.c: bloco [BATTLE_TERRAIN_BUILDING] foi alterado (nao devia)")
    graphics = (root / GRAPHICS_PATH).read_text(encoding="utf-8")
    if graphics.count("extern const u32 gBattleTerrainAnimTiles_Plain[];") != 1:
        errors.append("graphics.h: extern gBattleTerrainAnimTiles_Plain deve aparecer exatamente 1x")
    if graphics.count("extern const u32 gBattleTerrainAnimTilemap_Plain[];") != 1:
        errors.append("graphics.h: extern gBattleTerrainAnimTilemap_Plain deve aparecer exatamente 1x")
    return errors


def cmd_check(root: Path) -> int:
    states, errors, asset_md5s = classify(root)
    for rel_path, md5 in asset_md5s.items():
        print(f"[ASSET] {rel_path} md5={md5}")
    for rel_path, state in states.items():
        print(f"[{state}] {rel_path}")
    if errors:
        for err in errors:
            print(f"[ERRO] {err}", file=sys.stderr)
        return 1
    if all(state == "AFTER" for state in states.values()):
        print("[CHECK OK] Wiring do PLAIN aplicado (3 arquivos no estado DEPOIS).")
        return 0
    print("[CHECK] Wiring do PLAIN nao aplicado (rode sem --check para aplicar).")
    return 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    states, errors, asset_md5s = classify(root)
    for rel_path, md5 in asset_md5s.items():
        print(f"[ASSET] {rel_path} md5={md5}")
    if errors:
        for err in errors:
            print(f"[ERRO] {err}", file=sys.stderr)
        print("[ERRO] Pre-validacao falhou. Abortando sem escrever nada.", file=sys.stderr)
        return 1

    to_write = [rel for rel, state in states.items() if state == "BEFORE"]
    if not to_write:
        print("[SKIPPED] Wiring do PLAIN ja aplicado (3 arquivos no estado DEPOIS). Nada escrito.")
        return 0

    if dry_run:
        for rel_path in to_write:
            before, after = EDITS[rel_path]
            print(f"[DRY-RUN] Escreveria {rel_path}")
            print(f"  - {before.splitlines()[0][:100]}")
            print(f"  + {after.splitlines()[0][:100]}")
        print(f"[DRY-RUN OK] {len(to_write)} arquivo(s) seriam escritos, 0 escritos.")
        return 0

    for rel_path in to_write:
        before, after = EDITS[rel_path]
        path = root / rel_path
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace(before, after, 1), encoding="utf-8", newline="\n")

    post_errors = verify_after(root)
    if post_errors:
        for err in post_errors:
            print(f"[ERRO] {err}", file=sys.stderr)
        print("[ERRO] Verificacao pos-escrita falhou.", file=sys.stderr)
        return 1

    print(
        f"[OK] {len(to_write)} arquivo(s) escrito(s) e verificados "
        f"({len(states) - len(to_write)} ja no estado DEPOIS, no-op)."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Wiring da animacao de entrada do PLAIN (1.7, lote 8)."
    )
    parser.add_argument("--root", type=Path, default=Path("."), help="Raiz do repositorio.")
    parser.add_argument("--dry-run", action="store_true", help="Mostra o que seria escrito sem escrever.")
    parser.add_argument("--check", action="store_true", help="Verifica se o wiring ja esta aplicado.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
