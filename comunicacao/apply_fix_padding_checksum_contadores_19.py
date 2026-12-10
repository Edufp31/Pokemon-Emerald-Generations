#!/usr/bin/env python3
r"""Correcao D-19-006 (ALTO, CONDICIONAL) -- padding do checksum.

O que estava errado (dossie D-19-006, SM-02): CalculateChecksum soma
palavras u32 em size/4 iteracoes (divisao inteira, resto ignorado).
Com sizeof 0xF32 = 3890 B, 972 palavras cobrem os bytes 0..0xF2F e
achvShiniesCaught (0xF30-0xF31) fica FORA: corrupcao de so esses 2
bytes no flash nao e detectada na carga e o contador vale lixo
(0..65535), podendo conceder "Cacador de Brilhos" sem merito.

O que faz (script de cadeia novo, CONDICIONAL, corre DEPOIS da C2):
acrescenta 2 B de padding (u16 achvReserved) apos achvShiniesCaught
para o sizeof fechar em multiplo de 4. A variante depende da
hipotese de sizeof que estiver na arvore (D-19-005):
  - base 0xF2C (comentario da C2): campos em 0xF2C/0xF2E/0xF30,
    padding em /*0xF32*/, sizeof passa a 0xF34 (folga no sector: 76 B);
  - base 0xF1C (D-19-005 confirmar 0xF1C): campos em 0xF1C/0xF1E/0xF20,
    padding em /*0xF22*/, sizeof passa a 0xF24 (folga: 92 B).
O script decide pela ancora presente na arvore; fail-high se nenhuma
das duas casar. Reordenar os campos nao basta: com 3 u16 (6 B) o
ultimo campo sempre cai fora do checksum; o padding de 2 B e necessario.

Uso: apply_fix_padding_checksum_contadores_19.py [--repo DIR]
       [--check] [--dry-run]
Posicao na cadeia: 1.9, logo depois da C2 (contadores).
Disciplina: fail-high, idempotente (2a = SKIP), --dry-run de verdade,
round-trip antes de escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D19006_19"

# Variante A: base 0xF2C (a que a C2 ancora).
OLD_A = (
    "    /*0xF2C*/ u16 achvTrainerBattlesWon;    // batalhas contra treinadores vencidas (C2)\n"
    "    /*0xF2E*/ u16 achvMegaEvolutionsUsed;   // Mega Evolucoes do jogador (C2)\n"
    "    /*0xF30*/ u16 achvShiniesCaught;        // shinies capturados (C2)\n"
    "}; // sizeof=0xF32\n"
)
NEW_A = (
    "    /*0xF2C*/ u16 achvTrainerBattlesWon;    // batalhas contra treinadores vencidas (C2)\n"
    "    /*0xF2E*/ u16 achvMegaEvolutionsUsed;   // Mega Evolucoes do jogador (C2)\n"
    "    /*0xF30*/ u16 achvShiniesCaught;        // shinies capturados (C2)\n"
    "    /*0xF32*/ u16 achvReserved; // padding: fecha o sizeof em multiplo de 4 para o checksum cobrir achvShiniesCaught /* %s: D-19-006. */\n"
    "}; // sizeof=0xF34\n" % MARKER
)
# Variante B: base 0xF1C (se D-19-005 confirmar 0xF1C).
OLD_B = (
    "    /*0xF1C*/ u16 achvTrainerBattlesWon;    // batalhas contra treinadores vencidas (C2)\n"
    "    /*0xF1E*/ u16 achvMegaEvolutionsUsed;   // Mega Evolucoes do jogador (C2)\n"
    "    /*0xF20*/ u16 achvShiniesCaught;        // shinies capturados (C2)\n"
    "}; // sizeof=0xF22\n"
)
NEW_B = (
    "    /*0xF1C*/ u16 achvTrainerBattlesWon;    // batalhas contra treinadores vencidas (C2)\n"
    "    /*0xF1E*/ u16 achvMegaEvolutionsUsed;   // Mega Evolucoes do jogador (C2)\n"
    "    /*0xF20*/ u16 achvShiniesCaught;        // shinies capturados (C2)\n"
    "    /*0xF22*/ u16 achvReserved; // padding: fecha o sizeof em multiplo de 4 para o checksum cobrir achvShiniesCaught /* %s: D-19-006. */\n"
    "}; // sizeof=0xF24\n" % MARKER
)

REL = "include/global.h"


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
    variant = None
    for name, old, new in (("A (base 0xF2C)", OLD_A, NEW_A),
                           ("B (base 0xF1C)", OLD_B, NEW_B)):
        if text.count(new) == 1 and text.count(old) == 0:
            variant = (name, old, new, True)
        elif text.count(old) == 1 and text.count(new) == 0:
            if variant is not None:
                fail("estado parcial: as duas variantes estao presentes")
            variant = (name, old, new, False)
    if variant is None:
        fail("nenhuma das duas hipoteses de sizeof casou em %s "
             "(nem 0xF32 nem 0xF22) -- medir primeiro com "
             "check_sizeof_saveblock2_19.py (D-19-005); nada escrito" % REL)
    name, old, new, aplicado = variant

    if args.check:
        if aplicado:
            print("SKIP: D-19-006 ja aplicado (variante %s)" % name)
            return 0
        print("CHECK: pendente (variante %s, sem padding)" % name)
        return 1

    if aplicado:
        print("SKIP: D-19-006 ja aplicado (variante %s)" % name)
        return 0

    print("variante: %s" % name)
    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("mudanca: u16 achvReserved apos achvShiniesCaught (sizeof em "
          "multiplo de 4)")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(old, new, 1)
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if new_text.count(old) != 0:
        fail("auto-verificacao: texto antigo restou")
    if new_text.replace(new, old, 1) != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-006 -- padding u16 apos achvShiniesCaught "
          "(variante %s)" % name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
