#!/usr/bin/env python3
r"""Correcao D-19-016 (MEDIO) -- guarda do retroativo passa a usar so a flag.

O que estava errado (dossie D-19-016, SM-05): a guarda
"if (gSaveBlock2Ptr->achvTrainerBattlesWon == 0)" confunde "save
antigo que nunca contou" com "save novo com 0 vitorias". Num save
novo 1.9, GAME_STAT_TRAINER_BATTLES ja conta batalhas INICIADAS
(DoTrainerBattle incrementa no inicio, battle_setup.c:901, incluindo
derrotas e rematches). Se o jogador perder batalhas antes do primeiro
Continue+save, o scan preenche o contador de vitorias com batalhas
iniciadas -- vitorias fantasmas. A flag FLAG_ACHV_RETRO_DONE (0x2AE)
ja existe e e posta no fim do scan; ela sozinha basta como guarda.

O que faz (correcao no script gerador): em
scripts/apply_conquistas_contadores_19.py, no bloco do preenchimento
retroativo, troca a guarda por "if (!FlagGet(FLAG_ACHV_RETRO_DONE))"
e atualiza o comentario; atualiza tambem a entrada correspondente em
APPLIED_SIGNS (o script da C2 verifica o proprio estado aplicado).
Em save antigo real (1.6.5/1.7) o contador comeca em 0 e a flag
limpa, entao o comportamento para saves antigos nao muda.

RESSALVA (registada para o Muzi decidir): a flag sozinha nao
distingue save antigo de save novo -- os dois comecam com a flag
limpa. No primeiro Continue de um save novo 1.9 o preenchimento
ainda corre e copia batalhas INICIADAS para o contador de vitorias;
e, se o jogador ja venceu batalhas antes do primeiro Continue, o
preenchimento passa a SOBRESCREVER vitorias contadas ao vivo (caso
que a guarda antiga, == 0, pulava corretamente). O conserto completo
exigiria um marcador de versao do save (ou nao preencher em saves
criados pela 1.9). Este script aplica a guarda prescrita no dossie;
a decisao do conserto completo fica com o Muzi/Edu.

Uso: apply_fix_guarda_retroativo_19.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high, idempotente (2a = SKIP), --dry-run de verdade,
round-trip antes de escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

REL = "scripts/apply_conquistas_contadores_19.py"

OLD_BLOCK = (
    '     "    // -- nao existe estatistica de vitorias no jogo. A guarda\\n"\n'
    '     "    // (so preenche se o contador esta em 0) distingue um save\\n"\n'
    '     "    // antigo (contador zerado, nunca contou) de um save novo (que\\n"\n'
    '     "    // ja conta vitorias desde a C2 e nao deve ser sobrescrito).\\n"\n'
    '     "    // Mega e shiny NAO tem registro persistente: comecam em 0 e so\\n"\n'
    '     "    // contam daqui para frente (ver VERIFICACAO-C2.md).\\n"\n'
    '     "    if (gSaveBlock2Ptr->achvTrainerBattlesWon == 0)\\n"\n'
)
NEW_BLOCK = (
    '     "    // -- nao existe estatistica de vitorias no jogo. A guarda e a\\n"\n'
    '     "    // flag FLAG_ACHV_RETRO_DONE (D-19-016): o scan e 1x por save e\\n"\n'
    '     "    // a flag, posta no fim do scan, basta como guarda -- a guarda\\n"\n'
    '     "    // antiga (contador == 0) confundia save antigo (nunca contou)\\n"\n'
    '     "    // com save novo 1.9 com 0 vitorias. Mega e shiny NAO tem registro\\n"\n'
    '     "    // persistente: comecam em 0 e so contam daqui para frente\\n"\n'
    '     "    // (ver VERIFICACAO-C2.md).\\n"\n'
    '     "    if (!FlagGet(FLAG_ACHV_RETRO_DONE))\\n"\n'
)
OLD_SIGN = '    ("src/achievements.c", "if (gSaveBlock2Ptr->achvTrainerBattlesWon == 0)", 1),'
NEW_SIGN = '    ("src/achievements.c", "if (!FlagGet(FLAG_ACHV_RETRO_DONE))", 1),'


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
    aplicado = (text.count(NEW_BLOCK) == 1 and text.count(OLD_BLOCK) == 0
                and text.count(NEW_SIGN) == 1 and text.count(OLD_SIGN) == 0)
    pendente = (text.count(OLD_BLOCK) == 1 and text.count(NEW_BLOCK) == 0
                and text.count(OLD_SIGN) == 1 and text.count(NEW_SIGN) == 0)

    if args.check:
        if aplicado:
            print("SKIP: D-19-016 ja aplicado (guarda FLAG_ACHV_RETRO_DONE)")
            return 0
        if pendente:
            print("CHECK: pendente (guarda achvTrainerBattlesWon == 0)")
            return 1
        fail("estado parcial em %s" % REL)
        return 1

    if aplicado:
        print("SKIP: D-19-016 ja aplicado (guarda FLAG_ACHV_RETRO_DONE)")
        return 0
    if not pendente:
        fail("estado parcial: o bloco do retroativo nao esta no estado "
             "esperado -- nada escrito")

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("mudanca: guarda do retroativo passa a !FlagGet(FLAG_ACHV_RETRO_DONE)")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD_BLOCK, NEW_BLOCK, 1)
    new_text = new_text.replace(OLD_SIGN, NEW_SIGN, 1)
    if (new_text.count(NEW_BLOCK) != 1 or new_text.count(OLD_BLOCK) != 0
            or new_text.count(NEW_SIGN) != 1 or new_text.count(OLD_SIGN) != 0):
        fail("auto-verificacao: guarda fora do esperado apos a edicao")
    rt = new_text.replace(NEW_BLOCK, OLD_BLOCK, 1).replace(NEW_SIGN, OLD_SIGN, 1)
    if rt != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-016 -- guarda do retroativo usa FLAG_ACHV_RETRO_DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
