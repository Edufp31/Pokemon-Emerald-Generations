#!/usr/bin/env python3
r"""Correcao D-173-005 (ALTO) -- "Sim" num golpe invalido nao arma a Mega (F4-04).

O que estava errado (dossie F4-04): o gancho do ramo A abre a pergunta
antes de qualquer validacao do golpe. O jogador aperta A num golpe com
PP 0, responde Sim (arma megaRequested = 1), o confirm emite a escolha
e o motor a rejeita (BattleScript_SelectingMoveWithNoPP mostra
"There's no PP left for this move!" e volta a escolha de golpe). Nada
limpa o flag nesse caminho: ele so e limpo em HandleAction_UseMove
(que nem roda -- o golpe foi rejeitado na selecao) e, a partir do
passo 451, no early-return de battler ausente e no B da escolha de
golpe -- nenhum dos dois cobre a rejeicao de selecao. Na volta, o
jogador aperta A noutro golpe valido: o gancho ve !megaRequested
falso, nao pergunta, confirma direto e o mon mega-evolui -- numa
escolha que o jogador nunca confirmou com Mega.

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_mega_pergunta_173.py, no gancho do ramo A, a pergunta
so abre quando o golpe pode ser selecionado -- no minimo o caso PP 0,
espelhando o check do motor:
  && gBattleMons[gActiveBattler].pp[gMoveSelectionCursor[gActiveBattler]] != 0
Com PP 0 o A segue o fluxo vanilla (o motor mostra a mensagem de
rejeicao, sem abrir a pergunta e sem armar nada).

Por que so o PP 0 (viabilidade dos demais, conferida no pin ff218fc):
TrySetCantSelectMoveBattleScript (battle_util.c:963-1067) roda no lado
do battle script, DEPOIS do confirm emitido -- ele le o golpe de
gBattleBufferB[gActiveBattler][2], nao do cursor -- entao, na hora do
gancho, gSelectionBattleScripts ainda tem o valor da selecao anterior
(ou NULL): testa-lo no gancho seria ler estado velho. Espelhar cada
condicao inline (Disable / Torment / Taunt / Imprison / Choice)
duplicaria a logica do motor no controller -- e GetImprisonedMovesCount
/ CheckMoveLimitations vivem em battle_util.h, que
battle_controller_player.c NAO inclui (o controller nem chama
CheckMoveLimitations hoje). Alem disso, CheckMoveLimitations marcaria
tambem golpes bloqueados por Encore, que o motor NAO rejeita via
selection script -- usa-lo recusaria alem da conta. E Heal Block nao
tem selection script nenhum naquela funcao (nem em
CheckMoveLimitations): um golpe de cura sob Heal Block e selecionavel,
so a cura falha. Residual honesto: com Torment/Imprison/Choice/Taunt/
Disable, a pergunta ainda pode abrir e o Sim ainda pode ser armado
antes da rejeicao -- o buraco do F4-04 persiste nesses casos; fechar
todos exigiria limpar megaRequested quando um selection script e
atribuido (alternativa (b) do dossiê), decisao do Muzi.

Uso: apply_fix_mega_pergunta_pp_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D173005_173"

PERGUNTA_REL = "scripts/apply_mega_pergunta_173.py"

# Linha do else-if do gancho do ramo A (patch 4 do script da pergunta).
OLD_HOOK = (
    '        "        else if (EduMegaEvolutionAvailable(gActiveBattler) && !gBattleStruct->megaRequested[gActiveBattler])\\n"\n'
)

NEW_HOOK = (
    '        "        // %s: nao abrir a pergunta num golpe sem PP -- o motor\\n"\n'
    '        "        // rejeitaria o golpe (BattleScript_SelectingMoveWithNoPP)\\n"\n'
    '        "        // e voltaria a escolha com megaRequested armado. Com PP 0\\n"\n'
    '        "        // o A segue o fluxo vanilla (mensagem de rejeicao, sem\\n"\n'
    '        "        // abrir a pergunta e sem armar nada). Os demais\\n"\n'
    '        "        // gSelectionBattleScripts nao sao espelhados aqui: ver\\n"\n'
    '        "        // docstring deste script (TrySetCantSelectMoveBattleScript\\n"\n'
    '        "        // roda depois do confirm; o estado seria velho).\\n"\n'
    '        "        else if (EduMegaEvolutionAvailable(gActiveBattler) && !gBattleStruct->megaRequested[gActiveBattler]\\n"\n'
    '        "            && gBattleMons[gActiveBattler].pp[gMoveSelectionCursor[gActiveBattler]] != 0)\\n"\n'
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
    aplicado = (
        text.count(MARKER) == 1
        and text.count(NEW_HOOK) == 1
        and text.count(OLD_HOOK) == 0
    )
    pendente = (
        text.count(MARKER) == 0
        and text.count(OLD_HOOK) == 1
        and text.count(NEW_HOOK) == 0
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
            print("SKIP: D-173-005 ja aplicado (gancho recusa PP 0)")
            return 0
        if pendente:
            print("CHECK: pendente (gancho abre a pergunta sem checar PP)")
            return 1
        fail("estado parcial em %s" % PERGUNTA_REL)
        return 1

    if aplicado:
        print("SKIP: D-173-005 ja aplicado (gancho recusa PP 0)")
        return 0
    if not pendente:
        fail("estado parcial: esperava o else-if do gancho 1x em %s -- "
             "nada escrito" % PERGUNTA_REL)

    print("mudanca: gancho do ramo A exige PP > 0 no golpe do cursor "
          "antes de abrir a pergunta")
    print("sha256 antes (%s): %s" % (PERGUNTA_REL, sha256(repo + "/" + PERGUNTA_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD_HOOK, NEW_HOOK, 1)

    # Auto-verificacao antes de escrever.
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if new_text.count(NEW_HOOK) != 1:
        fail("auto-verificacao: texto novo != 1 apos a edicao")
    if OLD_HOOK in new_text:
        fail("auto-verificacao: texto antigo restou")
    # Round-trip: reverter reproduz o original.
    if new_text.replace(NEW_HOOK, OLD_HOOK, 1) != text:
        fail("auto-verificacao: round-trip divergiu em %s" % PERGUNTA_REL)

    with open(repo + "/" + PERGUNTA_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (PERGUNTA_REL, sha256(repo + "/" + PERGUNTA_REL)))
    print("APLICADO: D-173-005 -- pergunta da Mega recusa golpe sem PP")
    return 0


if __name__ == "__main__":
    sys.exit(main())
