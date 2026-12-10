#!/usr/bin/env python3
r"""Correcao D-19-003 (ALTO, CONDICIONAL) -- paleta do icone da Fada.

O que estava errado (dossie D-19-003, FN-02 + TV-02): o comentario
da F1 diz "pal 15 (move_types_3.pal, a rosa)". E falso: o
move_types_3.pal NAO tem rosa (indices 1-3 verdes, 4-6 roxos, 7-9
verde-oliva, 10-12 teal, 13 preto, 14 cinza, 15 branco). O rosa esta
em move_types_2.pal: indice 8 (255,90,139), 9 (255,197,180), 12
(222,131,189). O bloco #ifdef que a F1 apaga ja atribuia a paleta
certa (14). Com pal 15 o icone nao pode ser rosa em lugar nenhum.

O que faz (script de cadeia novo, CONDICIONAL, corre DEPOIS da F1):
1. Le a PLTE de graphics/types/fairy.png (SHA b13739c9...; --fairy-png
   permite apontar o original em assets/edu_fairy_type/fairy.png).
   Fail-high se o PNG faltar ou o SHA divergir -- nao inventa a PLTE.
2. Compara, indice a indice, as cores usadas pelo PNG com
   graphics/types/move_types_2.pal (slot 14) e move_types_3.pal
   (slot 15) -- modelo confirmado pela TV-02: a PLTE de cada PNG de
   tipo corresponde ao seu .pal de runtime, nos mesmos indices.
   - Se as cores usadas batem com a 2 (e incluem rosa) -> slot 14:
     [TYPE_FAIRY] = 14 em src/pokemon_summary_screen.c e
     TYPE_ICON_PAL_NUM_1 em src/pokedex.c e src/pokedex_plus_hgss.c,
     e o comentario passa a "pal 14 (move_types_2.pal, a rosa)".
   - Se batem com a 3 -> slot 15: mantem os valores e corrige so o
     comentario ("a rosa" -> "sem rosa").
   - Se nao bater com nenhuma -> FAIL, sem escrever nada.
3. Segunda execucao: re-decide a partir do PNG e da SKIP.

Uso: apply_fix_paleta_icone_fada_19.py [--repo DIR] [--check]
       [--dry-run] [--fairy-png CAMINHO]
Posicao na cadeia: 1.9, logo depois da F1 (antes da F2).
Disciplina: fail-high, idempotente, --dry-run de verdade.
"""

import argparse
import hashlib
import os
import struct
import sys
import zlib

MARKER = "EDU_FIX_D19003_19"
FAIRY_PNG_SHA = ("b13739c9b643f0a15caf2e013568fea6c96773d4d2bbbe21cdc74"
                 "98b7b086934")
FAIRY_REL = "graphics/types/fairy.png"
PAL2_REL = "graphics/types/move_types_2.pal"
PAL3_REL = "graphics/types/move_types_3.pal"

OLD_SUMMARY = "    [TYPE_FAIRY] = 15,"
OLD_DEX = ("    [TYPE_FAIRY] = TYPE_ICON_PAL_NUM_2, /* EDU_FADA_F1_19: "
           "F1 da 1.9 - pal 15 (move_types_3.pal, a rosa). */")
NEW_SUMMARY_14 = ("    [TYPE_FAIRY] = 14, /* %s: D-19-003 - pal 14 "
                  "(move_types_2.pal, a rosa). */" % MARKER)
NEW_DEX_14 = ("    [TYPE_FAIRY] = TYPE_ICON_PAL_NUM_1, /* EDU_FADA_F1_19: "
              "F1 da 1.9 - pal 14 (move_types_2.pal, a rosa). */ "
              "/* %s: D-19-003. */" % MARKER)
NEW_SUMMARY_15 = ("    [TYPE_FAIRY] = 15, /* %s: D-19-003 - pal 15 "
                  "(move_types_3.pal, sem rosa). */" % MARKER)
NEW_DEX_15 = ("    [TYPE_FAIRY] = TYPE_ICON_PAL_NUM_2, /* EDU_FADA_F1_19: "
              "F1 da 1.9 - pal 15 (move_types_3.pal, sem rosa). */ "
              "/* %s: D-19-003. */" % MARKER)


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError:
        fail("arquivo nao existe: %s" % path)


def read_text(path):
    raw = read_bytes(path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % path)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % path)


def sha256(path):
    return hashlib.sha256(read_bytes(path)).hexdigest()


def q5(v):
    """Converte um canal 8-bit para 5-bit (arredondado)."""
    return (v * 31 + 127) // 255


def png_plte_and_used(data):
    """Decodifica um PNG paletizado 8-bit nao-entrelacado.
    Devolve (plte, indices usados sem o 0). Copia minima do
    decodificador da F1 (filtros 0-4, sem entrelacamento)."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        fail("PNG sem assinatura valida")
    pos = 8
    ihdr = plte = None
    idat = b""
    while pos < len(data):
        if pos + 8 > len(data):
            fail("PNG truncado")
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + ln]
        if len(payload) != ln or pos + 12 + ln > len(data):
            fail("PNG truncado no chunk %r" % typ)
        crc = struct.unpack(">I", data[pos + 8 + ln:pos + 12 + ln])[0]
        if (zlib.crc32(typ + payload) & 0xFFFFFFFF) != crc:
            fail("CRC invalido no chunk %r" % typ)
        if typ == b"IEND":
            break
        if typ == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", payload)
        elif typ == b"PLTE":
            plte = payload
        elif typ == b"IDAT":
            idat += payload
        pos += 12 + ln
    if ihdr is None or plte is None:
        fail("PNG sem IHDR ou PLTE")
    w, h, depth, ctype, _cm, _fm, interlace = ihdr
    if depth != 8 or ctype != 3 or interlace != 0:
        fail("PNG inesperado: bit depth %d, color type %d, interlace %d "
             "(esperava 8/3/0)" % (depth, ctype, interlace))
    raw = zlib.decompress(idat)
    stride = w + 1
    if len(raw) != h * stride:
        fail("IDAT com %d bytes (esperava %d)" % (len(raw), h * stride))
    used = set()
    prev = bytearray(w)
    for y in range(h):
        f = raw[y * stride]
        row = bytearray(raw[y * stride + 1:(y + 1) * stride])
        if f == 0:
            pass
        elif f == 1:
            for x in range(1, w):
                row[x] = (row[x] + row[x - 1]) & 0xFF
        elif f == 2:
            for x in range(w):
                row[x] = (row[x] + prev[x]) & 0xFF
        elif f == 3:
            for x in range(w):
                a = row[x - 1] if x else 0
                row[x] = (row[x] + ((a + prev[x]) >> 1)) & 0xFF
        elif f == 4:
            for x in range(w):
                a = row[x - 1] if x else 0
                b = prev[x]
                c = prev[x - 1] if x else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[x] = (row[x] + pr) & 0xFF
        else:
            fail("filtro PNG %d nao suportado" % f)
        for v in row:
            if v != 0:
                used.add(v)
        prev = row
    return plte, used


def pal_colors(path):
    """Le um .pal GBA (u16 LE, 15-bit BGR) e devolve a lista de
    trios 5-bit (r, g, b) por indice."""
    data = read_bytes(path)
    if len(data) % 2 != 0:
        fail("%s com tamanho impar (%d bytes)" % (path, len(data)))
    out = []
    for i in range(0, len(data), 2):
        v = struct.unpack("<H", data[i:i + 2])[0]
        out.append((v & 31, (v >> 5) & 31, (v >> 10) & 31))
    return out


def decide_slot(repo, fairy_png):
    """Devolve (slot, detalhe). slot 14 ou 15; fail-high se o PNG
    faltar, o SHA divergir ou a PLTE nao bater com nenhuma paleta."""
    data = read_bytes(fairy_png)
    if hashlib.sha256(data).hexdigest() != FAIRY_PNG_SHA:
        fail("SHA-256 do fairy.png difere do esperado %s... "
             "(o arquivo nao e o do lote 2 verificado)" % FAIRY_PNG_SHA[:12])
    plte, used = png_plte_and_used(data)
    if not used:
        fail("fairy.png sem pixels nao-transparentes")
    if len(plte) < 3 * (max(used) + 1):
        fail("PLTE do fairy.png mais curta que o maior indice usado (%d)"
             % max(used))
    pal2 = pal_colors(repo + "/" + PAL2_REL)
    pal3 = pal_colors(repo + "/" + PAL3_REL)
    scores = {}
    for name, pal in (("14 (move_types_2.pal)", pal2),
                      ("15 (move_types_3.pal)", pal3)):
        ok = 0
        bad = []
        for idx in sorted(used):
            if idx >= len(pal):
                bad.append(idx)
                continue
            r, g, b = plte[3 * idx:3 * idx + 3]
            if (q5(r), q5(g), q5(b)) == pal[idx]:
                ok += 1
            else:
                bad.append(idx)
        scores[name] = (ok, bad)
    n = len(used)
    if scores["14 (move_types_2.pal)"][0] == n:
        pink = any((q5(plte[3 * i]), q5(plte[3 * i + 1]),
                    q5(plte[3 * i + 2])) == (31, 11, 17)
                   for i in used)
        return 14, ("PLTE bate com move_types_2.pal em %d/%d indices "
                    "usados; rosa %s" % (n, n, "presente" if pink else "ausente"))
    if scores["15 (move_types_3.pal)"][0] == n:
        return 15, ("PLTE bate com move_types_3.pal em %d/%d indices usados"
                    % (n, n))
    fail("PLTE do fairy.png nao bate com nenhuma paleta: "
         "14=%d/%d (fora: %s), 15=%d/%d (fora: %s) -- nao da para "
         "decidir o slot sem inventar; conferir o PNG com o Muzi"
         % (scores["14 (move_types_2.pal)"][0], n,
            scores["14 (move_types_2.pal)"][1],
            scores["15 (move_types_3.pal)"][0], n,
            scores["15 (move_types_3.pal)"][1]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do upstream")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--fairy-png", default=None,
                    help="PNG da Fada (padrao: graphics/types/fairy.png "
                         "da arvore, instalado pela F1)")
    args = ap.parse_args()
    repo = args.repo
    fairy_png = args.fairy_png or (repo + "/" + FAIRY_REL)

    slot, detalhe = decide_slot(repo, fairy_png)
    print("decisao: slot %d (%s)" % (slot, detalhe))

    files = ["src/pokemon_summary_screen.c", "src/pokedex.c",
             "src/pokedex_plus_hgss.c"]
    texts = {rel: read_text(repo + "/" + rel) for rel in files}
    if slot == 14:
        new_summary, new_dex = NEW_SUMMARY_14, NEW_DEX_14
    else:
        new_summary, new_dex = NEW_SUMMARY_15, NEW_DEX_15

    def old_line(text, old):
        # A linha antiga existe como linha completa? (Nao basta
        # `old in text`: no slot 15, OLD_SUMMARY e prefixo da linha
        # nova -- "[TYPE_FAIRY] = 15," -- e contaria sempre.)
        return (old + "\n") in text

    aplicado = (
        texts["src/pokemon_summary_screen.c"].count(new_summary) == 1
        and texts["src/pokedex.c"].count(new_dex) == 1
        and texts["src/pokedex_plus_hgss.c"].count(new_dex) == 1
        and not old_line(texts["src/pokemon_summary_screen.c"], OLD_SUMMARY)
        and not old_line(texts["src/pokedex.c"], OLD_DEX)
        and not old_line(texts["src/pokedex_plus_hgss.c"], OLD_DEX)
    )
    pendente = (
        texts["src/pokemon_summary_screen.c"].count(OLD_SUMMARY) == 1
        and texts["src/pokedex.c"].count(OLD_DEX) == 1
        and texts["src/pokedex_plus_hgss.c"].count(OLD_DEX) == 1
        and texts["src/pokemon_summary_screen.c"].count(MARKER) == 0
        and texts["src/pokedex.c"].count(MARKER) == 0
        and texts["src/pokedex_plus_hgss.c"].count(MARKER) == 0
    )

    if args.check:
        if aplicado:
            print("SKIP: D-19-003 ja aplicado (slot %d)" % slot)
            return 0
        if pendente:
            print("CHECK: pendente (F1 com pal 15, comentario errado)")
            return 1
        fail("estado parcial nos 3 arquivos da paleta")
        return 1

    if aplicado:
        print("SKIP: D-19-003 ja aplicado (slot %d)" % slot)
        return 0
    if not pendente:
        fail("estado parcial: a F1 nao esta no estado esperado "
             "(pal 15 + comentario 'a rosa') -- nada escrito")

    for rel in files:
        print("sha256 antes (%s): %s" % (rel, sha256(repo + "/" + rel)))
    print("mudanca: icone da Fada passa para o slot %d" % slot)
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_texts = {
        "src/pokemon_summary_screen.c":
            texts["src/pokemon_summary_screen.c"].replace(OLD_SUMMARY, new_summary, 1),
        "src/pokedex.c":
            texts["src/pokedex.c"].replace(OLD_DEX, new_dex, 1),
        "src/pokedex_plus_hgss.c":
            texts["src/pokedex_plus_hgss.c"].replace(OLD_DEX, new_dex, 1),
    }
    for rel, text in new_texts.items():
        if text.count(MARKER) != 1:
            fail("auto-verificacao: marcador != 1 em %s" % rel)
        old = OLD_SUMMARY if "summary" in rel else OLD_DEX
        if (old + "\n") in text:
            fail("auto-verificacao: texto antigo restou em %s" % rel)
    for rel, text in new_texts.items():
        with open(repo + "/" + rel, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    for rel in files:
        print("sha256 depois (%s): %s" % (rel, sha256(repo + "/" + rel)))
    print("APLICADO: D-19-003 -- icone da Fada no slot %d" % slot)
    return 0


if __name__ == "__main__":
    sys.exit(main())
