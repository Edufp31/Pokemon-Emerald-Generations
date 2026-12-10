#!/usr/bin/env python3
r"""Correcao D-19-012 (MEDIO) -- "Pescador" concedido sem pescar.

O que estava errado (dossie D-19-012, CQ-02 + TV-04): sFishingBattle
e posta a TRUE quando uma batalha de pesca comeca e so e limpa em
dois sitios: em OnCatch (quando ha captura) e em OnReturnToField
(regresso de qualquer batalha). Perder uma batalha de pesca vai para
CB2_WhiteOut, que nao passa por CB2_ReturnToField -- a flag fica TRUE
para sempre (ate a proxima captura ou ao proximo regresso ao campo).
A partir dai, QUALQUER captura selvagem concede "Pescador", mesmo
sem vara de pescar. Fugir da batalha de pesca NAO reproduz (o
regresso passa por CB2_ReturnToField e limpa a flag).

O que faz (script de cadeia novo): em src/overworld.c, funcao
CB2_WhiteOut, logo apos a chamada a DoWhiteOut(), acrescenta a
chamada a Achievements_OnReturnToField() -- que ja existe e ja e
chamada pelo hook de CB2_ReturnToField, e so limpa sFishingBattle.
Pre-condicao: #include "achievements.h" tem de existir em
overworld.c (os gatilhos da C1 incluem-no); fail-high se faltar.

Ancora verificada no pin ff218fc: "        DoWhiteOut();" ocorre 1x
em src/overworld.c, dentro de CB2_WhiteOut (pin L3036-3075, que
define diretamente CB2_Overworld sem passar por CB2_ReturnToField).

Uso: apply_fix_whiteout_pescador_19.py [--repo DIR] [--check] [--dry-run]
Posicao na cadeia: 1.9, depois da C1-gatilhos (que cria o hook e o
include). Disciplina: fail-high, idempotente (2a = SKIP), --dry-run
de verdade, round-trip antes de escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D19012_19"

OLD = "        DoWhiteOut();\n"
NEW = (
    "        DoWhiteOut();\n"
    "        Achievements_OnReturnToField(); /* %s: D-19-012 - limpa "
    "sFishingBattle; o whiteout nao passa por CB2_ReturnToField. */\n" % MARKER
)
INCLUDE = '#include "achievements.h"'

REL = "src/overworld.c"


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_text(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError:
        fail("arquivo nao existe: %s" % path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % path)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % path)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do upstream")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    text = read_text(repo + "/" + REL)
    if text.count(INCLUDE) != 1:
        fail("pre-condicao: %s nao encontrado 1x em %s (os gatilhos da "
             "C1 tem de correr antes)" % (INCLUDE, REL))
    # A ancora tem de estar dentro de CB2_WhiteOut.
    fn = text.find("void CB2_WhiteOut(void)")
    if fn < 0:
        fail("CB2_WhiteOut nao encontrada em %s" % REL)
    pos = text.find(OLD, fn)
    if pos < 0 or text.find(OLD) != pos:
        fail("ancora DoWhiteOut() fora do esperado em %s (tem de ocorrer "
             "1x, dentro de CB2_WhiteOut)" % REL)

    aplicado = text.count(NEW) == 1 and text.count(MARKER) == 1
    pendente = text.count(OLD) == 1 and text.count(MARKER) == 0

    if args.check:
        if aplicado:
            print("SKIP: D-19-012 ja aplicado (whiteout limpa sFishingBattle)")
            return 0
        if pendente:
            print("CHECK: pendente (CB2_WhiteOut sem limpar sFishingBattle)")
            return 1
        fail("estado parcial em %s" % REL)
        return 1

    if aplicado:
        print("SKIP: D-19-012 ja aplicado (whiteout limpa sFishingBattle)")
        return 0
    if not pendente:
        fail("estado parcial: DoWhiteOut() nao esta no estado esperado "
             "-- nada escrito")

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("mudanca: Achievements_OnReturnToField() apos DoWhiteOut() em CB2_WhiteOut")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD, NEW, 1)
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if new_text.replace(NEW, OLD, 1) != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-012 -- whiteout limpa sFishingBattle")
    return 0


if __name__ == "__main__":
    sys.exit(main())
