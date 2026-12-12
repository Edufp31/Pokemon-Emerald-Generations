#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Caixa de mensagem de batalha da Soul Gold (passo da 1.9 sobre a 1.8).

Escolha do Eduardo (2026-12-11 23:37 BRT, comparativo-party/): a caixa
de mensagem da batalha passa a ser a do Pokemon Soul Gold -- branca
retangular, borda cinza com filete dourado, texto preto legivel.
Substitui o passo apply_cor_caixa_batalha_181.py (volta ao vanilla)
no pacote: nao existe mais 1.8.1, tudo entra junto na 1.9; este
script entra como passo novo da 1.9 sobre a arvore pos-1.8, antes do
conteudo 1.9 ja preparado. Mantem: prompt em 2 linhas, painel de
info do golpe (B_WIN_MOVE_INFO), icone Mega e acentos.

CREDITO: tiles e paleta extraidos da ROM do Pokemon Soul Gold, de
rahtak, cujo readme autoriza o uso de codigo e graficos com credito.
Extracao local (ROM nunca sobe nem e distribuida): paleta 0 em
0x7502B8 e tiles smol em 0x7502F8 (8192 B descomprimidos, mesmo
layout de tiles do Emerald). Portados apenas os tiles 0x03-0x11
(moldura da mensagem/prompt) + paleta 0; a moldura do menu de
acao/golpes (tiles 0x12-0x1A, paleta 1, sobrescrita em runtime por
LoadUserWindowBorderGfx) e o painel do golpe (paleta 5) nao mudam.

O que muda (3 arquivos):
  1. graphics/battle_interface/textbox.png: tiles 0x03-0x11 com os
     indices da Soul Gold e PLTE = paleta Soul Gold (o gbagfx usa os
     indices; a PLTE so mantem o PNG coerente para visualizacao).
     Os demais tiles ficam byte a byte como estavam.
  2. graphics/battle_interface/textbox_0.pal: paleta 0 da Soul Gold
     (interior branco idx15, borda cinza idx9/11/12, filete dourado
     idx14 em cima / laranja idx3 embaixo, texto preto idx1).
  3. src/battle_message.c: B_WIN_MSG e B_WIN_ACTION_PROMPT, nas
     DUAS tabelas (Normal e Arena), fgColor -> 1 (preto 24,24,24),
     bgColor 15 (branco), shadowColor -> 6 (214,214,206). Nunca
     fgColor 0 (transparente -- era o bug da 1.8). Contraste
     fg/bg conferido numericamente neste script (WCAG >= 10:1).

Uso: apply_caixa_batalha_soulgold_181.py --repo DIR [--dry-run] [--check]
State-aware e idempotente: ja Soul Gold = SKIP (exit 0); aceita a
arvore pos-1.8 (paleta branco/verde + fg0/shadow7) e tambem a
vanilla (se o passo antigo tiver rodado); estado inesperado = FAIL
sem escrever nada. --check sai 1 se mudaria, 0 se ja aplicada.
--dry-run nao escreve. Sem dependencias alem da stdlib (roda na CI).
"""

import argparse
import struct
import sys
import zlib
from pathlib import Path

PNG_REL = "graphics/battle_interface/textbox.png"
PAL_REL = "graphics/battle_interface/textbox_0.pal"
MSG_REL = "src/battle_message.c"

# Paleta 0 da Soul Gold (rahtak), RGB expandido de 5 bits
# ((v<<3)|(v>>2)); o gbagfx recupera o valor de 5 bits com >>3.
PAL_SOULGOLD = [
    (0, 0, 0), (24, 24, 24), (74, 66, 82), (239, 165, 57),
    (107, 140, 189), (255, 255, 255), (214, 214, 206),
    (107, 90, 115), (214, 206, 214), (82, 82, 90),
    (74, 66, 82), (99, 99, 107), (90, 90, 99),
    (156, 156, 173), (255, 222, 107), (255, 255, 255),
]
PAL_VANILLA = [
    (0, 0, 0), (255, 255, 255), (255, 0, 0), (82, 98, 156),
    (106, 139, 189), (255, 255, 255), (106, 90, 115),
    (213, 205, 213), (65, 74, 123), (74, 65, 82),
    (131, 139, 139), (106, 65, 90), (172, 106, 98),
    (213, 74, 57), (156, 74, 98), (106, 164, 164),
]
PAL_18 = list(PAL_VANILLA)
PAL_18[9] = (32, 152, 8)
PAL_18[11] = (32, 152, 8)
PAL_18[12] = (144, 240, 144)
PAL_18[13] = (0, 248, 152)
PAL_18[14] = (0, 200, 184)
PAL_18[15] = (255, 255, 255)

# Tiles 0x03-0x11 (8 linhas de 8 indices hexadecimais cada).
TILES_VANILLA = {
    0x03: ["99999999", "99999999", "99999999", "9999bedd",
           "999edddd", "99eddddd", "9bdddddd", "9edddddc"],
    0x04: ["99999999", "99999999", "99999999", "dddddddd",
           "ddcaaaaa", "daffffff", "afffffff", "ffffffff"],
    0x05: ["99999999", "99999999", "99999999", "dddddddd",
           "aaaaaaaa", "ffffffff", "ffffffff", "ffffffff"],
    0x06: ["99999999", "99999999", "99999999", "dddddddd",
           "aaaaacdd", "ffffffad", "fffffffa", "ffffffff"],
    0x07: ["99999999", "99999999", "99999999", "ddeb9999",
           "dddde999", "ddddde99", "ddddddb9", "cddddde9"],
    0x08: ["9dddddda"] * 8,
    0x09: ["ffffffff"] * 8,
    0x0A: ["ffffffff"] * 8,
    0x0B: ["ffffffff"] * 8,
    0x0C: ["adddddd9"] * 8,
    0x0D: ["9edddddc", "9bdddddd", "99eddddd", "999edddd",
           "9999bedd", "99999999", "99999999", "99999999"],
    0x0E: ["ffffffff", "afffffff", "daffffff", "ddcaaaaa",
           "dddddddd", "99999999", "99999999", "99999999"],
    0x0F: ["ffffffff", "ffffffff", "ffffffff", "aaaaaaaa",
           "dddddddd", "99999999", "99999999", "99999999"],
    0x10: ["ffffffff", "fffffffa", "ffffffad", "aaaaacdd",
           "dddddddd", "99999999", "99999999", "99999999"],
    0x11: ["cddddde9", "ddddddb9", "ddddde99", "dddde999",
           "ddeb9999", "99999999", "99999999", "99999999"],
}
# Tiles da Soul Gold (rahtak), extraidos da ROM local.
TILES_SOULGOLD = {
    0x03: ["aaaaaaaa", "aaaaaaaa", "aaeeeeee", "aecbbbbb",
           "aebbbbbb", "aebbbbbb", "aebbbbbd", "aebbbbdf"],
    0x04: ["aaaaaaaa", "aaaaaaaa", "eeeeeeee", "bbbbbbbb",
           "bbbbbbbb", "bbbbbbbb", "ffffffff", "ffffffff"],
    0x05: ["aaaaaaaa", "aaaaaaaa", "eeeeeeee", "bbbbbbbb",
           "bbbbbbbb", "bbbbbbbb", "ffffffff", "ffffffff"],
    0x06: ["aaaaaaaa", "aaaaaaaa", "eeeeeeee", "bbbbbbbb",
           "bbbbbbbb", "bbbbbbbb", "ffffffff", "ffffffff"],
    0x07: ["aaaaaaaa", "aaaaaaaa", "eeeeeeaa", "bbbbbcea",
           "bbbbbbea", "bbbbbbea", "dbbbbbea", "fdbbbbea"],
    0x08: ["aebbbbff"] * 8,
    0x09: ["ffffffff"] * 8,
    0x0A: ["ffffffff"] * 8,
    0x0B: ["ffffffff"] * 8,
    0x0C: ["ffbbbbea"] * 8,
    0x0D: ["a3ccccff", "a39999df", "a399999d", "a3999999",
           "a3999999", "a3c99999", "aa333333", "aaaaaaaa"],
    0x0E: ["ffffffff", "ffffffff", "ffffffff", "99999999",
           "99999999", "99999999", "33333333", "aaaaaaaa"],
    0x0F: ["ffffffff", "ffffffff", "ffffffff", "99999999",
           "99999999", "99999999", "33333333", "aaaaaaaa"],
    0x10: ["ffffffff", "ffffffff", "ffffffff", "99999999",
           "99999999", "99999999", "33333333", "aaaaaaaa"],
    0x11: ["ffcccc3a", "fd99993a", "d999993a", "9999993a",
           "9999993a", "99999c3a", "333333aa", "aaaaaaaa"],
}


def _block(win, x, speed, fg, shadow):
    return (
        "    [%s] = {\n"
        "        .fillValue = PIXEL_FILL(0xF),\n"
        "        .fontId = FONT_NORMAL,\n"
        "        .x = %d,\n"
        "        .y = 1,\n"
        "        .speed = %d,\n"
        "        .fgColor = %d,\n"
        "        .bgColor = 15,\n"
        "        .shadowColor = %d,\n"
        "    },\n" % (win, x, speed, fg, shadow)
    )


# (estado 1.8, estado alvo) por janela; o alvo e o mesmo da vanilla
# (fg1/shadow6) -- muda a paleta por tras dos indices.
EDITS = [
    (_block("B_WIN_MSG", 0, 1, 0, 7), _block("B_WIN_MSG", 0, 1, 1, 6)),
    (_block("B_WIN_ACTION_PROMPT", 1, 0, 0, 7),
     _block("B_WIN_ACTION_PROMPT", 1, 0, 1, 6)),
]


def parse_pal(data):
    text = data.decode("ascii")
    lines = text.replace("\r\n", "\n").split("\n")
    if lines[0] != "JASC-PAL" or lines[1] != "0100" or lines[2] != "16":
        raise ValueError("cabecalho JASC-PAL inesperado: %r" % lines[:3])
    colors = []
    for line in lines[3:19]:
        parts = line.split()
        if len(parts) != 3:
            raise ValueError("linha de cor inesperada: %r" % line)
        colors.append(tuple(int(p) for p in parts))
    return colors


def render_pal(colors, crlf):
    eol = "\r\n" if crlf else "\n"
    out = ["JASC-PAL", "0100", "16"]
    out += ["%d %d %d" % c for c in colors]
    return (eol.join(out) + eol).encode("ascii")


# --- PNG indexado 4bpp (128x128), leitura/escrita so com stdlib ---
def read_png_indexed(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("nao e PNG")
    pos, idat, plte, ihdr = 8, b"", None, None
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", chunk)
        elif typ == b"PLTE":
            plte = [tuple(chunk[i:i + 3]) for i in range(0, len(chunk), 3)]
        elif typ == b"IDAT":
            idat += chunk
        pos += 12 + ln
    w, h, depth, ctype, comp, filt, inter = ihdr
    if (w, h, depth, ctype, inter) != (128, 128, 4, 3, 0):
        raise ValueError("PNG inesperado: %r" % (ihdr,))
    raw = zlib.decompress(idat)
    stride = w // 2  # 4bpp: 2 pixels por byte
    pixels, prev, p = [], bytearray(stride), 0
    for _y in range(h):
        f = raw[p]
        line = bytearray(raw[p + 1:p + 1 + stride])
        p += 1 + stride
        for i in range(stride):
            a = line[i - 1] if i else 0
            b = prev[i]
            c = prev[i - 1] if i else 0
            if f == 1:
                line[i] = (line[i] + a) & 0xFF
            elif f == 2:
                line[i] = (line[i] + b) & 0xFF
            elif f == 3:
                line[i] = (line[i] + (a + b) // 2) & 0xFF
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
            elif f != 0:
                raise ValueError("filtro PNG %d" % f)
        row = []
        for byte in line:
            row += [byte >> 4, byte & 15]
        pixels.append(row)
        prev = line
    return pixels, plte


def write_png_indexed(pixels, plte):
    def chunk(typ, payload):
        return (struct.pack(">I", len(payload)) + typ + payload
                + struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF))

    raw = b""
    for row in pixels:
        packed = bytes((row[i] << 4) | row[i + 1]
                       for i in range(0, len(row), 2))
        raw += b"\x00" + packed
    ihdr = struct.pack(">IIBBBBB", 128, 128, 4, 3, 0, 0, 0)
    plte_b = b"".join(bytes(c) for c in plte)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"PLTE", plte_b)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def get_tiles(pixels):
    tiles = {}
    for n in TILES_VANILLA:
        x0, y0 = (n % 16) * 8, (n // 16) * 8
        tiles[n] = ["".join("%x" % pixels[y0 + dy][x0 + dx]
                            for dx in range(8)) for dy in range(8)]
    return tiles


def set_tiles(pixels, tiles):
    out = [list(row) for row in pixels]
    for n, rows in tiles.items():
        x0, y0 = (n % 16) * 8, (n // 16) * 8
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                out[y0 + dy][x0 + dx] = int(ch, 16)
    return out


def contrast_ratio(c1, c2):
    def lum(c):
        def f(v):
            v = v / 255.0
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        r, g, b = (f(v) for v in c)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    l1, l2 = sorted((lum(c1), lum(c2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = Path(args.repo)

    # Contraste do texto garantido numericamente (fg idx1 x bg idx15).
    ratio = contrast_ratio(PAL_SOULGOLD[1], PAL_SOULGOLD[15])
    if ratio < 10.0:
        print("FAIL: contraste fg/bg %.2f:1 < 10:1" % ratio)
        return 1

    paths = {rel: repo / rel for rel in (PNG_REL, PAL_REL, MSG_REL)}
    for rel, p in paths.items():
        if not p.is_file():
            print("FAIL: nao achei %s" % p)
            return 1

    # --- estado dos tiles ---
    try:
        pixels, _plte = read_png_indexed(paths[PNG_REL].read_bytes())
    except (ValueError, zlib.error) as e:
        print("FAIL: %s: %s" % (PNG_REL, e))
        return 1
    tiles_now = get_tiles(pixels)
    if tiles_now == TILES_SOULGOLD:
        tile_state = "soulgold"
    elif tiles_now == TILES_VANILLA:
        tile_state = "vanilla/1.8"
    else:
        print("FAIL: tiles 0x03-0x11 em estado desconhecido")
        return 1

    # --- estado da paleta ---
    pal_data = paths[PAL_REL].read_bytes()
    crlf = b"\r\n" in pal_data
    try:
        pal_now = parse_pal(pal_data)
    except ValueError as e:
        print("FAIL: %s: %s" % (PAL_REL, e))
        return 1
    if pal_now == PAL_SOULGOLD:
        pal_state = "soulgold"
    elif pal_now == PAL_18:
        pal_state = "1.8 (branco/verde)"
    elif pal_now == PAL_VANILLA:
        pal_state = "vanilla"
    else:
        print("FAIL: paleta 0 em estado desconhecido: %r" % (pal_now,))
        return 1

    # --- estado do texto ---
    msg = paths[MSG_REL].read_text(encoding="utf-8", errors="strict")
    msg_state = None
    for old, new in EDITS:
        n_old, n_new = msg.count(old), msg.count(new)
        if n_old == 2 and n_new == 0:
            state = "1.8 (fg0/shadow7)"
        elif n_new == 2 and n_old == 0:
            state = "alvo (fg1/shadow6)"
        else:
            print("FAIL: bloco %s: old=%d new=%d (esperado 2/0 ou 0/2)"
                  % (old.split("]")[0], n_old, n_new))
            return 1
        if msg_state is None:
            msg_state = state
        elif msg_state != state:
            print("FAIL: tabelas em estados mistos (%s vs %s)"
                  % (msg_state, state))
            return 1

    # Guardas do que NAO pode sumir: painel do golpe, icone Mega,
    # prompt em 2 linhas. (Presenca, nao edicao.)
    for token in ("[B_WIN_MOVE_INFO]", "[B_WIN_MEGA_ICON]",
                  '"O que {B_ACTIVE_NAME_WITH_PREFIX}\\n"'):
        if token not in msg:
            print("FAIL: guarda ausente em %s: %s" % (MSG_REL, token))
            return 1

    if (tile_state == "soulgold" and pal_state == "soulgold"
            and msg_state.startswith("alvo")):
        print("SKIP: caixa de batalha ja e a da Soul Gold "
              "(tiles + paleta + texto fg1/shadow6)")
        return 0

    if args.check:
        print("CHECK: mudaria (tiles=%s, paleta=%s, texto=%s) -> Soul Gold"
              % (tile_state, pal_state, msg_state))
        return 1
    if args.dry_run:
        print("DRY-RUN: tiles 0x03-0x11 -> Soul Gold; paleta 0 -> Soul "
              "Gold; B_WIN_MSG/B_WIN_ACTION_PROMPT fg->1 shadow->6 "
              "(2 tabelas); contraste fg/bg %.2f:1" % ratio)
        return 0

    new_msg = msg
    for old, new in EDITS:
        new_msg = new_msg.replace(old, new)
    back = new_msg
    for old, new in EDITS:
        back = back.replace(new, old)
    if msg_state.startswith("1.8") and back != msg:
        print("FAIL: round-trip do battle_message.c nao fecha")
        return 1

    new_png = write_png_indexed(set_tiles(pixels, TILES_SOULGOLD),
                                PAL_SOULGOLD)
    # Round-trip do PNG: reler tem que dar os tiles Soul Gold e
    # preservar todos os pixels fora dos tiles 0x03-0x11.
    check_pixels, check_plte = read_png_indexed(new_png)
    if get_tiles(check_pixels) != TILES_SOULGOLD or check_plte != PAL_SOULGOLD:
        print("FAIL: round-trip do textbox.png nao fecha")
        return 1
    for y in range(128):
        for x in range(128):
            n = (y // 8) * 16 + (x // 8)
            if n not in TILES_SOULGOLD and check_pixels[y][x] != pixels[y][x]:
                print("FAIL: pixel fora dos tiles alvo mudou (%d,%d)" % (x, y))
                return 1

    paths[PNG_REL].write_bytes(new_png)
    paths[PAL_REL].write_bytes(render_pal(PAL_SOULGOLD, crlf))
    if new_msg != msg:
        paths[MSG_REL].write_text(new_msg, encoding="utf-8")
    print("OK: caixa de batalha Soul Gold aplicada (tiles 0x03-0x11 + "
          "paleta 0 + fg1/shadow6 nas 2 tabelas; contraste %.2f:1; "
          "painel/acentos intactos) -- arte de rahtak (Soul Gold)" % ratio)
    return 0


if __name__ == "__main__":
    sys.exit(main())
