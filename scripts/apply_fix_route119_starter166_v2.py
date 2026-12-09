#!/usr/bin/env python3
"""
apply_fix_route119_starter166_v2.py - 1.6.6: conserto do travamento da
historia na Rota 119 (May/Brendan).

v2 (2026-12-09): corrige os md5 de pre/pós-validacao. A v1 falhou na CI
(run 48425713881, passo 118) porque o BEFORE_MD5 dela (02c40c43...)
descrevia o estado da cadeia LOCAL, que a CI nunca produz. Causa raiz
medida: o TSV do repo ja contem as correcoes do item 10 para as duas
strings da Rota 119 ("FLY", nao "VOAR"), entao na CI a traducao ja
produz o texto corrigido e o passo do item 10 da SKIP nas duas; a base
local foi construida com um TSV mais antigo ("VOAR"), e o item 10 la
fez VOAR->FLY com o proprio renderizador. A unica diferenca entre o
estado da CI (1501ed22...) e o estado local (02c40c43...) e a quebra
de linha .string em Route119_Text_BrendanExplainFly ("eu tenho que
seguir em\\n" + "frente.$" vs "eu tenho que seguir em frente.$" numa
so linha) — o texto juntado e IDENTICO, mesmas palavras e mesmos
codigos de controle. Diferenca benigna: so os md5 mudam. BEFORE_MD5 e
AFTER_MD5 novos foram medidos no estado da CI reproduzido localmente
(pin pristino + traducao com os TSVs do repo + item 10). A v1 fica
intacta ao lado, fora de uso na cadeia.

CAUSA RAIZ (diagnostico ja feito, nao re-investigado aqui):
`VAR_STARTER_MON` nao vale mais 0-2. Com os 9 iniciais, vale o indice
absoluto 0-8 (src/starter_choose.c:209-222 — 0=Bulbasaur, 1=Charmander,
2=Squirtle, 3=Chikorita, 4=Cyndaquil, 5=Totodile, 6=Treecko, 7=Torchic,
8=Mudkip; confirmado em src/main_menu.c:2274-2285 e
src/battle_setup.c:910). O script `Route119_EventScript_BattleMay`
(data/maps/Route119/scripts.inc:95-100) tinha `switch VAR_STARTER_MON`
com so `case 0/1/2` — com inicial 3-8 nenhum case casava e a execucao
caia no `end`: sem batalha, sem HM Fly, a rival continuava no mapa e
o Scott nunca chegava — progresso da historia travado. O mesmo valia
para o Brendan (linhas 125-130).

O QUE ESTE SCRIPT FAZ (somente data/maps/Route119/scripts.inc):
- Acrescenta 6 linhas `case` em cada um dos dois `switch`
  VAR_STARTER_MON (May e Brendan), cobrindo 0-8. Total: 12 linhas
  adicionadas, 0 linhas removidas ou alteradas, nenhum outro arquivo
  tocado, nenhum treinador criado ou alterado.

DECISAO DE DESIGN (mapeamento por vantagem de tipo, reaproveitando os
3 times existentes — logica do vanilla: a rival tem vantagem sobre o
jogador):
- O sufixo do treinador e o INICIAL DO JOGADOR, nao o da rival — medido
  em src/data/trainer_parties.h (times de 4 mons, Lv33-35, Rota 119;
  o mon principal e o ultimo, Lv35, o inicial evoluido da rival):
    TRAINER_MAY_ROUTE_119_TREECKO  -> party sParty_MayRoute119Treecko
      = Grumpig 34, Kecleon 33, Wailmer 33, COMBUSKEN 35
        (fogo, vantagem sobre grama)
    TRAINER_MAY_ROUTE_119_TORCHIC  -> party sParty_MayRoute119Torchic
      = Grumpig 34, Kecleon 33, Breloom 33, MARSHTOMP 35
        (agua, vantagem sobre fogo)
    TRAINER_MAY_ROUTE_119_MUDKIP   -> party sParty_MayRoute119Mudkip
      = Grumpig 34, Kecleon 33, Torkoal 33, GROVYLE 35
        (grama, vantagem sobre agua)
  Idem para o Brendan (parties identicas as da May, mon a mon e level
  a level: sParty_BrendanRoute119Treecko=Combusken 35,
  Torchic=Marshtomp 35, Mudkip=Grovyle 35).
- Mapeamento aplicado (mesmo nos dois caminhos):
    grama  (0=Bulbasaur, 3=Chikorita, 6=Treecko) -> *BattleMayTreecko
      (rival com Combusken)
    fogo   (1=Charmander, 4=Cyndaquil, 7=Torchic) -> *BattleMayTorchic
      (rival com Marshtomp)
    agua   (2=Squirtle, 5=Totodile, 8=Mudkip)     -> *BattleMayMudkip
      (rival com Grovyle)
- Os rotulos `*BattleMayTreecko/Torchic/Mudkip` (e os do Brendan)
  foram MANTIDOS com os nomes antigos (que nomeiam o inicial do
  jogador, nao o da rival) para o diff ficar minimo: renomear rotulos
  nao muda comportamento e so aumentaria o risco. Os 3 times
  existentes sao reaproveitados sem nenhuma alteracao — nenhum time
  novo foi criado.
- Apos a batalha o fluxo ja existente e preservado sem mudanca:
  Start*Battle* -> trainerbattle_no_intro -> goto DefeatedMay/
  DefeatedBrendan -> msgbox -> call GiveFlyHM (giveitem ITEM_HM_FLY,
  setflag FLAG_RECEIVED_HM_FLY) -> msgbox -> goto
  RivalExitScottArrive (closemessage, removeobject LOCALID_RIVAL,
  setvar VAR_ROUTE119_STATE=1, chegada do Scott com
  addvar VAR_SCOTT_STATE, 1, releaseall, end).

O QUE ESTE SCRIPT NAO FAZ (deliberado):
- NAO corrige as outras 13 ocorrencias do mesmo padrao
  (`switch VAR_STARTER_MON` com so case 0-2) — ver
  VERIFICACAO-FIX-RIVAL-ROUTE103-165.md §5. Esta rodada corrige SO a
  Rota 119. (Eram 17 no total na cadeia; 2 foram as da Rota 103,
  corrigidas na 1.6.5; restam 15, das quais 2 sao as daqui.)
- NAO toca em src/, include/, trainers.h, trainer_parties.h, nem em
  nenhum outro .inc: so 12 linhas `case` em Route119/scripts.inc.

PRE-CONDICAO (fail-high): o arquivo tem que conter exatamente os dois
blocos ANTES (3 cases cada) ou exatamente os dois blocos DEPOIS
(9 cases cada). Qualquer outro conteudo aborta sem escrever nada.
Se ja estiver corrigido, a aplicacao e no-op (exit 0).

Suporta:
  - --dry-run: mostra as 12 linhas que seriam adicionadas sem escrever.
  - --check: verifica se o arquivo ja esta corrigido (exit 0) ou lista
    o que falta/difere (exit 1).
  - Aplicacao padrao: pre-valida tudo (md5 do arquivo + as 2 ancoras
    ANTES) ANTES de escrever qualquer coisa, escreve e confere o md5
    pos-escrita.
- Idempotente: segunda execucao e no-op (exit 0).
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import sys

SCRIPT_REL = "data/maps/Route119/scripts.inc"

BEFORE_MD5 = "1501ed22b4c893c4729fa9f3304dafba"
AFTER_MD5 = "15afe93a4fe27a9813635bdd392bcc81"

# Ancoras exatas (tab + texto). O bloco da May e o do Brendan diferem
# so no prefixo May/Brendan dos rotulos.
MAY_BEFORE = (
    "\tswitch VAR_STARTER_MON\n"
    "\tcase 0, Route119_EventScript_BattleMayTreecko\n"
    "\tcase 1, Route119_EventScript_BattleMayTorchic\n"
    "\tcase 2, Route119_EventScript_BattleMayMudkip\n"
)
MAY_AFTER = (
    "\tswitch VAR_STARTER_MON\n"
    "\tcase 0, Route119_EventScript_BattleMayTreecko\n"
    "\tcase 1, Route119_EventScript_BattleMayTorchic\n"
    "\tcase 2, Route119_EventScript_BattleMayMudkip\n"
    "\tcase 3, Route119_EventScript_BattleMayTreecko\n"
    "\tcase 4, Route119_EventScript_BattleMayTorchic\n"
    "\tcase 5, Route119_EventScript_BattleMayMudkip\n"
    "\tcase 6, Route119_EventScript_BattleMayTreecko\n"
    "\tcase 7, Route119_EventScript_BattleMayTorchic\n"
    "\tcase 8, Route119_EventScript_BattleMayMudkip\n"
)
BRENDAN_BEFORE = MAY_BEFORE.replace("BattleMay", "BattleBrendan")
BRENDAN_AFTER = MAY_AFTER.replace("BattleMay", "BattleBrendan")

# (rotulo do bloco, linhas adicionadas) — para o --dry-run.
ADDED_LINES = (
    ("May", (
        "\tcase 3, Route119_EventScript_BattleMayTreecko",
        "\tcase 4, Route119_EventScript_BattleMayTorchic",
        "\tcase 5, Route119_EventScript_BattleMayMudkip",
        "\tcase 6, Route119_EventScript_BattleMayTreecko",
        "\tcase 7, Route119_EventScript_BattleMayTorchic",
        "\tcase 8, Route119_EventScript_BattleMayMudkip",
    )),
    ("Brendan", (
        "\tcase 3, Route119_EventScript_BattleBrendanTreecko",
        "\tcase 4, Route119_EventScript_BattleBrendanTorchic",
        "\tcase 5, Route119_EventScript_BattleBrendanMudkip",
        "\tcase 6, Route119_EventScript_BattleBrendanTreecko",
        "\tcase 7, Route119_EventScript_BattleBrendanTorchic",
        "\tcase 8, Route119_EventScript_BattleBrendanMudkip",
    )),
)


def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def cmd_check(root: Path) -> int:
    dest = root / SCRIPT_REL
    if not dest.exists():
        print(f"[FALTANDO] {SCRIPT_REL}", file=sys.stderr)
        return 1
    data = dest.read_bytes()
    actual_md5 = md5_bytes(data)
    if actual_md5 == AFTER_MD5:
        print("[CHECK OK] Route119/scripts.inc corrigido (2 switches com "
              "cases 0-8, byte-identico ao esperado).")
        return 0
    if actual_md5 == BEFORE_MD5:
        print("[CHECK] Route119/scripts.inc ainda sem o conserto "
              "(2 switches com so cases 0-2).", file=sys.stderr)
        return 1
    print(
        f"[DIVERGENTE] {SCRIPT_REL} (atual={actual_md5}, esperado corrigido="
        f"{AFTER_MD5} ou sem conserto={BEFORE_MD5})",
        file=sys.stderr,
    )
    return 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    dest = root / SCRIPT_REL
    if not dest.exists():
        print(f"[ERRO] Arquivo ausente: {SCRIPT_REL}", file=sys.stderr)
        return 1
    text = dest.read_text(encoding="utf-8")
    actual_md5 = md5_bytes(text.encode("utf-8"))
    if actual_md5 == AFTER_MD5:
        print("[OK] Conserto ja aplicado (no-op, 0 linhas alteradas).")
        return 0
    # Pre-validacao total ANTES de qualquer escrita (fail-high).
    if actual_md5 != BEFORE_MD5:
        print(
            f"[ERRO] Arquivo com conteudo inesperado: {SCRIPT_REL} "
            f"(atual={actual_md5}, esperado sem conserto={BEFORE_MD5}). "
            "Abortando sem escrever nada.",
            file=sys.stderr,
        )
        return 1
    for name, before in (("May", MAY_BEFORE), ("Brendan", BRENDAN_BEFORE)):
        if text.count(before) != 1:
            print(
                f"[ERRO] Ancora {name} ANTES encontrada "
                f"{text.count(before)}x (esperado 1x). Abortando sem "
                "escrever nada.",
                file=sys.stderr,
            )
            return 1
    if text.count(MAY_AFTER) != 0 or text.count(BRENDAN_AFTER) != 0:
        print("[ERRO] Bloco DEPOIS ja presente em arquivo com md5 ANTES. "
              "Abortando sem escrever nada.", file=sys.stderr)
        return 1

    if dry_run:
        for name, lines in ADDED_LINES:
            for line in lines:
                print(f"[DRY-RUN] {name}: +{line}")
        print("[DRY-RUN OK] 12 linha(s) seriam adicionadas, 0 escritas.")
        return 0

    new_text = text.replace(MAY_BEFORE, MAY_AFTER).replace(
        BRENDAN_BEFORE, BRENDAN_AFTER
    )
    dest.write_text(new_text, encoding="utf-8")
    written_md5 = md5_bytes(dest.read_bytes())
    if written_md5 != AFTER_MD5:
        print(
            f"[ERRO] Falha na verificacao pos-escrita em {dest}: "
            f"md5={written_md5}, esperado={AFTER_MD5}",
            file=sys.stderr,
        )
        return 1
    print(f"[OK] 12 linha(s) adicionada(s) e verificadas (md5={AFTER_MD5}).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="1.6.6: corrige o travamento da historia na Rota 119 "
                    "(switch VAR_STARTER_MON 0-2 -> 0-8, May e Brendan)."
    )
    parser.add_argument("--root", type=Path, default=Path("."),
                        help="Raiz da arvore (padrao: diretorio atual).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Mostra as 12 linhas que seriam adicionadas "
                             "sem escrever.")
    parser.add_argument("--check", action="store_true",
                        help="Verifica se o arquivo ja esta corrigido.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
