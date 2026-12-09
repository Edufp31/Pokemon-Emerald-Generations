#!/usr/bin/env python3
"""
apply_fix_rustboro_starter166.py - 1.6.6: conserto da batalha com a
rival em Rustboro (May/Brendan) para os 9 iniciais.

CAUSA RAIZ (mesmo padrao da Rota 103, ja provado la):
`VAR_STARTER_MON` nao vale mais 0-2. Com os 9 iniciais, vale o indice
absoluto 0-8 (src/starter_choose.c:209-222 — 0=Bulbasaur, 1=Charmander,
2=Squirtle, 3=Chikorita, 4=Cyndaquil, 5=Totodile, 6=Treecko, 7=Torchic,
8=Mudkip; confirmado em src/main_menu.c:2274-2285 e
src/battle_setup.c:910). Os dois `switch VAR_STARTER_MON` de Rustboro
(`RustboroCity_EventScript_BattleMay`, data/maps/RustboroCity/
scripts.inc:874, e `RustboroCity_EventScript_BattleBrendan`, :943)
tinham so `case 0/1/2` — com inicial 3-8 nenhum case casava e a
execucao caia no `end`: sem batalha, sem
`FLAG_DEFEATED_RIVAL_RUSTBORO` e sem `VAR_ROUTE104_STATE = 2` — a
rival ficava em Rustboro e o estado da Rota 104 nao avancava.

O QUE ESTE SCRIPT FAZ (somente data/maps/RustboroCity/scripts.inc):
- Acrescenta 6 linhas `case` em cada um dos dois `switch`
  VAR_STARTER_MON (May e Brendan), cobrindo 0-8. Total: 12 linhas
  adicionadas, 0 linhas removidas ou alteradas, nenhum outro arquivo
  tocado, nenhum treinador criado ou alterado.

DECISAO DE DESIGN (mapeamento por vantagem de tipo, reaproveitando os
3 times existentes — logica do vanilla: a rival tem vantagem sobre o
jogador):
- O sufixo do treinador e o INICIAL DO JOGADOR, nao o da rival — medido
  em src/data/trainer_parties.h (times de 2 mons, Lv13 + Lv15, em
  Rustboro; o mon principal e o segundo, com iv 50, Lv15):
    TRAINER_MAY_RUSTBORO_TREECKO  -> sParty_MayRustboroTreecko
      = SPOINK Lv13 + TORCHIC Lv15 (fogo, vantagem sobre grama)
    TRAINER_MAY_RUSTBORO_TORCHIC  -> sParty_MayRustboroTorchic
      = SPOINK Lv13 + MUDKIP Lv15 (agua, vantagem sobre fogo)
    TRAINER_MAY_RUSTBORO_MUDKIP   -> sParty_MayRustboroMudkip
      = SPOINK Lv13 + TREECKO Lv15 (grama, vantagem sobre agua)
  Idem para o Brendan (sParty_BrendanRustboroTreecko=Spoink+Torchic,
  Torchic=Spoink+Mudkip, Mudkip=Spoink+Treecko).
  O SPOINK Lv13 e comum aos 3 times (neutro, nao muda a vantagem);
  o mon principal (Lv15) e o inicial com vantagem sobre o inicial
  do jogador em todos os 6 times.
- Mapeamento aplicado (mesmo nos dois caminhos):
    grama  (0=Bulbasaur, 3=Chikorita, 6=Treecko) -> *BattleMay/BrendanTreecko
      (rival com Torchic)
    fogo   (1=Charmander, 4=Cyndaquil, 7=Torchic) -> *BattleMay/BrendanTorchic
      (rival com Mudkip)
    agua   (2=Squirtle, 5=Totodile, 8=Mudkip)     -> *BattleMay/BrendanMudkip
      (rival com Treecko)
- Os rotulos `*BattleMayTreecko/Torchic/Mudkip` (e os do Brendan)
  foram MANTIDOS com os nomes antigos (que nomeiam o inicial do
  jogador, nao o da rival) para o diff ficar minimo: renomear rotulos
  nao muda comportamento e so aumentaria o risco. Os 3 times
  existentes sao reaproveitados sem nenhuma alteracao — nenhum time
  novo foi criado.
- Apos a batalha o fluxo ja existente e preservado sem mudanca:
  cada `*BattleMay/Brendan*` faz `trainerbattle_no_intro` ->
  `setflag FLAG_DEFEATED_RIVAL_RUSTBORO` ->
  `setvar VAR_ROUTE104_STATE, 2` -> `goto *BrineyHint` -> msgbox
  de dica do Sr. Briney -> `releaseall` -> `end`. Nao ha
  `removeobject` aqui (nem no vanilla): a rival continua em Rustboro
  como NPC de dica apos a derrota; o que destrava o progresso e a
  flag + o VAR_ROUTE104_STATE = 2. Com o case casando para 0-8,
  todo inicial chega la.

O QUE ESTE SCRIPT NAO FAZ (deliberado):
- NAO corrige as outras ocorrencias do mesmo padrao
  (`switch VAR_STARTER_MON` com so case 0-2) — ver
  VERIFICACAO-FIX-RIVAL-ROUTE103-165.md §5. Esta rodada corrige SO
  Rustboro. Vai para a 1.6.6, NAO para a 1.8.
- NAO toca em src/, include/, trainers.h, trainer_parties.h, nem em
  nenhum outro .inc: so 12 linhas `case` em RustboroCity/scripts.inc.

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

SCRIPT_REL = "data/maps/RustboroCity/scripts.inc"

BEFORE_MD5 = "fe356c6c841b12b0f4ef3d47bd31ecae"
AFTER_MD5 = "869478b759399e19760359b5d2cd8629"

# Ancoras exatas (tab + texto). O bloco da May e o do Brendan diferem
# so no prefixo May/Brendan dos rotulos.
MAY_BEFORE = (
    "\tswitch VAR_STARTER_MON\n"
    "\tcase 0, RustboroCity_EventScript_BattleMayTreecko\n"
    "\tcase 1, RustboroCity_EventScript_BattleMayTorchic\n"
    "\tcase 2, RustboroCity_EventScript_BattleMayMudkip\n"
)
MAY_AFTER = (
    "\tswitch VAR_STARTER_MON\n"
    "\tcase 0, RustboroCity_EventScript_BattleMayTreecko\n"
    "\tcase 1, RustboroCity_EventScript_BattleMayTorchic\n"
    "\tcase 2, RustboroCity_EventScript_BattleMayMudkip\n"
    "\tcase 3, RustboroCity_EventScript_BattleMayTreecko\n"
    "\tcase 4, RustboroCity_EventScript_BattleMayTorchic\n"
    "\tcase 5, RustboroCity_EventScript_BattleMayMudkip\n"
    "\tcase 6, RustboroCity_EventScript_BattleMayTreecko\n"
    "\tcase 7, RustboroCity_EventScript_BattleMayTorchic\n"
    "\tcase 8, RustboroCity_EventScript_BattleMayMudkip\n"
)
BRENDAN_BEFORE = MAY_BEFORE.replace("BattleMay", "BattleBrendan")
BRENDAN_AFTER = MAY_AFTER.replace("BattleMay", "BattleBrendan")

# (rotulo do bloco, linhas adicionadas) — para o --dry-run.
ADDED_LINES = (
    ("May", (
        "\tcase 3, RustboroCity_EventScript_BattleMayTreecko",
        "\tcase 4, RustboroCity_EventScript_BattleMayTorchic",
        "\tcase 5, RustboroCity_EventScript_BattleMayMudkip",
        "\tcase 6, RustboroCity_EventScript_BattleMayTreecko",
        "\tcase 7, RustboroCity_EventScript_BattleMayTorchic",
        "\tcase 8, RustboroCity_EventScript_BattleMayMudkip",
    )),
    ("Brendan", (
        "\tcase 3, RustboroCity_EventScript_BattleBrendanTreecko",
        "\tcase 4, RustboroCity_EventScript_BattleBrendanTorchic",
        "\tcase 5, RustboroCity_EventScript_BattleBrendanMudkip",
        "\tcase 6, RustboroCity_EventScript_BattleBrendanTreecko",
        "\tcase 7, RustboroCity_EventScript_BattleBrendanTorchic",
        "\tcase 8, RustboroCity_EventScript_BattleBrendanMudkip",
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
        print("[CHECK OK] RustboroCity/scripts.inc corrigido (2 switches com "
              "cases 0-8, byte-identico ao esperado).")
        return 0
    if actual_md5 == BEFORE_MD5:
        print("[CHECK] RustboroCity/scripts.inc ainda sem o conserto "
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
        description="1.6.6: corrige a batalha com a rival em Rustboro "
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
