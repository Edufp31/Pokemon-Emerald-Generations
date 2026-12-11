#!/usr/bin/env python3
r"""Correcao D-173-020 (BAIXO) -- dinheiro do Adm nao zera acima do teto (F4-07).

O que estava errado (dossie F4-07): com o hook do RemoveMoney, toSet
volta a 999999 e a deducao normal roda. Se toSub > 999999 numa unica
chamada, a guarda (if (toSet < toSub) toSet = 0;) zera o saldo em vez
de manter o "infinito" -- o proximo purchase refaz o refill, entao e
so um ciclo de display em P0, sem underflow (u32 protegido). Hoje e
inalcancavel: o maior custo total de uma transacao e 99x P10000 (pedra
Mega) = P990000 < P999999 (loja: shop.c:1135, RemoveMoney(&money,
sShopData->totalCost)); scripts usam valores pequenos (50-500). So
morderia se um item/preco futuro passar de P10101 por unidade em
compra de 99, ou um removemoney com valor alto.

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_adm_infinite_money_173.py, no hook do RemoveMoney,
depois do refill, limitar a deducao -- se toSub > MAX_MONEY,
toSub = MAX_MONEY (compra "gratis" no teto, nunca zera). A declaracao
de toSub e parametro, entao nao ha problema C89.

Uso: apply_fix_adm_teto_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D173020_173"

ADM_REL = "scripts/apply_adm_infinite_money_173.py"

# Hook do RemoveMoney (patch 3 do script do Adm). A ancora inclui o
# SetMoney + toSet, que so existem neste hook (o de IsEnoughMoney
# retorna TRUE, sem refill).
OLD_HOOK = (
    '        "    if (FlagGet(FLAG_ADM_PROFILE_TEST))\\n"\n'
    '        "    {\\n"\n'
    '        "        SetMoney(moneyPtr, MAX_MONEY);\\n"\n'
    '        "        toSet = MAX_MONEY;\\n"\n'
    '        "    }\\n"\n'
)

NEW_HOOK = (
    '        "    if (FlagGet(FLAG_ADM_PROFILE_TEST))\\n"\n'
    '        "    {\\n"\n'
    '        "        SetMoney(moneyPtr, MAX_MONEY);\\n"\n'
    '        "        toSet = MAX_MONEY;\\n"\n'
    '        "        // %s: compra acima do teto fica \\"gratis\\" no teto:\\n"\n'
    '        "        // sem isto, toSub > MAX_MONEY zeraria o saldo na\\n"\n'
    '        "        // guarda abaixo (toSet < toSub -> 0).\\n"\n'
    '        "        if (toSub > MAX_MONEY)\\n"\n'
    '        "            toSub = MAX_MONEY;\\n"\n'
    '        "    }\\n"\n'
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
    text = read_text(repo + "/" + ADM_REL)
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
            print("SKIP: D-173-020 ja aplicado (teto do Adm blindado)")
            return 0
        if pendente:
            print("CHECK: pendente (RemoveMoney pode zerar acima de P999999)")
            return 1
        fail("estado parcial em %s" % ADM_REL)
        return 1

    if aplicado:
        print("SKIP: D-173-020 ja aplicado (teto do Adm blindado)")
        return 0
    if not pendente:
        fail("estado parcial: esperava o hook do RemoveMoney 1x em %s -- "
             "nada escrito" % ADM_REL)

    print("mudanca: hook do RemoveMoney limita toSub a MAX_MONEY")
    print("sha256 antes (%s): %s" % (ADM_REL, sha256(repo + "/" + ADM_REL)))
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
        fail("auto-verificacao: round-trip divergiu em %s" % ADM_REL)

    with open(repo + "/" + ADM_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (ADM_REL, sha256(repo + "/" + ADM_REL)))
    print("APLICADO: D-173-020 -- teto do Adm blindado (compra gratis no teto)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
