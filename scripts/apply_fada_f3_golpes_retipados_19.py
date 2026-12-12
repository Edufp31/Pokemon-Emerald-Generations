#!/usr/bin/env python3
r"""Fatia F3 da 1.9: retipar Charm, Sweet Kiss e Moonlight para Fada.

O que faz
---------
Troca o campo ``.type`` de 3 golpes em ``src/data/battle_moves.h``
de ``TYPE_NORMAL`` para ``TYPE_FAIRY``, conforme o estudo
``fada-19/ESTUDO-FADA-19.md`` §3.1 (oficial Gen VI: "22 Pokémon and
three moves were changed to be of the Fairy type" — sao so estes 3):

- MOVE_CHARM (n. 204): Normal -> Fada.
- MOVE_SWEET_KISS (n. 186): Normal -> Fada.
- MOVE_MOONLIGHT (n. 236): Normal -> Fada.

Nada mais muda: efeito, power, accuracy, PP e flags de cada golpe
continuam exatamente os mesmos (no oficial tambem nao mudaram), e
nenhum outro golpe e tocado. Os learnsets que referenciam MOVE_X
continuam validos automaticamente.

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- O arquivo existe, e UTF-8, LF (sem CRLF).
- Cada bloco ``[MOVE_X] =`` ocorre exatamente 1 vez, e as linhas
  ``.effect``, ``.power``, ``.type``, ``.accuracy`` e ``.pp`` dentro
  do bloco sao exatamente as medidas na arvore da composicao 1.7.2.
- ``TYPE_FAIRY`` nao ocorre em lugar nenhum do arquivo (estado
  pendente) — ou: o fix ja esta aplicado (marcador proprio presente
  + 3 linhas novas; segunda execucao imprime SKIP e sai 0).
- A constante ``TYPE_FAIRY`` e da fatia F1 (``TYPE_FAIRY = 9``,
  substituindo o Mystery, ``NUMBER_OF_MON_TYPES`` continua 18):
  este script so escreve a referencia; se a F1 ainda nao estiver
  aplicada, o script avisa (sem abortar) e a compilacao so passa
  depois da F1. O gate de compilacao desta fatia usou um shim de
  teste documentado em ``VERIFICACAO-F2-F3.md`` — o shim NAO faz
  parte deste script.

Uso: apply_fada_f3_golpes_retipados_19.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime a tabela antes/depois e sai 0 sem modificar
    nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.9, depois da F1 (constante TYPE_FAIRY),
    antes da F5 (learnsets). Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FADA_F3_19"
MOVES_REL = "src/data/battle_moves.h"
CONSTANTS_REL = "include/constants/pokemon.h"

# (golpe, efeito, power, accuracy, pp) — medidos na arvore; o .type
# antigo e TYPE_NORMAL nos 3, o novo e TYPE_FAIRY nos 3.
MOVES = [
    ("SWEET_KISS", "EFFECT_CONFUSE",       0, 75,  10),
    ("CHARM",      "EFFECT_ATTACK_DOWN_2", 0, 100, 20),
    ("MOONLIGHT",  "EFFECT_MOONLIGHT",     0, 0,   5),
]

OLD_TYPE_LINE = "        .type = TYPE_NORMAL,"
NEW_TYPE_LINE = "        .type = TYPE_FAIRY,"


def field_line(field, value):
    return "        .%s = %s," % (field, value)


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def find_block(text, move):
    """Devolve (inicio, fim) do bloco [MOVE_X] = { ... }, ou falha."""
    header = "    [MOVE_%s] =" % move
    if text.count(header) != 1:
        fail("bloco [MOVE_%s]: %d ocorrencias (esperava 1) — estado "
             "diferente da arvore medida?" % (move, text.count(header)))
    start = text.index(header)
    end = text.find("\n    },", start)
    if end == -1:
        fail("bloco [MOVE_%s] sem fechamento '    },'" % move)
    return start, end


def block_field(text, move, field):
    start, end = find_block(text, move)
    block = text[start:end]
    lines = [ln for ln in block.splitlines()
             if ln.strip().startswith(".%s = " % field)]
    if len(lines) != 1:
        fail("bloco [MOVE_%s]: %d linhas .%s (esperava 1)"
             % (move, len(lines), field))
    return lines[0]


def check_block(text, move, effect, power, accuracy, pp, want_type):
    """Confere os 5 campos do bloco; devolve True se tudo bate."""
    expected = {
        "effect": field_line("effect", effect),
        "power": field_line("power", power),
        "type": ("        .type = TYPE_%s," % want_type),
        "accuracy": field_line("accuracy", accuracy),
        "pp": field_line("pp", pp),
    }
    for field, want in expected.items():
        got = block_field(text, move, field)
        if got != want:
            fail("bloco [MOVE_%s]: .%s e %r (esperava %r) — estado "
                 "diferente da arvore medida?"
                 % (move, field, got, want))
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    path = repo + "/" + MOVES_REL
    try:
        raw = read_bytes(path)
    except OSError:
        fail("arquivo nao existe: %s" % path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % MOVES_REL)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % MOVES_REL)

    # Aviso (nao fatal): a constante e da F1.
    try:
        consts = read_bytes(repo + "/" + CONSTANTS_REL).decode("utf-8")
        if "TYPE_FAIRY" not in consts:
            print("AVISO: TYPE_FAIRY ainda nao definido em %s — a F1 "
                  "precisa ser aplicada antes da compilacao"
                  % CONSTANTS_REL)
    except OSError:
        print("AVISO: %s nao encontrado; nao foi possivel conferir "
              "a constante TYPE_FAIRY" % CONSTANTS_REL)

    marker_count = text.count(MARKER)
    if marker_count > 1:
        fail("marcador %s ocorre %d vezes" % (MARKER, marker_count))

    # --- estado atual por golpe ---
    state = {}
    for move, effect, power, accuracy, pp in MOVES:
        type_line = block_field(text, move, "type")
        if type_line == OLD_TYPE_LINE:
            state[move] = "old"
            check_block(text, move, effect, power, accuracy, pp, "NORMAL")
        elif type_line == NEW_TYPE_LINE:
            state[move] = "new"
            check_block(text, move, effect, power, accuracy, pp, "FAIRY")
        else:
            fail("bloco [MOVE_%s]: linha .type inesperada %r "
                 "(esperava %r ou %r)"
                 % (move, type_line, OLD_TYPE_LINE, NEW_TYPE_LINE))

    if marker_count == 1:
        bad_old = [m for m, s in state.items() if s == "old"]
        if bad_old:
            fail("estado parcial: marcador presente mas %d golpe(s) "
                 "ainda com TYPE_NORMAL (%s)"
                 % (len(bad_old), ", ".join(bad_old)))
        # Frente1 (cadeia combinada): a F4, passo seguinte da 1.9,
        # adiciona 7 golpes TYPE_FAIRY a este arquivo (3 -> 10) e deixa
        # o marcador EDU_FADA_F4_19. Sem aceitar esse estado sucessor,
        # a 2a execucao apos a cadeia completa falhava como "parcial".
        n_fairy = text.count("TYPE_FAIRY")
        if n_fairy != 3 and not (n_fairy == 10
                                 and "EDU_FADA_F4_19" in text):
            fail("estado parcial: marcador presente mas TYPE_FAIRY "
                 "ocorre %d vezes (esperava 3, ou 10 pos-F4)"
                 % n_fairy)
        print("SKIP: F3 ja aplicada (marcador presente, 3 golpes "
              "com tipo Fada)")
        return 0

    # Marcador ausente: o estado tem que ser exatamente o antigo.
    if any(s == "new" for s in state.values()):
        fail("estado parcial: marcador ausente mas %d golpe(s) ja "
             "estao com TYPE_FAIRY (%s)"
             % (sum(1 for s in state.values() if s == "new"),
                ", ".join(m for m, s in state.items() if s == "new")))
    if text.count("TYPE_FAIRY") != 0:
        fail("TYPE_FAIRY ocorre %d vezes no arquivo sem o marcador — "
             "estado diferente da arvore medida?"
             % text.count("TYPE_FAIRY"))

    print("golpes a retipar: 3 (Charm, Sweet Kiss, Moonlight)")
    print("  MOVE_SWEET_KISS: .type TYPE_NORMAL -> TYPE_FAIRY "
          "(EFFECT_CONFUSE, power 0, acc 75, pp 10 — intactos)")
    print("  MOVE_CHARM:      .type TYPE_NORMAL -> TYPE_FAIRY "
          "(EFFECT_ATTACK_DOWN_2, power 0, acc 100, pp 20 — intactos)")
    print("  MOVE_MOONLIGHT:  .type TYPE_NORMAL -> TYPE_FAIRY "
          "(EFFECT_MOONLIGHT, power 0, acc 0, pp 5 — intactos)")
    print("mudanca: 3 linhas .type em %s + 1 linha de marcador "
          "antes do bloco [MOVE_SWEET_KISS]" % MOVES_REL)
    print("sha256 antes: %s" % sha256_bytes(raw))

    if args.check:
        print("CHECK: pendente (marcador ausente, 3 golpes com "
              "TYPE_NORMAL)")
        return 1
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao (troca exata das 3 linhas + marcador) ---
    new_text = text
    for move, _effect, _power, _acc, _pp in MOVES:
        start, end = find_block(new_text, move)
        block = new_text[start:end]
        if block.count(OLD_TYPE_LINE) != 1:
            fail("auto-verificacao: linha antiga de %s != 1 no bloco"
                 % move)
        new_text = (new_text[:start]
                    + block.replace(OLD_TYPE_LINE, NEW_TYPE_LINE, 1)
                    + new_text[end:])
    marker_line = ("    /* %s: F3 da 1.9 - Charm, Sweet Kiss e Moonlight "
                   "retipados de Normal para Fada (oficial Gen VI, "
                   "estudo §3.1: sao os unicos 3 golpes retipados). */\n"
                   % MARKER)
    anchor = "    [MOVE_SWEET_KISS] =\n"
    if new_text.count(anchor) != 1:
        fail("auto-verificacao: cabecalho [MOVE_SWEET_KISS] != 1")
    new_text = new_text.replace(anchor, marker_line + anchor, 1)

    # --- auto-verificacao antes de escrever ---
    for move, effect, power, accuracy, pp in MOVES:
        check_block(new_text, move, effect, power, accuracy, pp, "FAIRY")
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a reescrita")
    if new_text.count("TYPE_FAIRY") != 3:
        fail("auto-verificacao: TYPE_FAIRY ocorre %d vezes (esperava 3)"
             % new_text.count("TYPE_FAIRY"))
    # Round-trip: tirar o marcador e voltar as 3 linhas ao tipo
    # antigo tem que reproduzir o original byte a byte.
    roundtrip = new_text.replace(marker_line, "", 1)
    for move, _effect, _power, _acc, _pp in MOVES:
        start, end = find_block(roundtrip, move)
        block = roundtrip[start:end]
        if block.count(NEW_TYPE_LINE) != 1:
            fail("auto-verificacao: linha nova de %s != 1 no round-trip"
                 % move)
        roundtrip = (roundtrip[:start]
                     + block.replace(NEW_TYPE_LINE, OLD_TYPE_LINE, 1)
                     + roundtrip[end:])
    if roundtrip != text:
        fail("auto-verificacao: round-trip nao reproduz o original")

    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois: %s" % sha256_bytes(new_text.encode("utf-8")))
    print("APLICADO: %s (3 golpes retipados para Fada)" % MOVES_REL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
