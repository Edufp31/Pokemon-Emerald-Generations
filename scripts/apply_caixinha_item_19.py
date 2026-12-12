#!/usr/bin/env python3
r"""Caixinha de item (1.9) -- popup no topo ao ganhar item.

Pedido do Eduardo (2026-12-11): o tutorial do Definitivo ao pegar
item ("EDU colocou REPARTIR EXP no BOLSO ITEM CHAVE." numa caixa no
topo, nome do item em destaque) entra na 1.9.

O que faz (passo novo, depois da base pos-1.8; se as conquistas ja
estiverem na arvore, tambem adia o toast delas enquanto a caixinha
esta na tela):
  1. Copia payload/src/item_popup.c e payload/include/item_popup.h
     para a arvore (o Makefile compila src/*.c por wildcard).
  2. Registra o special Special_ShowItemPopup no fim de
     data/specials.inc (append: IDs existentes nao mudam).
  3. Em data/scripts/obtain_item.inc, EventScript_PutItemMsg deixa
     de ser msgbox (que travava o script ate apertar A) e chama o
     special: popup 22x4 no topo, ~3,5 s ou A, script continua.
     Vale para Std_ObtainItem (NPC entrega), Std_FindItem (item no
     chao) e item escondido -- os tres passam por PutItemMsg.
     A primeira mensagem ("Ganhou X!"/"achou X!" + fanfarra) e as
     mensagens de bolsa cheia NAO mudam.
  4. As 3 maquinas de bebida do terraco de Lilycove (unicos usos
     diretos de gText_PutItemInPocket fora do obtain_item.inc)
     passam a usar o mesmo popup.
  5. (Opcional, so se src/achievements.c existir) o toast das
     conquistas espera a caixinha sair da tela.

Payload: procurado em --payload, depois <dir do script>/payload,
depois <repo>/../assets/caixinha-item/payload (layout proposto no
repo: script achatado em scripts/, payload em assets/).

Uso: apply_caixinha_item_19.py --repo DIR [--payload DIR]
     [--check] [--dry-run]
Disciplina: state-aware, fail-high, idempotente (2a = SKIP),
--dry-run de verdade, round-trip antes de escrever. Nao sobe nada.
"""

import argparse
import hashlib
import os
import sys

MARKER = "EDU_CAIXINHA_ITEM_19"

PAYLOAD_FILES = [
    ("src/item_popup.c", "src/item_popup.c"),
    ("include/item_popup.h", "include/item_popup.h"),
]

SPECIALS_REL = "data/specials.inc"
SPECIAL_LINE = "\tdef_special Special_ShowItemPopup\n"

OBTAIN_REL = "data/scripts/obtain_item.inc"
OBTAIN_OLD = (
    "EventScript_PutItemMsg::\n"
    "\tgoto_if_eq VAR_0x8007, 2, EventScript_PutItemPCMsg\n"
    "\tmsgbox gText_PutItemInPocket, MSGBOX_DEFAULT\n"
    "\tgoto EventScript_PutItemContinueMsg\n"
    "EventScript_PutItemPCMsg::\n"
    "\tmsgbox gText_PutItemInPC, MSGBOX_DEFAULT\n"
    "EventScript_PutItemContinueMsg::\n"
    "\treturn\n"
)
OBTAIN_NEW = (
    "EventScript_PutItemMsg::\n"
    "\t@ %s: popup no topo no lugar do msgbox do bolso/PC;\n"
    "\t@ nao trava o script (some sozinho ou com A). Contrato:\n"
    "\t@ STR_VAR_2 = item, STR_VAR_3 = bolso, VAR_0x8007 = 2 se PC.\n"
    "\tspecial Special_ShowItemPopup\n"
    "\treturn\n" % MARKER
)

ROOFTOP_REL = "data/maps/LilycoveCity_DepartmentStoreRooftop/scripts.inc"
ROOFTOP_OLD = (
    "\tbufferstdstring STR_VAR_3, STDSTRING_ITEMS\n"
    "\tmsgbox gText_PutItemInPocket, MSGBOX_DEFAULT\n"
)
ROOFTOP_NEW = (
    "\tbufferstdstring STR_VAR_3, STDSTRING_ITEMS\n"
    "\tsetvar VAR_0x8007, 1 @ %s: bolso (nao PC)\n"
    "\tspecial Special_ShowItemPopup\n" % MARKER
)
ROOFTOP_COUNT = 3

ACHV_REL = "src/achievements.c"
ACHV_INCLUDE_OLD = '#include "achievements.h"\n'
ACHV_INCLUDE_NEW = '#include "achievements.h"\n#include "item_popup.h" /* %s */\n' % MARKER
ACHV_GUARD_OLD = (
    "    if (IsTextPrinterActive(0))\n"
    "        return;\n"
    "    if (GetStartMenuWindowId() != WINDOW_NONE)\n"
    "        return;\n"
)
ACHV_GUARD_NEW = (
    "    if (IsTextPrinterActive(0))\n"
    "        return;\n"
    "    if (ItemPopup_IsActive()) /* %s: caixinha de item na tela */\n"
    "        return;\n"
    "    if (GetStartMenuWindowId() != WINDOW_NONE)\n"
    "        return;\n" % MARKER
)


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_text(path, required=True):
    if not os.path.exists(path):
        if required:
            fail("arquivo nao existe: %s" % path)
        return None
    with open(path, "rb") as f:
        raw = f.read()
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % path)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % path)


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def find_payload(args):
    candidates = []
    if args.payload:
        candidates.append(args.payload)
    candidates.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "payload"))
    candidates.append(os.path.join(args.repo, "..", "assets", "caixinha-item", "payload"))
    for cand in candidates:
        if all(os.path.exists(os.path.join(cand, rel)) for rel, _ in PAYLOAD_FILES):
            return cand
    fail("payload nao encontrado (procurado em: %s)" % ", ".join(candidates))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do upstream")
    ap.add_argument("--payload", help="dir do payload (src/ + include/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo
    payload_dir = find_payload(args)

    # --- levantamento de estado (nada escrito ainda) ---
    edits = []  # (rel, novo_texto, descricao)
    states = []

    for rel, dest_rel in PAYLOAD_FILES:
        with open(os.path.join(payload_dir, rel), "rb") as f:
            payload_raw = f.read()
        dest = os.path.join(repo, dest_rel)
        if os.path.exists(dest):
            with open(dest, "rb") as f:
                dest_raw = f.read()
            if dest_raw == payload_raw:
                states.append("ok")
                continue
            fail("estado parcial: %s ja existe mas difere do payload "
                 "(sha %s != %s) -- nada escrito"
                 % (dest_rel, sha256_bytes(dest_raw)[:12],
                    sha256_bytes(payload_raw)[:12]))
        states.append("pendente")
        edits.append((dest_rel, payload_raw.decode("utf-8"),
                      "criar %s (payload, sha %s)"
                      % (dest_rel, sha256_bytes(payload_raw)[:12])))

    specials = read_text(os.path.join(repo, SPECIALS_REL))
    n_special = specials.count("Special_ShowItemPopup")
    if n_special == 1 and specials.count(SPECIAL_LINE) == 1:
        states.append("ok")
    elif n_special == 0:
        if not specials.endswith("\n"):
            fail("%s nao termina com newline; append inseguro" % SPECIALS_REL)
        states.append("pendente")
        edits.append((SPECIALS_REL, specials + SPECIAL_LINE,
                      "append def_special Special_ShowItemPopup em %s"
                      % SPECIALS_REL))
    else:
        fail("estado parcial em %s (Special_ShowItemPopup x%d)"
             % (SPECIALS_REL, n_special))

    obtain = read_text(os.path.join(repo, OBTAIN_REL))
    if obtain.count(OBTAIN_NEW) == 1 and obtain.count(OBTAIN_OLD) == 0:
        states.append("ok")
    elif obtain.count(OBTAIN_OLD) == 1 and MARKER not in obtain:
        states.append("pendente")
        edits.append((OBTAIN_REL, obtain.replace(OBTAIN_OLD, OBTAIN_NEW, 1),
                      "EventScript_PutItemMsg vira special em %s" % OBTAIN_REL))
    else:
        fail("estado parcial em %s (ancora PutItemMsg fora do esperado)"
             % OBTAIN_REL)

    rooftop = read_text(os.path.join(repo, ROOFTOP_REL))
    if rooftop.count(ROOFTOP_NEW) == ROOFTOP_COUNT and rooftop.count(ROOFTOP_OLD) == 0:
        states.append("ok")
    elif rooftop.count(ROOFTOP_OLD) == ROOFTOP_COUNT and MARKER not in rooftop:
        states.append("pendente")
        edits.append((ROOFTOP_REL,
                      rooftop.replace(ROOFTOP_OLD, ROOFTOP_NEW),
                      "%d maquinas de bebida usam o popup em %s"
                      % (ROOFTOP_COUNT, ROOFTOP_REL)))
    else:
        fail("estado parcial em %s (esperava %d blocos antigos ou %d novos; "
             "achei %d/%d)" % (ROOFTOP_REL, ROOFTOP_COUNT, ROOFTOP_COUNT,
                               rooftop.count(ROOFTOP_OLD),
                               rooftop.count(ROOFTOP_NEW)))

    achv = read_text(os.path.join(repo, ACHV_REL), required=False)
    if achv is None:
        states.append("sem-conquistas")
        print("nota: %s ausente (conquistas ainda nao entraram); "
              "toast nao precisa adiar" % ACHV_REL)
    elif achv.count(MARKER) == 2 and achv.count(ACHV_INCLUDE_NEW) == 1 \
            and achv.count(ACHV_GUARD_NEW) == 1:
        states.append("ok")
    elif MARKER not in achv and achv.count(ACHV_INCLUDE_OLD) == 1 \
            and achv.count(ACHV_GUARD_OLD) == 1:
        states.append("pendente")
        novo = achv.replace(ACHV_INCLUDE_OLD, ACHV_INCLUDE_NEW, 1)
        novo = novo.replace(ACHV_GUARD_OLD, ACHV_GUARD_NEW, 1)
        edits.append((ACHV_REL, novo,
                      "toast das conquistas espera a caixinha (%s)" % ACHV_REL))
    else:
        fail("estado parcial em %s (ancoras do toast fora do esperado; "
             "conquistas mudaram?)" % ACHV_REL)

    pendentes = states.count("pendente")
    if args.check:
        if pendentes == 0:
            print("SKIP: caixinha de item ja aplicada (%s)"
                  % ", ".join(states))
            return 0
        print("CHECK: pendente (%d edicoes; estados: %s)"
              % (pendentes, ", ".join(states)))
        return 1
    if pendentes == 0:
        print("SKIP: caixinha de item ja aplicada (%s)" % ", ".join(states))
        return 0

    for rel, _novo, desc in edits:
        print("mudanca: %s" % desc)
    if args.dry_run:
        print("DRY-RUN: nada escrito (%d arquivos)" % len(edits))
        return 0

    # round-trip: o texto novo tem de conter o marcador/ancoras
    for rel, novo, _desc in edits:
        if rel.endswith(("item_popup.c", "item_popup.h")):
            if MARKER not in novo:
                fail("round-trip falhou: payload %s sem marcador" % rel)
        elif rel == SPECIALS_REL:
            if novo.count(SPECIAL_LINE) != 1:
                fail("round-trip falhou em %s" % rel)
        elif MARKER not in novo:
            fail("round-trip falhou: %s sem marcador" % rel)

    for rel, novo, _desc in edits:
        path = os.path.join(repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(novo.encode("utf-8"))
        print("escrito: %s (sha %s)" % (rel, sha256_bytes(novo.encode("utf-8"))[:12]))
    print("OK: caixinha de item aplicada (%d arquivos)" % len(edits))
    return 0


if __name__ == "__main__":
    sys.exit(main())
