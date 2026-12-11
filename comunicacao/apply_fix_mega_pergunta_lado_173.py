#!/usr/bin/env python3
r"""Correcao D-173-004 (ALTO) -- pergunta da Mega usa o teste por lado (F4-03).

O que estava errado (dossie F4-03): EduMegaEvolutionAvailable testava
!(gBattleStruct->megaUsed[GetBattlerSide(battler)] & gBitTable[battler])
-- o mesmo teste por battler da Fatia 2 que o fix A-01 condena. Depois
do A-01, em duplas: o 1o battler mega-evolui e megaUsed[side] vira 1
(TRUE). Na vez do 2o battler (bit 4), 1 & 4 == 0 -- a pergunta
aparece, o jogador responde Sim, megaRequested e armado, mas em
HandleAction_UseMove o bloco da Fatia 2 limpa megaRequested antes do
teste e, com o lado ja usado, o if e falso: nenhuma transformacao,
nenhuma animacao, nenhuma mensagem; o golpe sai na forma base e o
pedido some. O jogador respondeu Sim a uma pergunta que prometia a
Mega e nao recebeu nada.

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_mega_pergunta_173.py, troca o teste em
EduMegaEvolutionAvailable pelo mesmo teste por lado do fix A-01 e
ajusta o comentario da funcao:
  return megaTarget != SPECIES_NONE
      && !gBattleStruct->megaUsed[GetBattlerSide(battler)];
A docstring do script passa a dizer "teste por lado (fix A-01)" em
vez de "o mesmo teste que o START usa" sem qualificacao.

Ressalva: o workflow roda apply_fix_mega_used_per_side_17_v2.py, e a
v2 nao estava na base da auditoria -- so a v1 foi lida, e ela nao
cobre EduMegaEvolutionAvailable (a funcao nao existia quando o fix
foi escrito). Se a v2 ja fizer esta troca, este conserto nao se
aplica (ancora nao casa -- fail-high, nada escrito) e o dossiê cai;
confirmar com o Muzi antes de aplicar.

Uso: apply_fix_mega_pergunta_lado_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D173004_173"

PERGUNTA_REL = "scripts/apply_mega_pergunta_173.py"

# Linha do return em EduMegaEvolutionAvailable (dentro de NEW_FUNCTIONS).
OLD_RETURN = (
    "    return megaTarget != SPECIES_NONE && !(gBattleStruct->megaUsed[GetBattlerSide(battler)] & gBitTable[battler]);"
)

NEW_RETURN = (
    "    // %s: teste por LADO (fix A-01), nao por battler: depois que um\n"
    "    // mon do lado mega-evolui, megaUsed[side] e TRUE e a pergunta nao\n"
    "    // abre mais para o segundo battler em duplas (antes, 1 & 4 == 0\n"
    "    // deixava a pergunta abrir e o Sim era descartado em silencio).\n"
    "    return megaTarget != SPECIES_NONE && !gBattleStruct->megaUsed[GetBattlerSide(battler)];"
) % MARKER

# Comentario da funcao na docstring do script (linhas 21-26).
OLD_DOC = (
    "   - EduMegaEvolutionAvailable(battler): the same availability\n"
    "     check the START toggle uses (valid Mega target for the held\n"
    "     item -- or Dragon Ascent for Rayquaza -- and Mega not yet\n"
    "     used by this side in this battle).\n"
)

NEW_DOC = (
    "   - EduMegaEvolutionAvailable(battler): the same per-side\n"
    "     availability check the START toggle uses after the A-01\n"
    "     fix (valid Mega target for the held item -- or Dragon\n"
    "     Ascent for Rayquaza -- and Mega not yet used by this side\n"
    "     in this battle). D-173-004: the test is on megaUsed[side], not\n"
    "     per battler, so in doubles the question does not open for\n"
    "     the second battler after the first Mega Evolved.\n"
)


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


def state(repo):
    text = read_text(repo + "/" + PERGUNTA_REL)
    aplicado = (
        text.count(MARKER) == 1
        and text.count(NEW_RETURN) == 1
        and text.count(NEW_DOC) == 1
        and text.count(OLD_RETURN) == 0
        and text.count(OLD_DOC) == 0
    )
    pendente = (
        text.count(MARKER) == 0
        and text.count(OLD_RETURN) == 1
        and text.count(OLD_DOC) == 1
        and text.count(NEW_RETURN) == 0
        and text.count(NEW_DOC) == 0
    )
    return aplicado, pendente, text


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz do repositorio do projeto (contem scripts/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    aplicado, pendente, text = state(repo)

    if args.check:
        if aplicado:
            print("SKIP: D-173-004 ja aplicado (teste por lado em EduMegaEvolutionAvailable)")
            return 0
        if pendente:
            print("CHECK: pendente (teste por battler em EduMegaEvolutionAvailable)")
            return 1
        fail("estado parcial em %s" % PERGUNTA_REL)
        return 1

    if aplicado:
        print("SKIP: D-173-004 ja aplicado (teste por lado em EduMegaEvolutionAvailable)")
        return 0
    if not pendente:
        fail("estado parcial: esperava o return por battler 1x e o "
             "comentario 1x em %s -- nada escrito (se a v2 do A-01 ja "
             "fez esta troca, o dossiê cai -- ver docstring)" % PERGUNTA_REL)

    print("mudanca: EduMegaEvolutionAvailable passa ao teste por lado "
          "(megaUsed[side])")
    print("sha256 antes (%s): %s" % (PERGUNTA_REL, sha256(repo + "/" + PERGUNTA_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD_RETURN, NEW_RETURN, 1)
    new_text = new_text.replace(OLD_DOC, NEW_DOC, 1)

    # Auto-verificacao antes de escrever.
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if new_text.count(NEW_RETURN) != 1 or new_text.count(NEW_DOC) != 1:
        fail("auto-verificacao: texto novo != 1 apos a edicao")
    for bad in (OLD_RETURN, OLD_DOC):
        if bad in new_text:
            fail("auto-verificacao: texto antigo restou: %r" % bad[:40])
    # Round-trip: reverter reproduz o original.
    rt = new_text.replace(NEW_RETURN, OLD_RETURN, 1)
    rt = rt.replace(NEW_DOC, OLD_DOC, 1)
    if rt != text:
        fail("auto-verificacao: round-trip divergiu em %s" % PERGUNTA_REL)

    with open(repo + "/" + PERGUNTA_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (PERGUNTA_REL, sha256(repo + "/" + PERGUNTA_REL)))
    print("APLICADO: D-173-004 -- pergunta da Mega com teste por lado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
