#!/usr/bin/env python3
"""
apply_retratos_dialogo_18.py - Retratos de diálogo (item 3 do lote Soul Gold)
da 1.8 do Pokémon Emerald: Generations.

Adapta o sistema de retratos da Soul Gold para o nosso jogo, com os
retratos DESENHADOS para os nossos personagens. A arte final da fase 1
(folha do Gemini entregue pelo Eduardo em 2026-12-11, processada por
scripts/processar_folha_retratos_18.py) ja esta no payload.

Base principal: grafica-18/scratch-retratos-dialogo/ESTUDO-RETRATOS.md
(estudo completo do outro coordenador, 2026-12-11 01:18 BRT) +
ROM-SOUL-GOLD.md + NOSSO-JOGO.md + RETRATOS-DIALOGO.md
(pesquisa-hacks-emerald/soul-gold/). Achados incorporados:
- 52 retratos na Soul Gold, automáticos pelo ID do sprite de overworld
  (não por importância: o doutor/Aide NÃO tem, o Youngster TEM);
- retrato 64x64 4bpp, 1 frame, em (168,51) — ACIMA da caixa; a nossa
  caixa começa em y=120, cabe com 5px de folga, SEM reescrever falas;
- motor + arte fase 1 (15-20 bustos); versão 1.8.

O que faz (4 arquivos novos + 4 editados + 16 PNGs, tudo por acréscimo):
1. ``src/field_mugshot.c`` (novo): o motor — AUTO por gráfico de
   overworld, MANUAL por `callfunc`, supressão em cutscene. Código
   escrito do zero para o pin Modern Emerald ff218fc: o .c da Soul Gold
   não existe no nosso material (só o .gba), então o porte segue o
   comportamento descrito nos relatórios, não uma cópia do fonte.
2. ``include/field_mugshot.h`` (novo): API do motor.
3. ``include/constants/field_mugshots.h`` (novo): ids, posição (200,83)
   = topo-esquerdo (168,51), tags 0x9000/0x9001, modos AUTO/MANUAL/NONE.
4. ``src/data/field_mugshots.h`` (novo): tabela {gfx, pal} dos 16
   retratos da fase 1 (INCBIN .4bpp.lz + .gbapal.lz).
5. ``graphics/field_mugshots/*.png`` (novos, 16): arte final 64x64,
   paleta de 16 entradas com indice 0 transparente. Arvore com os
   placeholders antigos conhecidos (SHA-256 em PLACEHOLDER_SHA256) e
   atualizada no lugar; arte diferente ja presente aborta sem gravar.
6. ``src/field_message_box.c``: RemoveFieldMugshot() em
   HideFieldMessageBox() e StopFieldMessage() (o retrato some com a
   caixa; o modo volta para AUTO).
7. ``src/scrcmd.c``: ScrCmd_faceplayer arma o falante do AUTO;
   ScrCmd_message chama TryCreateFieldMugshotFromObjectEventSource();
   ScrCmd_release/releaseall desarmam. NENHUM opcode novo: o MANUAL
   usa `callfunc` (0xe4), o padrão do pin para funções novas.
8. ``asm/macros/event.inc``: macros showmugshot / showmugshotrival /
   hidemugshot / suppressmugshots / unsuppressmugshots / setmugshotmode.
9. ``README.md``: 1 linha na lista de features (regra do AGENTS.md do
   pin: toda feature atualiza o README).

Desvios conscientes da Soul Gold (documentados no .c):
- Gancho do AUTO em ScrCmd_message + faceplayer (e não em
  ShowFieldMessage): ShowFieldMessage não sabe quem fala, e usá-lo
  direto mostraria retrato velho em placa/mensagem de sistema. O
  `faceplayer` só roda com NPC selecionado ativo — sem falso positivo.
- 1 slot de sprite, em vez do double-buffer de 2 slots deles: só 1
  retrato existe por vez e a troca acontece no mesmo passo de script;
  evita 2 retratos dividirem 1 slot de paleta.

Decisões do Eduardo (2026-12-11 01:25 BRT, §9 do estudo RESOLVIDO):
1. Critério (A) — SÓ OS IMPORTANTES: Birch, rivais, líderes de ginásio,
   Steven, vilões (Archie, Maxie, Wallace). Fase 1 com 16 bustos:
   Birch, Brendan, May, Wally, 8 líderes, Steven, Archie, Maxie,
   Wallace. (Wally entra como terceiro rival — ver ELENCO.md.)
2. Posição: copiar a deles, (168,51) acima da caixa.
3. Joy e atendente: FORA da fase 1 — o critério (A) não as inclui como
   "importantes". O redesenho delas no nosso traço vale para quando
   entrarem (fase posterior ou como serviço); ver ELENCO.md.
4. Toggle em OPÇÕES: depois da fase 1 — NÃO incluído aqui.
REFINAMENTO (01:25 BRT): a fase 1 é um PROTÓTIPO. Depois, numa fase
posterior, a adaptação se expande para TODOS os NPCs — fora da 1.8,
sem versão definida. A arquitetura já prevê a expansão: a lista curada
de hoje vira a base da lista completa depois (1 entrada na tabela + 1
`case` por retrato, sem mexer no motor); a expansão NÃO é implementada
aqui.

Pre-condições (fail-high: se uma âncora não bater exatamente, aborta
sem gravar nada):
- Árvore Modern Emerald do pin ff218fc, com field_message_box.c,
  scrcmd.c, asm/macros/event.inc e README.md no estado do pin
  (verificado byte a byte contra d8-verify/pristine na verificação).
- Nenhum arquivo `field_mugshot*` na árvore (o sistema ainda não
  existe); tags 0x9000/0x9001 livres como tags de sprite.
- O build descobre src/*.c sozinho (Makefile: C_SRCS wildcard) e gera
  .4bpp.lz/.gbapal.lz dos .png pelas regras genéricas (%.4bpp: %.png,
  %.lz: %) — nenhuma regra nova no Makefile.

Uso:
  python3 apply_retratos_dialogo_18.py --repo <raiz-da-arvore> [--dry-run | --check]
"""

import argparse
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Layout do pacote: ../payload. Layout achatado do repo (script em
# scripts/): payload-retratos-dialogo/ ao lado do script.
PAYLOAD_CANDIDATES = [
    os.path.normpath(os.path.join(HERE, "..", "payload")),
    os.path.join(HERE, "payload-retratos-dialogo"),
    os.path.join(HERE, "payload"),
]
_PAYLOAD_DIR = None


def payload_dir():
    global _PAYLOAD_DIR
    if _PAYLOAD_DIR is None:
        for candidate in PAYLOAD_CANDIDATES:
            if all(os.path.isfile(os.path.join(candidate, rel))
                   for rel in NEW_FILES):
                _PAYLOAD_DIR = candidate
                break
        else:
            _fail("payload incompleto/ausente; procurado em: %s"
                  % ", ".join(PAYLOAD_CANDIDATES))
    return _PAYLOAD_DIR

FIELD_MSGBOX_REL = "src/field_message_box.c"
SCRCMD_REL = "src/scrcmd.c"
EVENT_INC_REL = "asm/macros/event.inc"
README_REL = "README.md"

NEW_FILES = [
    "src/field_mugshot.c",
    "include/field_mugshot.h",
    "include/constants/field_mugshots.h",
    "src/data/field_mugshots.h",
]

PORTRAIT_NAMES = [
    "archie", "birch", "brawly", "brendan", "flannery", "liza",
    "maxie", "may", "norman", "roxanne", "steven", "tate",
    "wallace", "wally", "wattson", "winona",
]

for _name in PORTRAIT_NAMES:
    NEW_FILES.append("graphics/field_mugshots/%s.png" % _name)

# Placeholders da fase 1 (make_placeholder_portraits.py), reconhecidos
# para atualizacao state-aware para a arte final. Qualquer outro PNG ja
# presente na arvore e tratado como arte custom e preservado (fail-high).
PLACEHOLDER_SHA256 = {
    "archie": "c601f004c3eee7c515470ee5bc4286665f14245d4fbb2d1c1cc27a191d770e32",
    "birch": "58bfebdad6467b78051f9d04b76c36f2af7f06a6035cf0b3915f644b47986d04",
    "brawly": "88a02cdf7a34f3e388cc522c51ea36c264f5352e94e207464ecffcbdc7638e40",
    "brendan": "314c1247d716947e37413f1d7cfa069184613929af4058ccf5486a4908f2e765",
    "flannery": "612f34749af442f1c82bd283fe57a0640fbd75051b83a79b7d8d718e862fd035",
    "liza": "fc87e2848f15e0cf80be21b21e563e65e9a0683ee05856580aaec117c0302a0b",
    "maxie": "ec3f7264a2f742581440816287c8d89c70f0b8a4a5e04f34b130ec22a6e91777",
    "may": "799063065789a8a975ff7dd2d77c81f393e23ef7e259bf1be7e9d8d71a7da566",
    "norman": "0ac36b13ec8b65ec499634bfbc5ea363f87d4436791237e1a0e03cd461975746",
    "roxanne": "f20589f294454a65f681d930453273eb8d76de6ce353c09ef26d2254eb2a5825",
    "steven": "0a7983216b7934a6fc5c6240a9393425a5c8c0dae9f29eae3879c70215a1411e",
    "tate": "22cf248da24f72e2b3d5bf6b27d5074f16c58e42d4fbb1e4a17d0d7dc93d4036",
    "wallace": "8cbcbf879253ab5ead72099b0c4cf138297e112dd48e0edbc308255d93522826",
    "wally": "cc9d6dccb79b72bbac7450f637400d7d7a4590e51d7d73f19bf6e6f88ca66910",
    "wattson": "fe525174580eddfcab6bd0cc3fc5906447aede5b8264948dd42d3a7f0999ba6c",
    "winona": "6edf60ddecc7b417ab521dd838032e1064100b22100c1ad2c48ed8cb5dbeb658",
}


# Variantes antigas conhecidas dos .h do payload: texto de placeholder
# e, no constants, a mesma variante depois do passo de strings
# acentuadas da 1.8 (Pokemon -> Pokémon no comentario). Reconhecidas
# para atualizacao; qualquer outro conteudo aborta sem gravar.
KNOWN_OLD_SHA256 = {
    "include/constants/field_mugshots.h": {
        "f0b693f7ebb3b176748e4476343914a35c66a88ddae9f6e4e44380b3806c639a",
        "7ae5088fea8a449a913ec541cfb9147d1b1d0cea5802255fabc4f0bd5535bf71",
    },
    "src/data/field_mugshots.h": {
        "ac31da0ee8a2a475ec88726a204a50beb222db7094a7834d489b85da2c5228e5",
    },
}


def _is_known_old(rel, data):
    name = _portrait_name(rel)
    if name is not None:
        return hashlib.sha256(data).hexdigest() == PLACEHOLDER_SHA256[name]
    return hashlib.sha256(data).hexdigest() in KNOWN_OLD_SHA256.get(rel, set())


def _portrait_name(rel):
    prefix = "graphics/field_mugshots/"
    if rel.startswith(prefix) and rel.endswith(".png"):
        name = rel[len(prefix):-4]
        if name in PLACEHOLDER_SHA256:
            return name
    return None


def _validate_portrait_png(rel, data):
    """Formato exato da SPEC-ARTE.md, sem depender de PIL no apply."""
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        _fail("arte final invalida (nao e PNG): %s" % rel)
    pos = 8
    ihdr = None
    plte_len = None
    trns_first = None
    while pos + 8 <= len(data):
        length = int.from_bytes(data[pos:pos + 4], "big")
        kind = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        if len(body) != length:
            _fail("arte final invalida (chunk truncado): %s" % rel)
        if kind == b"IHDR":
            ihdr = body
        elif kind == b"PLTE":
            plte_len = length
        elif kind == b"tRNS":
            trns_first = body[0] if body else None
        pos += 12 + length
        if kind == b"IEND":
            break
    if ihdr is None or len(ihdr) != 13:
        _fail("arte final invalida (sem IHDR): %s" % rel)
    width = int.from_bytes(ihdr[0:4], "big")
    height = int.from_bytes(ihdr[4:8], "big")
    bit_depth, color_type = ihdr[8], ihdr[9]
    if (width, height, bit_depth, color_type) != (64, 64, 8, 3):
        _fail("arte final fora do formato 64x64 paletizado: %s "
              "(%sx%s, bit_depth=%s, color_type=%s)"
              % (rel, width, height, bit_depth, color_type))
    if plte_len != 48:
        _fail("arte final sem paleta de 16 entradas: %s" % rel)
    if trns_first != 0:
        _fail("arte final sem indice 0 transparente: %s" % rel)

# (arquivo, texto antigo exato, texto novo exato, descrição)
EDITS = [
    (FIELD_MSGBOX_REL,
     '#include "field_message_box.h"\n',
     '#include "field_message_box.h"\n#include "field_mugshot.h"\n',
     "include field_mugshot.h em field_message_box.c"),
    (FIELD_MSGBOX_REL,
     "void HideFieldMessageBox(void)\n{\n    DestroyTask_DrawFieldMessage();\n",
     "void HideFieldMessageBox(void)\n{\n    RemoveFieldMugshot();\n    DestroyTask_DrawFieldMessage();\n",
     "RemoveFieldMugshot() em HideFieldMessageBox()"),
    (FIELD_MSGBOX_REL,
     "void StopFieldMessage(void)\n{\n    DestroyTask_DrawFieldMessage();\n",
     "void StopFieldMessage(void)\n{\n    RemoveFieldMugshot();\n    DestroyTask_DrawFieldMessage();\n",
     "RemoveFieldMugshot() em StopFieldMessage()"),
    (SCRCMD_REL,
     '#include "field_message_box.h"\n',
     '#include "field_message_box.h"\n#include "field_mugshot.h"\n',
     "include field_mugshot.h em scrcmd.c"),
    (SCRCMD_REL,
     "bool8 ScrCmd_faceplayer(struct ScriptContext *ctx)\n"
     "{\n"
     "    if (gObjectEvents[gSelectedObjectEvent].active)\n"
     "        ObjectEventFaceOppositeDirection(&gObjectEvents[gSelectedObjectEvent], GetPlayerFacingDirection());\n"
     "    return FALSE;\n"
     "}\n",
     "bool8 ScrCmd_faceplayer(struct ScriptContext *ctx)\n"
     "{\n"
     "    if (gObjectEvents[gSelectedObjectEvent].active)\n"
     "    {\n"
     "        ObjectEventFaceOppositeDirection(&gObjectEvents[gSelectedObjectEvent], GetPlayerFacingDirection());\n"
     "        FieldMugshot_ArmSpeaker(gSelectedObjectEvent);\n"
     "    }\n"
     "    return FALSE;\n"
     "}\n",
     "arma o falante do AUTO em ScrCmd_faceplayer"),
    (SCRCMD_REL,
     "    if (msg == NULL)\n"
     "        msg = (const u8 *)ctx->data[0];\n"
     "    ShowFieldMessage(msg);\n"
     "    return FALSE;\n"
     "}\n",
     "    if (msg == NULL)\n"
     "        msg = (const u8 *)ctx->data[0];\n"
     "    ShowFieldMessage(msg);\n"
     "    TryCreateFieldMugshotFromObjectEventSource();\n"
     "    return FALSE;\n"
     "}\n",
     "AUTO em ScrCmd_message"),
    (SCRCMD_REL,
     "    HideFieldMessageBox();\n"
     "    playerObjectId = GetObjectEventIdByLocalIdAndMap(OBJ_EVENT_ID_PLAYER, 0, 0);\n"
     "    ObjectEventClearHeldMovementIfFinished(&gObjectEvents[playerObjectId]);\n"
     "    ScriptMovement_UnfreezeObjectEvents();\n"
     "    UnfreezeObjectEvents();\n"
     "    return FALSE;\n"
     "}\n"
     "\n"
     "bool8 ScrCmd_release(struct ScriptContext *ctx)\n",
     "    FieldMugshot_DisarmSpeaker();\n"
     "    HideFieldMessageBox();\n"
     "    playerObjectId = GetObjectEventIdByLocalIdAndMap(OBJ_EVENT_ID_PLAYER, 0, 0);\n"
     "    ObjectEventClearHeldMovementIfFinished(&gObjectEvents[playerObjectId]);\n"
     "    ScriptMovement_UnfreezeObjectEvents();\n"
     "    UnfreezeObjectEvents();\n"
     "    return FALSE;\n"
     "}\n"
     "\n"
     "bool8 ScrCmd_release(struct ScriptContext *ctx)\n",
     "desarma o falante em ScrCmd_releaseall"),
    (SCRCMD_REL,
     "    HideFieldMessageBox();\n"
     "    if (gObjectEvents[gSelectedObjectEvent].active)\n"
     "        ObjectEventClearHeldMovementIfFinished(&gObjectEvents[gSelectedObjectEvent]);\n",
     "    FieldMugshot_DisarmSpeaker();\n"
     "    HideFieldMessageBox();\n"
     "    if (gObjectEvents[gSelectedObjectEvent].active)\n"
     "        ObjectEventClearHeldMovementIfFinished(&gObjectEvents[gSelectedObjectEvent]);\n",
     "desarma o falante em ScrCmd_release"),
    (README_REL,
     "### 🎒 Quality of Life & Field Mechanics\n",
     "### 🎒 Quality of Life & Field Mechanics\n"
     "- **Dialogue Portraits (Soul Gold-style)**: story characters and Gym Leaders show a 64x64 portrait above the message box while they talk (see `src/field_mugshot.c`).\n",
     "linha de feature no README.md"),
]

EVENT_INC_TAIL = (
    "\t@ Start a scripted approach for a specified (localId) overworld wild encounter towards the player.\n"
    "\t.macro overworldwildencounterapproach localId=VAR_LAST_TALKED\n"
    "\tcallfunc OWEApproachForBattle\n"
    "\t.2byte \\localId\n"
    "\t.endm\n"
)

EVENT_INC_APPEND = """
\t@ Retratos de diálogo (1.8, Soul Gold adaptado). Todos via `callfunc`
\t@ (0xe4): nenhum opcode novo na tabela de comandos.
\t@ Mostra o retrato de um personagem (id MUGSHOT_*). O retrato fica
\t@ na tela até a caixa fechar (ou até `hidemugshot`).
\t.macro showmugshot id:req
\tcallfunc ScrFunc_CreateFieldMugshot
\t.2byte \\id
\t.endm

\t@ Mostra o retrato do rival: jogador homem -> MAY, jogadora -> BRENDAN.
\t.macro showmugshotrival
\tcallfunc ScrFunc_CreateFieldMugshotRival
\t.endm

\t@ Esconde o retrato (e devolve o modo para AUTO).
\t.macro hidemugshot
\tcallfunc ScrFunc_RemoveFieldMugshot
\t.endm

\t@ Desliga o AUTO (cutscenes que controlam o retrato à mão).
\t.macro suppressmugshots
\tcallfunc ScrFunc_BeginSuppressingAutoFieldMugshots
\t.endm

\t@ Religa o AUTO.
\t.macro unsuppressmugshots
\tcallfunc ScrFunc_EndSuppressingAutoFieldMugshots
\t.endm

\t@ Muda o modo: FIELD_MUGSHOT_AUTO (0), FIELD_MUGSHOT_MANUAL (1),
\t@ FIELD_MUGSHOT_NONE (2, desliga tudo).
\t.macro setmugshotmode mode:req
\tcallfunc ScrFunc_SetFieldMugshotMode
\t.2byte \\mode
\t.endm
"""


def _fail(msg):
    print("[FALHOU] %s" % msg, file=sys.stderr)
    sys.exit(1)


def _read(path):
    with open(path, "rb") as f:
        return f.read()


def _read_text(path):
    return _read(path).decode("utf-8")


def _write(path, data):
    with open(path, "wb") as f:
        f.write(data)


def _sha(data):
    return hashlib.sha256(data).hexdigest()[:12]


def verify_repo(repo):
    """Fail-high: âncoras exatas + ausência de colisão. Não grava nada."""
    for rel in (FIELD_MSGBOX_REL, SCRCMD_REL, EVENT_INC_REL, README_REL):
        if not os.path.isfile(os.path.join(repo, rel)):
            _fail("âncora ausente: %s não existe em %s" % (rel, repo))
    # O sistema ainda não existe na árvore — mas a varredura tem que
    # ignorar os arquivos do próprio pacote (na 2ª aplicação eles já
    # contêm field_mugshot; sem isso a idempotência falharia).
    _own = set(NEW_FILES) | {FIELD_MSGBOX_REL, SCRCMD_REL, EVENT_INC_REL}
    for root, dirs, files in os.walk(repo):
        if ".git" in root.split(os.sep):
            continue
        dirs[:] = [d for d in dirs if d != ".git"]
        for fn in files:
            if fn.endswith((".c", ".h", ".inc", ".s")):
                p = os.path.join(root, fn)
                if os.path.relpath(p, repo) in _own:
                    continue
                try:
                    text = _read_text(p)
                except UnicodeDecodeError:
                    continue
                if "field_mugshot" in text or "FieldMugshot" in text or "FIELD_MUGSHOT" in text:
                    _fail("colisão: %s já menciona field_mugshot" % os.path.relpath(p, repo))
    # Arquivos novos nao podem existir com conteudo diferente -- exceto
    # retrato ainda no placeholder conhecido, que e atualizado.
    pending_placeholders = []
    for rel in NEW_FILES:
        src = os.path.join(payload_dir(), rel)
        dst = os.path.join(repo, rel)
        data = _read(src)
        name = _portrait_name(rel)
        if name is not None:
            _validate_portrait_png(rel, data)
        if os.path.isfile(dst) and _read(dst) != data:
            if _is_known_old(rel, _read(dst)):
                if name is not None:
                    pending_placeholders.append(name)
            else:
                _fail("conflito: %s ja existe com conteudo diferente" % rel)
    # Âncoras de edição (texto antigo exato, 1 ocorrência; ou já aplicado).
    for rel, old, new, _desc in EDITS:
        text = _read_text(os.path.join(repo, rel))
        if new in text:
            continue
        if text.count(old) != 1:
            _fail("âncora de %s: esperado 1 ocorrência, achado %d" % (rel, text.count(old)))
    text = _read_text(os.path.join(repo, EVENT_INC_REL))
    if "showmugshot" in text:
        if not text.endswith(EVENT_INC_TAIL) and "ScrFunc_CreateFieldMugshot" not in text:
            _fail("event.inc: macros de retrato presentes mas cauda inesperada")
    elif not text.endswith(EVENT_INC_TAIL):
        _fail("âncora de %s: a cauda do arquivo não é a do pin" % EVENT_INC_REL)
    return pending_placeholders


def patch_new_files(repo, dry_run=False):
    changed = []
    for rel in NEW_FILES:
        src = os.path.join(payload_dir(), rel)
        dst = os.path.join(repo, rel)
        data = _read(src)
        if os.path.isfile(dst) and _read(dst) == data:
            print("[já estava] %s" % rel)
            continue
        updating = os.path.isfile(dst) and _is_known_old(rel, _read(dst))
        print("[%s] %s (%s)%s" % (
            "DRY-RUN" if dry_run else "OK", rel, _sha(data),
            " [versao antiga conhecida -> arte final]" if updating else ""))
        changed.append(rel)
        if not dry_run:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            _write(dst, data)
    return changed


def patch_edits(repo, dry_run=False):
    changed = []
    for rel, old, new, desc in EDITS:
        path = os.path.join(repo, rel)
        text = _read_text(path)
        if new in text:
            print("[já estava] %s: %s" % (rel, desc))
            continue
        print("[%s] %s: %s" % ("DRY-RUN" if dry_run else "OK", rel, desc))
        changed.append((rel, desc))
        if not dry_run:
            _write(path, text.replace(old, new, 1).encode("utf-8"))
    return changed


def patch_event_inc(repo, dry_run=False):
    path = os.path.join(repo, EVENT_INC_REL)
    text = _read_text(path)
    if "ScrFunc_CreateFieldMugshot" in text:
        print("[já estava] %s: macros de retrato" % EVENT_INC_REL)
        return []
    print("[%s] %s: macros showmugshot/hidemugshot/..." % ("DRY-RUN" if dry_run else "OK", EVENT_INC_REL))
    if not dry_run:
        _write(path, (text + EVENT_INC_APPEND).encode("utf-8"))
    return [EVENT_INC_REL]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, help="Raiz da árvore Modern Emerald (pin ff218fc)")
    parser.add_argument("--dry-run", action="store_true", help="Simula alterações sem gravar arquivos.")
    parser.add_argument("--check", action="store_true", help="Só verifica as âncoras, sem gravar.")
    args = parser.parse_args()

    repo = os.path.normpath(args.repo)
    if not os.path.isdir(os.path.join(repo, "src")):
        _fail("--repo %s não parece uma árvore do jogo (sem src/)" % repo)

    pending = verify_repo(repo)
    print("[OK] âncoras verificadas em %s" % repo)
    if pending:
        print("[PENDENTE] retratos ainda em placeholder: %s"
              % ", ".join(sorted(pending)))
    if args.check:
        print("[OK] check passou; nada gravado")
        return 0

    n1 = patch_new_files(repo, dry_run=args.dry_run)
    n2 = patch_edits(repo, dry_run=args.dry_run)
    n3 = patch_event_inc(repo, dry_run=args.dry_run)
    total = len(n1) + len(n2) + len(n3)
    if total == 0:
        print("[OK] nada a fazer: pacote já aplicado")
    elif args.dry_run:
        print("[DRY-RUN] %d mudança(s) planejada(s); nada gravado" % total)
    else:
        print("[OK] aplicado: %d arquivo(s) novo(s)/editado(s)" % total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
