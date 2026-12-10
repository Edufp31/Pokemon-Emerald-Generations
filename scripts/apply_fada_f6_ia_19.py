#!/usr/bin/env python3
r"""Fatia F6 da 1.9: tipo Fada nas 3 listas especiais de IA.

O que faz (DESIGN-F1.md §13.1)
-------------------------------
Adiciona `TYPE_FAIRY` as 3 listas especiais de
`data/battle_ai_scripts.s` (a Fada e Especial — DESIGN §2, D2):

- AI_CV_SpAtkDown_SpecialTypeList
- AI_CV_LightScreen_SpecialTypeList
- AI_CV_MirrorCoat_SpecialTypeList

Em cada uma, a linha entra apos `TYPE_GHOST` e antes do terminador
`.byte -1` (a lista nao e ordenada por indice; a Fada segue o
Fantasma, o outro tipo Especial fora da sequencia 10-16).

Nada muda nas 3 listas fisicas (AI_CV_AttackDown_PhysicalTypeList,
AI_CV_Reflect_PhysicalTypeList, AI_CV_Counter_PhysicalTypeList): a
Fada nao e fisica. Nada mais muda no arquivo.

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- O arquivo existe, e UTF-8, LF (sem CRLF).
- Cada lista ocorre exatamente 1 vez, com o conteudo exato medido
  (FIRE, WATER, GRASS, ELECTRIC, PSYCHIC, ICE, DRAGON, GHOST, -1).
- TYPE_FAIRY nao ocorre em lugar nenhum do arquivo (estado pendente)
  — ou: o fix ja esta aplicado (3 marcadores presentes + 3 linhas
  novas; segunda execucao imprime SKIP e sai 0).
- A constante TYPE_FAIRY e da fatia F1 (TYPE_FAIRY = 9, substituindo
  o Mystery): este script so escreve a referencia; se a F1 ainda nao
  estiver aplicada, o script avisa (sem abortar) e a compilacao so
  passa depois da F1.

Uso: apply_fada_f6_ia_19.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime o plano e sai 0 sem modificar nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.9, depois da F1 (constante TYPE_FAIRY).
    Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FADA_F6_19"
AI_REL = "data/battle_ai_scripts.s"
CONSTANTS_REL = "include/constants/pokemon.h"

LISTS = [
    "AI_CV_SpAtkDown_SpecialTypeList",
    "AI_CV_LightScreen_SpecialTypeList",
    "AI_CV_MirrorCoat_SpecialTypeList",
]

OLD_BODY = ("\t.byte TYPE_FIRE\n"
            "\t.byte TYPE_WATER\n"
            "\t.byte TYPE_GRASS\n"
            "\t.byte TYPE_ELECTRIC\n"
            "\t.byte TYPE_PSYCHIC\n"
            "\t.byte TYPE_ICE\n"
            "\t.byte TYPE_DRAGON\n"
            "\t.byte TYPE_GHOST\n"
            "\t.byte -1\n")
NEW_BODY = ("\t.byte TYPE_FIRE\n"
            "\t.byte TYPE_WATER\n"
            "\t.byte TYPE_GRASS\n"
            "\t.byte TYPE_ELECTRIC\n"
            "\t.byte TYPE_PSYCHIC\n"
            "\t.byte TYPE_ICE\n"
            "\t.byte TYPE_DRAGON\n"
            "\t.byte TYPE_GHOST\n"
            "\t.byte TYPE_FAIRY\n"
            "\t.byte -1\n")

# Listas fisicas que NAO mudam — verificadas intactas.
PHYSICAL_LISTS = {
    "AI_CV_AttackDown_PhysicalTypeList": (
        "\t.byte TYPE_NORMAL\n"
        "\t.byte TYPE_FIGHTING\n"
        "\t.byte TYPE_GROUND\n"
        "\t.byte TYPE_ROCK\n"
        "\t.byte TYPE_BUG\n"
        "\t.byte TYPE_STEEL\n"
        "\t.byte -1\n"),
    "AI_CV_Reflect_PhysicalTypeList": (
        "\t.byte TYPE_NORMAL\n"
        "\t.byte TYPE_FIGHTING\n"
        "\t.byte TYPE_FLYING\n"
        "\t.byte TYPE_POISON\n"
        "\t.byte TYPE_GROUND\n"
        "\t.byte TYPE_ROCK\n"
        "\t.byte TYPE_BUG\n"
        "\t.byte TYPE_DARK\n"
        "\t.byte TYPE_STEEL\n"
        "\t.byte -1\n"),
    "AI_CV_Counter_PhysicalTypeList": (
        "\t.byte TYPE_NORMAL\n"
        "\t.byte TYPE_FIGHTING\n"
        "\t.byte TYPE_FLYING\n"
        "\t.byte TYPE_POISON\n"
        "\t.byte TYPE_GROUND\n"
        "\t.byte TYPE_ROCK\n"
        "\t.byte TYPE_BUG\n"
        "\t.byte TYPE_DARK\n"
        "\t.byte TYPE_STEEL\n"
        "\t.byte -1\n"),
}


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def marker_line(name):
    """Linha de marcador (unica por lista — inclui o nome dela)."""
    return ("\t@ %s: F6 da 1.9 - TYPE_FAIRY em %s (Fada e Especial).\n"
            % (MARKER, name))


def list_block(text, name):
    """Devolve o bloco `label:\n<body>` da lista, ou falha."""
    header = name + ":\n"
    if text.count(header) != 1:
        fail("lista %s: %d ocorrencias do rotulo (esperava 1)"
             % (name, text.count(header)))
    start = text.index(header)
    return start, text[start:start + len(header)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    path = repo + "/" + AI_REL
    try:
        raw = read_bytes(path)
    except OSError:
        fail("arquivo nao existe: %s" % path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % AI_REL)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % AI_REL)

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
    if marker_count > 3:
        fail("marcador %s ocorre %d vezes (esperava no maximo 3)"
             % (MARKER, marker_count))

    # --- estado atual por lista ---
    old_found = {}
    new_found = {}
    for name in LISTS:
        start, _hdr = list_block(text, name)
        old_block = name + ":\n" + OLD_BODY
        new_block = name + ":\n" + NEW_BODY
        old_found[name] = text.count(old_block) == 1
        new_found[name] = text.count(new_block) == 1
        if not old_found[name] and not new_found[name]:
            fail("lista %s: conteudo inesperado (nem o antigo nem o "
                 "novo com TYPE_FAIRY)" % name)

    # Listas fisicas intactas.
    for name, body in PHYSICAL_LISTS.items():
        if text.count(name + ":\n" + body) != 1:
            fail("lista fisica %s mudou ou esta duplicada — esperava "
                 "intacta" % name)

    if marker_count == 3:
        bad_old = [n for n in old_found if old_found[n]]
        bad_new = [n for n in new_found if not new_found[n]]
        if bad_old:
            fail("estado parcial: marcador presente mas %d lista(s) "
                 "ainda com o conteudo antigo (%s)"
                 % (len(bad_old), ", ".join(bad_old)))
        if bad_new:
            fail("estado parcial: marcador presente mas %d lista(s) "
                 "sem TYPE_FAIRY (%s)"
                 % (len(bad_new), ", ".join(bad_new)))
        if text.count("\t.byte TYPE_FAIRY") != 3:
            fail("estado parcial: marcador presente mas .byte TYPE_FAIRY "
                 "ocorre %d vezes (esperava 3)"
                 % text.count("\t.byte TYPE_FAIRY"))
        print("SKIP: F6 ja aplicada (3 marcadores, TYPE_FAIRY nas 3 "
              "listas especiais)")
        return 0

    # Marcador ausente (ou parcial): o estado tem que ser o antigo.
    if marker_count != 0:
        fail("estado parcial: %d marcador(es) presente(s), esperava 0 "
             "ou 3" % marker_count)
    if any(new_found.values()):
        fail("estado parcial: marcador ausente mas %d lista(s) ja "
             "tem TYPE_FAIRY (%s)"
             % (sum(1 for v in new_found.values() if v),
                ", ".join(n for n, v in new_found.items() if v)))
    if text.count("\t.byte TYPE_FAIRY") != 0:
        fail(".byte TYPE_FAIRY ocorre %d vezes no arquivo sem o "
             "marcador — estado diferente da arvore medida?"
             % text.count("\t.byte TYPE_FAIRY"))

    print("listas especiais a atualizar: 3")
    print("  AI_CV_SpAtkDown_SpecialTypeList")
    print("  AI_CV_LightScreen_SpecialTypeList")
    print("  AI_CV_MirrorCoat_SpecialTypeList")
    print("  TYPE_FAIRY apos TYPE_GHOST, antes de .byte -1, em cada uma")
    print("listas fisicas intactas: 3 (AttackDown, Reflect, Counter)")
    print("mudanca: 3 linhas .byte TYPE_FAIRY em %s + 3 linhas de "
          "marcador" % AI_REL)
    print("sha256 antes: %s" % sha256_bytes(raw))

    if args.check:
        print("CHECK: pendente (marcadores ausentes, 3 listas sem "
              "TYPE_FAIRY)")
        return 1
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao (troca exata dos 3 blocos + marcadores) ---
    new_text = text
    for name in LISTS:
        old_block = name + ":\n" + OLD_BODY
        # O marcador vai logo acima do rotulo, dentro do bloco.
        new_block = marker_line(name) + name + ":\n" + NEW_BODY
        if new_text.count(old_block) != 1:
            fail("auto-verificacao: bloco antigo de %s != 1" % name)
        new_text = new_text.replace(old_block, new_block, 1)

    # --- auto-verificacao antes de escrever ---
    for name in LISTS:
        if new_text.count(name + ":\n" + NEW_BODY) != 1:
            fail("auto-verificacao: %s nao ficou com o bloco novo"
                 % name)
        if new_text.count(name + ":\n" + OLD_BODY) != 0:
            fail("auto-verificacao: bloco antigo de %s restou" % name)
    if new_text.count(MARKER) != 3:
        fail("auto-verificacao: marcador != 3 apos a reescrita")
    if new_text.count("\t.byte TYPE_FAIRY") != 3:
        fail("auto-verificacao: .byte TYPE_FAIRY ocorre %d vezes "
             "(esperava 3)" % new_text.count("\t.byte TYPE_FAIRY"))
    for name, body in PHYSICAL_LISTS.items():
        if new_text.count(name + ":\n" + body) != 1:
            fail("auto-verificacao: lista fisica %s mudou" % name)
    # Round-trip: tirar os marcadores e voltar os 3 blocos ao antigo
    # tem que reproduzir o original byte a byte.
    roundtrip = new_text
    for name in LISTS:
        ml = marker_line(name)
        if roundtrip.count(ml) != 1:
            fail("auto-verificacao: marcador de %s != 1 no round-trip"
                 % name)
        roundtrip = roundtrip.replace(ml, "", 1)
        new_block = name + ":\n" + NEW_BODY
        old_block = name + ":\n" + OLD_BODY
        if roundtrip.count(new_block) != 1:
            fail("auto-verificacao: bloco novo de %s != 1 no round-trip"
                 % name)
        roundtrip = roundtrip.replace(new_block, old_block, 1)
    if roundtrip != text:
        fail("auto-verificacao: round-trip nao reproduz o original")

    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois: %s" % sha256_bytes(new_text.encode("utf-8")))
    print("APLICADO: %s (TYPE_FAIRY nas 3 listas especiais)" % AI_REL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
