#!/usr/bin/env python3
r"""Correcao D-19-013 (MEDIO) -- limpeza do toast escreve em VRAM com batalha.

O que estava errado (dossie D-19-013, CQ-03): o case 1 de
Task_AchievementsToast ja deteta corretamente o inicio de uma
batalha (gMain.inBattle) e salta logo para o case 2 -- mas o case 2
limpa SEMPRE: escreve tiles transparentes nos 112 tiles VRAM do
toast (baseBlock 0x36D-0x3DC). No overworld esses tiles sao so do
toast (disjuntos da caixa de dialogo e do menu). Mas quando uma
batalha comecou, a batalha e dona da VRAM: a limpeza corre durante o
intro da batalha e, se os graficos da batalha ja tiverem sido
carregados nesses 112 slots, 112 tiles de grafismo da batalha sao
apagados. A janela de vulnerabilidade e estreita (~1 frame depois de
gMain.inBattle ficar TRUE, em principio antes do carregamento) --
por isso e MEDIO e nao ALTO.

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_conquistas_nucleo_19.py, no case 2 do toast, quando ha
batalha nao toca na VRAM -- a batalha recarrega o tilemap e os tiles,
por isso basta remover a janela:
    if (!gMain.inBattle)
    {
        ClearStdWindowAndFrameToTransparent(windowId, FALSE);
        CopyWindowToVram(windowId, COPYWIN_GFX);
    }
    RemoveWindow(windowId);
gMain.inBattle ja e usado no case 1 do mesmo ficheiro, por isso o
identificador e valido neste contexto. Mantem a limpeza atual para
os casos de dialogo/menu. Corrige tambem o comentario do case 1
("A limpeza no case 2 e incondicional" -> pula a VRAM com batalha).

Uso: apply_fix_toast_vram_batalha_19.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high, idempotente (2a = SKIP), --dry-run de verdade,
round-trip antes de escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

REL = "scripts/apply_conquistas_nucleo_19.py"

OLD_CODE = (
    "        if (windowId != WINDOW_NONE)\n"
    "        {\n"
    "            ClearStdWindowAndFrameToTransparent(windowId, FALSE);\n"
    "            CopyWindowToVram(windowId, COPYWIN_GFX);\n"
    "            RemoveWindow(windowId);\n"
    "        }\n"
)
NEW_CODE = (
    "        if (windowId != WINDOW_NONE)\n"
    "        {\n"
    "            // D-19-013: com batalha a comecar nao tocar na VRAM --\n"
    "            // a batalha e dona dos tiles (0x36D-0x3DC) e recarrega\n"
    "            // o tilemap; basta remover a janela.\n"
    "            if (!gMain.inBattle)\n"
    "            {\n"
    "                ClearStdWindowAndFrameToTransparent(windowId, FALSE);\n"
    "                CopyWindowToVram(windowId, COPYWIN_GFX);\n"
    "            }\n"
    "            RemoveWindow(windowId);\n"
    "        }\n"
)
OLD_COMMENT = "        // do aviso, some. A limpeza no case 2 e incondicional: o\n"
NEW_COMMENT = "        // do aviso, some. A limpeza no case 2 pula a VRAM se ha batalha: o\n"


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
    ap.add_argument("--repo", required=True,
                    help="raiz do repositorio do projeto (contem scripts/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    text = read_text(repo + "/" + REL)
    aplicado = (text.count(NEW_CODE) == 1 and text.count(OLD_CODE) == 0
                and text.count(NEW_COMMENT) == 1)
    pendente = (text.count(OLD_CODE) == 1 and text.count(NEW_CODE) == 0
                and text.count(OLD_COMMENT) == 1)

    if args.check:
        if aplicado:
            print("SKIP: D-19-013 ja aplicado (case 2 pula a VRAM com batalha)")
            return 0
        if pendente:
            print("CHECK: pendente (case 2 limpa a VRAM sempre)")
            return 1
        fail("estado parcial em %s" % REL)
        return 1

    if aplicado:
        print("SKIP: D-19-013 ja aplicado (case 2 pula a VRAM com batalha)")
        return 0
    if not pendente:
        fail("estado parcial: o case 2 do toast nao esta no estado "
             "esperado -- nada escrito")

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("mudanca: case 2 do toast so limpa a VRAM sem batalha "
          "(gMain.inBattle)")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD_CODE, NEW_CODE, 1)
    new_text = new_text.replace(OLD_COMMENT, NEW_COMMENT, 1)
    if new_text.count(NEW_CODE) != 1 or new_text.count(OLD_CODE) != 0:
        fail("auto-verificacao: case 2 fora do esperado apos a edicao")
    if new_text.count(NEW_COMMENT) != 1 or new_text.count(OLD_COMMENT) != 0:
        fail("auto-verificacao: comentario fora do esperado apos a edicao")
    rt = new_text.replace(NEW_CODE, OLD_CODE, 1).replace(NEW_COMMENT, OLD_COMMENT, 1)
    if rt != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-013 -- case 2 do toast pula a VRAM com batalha")
    return 0


if __name__ == "__main__":
    sys.exit(main())
