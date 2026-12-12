#!/usr/bin/env python3
r"""Correcao D-19-007 (ALTO) -- novo jogo nao zera os 3 contadores.

O que estava errado (dossie D-19-007, SM-03): Sav2_ClearSetDefault
(que zera o SaveBlock2 inteiro, incluindo os 3 contadores novos) so
corre no boot quando o save esta EMPTY ou CORRUPT. O caminho NOVO
JOGO com save valido vai para CB2_NewGame -> NewGameInitData, que
zera subestruturas uma a uma e NAO toca nos 3 contadores -- mas
ClearSav1 zera as 31 flags (SaveBlock1). Resultado: flags resetam,
contadores nao -- conquistas por limiar desbloqueiam cedo demais
(ex.: 40 vitorias herdadas + 10 novas = conquista de 50) e a guarda
do retroativo pula o scan. O primeiro NOVO JOGO num flash vazio nao
sofre o bug (o boot com EMPTY chama Sav2_ClearSetDefault).

O que faz (script de cadeia novo, corre DEPOIS da C2): em
src/new_game.c, dentro de NewGameInitData, logo apos a chamada a
ResetGameStats(), acrescenta a zeragem explicita dos 3 campos.
Nao zerar via ClearSav2 no inicio de NewGameInitData sem analise: a
funcao depende de campos do SaveBlock2 que devem persistir entre
jogos (opcoes e filler_90 de settings). Zeragem explicita e a
correcao minima. (Se o Edu quiser que os contadores persistam entre
jogos, vira decisao -- ver Pergunta do dossie.)

AJUSTE (verificacao independente, 2026-12-10; decisao Q11 + D-19-016,
secao 3 das DECISOES-D19): alem de zerar os 3 contadores, marca
FLAG_ACHV_RETRO_DONE (0x2AE) no NewGameInitData -- saves criados
pela 1.9 nunca correm o preenchimento retroativo; saves antigos
(flag limpa, contador 0) recebem o preenchimento unico. Nome da
flag conferido no script do nucleo da C1
(apply_conquistas_nucleo_19.py: `#define FLAG_ACHV_RETRO_DONE
0x2AE`, e `FlagSet(FLAG_ACHV_RETRO_DONE)` no fim do scan) e na
arvore encadeada (include/constants/flags.h:731). FlagSet ja e
usado em src/new_game.c; ClearSav1 corre ANTES de ResetGameStats
e nada depois limpa flags (EventScript_ResetAllMapFlags so da
setflag em flags HIDE_*), entao a flag sobrevive ao NewGameInitData.

Ancora verificada no pin ff218fc: "    ResetGameStats();" ocorre 1x
em src/new_game.c, dentro de NewGameInitData (pin L332).

Uso: apply_fix_zerar_contadores_novo_jogo_19.py [--repo DIR]
       [--check] [--dry-run]
Posicao na cadeia: 1.9, depois da C2 (os campos so existem depois
dela). Disciplina: fail-high, idempotente (2a = SKIP), --dry-run de
verdade, round-trip antes de escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D19007_19"
MARKER2 = "EDU_FIX_D19016_19"

OLD = "    ResetGameStats();\n"
NEW = (
    "    ResetGameStats();\n"
    "    /* %s: D-19-007 - NOVO JOGO zerava as flags (ClearSav1) mas nao "
    "os contadores: zerar os 3 aqui. */\n"
    "    gSaveBlock2Ptr->achvTrainerBattlesWon = 0;\n"
    "    gSaveBlock2Ptr->achvMegaEvolutionsUsed = 0;\n"
    "    gSaveBlock2Ptr->achvShiniesCaught = 0;\n"
    "    /* %s: D-19-016 - save novo 1.9 nunca corre o preenchimento "
    "retroativo: marcar a flag aqui. */\n"
    "    FlagSet(FLAG_ACHV_RETRO_DONE);\n" % (MARKER, MARKER2)
)

REL = "src/new_game.c"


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
    # A ancora tem de estar dentro de NewGameInitData, nao noutra funcao.
    ng = text.find("void NewGameInitData(void)")
    if ng < 0:
        fail("NewGameInitData nao encontrada em %s" % REL)
    pos = text.find(OLD, ng)
    if pos < 0 or text.find(OLD) != pos:
        fail("ancora ResetGameStats() fora do esperado em %s "
             "(tem de ocorrer 1x, dentro de NewGameInitData)" % REL)

    aplicado = (text.count(NEW) == 1 and text.count(MARKER) == 1
                and text.count(MARKER2) == 1)
    pendente = (text.count(OLD) == 1 and text.count(MARKER) == 0
                and text.count(MARKER2) == 0)

    if args.check:
        if aplicado:
            print("SKIP: D-19-007 ja aplicado (3 contadores zerados no "
                  "novo jogo + FLAG_ACHV_RETRO_DONE marcada)")
            return 0
        if pendente:
            print("CHECK: pendente (NewGameInitData sem zerar contadores)")
            return 1
        fail("estado parcial em %s" % REL)
        return 1

    if aplicado:
        print("SKIP: D-19-007 ja aplicado (3 contadores zerados no novo jogo "
          "+ FLAG_ACHV_RETRO_DONE marcada)")
        return 0
    if not pendente:
        fail("estado parcial: ResetGameStats() nao esta no estado esperado "
             "-- nada escrito")

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("mudanca: zerar os 3 contadores em NewGameInitData, apos "
          "ResetGameStats(), e marcar FLAG_ACHV_RETRO_DONE")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD, NEW, 1)
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if new_text.count(MARKER2) != 1:
        fail("auto-verificacao: marcador2 != 1 apos a edicao")
    if new_text.count("gSaveBlock2Ptr->achvTrainerBattlesWon = 0;") != 1:
        fail("auto-verificacao: zeragem != 1 apos a edicao")
    if new_text.replace(NEW, OLD, 1) != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-007 -- 3 contadores zerados no novo jogo + "
          "FLAG_ACHV_RETRO_DONE marcada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
