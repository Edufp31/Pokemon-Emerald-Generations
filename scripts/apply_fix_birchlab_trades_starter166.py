#!/usr/bin/env python3
"""
apply_fix_birchlab_trades_starter166.py - 1.6.6: conserto das trocas
pos-jogo com a rival no Laboratorio do Birch
(LittlerootTown_ProfessorBirchsLab).

CAUSA RAIZ (medida, nao herdada):
`VAR_STARTER_MON` nao vale mais 0-2. Com os 9 iniciais, vale o indice
absoluto 0-8 (src/starter_choose.c:209-222 — 0=Bulbasaur, 1=Charmander,
2=Squirtle, 3=Chikorita, 4=Cyndaquil, 5=Totodile, 6=Treecko, 7=Torchic,
8=Mudkip; setado em src/battle_setup.c:910). Os 4 `switch
VAR_STARTER_MON` do laboratorio tinham so `case 0/1/2` — e os 3 cases
existentes ainda apontavam para as trocas dos 3 iniciais de Hoenn:

  1. PROBLEMA DUPLO. (a) Cases 0-2 apontam para as trocas
     TREECKO/TORCHIC/MUDKIP: com Bulbasaur (=0) o jogo ofereceria a
     troca certa por tipo (Torchic) mas pediria um TREECKO em troca —
     troca errada. (b) Com inicial 3-8 nenhum case casa e, como NAO ha
     `end` apos os cases, a execucao cai no switch seguinte e depois
     em `MayStarterTreecko1`, oferecendo `INGAME_TRADE_TORCHIC_MAY_
     TREECKO` (troca 1) / `INGAME_TRADE_MUDKIP_MAY_TREECKO` (troca 2)
     seja qual for o inicial — e QUEIMA a flag da troca
     (`FLAG_RIVAL_TRADE_1_COMPLETED` / `_2_COMPLETED`) via
     `ChoseTradeMon(2)`.

  2. A TABELA SO TEM TROCAS PARA HOENN. `sIngameTrades`
     (src/data/trade.h) so tem as 12 combinacoes
     oferecido x pedido x rival entre os 3 iniciais de Hoenn
     (IDs 4-15). Para os 6 iniciais de Kanto/Johto nao existe nenhuma
     entrada: nem constante, nem dados. Por isso este conserto CRIA as
     24 entradas que faltam (IDs 19-42) em
     `include/constants/trade.h` + `src/data/trade.h`, alem de corrigir
     os 4 switches e criar os 24 rotulos de troca e os 6 textos
     `PleaseBeGoodToMy*` que faltam em `scripts.inc`.

DECISAO DE DESIGN (logica do vanilla, estendida por tipo — igual a
Rota 103): a rival oferece os dois iniciais de Hoenn que o jogador NAO
escolheu, um por troca. Troca 1 oferece o inicial com vantagem de tipo
sobre o inicial do jogador; troca 2 oferece o terceiro inicial. Nas
duas trocas ela pede um exemplar da especie do inicial do jogador
(igual ao vanilla, que pede TREECKO/TORCHIC/MUDKIP conforme o inicial):

  tipo do inicial do jogador -> troca 1 (oferece) / troca 2 (oferece)
  grama  (0=Bulbasaur, 3=Chikorita, 6=Treecko) -> TORCHIC / MUDKIP
  fogo   (1=Charmander, 4=Cyndaquil, 7=Torchic) -> MUDKIP / TREECKO
  agua   (2=Squirtle, 5=Totodile, 8=Mudkip)     -> TREECKO / TORCHIC

  pedido nas duas trocas = especie do inicial do jogador.
  Os 3 rotulos antigos (Treecko/Torchic/Mudkip) sao REAPROVEITADOS nos
  cases 6/7/8 (iniciais de Hoenn) e os cases 0-2 sao REAPONTADOS para
  os rotulos novos (Bulbasaur/Charmander/Squirtle). Os 12 rotulos
  antigos continuam existindo e sendo usados — nada deles muda.

  Entradas novas de troca: copia exata do template da especie
  OFERECIDA ja existente (nickname, ivs, abilityNum 0, otId 42424,
  conditions {5,5,5,30,5}, personality 0x7F, heldItem ITEM_NONE,
  mailNum -1, sheen 10), mudando so otName/otGender (rival) e
  requestedSpecies (inicial do jogador). IDs 19-42, ANEXADOS apos
  INGAME_TRADE_LOUDRED (18) — nenhum ID existente e renumerado.
  Textos novos `PleaseBeGoodToMy*`: mesmo template dos 3 existentes,
  com o nome da especie na propria linha (linhas <= 24 caracteres;
  o maior `.string` do arquivo tem 30, e "Vou garantir que este
  BULBASAUR" teria 31).

  Terminador de cada switch: `release` + `end` apos os cases. Com
  0-8 cobertos ele e inalcançavel em jogo normal; se um dia for
  alcançado (VAR fora de 0-8), o jogador e liberado e o script
  termina limpo, sem queimar flag — mesmo comportamento de
  `DeclineTrade`. Detalhe do vanilla preservado: os blocos
  `BrendanStarterMudkip1/2` nao tem o `goto ChoseTradeMon(2)` final
  (caem direto no rotulo seguinte); o conserto nao toca nisso.

O QUE ESTE SCRIPT FAZ (3 arquivos, nada mais):
- data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc:
  4 switches reescritos (cases 0-8 + release + end), 24 rotulos novos
  de troca (12 por troca), 6 textos novos. +248 linhas, 12 linhas
  reapontadas (cases 0-2 dos 4 switches), 0 removidas.
- include/constants/trade.h: +24 #defines (IDs 19-42).
- src/data/trade.h: +24 entradas em sIngameTrades (408 linhas).

O QUE ESTE SCRIPT NAO FAZ (deliberado):
- NAO toca em nenhum outro mapa, .c, ou flag; NAO muda saves
  (nenhum campo de save e tocado; IDs de troca nao sao salvos).
- NAO resolve a 2a troca exigir um SEGUNDO exemplar do inicial do
  jogador (o jogador precisa capturar outro — mesma exigencia do
  vanilla, que pede um segundo Treecko/Torchic/Mudkip). Ver o
  relatorio de verificacao.

PRE-CONDICAO (fail-high): cada arquivo tem que conter exatamente os
blocos ANTES ou exatamente os blocos DEPOIS. Qualquer outro conteudo
aborta sem escrever nada. Se ja estiver corrigido, a aplicacao e
no-op (exit 0).

Suporta:
  - --dry-run: mostra o que seria adicionado/alterado sem escrever.
  - --check: verifica se os 3 arquivos ja estao corrigidos (exit 0)
    ou lista o que falta/difere (exit 1).
  - Aplicacao padrao: pre-valida tudo (md5 dos 3 arquivos + todas as
    ancoras ANTES) ANTES de escrever qualquer coisa, escreve e confere
    o md5 pos-escrita de cada arquivo.
- Idempotente: segunda execucao e no-op (exit 0).
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import sys

# ---------------------------------------------------------------------------
# Arquivos-alvo (relativos a --root) e md5 medidos do arquivo real.
# ---------------------------------------------------------------------------
FILES = (
    "data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc",
    "include/constants/trade.h",
    "src/data/trade.h",
)

BEFORE_MD5 = {
    "data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc":
        "60878b5d72dee6a735c8f588c2e715f0",
    "include/constants/trade.h":
        "4115bb8d07118b59c58be02326f0e900",
    "src/data/trade.h":
        "247ec7903b8fe4862c6d30426e397a80",
}

AFTER_MD5 = {
    "data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc":
        "18fcc2bb4e7e5554cb70a659dbc055b3",
    "include/constants/trade.h":
        "b49eac6220766e027784f102c101013a",
    "src/data/trade.h":
        "de52b8593a98c9565b532522c11ca42e",
}

# ---------------------------------------------------------------------------
# Tabelas de design (ver docstring). Indice do inicial -> (especie, tipo).
# ---------------------------------------------------------------------------
# (indice, especie, tipo) — indices 0-5 sao os 6 iniciais novos; 6-8 sao
# Hoenn e reaproveitam os rotulos/trocas ja existentes.
NEW_STARTERS = (
    (0, "BULBASAUR", "grama"),
    (1, "CHARMANDER", "fogo"),
    (2, "SQUIRTLE", "agua"),
    (3, "CHIKORITA", "grama"),
    (4, "CYNDAQUIL", "fogo"),
    (5, "TOTODILE", "agua"),
)

# Rotulos antigos, por indice 6-8 (iniciais de Hoenn, reaproveitados).
OLD_LABEL_SPECIES = {6: "Treecko", 7: "Torchic", 8: "Mudkip"}

# Tipo -> (oferecido na troca 1, oferecido na troca 2).
OFFER_BY_TYPE = {
    "grama": ("TORCHIC", "MUDKIP"),
    "fogo": ("MUDKIP", "TREECKO"),
    "agua": ("TREECKO", "TORCHIC"),
}

# Template da especie OFERECIDA (copia exata das entradas existentes).
OFFER_TEMPLATE = {
    "TORCHIC": "{13, 15, 13, 13, 15, 13}",
    "MUDKIP": "{15, 15, 13, 13, 13, 13}",
    "TREECKO": "{13, 13, 13, 15, 15, 13}",
}

RIVALS = ("May", "Brendan")

# Ordem dos IDs novos (19-42): por indice do inicial (0-5), troca 1
# antes da 2, May antes de Brendan.
# (indice, especie, troca, rival) -> (oferecido, id)
NEW_TRADES = []
_next_id = 19
for _idx, _sp, _tipo in NEW_STARTERS:
    for _trade in (1, 2):
        _offered = OFFER_BY_TYPE[_tipo][_trade - 1]
        for _rival in RIVALS:
            NEW_TRADES.append((_idx, _sp, _trade, _rival, _offered,
                               _next_id))
            _next_id += 1

PREFIX = "LittlerootTown_ProfessorBirchsLab"


def _label(rival: str, species_title: str, trade: int) -> str:
    return (f"{PREFIX}_EventScript_{rival}Starter{species_title}"
            f"{trade}")


def _trade_const(offered: str, rival: str, species: str) -> str:
    return f"INGAME_TRADE_{offered}_{rival.upper()}_{species}"


# ---------------------------------------------------------------------------
# Ancoras ANTES (literais, com tabs) — scripts.inc.
# ---------------------------------------------------------------------------
def _switch_before(rival: str, trade: int) -> str:
    old = ("Treecko", "Torchic", "Mudkip")
    lines = [f"{PREFIX}_EventScript_{rival}Starter{trade}::",
             "\tswitch VAR_STARTER_MON"]
    for i, sp in enumerate(old):
        lines.append(f"\tcase {i}, {_label(rival, sp, trade)}")
    return "\n".join(lines) + "\n"


def _switch_after(rival: str, trade: int) -> str:
    # Cases 0-8 em ordem de indice; 0-5 rotulos novos, 6-8 reaproveitados.
    lines = [f"{PREFIX}_EventScript_{rival}Starter{trade}::",
             "\tswitch VAR_STARTER_MON"]
    for idx, sp, _tipo in NEW_STARTERS:
        lines.append(f"\tcase {idx}, "
                     f"{_label(rival, sp.title(), trade)}")
    for idx in (6, 7, 8):
        lines.append(f"\tcase {idx}, "
                     f"{_label(rival, OLD_LABEL_SPECIES[idx], trade)}")
    lines.append("\trelease")
    lines.append("\tend")
    return "\n".join(lines) + "\n"


def _trade_label_block(rival: str, species: str, trade: int,
                       offered: str) -> str:
    chose = ("ChoseTradeMon" if trade == 1 else "ChoseTradeMon2")
    const = _trade_const(offered, rival, species)
    return (
        f"{_label(rival, species.title(), trade)}::\n"
        f"\tsetvar VAR_0x8008, {const}\n"
        f"\tcall {PREFIX}_EventScript_DoTrade{trade}\n"
        f"\tlockall\n"
        f"\tmsgbox {PREFIX}_Text_PleaseBeGoodToMy{species.title()}, "
        f"MSGBOX_DEFAULT\n"
        f"\tgoto {PREFIX}_EventScript_{chose}\n"
    )


def _labels_anchor(rival: str, trade: int) -> str:
    # Bloco antigo do Brendan/Mudkip (ultimo rotulo de cada troca).
    # NOTA: no vanilla estes dois blocos NAO tem o `goto ChoseTradeMon(2)`
    # final — caem direto no rotulo seguinte, que e o proprio
    # ChoseTradeMon(2). Comportamento identico ao goto; o conserto nao
    # toca nisso (diff minimo). A ancora reflete o arquivo real.
    offered = "TREECKO" if trade == 1 else "TORCHIC"
    const = _trade_const(offered, rival, "MUDKIP")
    return (
        f"{_label(rival, 'Mudkip', trade)}::\n"
        f"\tsetvar VAR_0x8008, {const}\n"
        f"\tcall {PREFIX}_EventScript_DoTrade{trade}\n"
        f"\tlockall\n"
        f"\tmsgbox {PREFIX}_Text_PleaseBeGoodToMyMudkip, "
        f"MSGBOX_DEFAULT\n"
    )


def _labels_after(trade: int) -> str:
    blocks = []
    for rival in RIVALS:
        for _idx, sp, tipo in NEW_STARTERS:
            offered = OFFER_BY_TYPE[tipo][trade - 1]
            blocks.append(_trade_label_block(rival, sp, trade, offered))
    return "\n\n".join(b.rstrip("\n") for b in blocks) + "\n"


def _text_block(species: str) -> str:
    return (
        f"{PREFIX}_Text_PleaseBeGoodToMy{species.title()}:\n"
        f"\t.string \"Eheheh... Obrigado!\\p\"\n"
        f"\t.string \"Vou garantir que este\\n\"\n"
        f"\t.string \"{species} encontre\\n\"\n"
        f"\t.string \"o treinador certo para\\n\"\n"
        f"\t.string \"embarcar numa\\l\"\n"
        f"\t.string \"grande aventura.$\"\n"
    )


TEXT_ANCHOR = (
    f"{PREFIX}_Text_PleaseBeGoodToMyTorchic:\n"
    f"\t.string \"Eheheh... Obrigado!\\p\"\n"
    f"\t.string \"Vou garantir que este TORCHIC\\n\"\n"
    f"\t.string \"encontre\\n\"\n"
    f"\t.string \"o treinador certo para\\n\"\n"
    f"\t.string \"embarcar numa\\l\"\n"
    f"\t.string \"grande aventura.$\"\n"
)

# ---------------------------------------------------------------------------
# Ancoras ANTES — include/constants/trade.h e src/data/trade.h.
# ---------------------------------------------------------------------------
CONSTANTS_ANCHOR = "#define INGAME_TRADE_LOUDRED 18\n"


def _constants_after() -> str:
    lines = [CONSTANTS_ANCHOR.rstrip("\n")]
    for _idx, _sp, _trade, _rival, _offered, _id in NEW_TRADES:
        lines.append(f"#define {_trade_const(_offered, _rival, _sp)} "
                     f"{_id}")
    return "\n".join(lines) + "\n"


DATA_ANCHOR = (
    "    [INGAME_TRADE_LOUDRED] =\n"
    "    {\n"
    "        .nickname = _(\"ECHO\"),\n"
    "        .species = SPECIES_LOUDRED,\n"
    "        .ivs = {16, 17, 13, 13, 13, 13},\n"
    "        .abilityNum = 0,\n"
    "        .otId = 73997,\n"
    "        .conditions = {5, 5, 30, 5, 5},\n"
    "        .personality = 0x8B,\n"
    "        .heldItem = ITEM_WOOD_MAIL,\n"
    "        .mailNum = 3,\n"
    "        .otName = _(\"ANTON\"),\n"
    "        .otGender = MALE,\n"
    "        .sheen = 10,\n"
    "        .requestedSpecies = SPECIES_KECLEON\n"
    "    }\n"
)


def _trade_entry(idx: int, species: str, trade: int, rival: str,
                 offered: str, trade_id: int) -> str:
    ot_name = "MAY" if rival == "May" else "BRENDAN"
    ot_gender = "FEMALE" if rival == "May" else "MALE"
    return (
        f"    [{_trade_const(offered, rival, species)}] =\n"
        f"    {{\n"
        f"        .nickname = _(\"{offered}\"),\n"
        f"        .species = SPECIES_{offered},\n"
        f"        .ivs = {OFFER_TEMPLATE[offered]},\n"
        f"        .abilityNum = 0,\n"
        f"        .otId = 42424,\n"
        f"        .conditions = {{5, 5, 5, 30, 5}},\n"
        f"        .personality = 0x7F,\n"
        f"        .heldItem = ITEM_NONE,\n"
        f"        .mailNum = -1,\n"
        f"        .otName = _(\"{ot_name}\"),\n"
        f"        .otGender = {ot_gender},\n"
        f"        .sheen = 10,\n"
        f"        .requestedSpecies = SPECIES_{species}\n"
        f"    }},\n"
    )


def _data_after() -> str:
    # O LOUDRED era a ultima entrada (sem virgula); ao anexar as 24
    # novas ele ganha a virgula e as novas terminam com virgula, com
    # `};` fechando o array logo depois.
    return DATA_ANCHOR.rstrip("\n") + ",\n" + "".join(
        _trade_entry(*t) for t in NEW_TRADES)


# ---------------------------------------------------------------------------
# Transformacoes por arquivo: lista de (ancora_antes, texto_depois).
# ---------------------------------------------------------------------------
def transforms() -> dict[str, list[tuple[str, str]]]:
    scripts = []
    for rival in RIVALS:
        for trade in (1, 2):
            scripts.append((_switch_before(rival, trade),
                            _switch_after(rival, trade)))
    for trade in (1, 2):
        anchor = _labels_anchor("Brendan", trade)
        scripts.append((anchor, anchor + "\n" + _labels_after(trade)))
    texts = "\n\n".join(
        _text_block(sp).rstrip("\n") for _idx, sp, _t in NEW_STARTERS)
    scripts.append((TEXT_ANCHOR, TEXT_ANCHOR + "\n" + texts + "\n"))
    return {
        FILES[0]: scripts,
        FILES[1]: [(CONSTANTS_ANCHOR, _constants_after())],
        FILES[2]: [(DATA_ANCHOR, _data_after())],
    }


def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def _read(root: Path, rel: str) -> bytes:
    dest = root / rel
    if not dest.exists():
        raise FileNotFoundError(rel)
    return dest.read_bytes()


def cmd_check(root: Path) -> int:
    ok = True
    for rel in FILES:
        try:
            actual = md5_bytes(_read(root, rel))
        except FileNotFoundError:
            print(f"[FALTANDO] {rel}", file=sys.stderr)
            ok = False
            continue
        if actual == AFTER_MD5[rel]:
            print(f"[CHECK OK] {rel} corrigido "
                  f"(byte-identico ao esperado).")
        elif actual == BEFORE_MD5[rel]:
            print(f"[CHECK] {rel} ainda sem o conserto.",
                  file=sys.stderr)
            ok = False
        else:
            print(f"[DIVERGENTE] {rel} (atual={actual}, esperado "
                  f"corrigido={AFTER_MD5[rel]} ou sem conserto="
                  f"{BEFORE_MD5[rel]})", file=sys.stderr)
            ok = False
    return 0 if ok else 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    # Pre-validacao total ANTES de qualquer escrita (fail-high).
    originals: dict[str, str] = {}
    for rel in FILES:
        try:
            data = _read(root, rel)
        except FileNotFoundError:
            print(f"[ERRO] Arquivo ausente: {rel}", file=sys.stderr)
            return 1
        actual = md5_bytes(data)
        if actual == AFTER_MD5[rel]:
            print(f"[OK] {rel} ja corrigido (no-op).")
            continue
        if actual != BEFORE_MD5[rel]:
            print(
                f"[ERRO] Arquivo com conteudo inesperado: {rel} "
                f"(atual={actual}, esperado sem conserto="
                f"{BEFORE_MD5[rel]}). Abortando sem escrever nada.",
                file=sys.stderr)
            return 1
        originals[rel] = data.decode("utf-8")

    if not originals:
        print("[OK] Conserto ja aplicado em todos os arquivos "
              "(no-op, 0 linhas alteradas).")
        return 0

    new_texts: dict[str, str] = {}
    for rel, text in originals.items():
        new_text = text
        for before, after in transforms()[rel]:
            count = new_text.count(before)
            if count != 1:
                print(
                    f"[ERRO] Ancora em {rel} encontrada {count}x "
                    f"(esperado 1x): {before.splitlines()[0][:80]!r}. "
                    "Abortando sem escrever nada.",
                    file=sys.stderr)
                return 1
            new_text = new_text.replace(before, after)
        new_texts[rel] = new_text

    if dry_run:
        for rel, new_text in new_texts.items():
            old_lines = originals[rel].splitlines()
            new_lines = new_text.splitlines()
            added = len(new_lines) - len(old_lines)
            print(f"[DRY-RUN] {rel}: +{added} linha(s) liquida(s), "
                  f"0 escritas.")
        print("[DRY-RUN OK] 3 arquivo(s) seriam alterados, 0 escritas.")
        return 0

    for rel, new_text in new_texts.items():
        dest = root / rel
        dest.write_text(new_text, encoding="utf-8")
        written_md5 = md5_bytes(dest.read_bytes())
        if written_md5 != AFTER_MD5[rel]:
            print(
                f"[ERRO] Falha na verificacao pos-escrita em {dest}: "
                f"md5={written_md5}, esperado={AFTER_MD5[rel]}",
                file=sys.stderr)
            return 1
        print(f"[OK] {rel} corrigido e verificado "
              f"(md5={AFTER_MD5[rel]}).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="1.6.6: corrige as trocas pos-jogo com a rival no "
                    "Laboratorio do Birch (switch VAR_STARTER_MON 0-2 "
                    "-> 0-8 + fall-through + 24 entradas novas de troca).")
    parser.add_argument("--root", type=Path, default=Path("."),
                        help="Raiz da arvore (padrao: diretorio atual).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Mostra o que seria alterado sem escrever.")
    parser.add_argument("--check", action="store_true",
                        help="Verifica se os arquivos ja estao "
                             "corrigidos.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
