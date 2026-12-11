#!/usr/bin/env python3
r"""Correcao D-173-019 (BAIXO) -- SKIP da estrela verifica o ramo novo (F4-06).

O que estava errado (dossie F4-06): em apply_edu_shiny_star_inside_173.py,
o caminho SKIP (linhas 425-428) so verifica o marcador
EDU_SHINY_STAR_INSIDE_173: basta ele estar presente para pular. O
MARKER aparece 2x no arquivo aplicado (comentario dos dados +
comentario do ramo novo), e uma aplicacao parcial manual (dados
inseridos sem o ramo, ou vice-versa) seria dada como "ja aplicada". As
pos-condicoes do proprio script verificam o ramo do oponente
byte-identico, o marcador v165 2x, o ramo antigo 0x e o ramo novo 1x --
mas o caminho SKIP nao verifica nada disso. Na pratica o script escreve
os 2 patches numa so escrita, entao uma corrida normal nao produz esse
estado -- o risco e so edicao manual ou uma versao futura.

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_edu_shiny_star_inside_173.py, no SKIP, antes de retornar
0, verificar tambem que o ramo novo do jogador esta aplicado exatamente
1x (new_content.count(NEW_PLAYER_BRANCH) == 1 -- no main() a variavel
se chama content, nao new_content); se o marcador estiver presente sem
o ramo, abortar como estado parcial (mesma mensagem dos outros dois
scripts) em vez de pular.

Uso: apply_fix_estrela_skip_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D173019_173"

ESTRELA_REL = "scripts/apply_edu_shiny_star_inside_173.py"

OLD_SKIP = (
    "    if MARKER in content:\n"
    '        print("SKIPPED: marker already present, shiny star already inside "\n'
    '              "the plate; no changes made.")\n'
    "        return 0\n"
)

NEW_SKIP = (
    "    if MARKER in content:\n"
    "        # %s: o marcador sozinho nao prova a aplicacao -- verificar\n"
    "        # tambem o ramo novo (tile 17); marcador sem ramo e estado\n"
    "        # parcial, nao SKIP (o marcador aparece 2x no arquivo aplicado:\n"
    "        # comentario dos dados + comentario do ramo novo).\n"
    "        if content.count(NEW_PLAYER_BRANCH) != 1:\n"
    '            fail("Partial/corrupt state: marker "\n'
    '                 f"{MARKER} present but the new player branch (tile 17) "\n'
    '                 "is not applied exactly once -- restore the tree and "\n'
    '                 "re-apply from a clean state")\n'
    '        print("SKIPPED: marker already present, shiny star already inside "\n'
    '              "the plate; no changes made.")\n'
    "        return 0\n"
) % MARKER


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
    text = read_text(repo + "/" + ESTRELA_REL)
    aplicado = (
        text.count(MARKER) == 1
        and text.count(NEW_SKIP) == 1
        and text.count(OLD_SKIP) == 0
    )
    pendente = (
        text.count(MARKER) == 0
        and text.count(OLD_SKIP) == 1
        and text.count(NEW_SKIP) == 0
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
            print("SKIP: D-173-019 ja aplicado (SKIP da estrela verifica o ramo)")
            return 0
        if pendente:
            print("CHECK: pendente (SKIP da estrela so verifica o marcador)")
            return 1
        fail("estado parcial em %s" % ESTRELA_REL)
        return 1

    if aplicado:
        print("SKIP: D-173-019 ja aplicado (SKIP da estrela verifica o ramo)")
        return 0
    if not pendente:
        fail("estado parcial: esperava o bloco SKIP 1x em %s -- nada "
             "escrito" % ESTRELA_REL)

    print("mudanca: SKIP da estrela exige NEW_PLAYER_BRANCH 1x antes de pular")
    print("sha256 antes (%s): %s" % (ESTRELA_REL, sha256(repo + "/" + ESTRELA_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD_SKIP, NEW_SKIP, 1)

    # Auto-verificacao antes de escrever.
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if new_text.count(NEW_SKIP) != 1:
        fail("auto-verificacao: texto novo != 1 apos a edicao")
    if OLD_SKIP in new_text:
        fail("auto-verificacao: texto antigo restou")
    # Round-trip: reverter reproduz o original.
    if new_text.replace(NEW_SKIP, OLD_SKIP, 1) != text:
        fail("auto-verificacao: round-trip divergiu em %s" % ESTRELA_REL)

    with open(repo + "/" + ESTRELA_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (ESTRELA_REL, sha256(repo + "/" + ESTRELA_REL)))
    print("APLICADO: D-173-019 -- SKIP da estrela verifica o ramo novo")
    return 0


if __name__ == "__main__":
    sys.exit(main())
