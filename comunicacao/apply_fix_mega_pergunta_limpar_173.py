#!/usr/bin/env python3
r"""Correcao D-173-021 (BAIXO) -- pergunta da Mega limpa a janela antes de desenhar (F4-08).

O que estava errado (dossie F4-08): MegaQuestionShow() chama
LoadMessageBoxAndBorderGfx() + DrawStdWindowFrame() +
BattlePutTextOnWindow() sem o FillWindowPixelBuffer(
B_WIN_MOVE_DESCRIPTION, PIXEL_FILL(0)) que o fechamento do submenu faz
(battle_controller_player.c do pin, linhas 632-634) e que o proprio
MegaQuestionHide faz. Robustez, nao bug atual: a pergunta so abre com
!sDescriptionSubmenu, e todo caminho que fecha o submenu limpa a
janela -- entao hoje a janela esta sempre limpa quando a pergunta abre
(verificado: A/B/START com submenu aberto fecham e limpam; o confirm
exige submenu fechado). Mas se algum caminho futuro deixar texto velho
na janela (ex.: descricao longa de outro fluxo), a pergunta
renderizaria por cima do resto. O MoveSelectionDisplayMoveDescription
vanilla tem a mesma omissao, entao e o padrao do arquivo -- ainda
assim, um FillWindowPixelBuffer custa 1 linha.

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_mega_pergunta_173.py, em MegaQuestionShow, inserir
FillWindowPixelBuffer(B_WIN_MOVE_DESCRIPTION, PIXEL_FILL(0)); no
inicio, antes de DrawStdWindowFrame -- igual ao MegaQuestionHide.

Uso: apply_fix_mega_pergunta_limpar_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D173021_173"

PERGUNTA_REL = "scripts/apply_mega_pergunta_173.py"

# Inicio de MegaQuestionShow (dentro de NEW_FUNCTIONS). A ancora e o
# par LoadMessageBoxAndBorderGfx + DrawStdWindowFrame, 1x no arquivo.
OLD_SHOW = (
    "    LoadMessageBoxAndBorderGfx();\n"
    "    DrawStdWindowFrame(B_WIN_MOVE_DESCRIPTION, FALSE);\n"
)

NEW_SHOW = (
    "    // %s: limpar o buffer da janela antes de desenhar -- sem isto\n"
    "    // a pergunta renderizaria por cima de texto velho se algum\n"
    "    // caminho futuro deixar resto na janela (hoje o submenu sempre\n"
    "    // limpa ao fechar; o MegaQuestionHide ja limpa).\n"
    "    FillWindowPixelBuffer(B_WIN_MOVE_DESCRIPTION, PIXEL_FILL(0));\n"
    "    LoadMessageBoxAndBorderGfx();\n"
    "    DrawStdWindowFrame(B_WIN_MOVE_DESCRIPTION, FALSE);\n"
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
    text = read_text(repo + "/" + PERGUNTA_REL)
    # NEW_SHOW contem OLD_SHOW (as 2 ultimas linhas): no estado aplicado
    # o antigo ocorre 1x (dentro do novo); o que distingue e o novo.
    aplicado = (
        text.count(MARKER) == 1
        and text.count(NEW_SHOW) == 1
        and text.count(OLD_SHOW) == 1
    )
    pendente = (
        text.count(MARKER) == 0
        and text.count(OLD_SHOW) == 1
        and text.count(NEW_SHOW) == 0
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
            print("SKIP: D-173-021 ja aplicado (MegaQuestionShow limpa a janela)")
            return 0
        if pendente:
            print("CHECK: pendente (MegaQuestionShow desenha sem limpar)")
            return 1
        fail("estado parcial em %s" % PERGUNTA_REL)
        return 1

    if aplicado:
        print("SKIP: D-173-021 ja aplicado (MegaQuestionShow limpa a janela)")
        return 0
    if not pendente:
        fail("estado parcial: esperava o inicio de MegaQuestionShow 1x em "
             "%s -- nada escrito" % PERGUNTA_REL)

    print("mudanca: MegaQuestionShow comeca com FillWindowPixelBuffer "
          "(PIXEL_FILL(0))")
    print("sha256 antes (%s): %s" % (PERGUNTA_REL, sha256(repo + "/" + PERGUNTA_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD_SHOW, NEW_SHOW, 1)

    # Auto-verificacao antes de escrever. OLD_SHOW ocorre 1x dentro de
    # NEW_SHOW: conferir as contagens, nao a ausencia.
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if new_text.count(NEW_SHOW) != 1:
        fail("auto-verificacao: texto novo != 1 apos a edicao")
    if new_text.count(OLD_SHOW) != 1:
        fail("auto-verificacao: texto antigo != 1 apos a edicao")
    # Round-trip: reverter reproduz o original.
    if new_text.replace(NEW_SHOW, OLD_SHOW, 1) != text:
        fail("auto-verificacao: round-trip divergiu em %s" % PERGUNTA_REL)

    with open(repo + "/" + PERGUNTA_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (PERGUNTA_REL, sha256(repo + "/" + PERGUNTA_REL)))
    print("APLICADO: D-173-021 -- MegaQuestionShow limpa a janela antes de desenhar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
