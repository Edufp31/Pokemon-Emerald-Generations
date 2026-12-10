#!/usr/bin/env python3
r"""Fatia F2 da 1.9: retipar as especies Fada em src/data/pokemon/species_info.h.

O que faz
---------
Troca o campo ``.types`` de 21 especies (18 oficiais Gen VI + 3 Megas)
para o tipo Fada, conforme o estudo ``fada-19/ESTUDO-FADA-19.md`` §2.1
e §2.2 e as decisoes ``fada-19/DECISOES-FADA-19.md`` (D4: Meganium fica
Grama pura — NAO entra; D5: Snubbull/Granbull Fada pura, oficial):

- Fada pura (``{ TYPE_FAIRY, TYPE_FAIRY }``): Clefairy, Clefable,
  Cleffa, Togepi, Snubbull, Granbull.
- Fada como 2o tipo: Jigglypuff, Wigglytuff, Igglybuff, Azurill
  (Normal/Fairy); Mr. Mime, Ralts, Kirlia, Gardevoir (Psychic/Fairy);
  Marill, Azumarill (Water/Fairy); Togetic (Fairy/Flying);
  Mawile (Steel/Fairy).
- Megas: Mega Gardevoir (Psychic/Fairy), Mega Altaria (Dragon/Fairy),
  Mega Mawile (Steel/Fairy).

Nada mais muda: nenhum outro campo da especie (stats, habilidades,
evolucoes, learnsets), nenhuma outra especie, nenhum outro arquivo.
Meganium continua ``{ TYPE_GRASS, TYPE_GRASS }`` (D4).

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- O arquivo existe, e UTF-8, LF (sem CRLF).
- Cada bloco ``[SPECIES_X] =`` ocorre exatamente 1 vez, e a linha
  ``.types`` dentro do bloco e exatamente a esperada (tipo antigo
  Gen III medido na arvore da composicao 1.7.2).
- ``TYPE_FAIRY`` nao ocorre em lugar nenhum do arquivo (estado
  pendente) — ou: o fix ja esta aplicado (marcador proprio presente
  + 21 linhas novas; segunda execucao imprime SKIP e sai 0).
- A constante ``TYPE_FAIRY`` e da fatia F1 (``TYPE_FAIRY = 9``,
  substituindo o Mystery, ``NUMBER_OF_MON_TYPES`` continua 18):
  este script so escreve a referencia; se a F1 ainda nao estiver
  aplicada, o script avisa (sem abortar) e a compilacao so passa
  depois da F1. O gate de compilacao desta fatia usou um shim de
  teste documentado em ``VERIFICACAO-F2-F3.md`` — o shim NAO faz
  parte deste script.

Uso: apply_fada_f2_especies_19.py [--check | --dry-run] --repo <repo>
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

MARKER = "EDU_FADA_F2_19"
SPECIES_REL = "src/data/pokemon/species_info.h"
CONSTANTS_REL = "include/constants/pokemon.h"

# (especie, (tipo1 antigo, tipo2 antigo), (tipo1 novo, tipo2 novo))
# Tipos exatos do estudo §2.1 (18 oficiais) e §2.2 (3 Megas).
SPECIES = [
    ("CLEFAIRY",       ("NORMAL", "NORMAL"),   ("FAIRY", "FAIRY")),
    ("CLEFABLE",       ("NORMAL", "NORMAL"),   ("FAIRY", "FAIRY")),
    ("JIGGLYPUFF",     ("NORMAL", "NORMAL"),   ("NORMAL", "FAIRY")),
    ("WIGGLYTUFF",     ("NORMAL", "NORMAL"),   ("NORMAL", "FAIRY")),
    ("MR_MIME",        ("PSYCHIC", "PSYCHIC"), ("PSYCHIC", "FAIRY")),
    ("CLEFFA",         ("NORMAL", "NORMAL"),   ("FAIRY", "FAIRY")),
    ("IGGLYBUFF",      ("NORMAL", "NORMAL"),   ("NORMAL", "FAIRY")),
    ("TOGEPI",         ("NORMAL", "NORMAL"),   ("FAIRY", "FAIRY")),
    ("TOGETIC",        ("NORMAL", "FLYING"),   ("FAIRY", "FLYING")),
    ("MARILL",         ("WATER", "WATER"),     ("WATER", "FAIRY")),
    ("AZUMARILL",      ("WATER", "WATER"),     ("WATER", "FAIRY")),
    ("SNUBBULL",       ("NORMAL", "NORMAL"),   ("FAIRY", "FAIRY")),
    ("GRANBULL",       ("NORMAL", "NORMAL"),   ("FAIRY", "FAIRY")),
    ("RALTS",          ("PSYCHIC", "PSYCHIC"), ("PSYCHIC", "FAIRY")),
    ("KIRLIA",         ("PSYCHIC", "PSYCHIC"), ("PSYCHIC", "FAIRY")),
    ("GARDEVOIR",      ("PSYCHIC", "PSYCHIC"), ("PSYCHIC", "FAIRY")),
    ("AZURILL",        ("NORMAL", "NORMAL"),   ("NORMAL", "FAIRY")),
    ("MAWILE",         ("STEEL", "STEEL"),     ("STEEL", "FAIRY")),
    ("GARDEVOIR_MEGA", ("PSYCHIC", "PSYCHIC"), ("PSYCHIC", "FAIRY")),
    ("MAWILE_MEGA",    ("STEEL", "STEEL"),     ("STEEL", "FAIRY")),
    ("ALTARIA_MEGA",   ("DRAGON", "FLYING"),   ("DRAGON", "FAIRY")),
]

# Especies que NAO mudam (decisao D4) — verificadas intactas.
UNCHANGED = [
    ("MEGANIUM", ("GRASS", "GRASS")),
]


def types_line(t1, t2):
    return "        .types = { TYPE_%s, TYPE_%s }," % (t1, t2)


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def find_block(text, species):
    """Devolve (inicio, fim) do bloco [SPECIES_X] = { ... }, ou falha.

    Ressalva medida: as especies normais tem o cabecalho indentado
    (``    [SPECIES_X] =``) e as Megas nao (``[SPECIES_X] =``, coluna
    0); o corpo e o fechamento (``    },``) sao iguais nos dois casos.
    Por isso o cabecalho e procurado sem espacos a esquerda.
    """
    header = "[SPECIES_%s] =" % species
    if text.count(header) != 1:
        fail("bloco [SPECIES_%s]: %d ocorrencias (esperava 1) — estado "
             "diferente da arvore medida?" % (species, text.count(header)))
    start = text.index(header)
    end = text.find("\n    },", start)
    if end == -1:
        fail("bloco [SPECIES_%s] sem fechamento '    },'" % species)
    return start, end


def block_types_line(text, species):
    start, end = find_block(text, species)
    block = text[start:end]
    lines = [ln for ln in block.splitlines()
             if ln.strip().startswith(".types = {")]
    if len(lines) != 1:
        fail("bloco [SPECIES_%s]: %d linhas .types (esperava 1)"
             % (species, len(lines)))
    return lines[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    path = repo + "/" + SPECIES_REL
    try:
        raw = read_bytes(path)
    except OSError:
        fail("arquivo nao existe: %s" % path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % SPECIES_REL)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % SPECIES_REL)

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

    # --- estado atual por especie ---
    old_found = {}
    new_found = {}
    for species, old_types, new_types in SPECIES:
        line = block_types_line(text, species)
        old_found[species] = (line == types_line(*old_types))
        new_found[species] = (line == types_line(*new_types))
        if not old_found[species] and not new_found[species]:
            fail("bloco [SPECIES_%s]: linha .types inesperada %r "
                 "(esperava %r ou %r)"
                 % (species, line, types_line(*old_types),
                    types_line(*new_types)))

    # Especies que nao mudam (D4) continuam intactas.
    for species, types in UNCHANGED:
        line = block_types_line(text, species)
        if line != types_line(*types):
            fail("bloco [SPECIES_%s] mudou (%r) — esperava intacto %r "
                 "(D4: Meganium nao vira Fada)"
                 % (species, line, types_line(*types)))

    if marker_count == 1:
        bad_old = [s for s in old_found if old_found[s]]
        bad_new = [s for s in new_found if not new_found[s]]
        if bad_old:
            fail("estado parcial: marcador presente mas %d especie(s) "
                 "ainda com o tipo antigo (%s)"
                 % (len(bad_old), ", ".join(bad_old)))
        if bad_new:
            fail("estado parcial: marcador presente mas %d especie(s) "
                 "sem o tipo novo (%s)"
                 % (len(bad_new), ", ".join(bad_new)))
        if text.count("TYPE_FAIRY") != 27:
            fail("estado parcial: marcador presente mas TYPE_FAIRY "
                 "ocorre %d vezes (esperava 27)"
                 % text.count("TYPE_FAIRY"))
        print("SKIP: F2 ja aplicada (marcador presente, 21 especies "
              "com tipo Fada)")
        return 0

    # Marcador ausente: o estado tem que ser exatamente o antigo.
    if any(new_found.values()):
        fail("estado parcial: marcador ausente mas %d especie(s) ja "
             "estao com o tipo novo (%s)"
             % (sum(1 for v in new_found.values() if v),
                ", ".join(s for s, v in new_found.items() if v)))
    if text.count("TYPE_FAIRY") != 0:
        fail("TYPE_FAIRY ocorre %d vezes no arquivo sem o marcador — "
             "estado diferente da arvore medida?"
             % text.count("TYPE_FAIRY"))

    print("especies a retipar: 21 (18 oficiais + 3 Megas)")
    print("  Fada pura (6): Clefairy, Clefable, Cleffa, Togepi, "
          "Snubbull, Granbull")
    print("  2o tipo Fada (12): Jigglypuff, Wigglytuff, Mr. Mime, "
          "Igglybuff, Togetic, Marill, Azumarill, Ralts, Kirlia, "
          "Gardevoir, Azurill, Mawile")
    print("  Megas (3): Gardevoir, Altaria, Mawile")
    print("  Meganium: intacto (Grama pura, D4)")
    print("ocorrencias de TYPE_FAIRY depois: 27 "
          "(6x2 puras + 15x1 segundo tipo)")
    print("mudanca: 21 linhas .types em %s + 1 linha de marcador "
          "antes do bloco [SPECIES_CLEFAIRY]" % SPECIES_REL)
    print("sha256 antes: %s" % sha256_bytes(raw))

    if args.check:
        print("CHECK: pendente (marcador ausente, 21 especies com o "
              "tipo antigo)")
        return 1
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao (troca exata das 21 linhas + marcador) ---
    new_text = text
    for species, old_types, new_types in SPECIES:
        old_line = types_line(*old_types)
        new_line = types_line(*new_types)
        start, end = find_block(new_text, species)
        block = new_text[start:end]
        if block.count(old_line) != 1:
            fail("auto-verificacao: linha antiga de %s != 1 no bloco"
                 % species)
        new_text = (new_text[:start]
                    + block.replace(old_line, new_line, 1)
                    + new_text[end:])
    marker_line = ("    /* %s: F2 da 1.9 - 21 especies retipadas para "
                   "Fada (18 oficiais Gen VI + 3 Megas; Meganium fora, "
                   "D4; Snubbull/Granbull Fada pura, D5). */\n" % MARKER)
    anchor = "    [SPECIES_CLEFAIRY] =\n"
    if new_text.count(anchor) != 1:
        fail("auto-verificacao: cabecalho [SPECIES_CLEFAIRY] != 1")
    new_text = new_text.replace(anchor, marker_line + anchor, 1)

    # --- auto-verificacao antes de escrever ---
    for species, old_types, new_types in SPECIES:
        line = block_types_line(new_text, species)
        if line != types_line(*new_types):
            fail("auto-verificacao: %s nao ficou com o tipo novo (%r)"
                 % (species, line))
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a reescrita")
    if new_text.count("TYPE_FAIRY") != 27:
        fail("auto-verificacao: TYPE_FAIRY ocorre %d vezes (esperava 27)"
             % new_text.count("TYPE_FAIRY"))
    line = block_types_line(new_text, "MEGANIUM")
    if line != types_line("GRASS", "GRASS"):
        fail("auto-verificacao: Meganium mudou (%r)" % line)
    # Round-trip: tirar o marcador e voltar as 21 linhas ao tipo
    # antigo tem que reproduzir o original byte a byte.
    roundtrip = new_text.replace(marker_line, "", 1)
    for species, old_types, new_types in SPECIES:
        old_line = types_line(*old_types)
        new_line = types_line(*new_types)
        start, end = find_block(roundtrip, species)
        block = roundtrip[start:end]
        if block.count(new_line) != 1:
            fail("auto-verificacao: linha nova de %s != 1 no round-trip"
                 % species)
        roundtrip = (roundtrip[:start]
                     + block.replace(new_line, old_line, 1)
                     + roundtrip[end:])
    if roundtrip != text:
        fail("auto-verificacao: round-trip nao reproduz o original")

    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois: %s" % sha256_bytes(new_text.encode("utf-8")))
    print("APLICADO: %s (21 especies retipadas para Fada)" % SPECIES_REL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
