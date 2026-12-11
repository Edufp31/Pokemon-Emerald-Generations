#!/usr/bin/env python3
r"""Correcao D-173-011 (MEDIO) -- redesenhar os indicadores de aba apos a troca (F3-01).

O que estava errado (dossie F3-01): a lista sobe uma linha de tile
(topo 3 -> 2) e o fill da troca de aba passa a cobrir a linha 2 -- que
NAO e painel, e a barra de indicadores das 5 abas. Os 5 marcadores sao
desenhados por codigo em DrawPocketIndicatorSquare na linha de tile 2
(tabX = (x * 2) + 2 para o bolso x 0..4 -> tiles (2,2), (4,2), (6,2),
(8,2) e (10,2) Berries). Ordem em SwitchBagPocket: primeiro
DrawPocketIndicatorSquare(bolso_antigo, FALSE) e
DrawPocketIndicatorSquare(bolso_novo, TRUE), DEPOIS o fill. O fill
apaga o marcador que acabou de ser desenhado; o wipe escreve o tile
17 por cima. Nada redesenha os indicadores depois: Task_SwitchBagPocket
case 1 (ChangeBagPocketId, LoadBagItemListBuffers, ListMenuInit,
PutWindowTilemap, setas) nao chama DrawPocketIndicatorSquare. Resultado:
apos a primeira troca de aba, o marcador da aba Berries some e fica
sumido ate fechar e reabrir a Mochila. A premissa da docstring do fix
da Mochila ("The panel artwork already spans tile rows 2..14") esta
errada: o gerador de assets poe tile 3 na linha 2 e tile 17 (painel)
so nas linhas 3..14.

O que faz (script de cadeia NOVO, corre DEPOIS de apply_fix_bag_173.py):
em src/item_menu.c, em Task_SwitchBagPocket:
1. declarar u8 i; no topo da funcao, depois de
   s16 *data = gTasks[taskId].data;
2. em case 1:, imediatamente depois de
   ChangeBagPocketId(&gBagPosition.pocket, tPocketSwitchDir);
   inserir o loop que redesenha os 5 indicadores:
     for (i = 0; i < POCKETS_COUNT; i++)
         DrawPocketIndicatorSquare(i, i == gBagPosition.pocket);
O wipe ja terminou quando o case 1 roda (o timer chegou a 16), entao
o redesenho nao e apagado de novo. Durante os 16 frames da animacao o
marcador fica ausente (o painel esta sendo redesenhado) -- aceitavel.
NAO em SwitchBagPocket: o fill/wipe apagariam de novo. POCKETS_COUNT
ja e usado em ChangeBagPocketId no mesmo arquivo; DrawPocketIndicatorSquare
ja tem prototipo no topo do arquivo. As ancoras sao o texto exato do
pin ff218fc (src/item_menu.c:1402-1440, Task_SwitchBagPocket) -- o
trecho case 1 e vanilla, intocado pelas slices e pelo fix da Mochila.

Uso: apply_fix_bag_indicadores_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz da arvore do jogo (a que contem src/item_menu.c).
Posicao na cadeia: 1.7.3, logo depois de apply_fix_bag_173.py (o
script exige o marcador EDU_BAG_LAYOUT_173).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D173011_173"
MARKER_BAG = "EDU_BAG_LAYOUT_173"

TARGET = "src/item_menu.c"

# Topo de Task_SwitchBagPocket (pin, src/item_menu.c:1402-1404). A
# assinatura desambigua de SwitchBagPocket, que comeca igual.
OLD_TASK_HEAD = (
    "static void Task_SwitchBagPocket(u8 taskId)\n"
    "{\n"
    "    s16 *data = gTasks[taskId].data;\n"
)

NEW_TASK_HEAD = (
    "static void Task_SwitchBagPocket(u8 taskId)\n"
    "{\n"
    "    s16 *data = gTasks[taskId].data;\n"
    "    u8 i;\n"
)

# case 1: (pin, src/item_menu.c:1436-1437). O "case 1:" desambigua dos
# outros ChangeBagPocketId(&gBagPosition.pocket, ...) da funcao.
OLD_CASE1 = (
    "    case 1:\n"
    "        ChangeBagPocketId(&gBagPosition.pocket, tPocketSwitchDir);\n"
)

NEW_CASE1 = (
    "    case 1:\n"
    "        ChangeBagPocketId(&gBagPosition.pocket, tPocketSwitchDir);\n"
    "        // [%s] F3-01 (1.7.3): redesenhar os 5 indicadores de aba\n"
    "        // ao fim do wipe -- o fill da troca de aba cobre o tile\n"
    "        // (10,2) e apaga o marcador de Berries desenhado por\n"
    "        // SwitchBagPocket antes do fill. O wipe ja terminou aqui\n"
    "        // (timer em 16), entao o redesenho nao e apagado de novo.\n"
    "        for (i = 0; i < POCKETS_COUNT; i++)\n"
    "            DrawPocketIndicatorSquare(i, i == gBagPosition.pocket);\n"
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
    text = read_text(repo + "/" + TARGET)
    # NEW_TASK_HEAD / NEW_CASE1 comecam com OLD_TASK_HEAD / OLD_CASE1:
    # no estado aplicado os antigos ocorrem 1x (dentro dos novos); o
    # que distingue e a contagem dos novos.
    aplicado = (
        text.count(MARKER) == 1
        and text.count(NEW_TASK_HEAD) == 1
        and text.count(NEW_CASE1) == 1
        and text.count(OLD_TASK_HEAD) == 1
        and text.count(OLD_CASE1) == 1
    )
    pendente = (
        text.count(MARKER) == 0
        and text.count(OLD_TASK_HEAD) == 1
        and text.count(OLD_CASE1) == 1
        and text.count(NEW_TASK_HEAD) == 0
        and text.count(NEW_CASE1) == 0
    )
    return aplicado, pendente, text


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz da arvore do jogo (contem src/item_menu.c)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    aplicado, pendente, text = state(repo)

    if args.check:
        if aplicado:
            print("SKIP: D-173-011 ja aplicado (indicadores redesenhados no case 1)")
            return 0
        if pendente:
            print("CHECK: pendente (case 1 sem redesenho dos indicadores)")
            return 1
        fail("estado parcial em %s" % TARGET)
        return 1

    if aplicado:
        print("SKIP: D-173-011 ja aplicado (indicadores redesenhados no case 1)")
        return 0
    if not pendente:
        fail("estado parcial: esperava o topo de Task_SwitchBagPocket 1x "
             "e o case 1: 1x em %s -- nada escrito" % TARGET)

    # Ordem na cadeia: o fix da Mochila tem de estar aplicado.
    if MARKER_BAG not in text:
        fail("ordem na cadeia: o fix da Mochila (EDU_BAG_LAYOUT_173) "
             "nao esta aplicado em %s -- rode apply_fix_bag_173.py "
             "primeiro; este script corre depois dele" % TARGET)
    if "DrawPocketIndicatorSquare" not in text:
        fail("DrawPocketIndicatorSquare ausente em %s" % TARGET)
    if "POCKETS_COUNT" not in text:
        fail("POCKETS_COUNT ausente em %s" % TARGET)

    print("mudanca: Task_SwitchBagPocket: +u8 i; + loop redesenhando os 5 "
          "indicadores no case 1:")
    print("sha256 antes (%s): %s" % (TARGET, sha256(repo + "/" + TARGET)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD_TASK_HEAD, NEW_TASK_HEAD, 1)
    new_text = new_text.replace(OLD_CASE1, NEW_CASE1, 1)

    # Auto-verificacao antes de escrever. Os textos antigos ocorrem 1x
    # dentro dos novos (prefixo): conferir as contagens, nao a ausencia.
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if new_text.count(NEW_TASK_HEAD) != 1 or new_text.count(NEW_CASE1) != 1:
        fail("auto-verificacao: texto novo != 1 apos a edicao")
    if new_text.count(OLD_TASK_HEAD) != 1 or new_text.count(OLD_CASE1) != 1:
        fail("auto-verificacao: texto antigo != 1 apos a edicao")
    # Round-trip: reverter reproduz o original.
    rt = new_text.replace(NEW_TASK_HEAD, OLD_TASK_HEAD, 1)
    rt = rt.replace(NEW_CASE1, OLD_CASE1, 1)
    if rt != text:
        fail("auto-verificacao: round-trip divergiu em %s" % TARGET)

    with open(repo + "/" + TARGET, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (TARGET, sha256(repo + "/" + TARGET)))
    print("APLICADO: D-173-011 -- indicadores de aba redesenhados no case 1:")
    return 0


if __name__ == "__main__":
    sys.exit(main())
