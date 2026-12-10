#!/usr/bin/env python3
"""
apply_fix_mega_used_per_side_17_v2.py - 1.7: 1 Mega por lado em batalha
dupla (achado A-01 da caca a bugs da 1.7). V2 do script do Jim.

V2 (Muzi, 2026-12-10): a LOGICA e identica a v1 do Jim
(`apply_fix_mega_used_per_side_17.py`, SHA
`b9f617cd1d7df8f9dab208ce9746f8a1fc30bd95fee9a88a68d735e468279669`) —
só as 2 ANCORAS do `src/battle_controller_player.c` foram atualizadas.
A v1 foi REJEITADA na verificacao independente
(`grafica-18/scratch-jim-correcoes-172/VERIFICACAO-CORRECOES-JIM.md`,
SHA `eadaf685…`): o Jim conferiu as ancoras só no texto da Fatia 2,
mas a integracao do Mega Rayquaza (passo posterior da cadeia) mudou os
2 sitios — entre `u16 megaTarget;` e o teste
`if (megaTarget != SPECIES_NONE && …)` entrou o ramo
`if (species == SPECIES_RAYQUAZA) … else …`. Na arvore real as
ancoras da v1 ocorrem 0x e o script aborta sem escrever nada
(fail-high funcionou). O agente de verificacao demonstrou em scratch
(`a01diag`) que, com as 2 ancoras corrigidas, a mudanca pretendida
aplica e compila (gate PASS, ROM SHA `71c38b00…`). Esta v2 e essa
correcao, sem mudar mais nada: os textos DEPOIS sao byte-identicos
aos da v1, entao uma arvore onde a v1 ja tenha aplicado (sem a
integracao do Rayquaza) da SKIP correto.

CAUSA RAIZ (RELATORIO.md, A-01; evidencias em work/mega/ACHADOS.md, A1):
`apply_mega_fatia2_v4.py` declara `u8 megaUsed[NUM_BATTLE_SIDES]` e o
usa como bitmask por battler: o toggle do START testa
`!(megaUsed[side] & gBitTable[battler])` e a transformacao marca so o
bit do atacante (`megaUsed[side] |= gBitTable[attacker]`). Em simples
isso da 1 Mega por lado (so ha 1 battler por lado). Em duplas, cada
battler tem seu bit: o jogador mega-evolui o mon do slot 0 num turno e
o do slot 2 em outro — 2 Megas pelo mesmo treinador na mesma batalha,
contra a regra oficial (1 Mega por treinador por batalha).

CORRECAO: tratar `megaUsed[side]` como flag por lado, nao por battler
(opcao recomendada no relatorio; a outra opcao — trocar o campo para
`bool8` — mudaria o layout da struct sem necessidade, entao o campo
continua `u8`, com comentario documentando a semantica):
- toggle do START (battle_controller_player.c): testa
  `!(megaUsed[side])` — qualquer bit setado bloqueia.
- indicador `(START)`/`(MEGA)` (MoveSelectionDisplayMoveNames, mesmo
  arquivo): mesmo teste, senao a UI continuaria oferecendo a Mega ao
  2o mon depois de o 1o ja ter mega-evoluido.
- transformacao (battle_util.c, HandleAction_UseMove): testa
  `!(megaUsed[side])` e marca `megaUsed[side] = TRUE`.
O reset por batalha ja existe (`BattleStruct` e `AllocZeroed` por
batalha — `src/battle_util2.c:22`), entao nada muda no ciclo de vida.

RESSALVA CONHECIDA (fora do escopo da decisao): em multi-battle por
link (2 jogadores humanos por lado), o bit por battler estaria certo —
com a flag por lado, o parceiro de link fica sem Mega depois que o
primeiro mega-evolui. A regra oficial e 1 Mega por treinador; neste
motor os dois battlers de um lado compartilham o flag. Se o Edu/Muzi
quiserem distinguir link-multi de duplas de 1 treinador, e decisao
pendente — este fix implementa a opcao prescrita (flag por lado).

O QUE ESTE SCRIPT FAZ (3 arquivos, nada mais):
- include/battle.h: comentario na declaracao de `megaUsed`
  documentando a semantica de flag por lado.
- src/battle_controller_player.c: toggle START + indicador visual.
- src/battle_util.c: cheque + marcacao na transformacao.
Nao muda saves (o campo ja existia; so a semantica de leitura/escrita
muda) e nao toca em nenhum outro sitio que leia `megaUsed` (sao so
esses 3 — conferido por busca no repo).

ORDEM NA CADEIA: roda DEPOIS de `apply_mega_fatia2_v4.py` (que cria o
campo e os 3 sitios) E DEPOIS da integracao do Mega Rayquaza
(`apply_mega_rayquaza_17.py`, que insere o ramo Rayquaza nos 2
sitios do `player.c`). Se a Fatia 2 nao foi aplicada, este aborta sem
escrever nada (guarda de pre-requisito). Se o ramo Rayquaza ainda
nao estiver la (arvore anterior a integracao), as ancoras do
`player.c` nao casam e o script aborta sem escrever nada — nesse
caso use a v1 do Jim, que ancora no texto da Fatia 2.

PRE-CONDICAO (fail-high): cada ancora tem que ocorrer exatamente 1x;
qualquer divergencia aborta sem escrever nada. Se ja estiver
corrigido, a aplicacao e no-op (exit 0).

Suporta --dry-run e --check; idempotente.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

# ---------------------------------------------------------------------------
# Arquivos-alvo (relativos a --root).
# ---------------------------------------------------------------------------
BATTLE_H = "include/battle.h"
PLAYER_C = "src/battle_controller_player.c"
BATTLE_UTIL_C = "src/battle_util.c"

# Guarda de pre-requisito: marcadores que a Fatia 2 deixa na arvore.
PREREQ_MARKERS = [
    (BATTLE_H, "megaUsed[NUM_BATTLE_SIDES]"),
    (PLAYER_C, "megaRequested[gActiveBattler]"),
    (BATTLE_UTIL_C, "gBattleStruct->megaRequested[gBattlerAttacker]"),
]

# ---------------------------------------------------------------------------
# Patches: (arquivo, marcador_de_aplicado, ancora_antes, texto_depois).
# O marcador e o proprio texto depois (bloco inteiro), para o skip ser
# exato por patch — os testes antigo/novo se repetem entre toggle e
# indicador, entao o marcador nunca e so a linha do teste.
#
# V2: as ancoras do player.c incluem o ramo Rayquaza (inserido por
# apply_mega_rayquaza_17.py), que a v1 nao tinha. A linha do teste em
# si NAO mudou — so as linhas de atribuicao do megaTarget. Os textos
# DEPOIS sao byte-identicos aos da v1.
# ---------------------------------------------------------------------------

_BATTLE_H_ANCHOR = "    u8 megaUsed[NUM_BATTLE_SIDES];"
_BATTLE_H_AFTER = (
    "    u8 megaUsed[NUM_BATTLE_SIDES]; // A-01: flag por lado "
    "(nonzero = Mega ja usada na batalha); nao e bitmask por battler"
)

_TOGGLE_ANCHOR = """    if (JOY_NEW(START_BUTTON) && !sDescriptionSubmenu)
    {
        u16 megaTarget;
        if (gBattleMons[gActiveBattler].species == SPECIES_RAYQUAZA)
            megaTarget = GetRayquazaMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].moves);
        else
            megaTarget = GetMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].item);
        if (megaTarget != SPECIES_NONE && !(gBattleStruct->megaUsed[GetBattlerSide(gActiveBattler)] & gBitTable[gActiveBattler]))"""
_TOGGLE_AFTER = """    if (JOY_NEW(START_BUTTON) && !sDescriptionSubmenu)
    {
        u16 megaTarget;
        if (gBattleMons[gActiveBattler].species == SPECIES_RAYQUAZA)
            megaTarget = GetRayquazaMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].moves);
        else
            megaTarget = GetMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].item);
        if (megaTarget != SPECIES_NONE && !(gBattleStruct->megaUsed[GetBattlerSide(gActiveBattler)]))"""

_DISPLAY_ANCHOR = """        if (i == 0)
        {
            u16 megaTarget;
            if (gBattleMons[gActiveBattler].species == SPECIES_RAYQUAZA)
                megaTarget = GetRayquazaMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].moves);
            else
                megaTarget = GetMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].item);
            if (megaTarget != SPECIES_NONE && !(gBattleStruct->megaUsed[GetBattlerSide(gActiveBattler)] & gBitTable[gActiveBattler]))"""
_DISPLAY_AFTER = """        if (i == 0)
        {
            u16 megaTarget;
            if (gBattleMons[gActiveBattler].species == SPECIES_RAYQUAZA)
                megaTarget = GetRayquazaMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].moves);
            else
                megaTarget = GetMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].item);
            if (megaTarget != SPECIES_NONE && !(gBattleStruct->megaUsed[GetBattlerSide(gActiveBattler)]))"""

_TRANSFORM_ANCHOR = """        if (megaSpecies != SPECIES_NONE && !(gBattleStruct->megaUsed[side] & gBitTable[gBattlerAttacker]))
        {
            struct Pokemon tempMon;

            gBattleStruct->megaUsed[side] |= gBitTable[gBattlerAttacker];"""
_TRANSFORM_AFTER = """        if (megaSpecies != SPECIES_NONE && !(gBattleStruct->megaUsed[side]))
        {
            struct Pokemon tempMon;

            gBattleStruct->megaUsed[side] = TRUE;"""


def patches() -> list[tuple[str, str, str, str]]:
    return [
        (BATTLE_H, _BATTLE_H_AFTER, _BATTLE_H_ANCHOR, _BATTLE_H_AFTER),
        (PLAYER_C, _TOGGLE_AFTER, _TOGGLE_ANCHOR, _TOGGLE_AFTER),
        (PLAYER_C, _DISPLAY_AFTER, _DISPLAY_ANCHOR, _DISPLAY_AFTER),
        (BATTLE_UTIL_C, _TRANSFORM_AFTER, _TRANSFORM_ANCHOR,
         _TRANSFORM_AFTER),
    ]


def _read(root: Path, rel: str) -> str:
    dest = root / rel
    if not dest.exists():
        print(f"[ERRO] Arquivo ausente: {rel}", file=sys.stderr)
        sys.exit(1)
    return dest.read_text(encoding="utf-8")


def check_prereq(root: Path) -> None:
    missing = []
    for rel, marker in PREREQ_MARKERS:
        try:
            text = _read(root, rel)
        except SystemExit:
            raise
        if marker not in text:
            missing.append(f"{rel} (sem {marker!r})")
    if missing:
        print("[FAIL] Pre-requisito ausente: a Fatia 2 da Mega "
              "(apply_mega_fatia2_v4.py) nao foi aplicada nesta arvore.",
              file=sys.stderr)
        for item in missing:
            print(f"       faltando: {item}", file=sys.stderr)
        print("       Aplique primeiro a Fatia 2 antes deste fix. Nada "
              "foi alterado.", file=sys.stderr)
        sys.exit(1)
    print("[OK] Pre-requisito presente: Fatia 2 aplicada "
          "(megaUsed/megaRequested).")


def _load_all(root: Path) -> dict[str, str]:
    texts: dict[str, str] = {}
    for rel, _marker, _before, _after in patches():
        if rel not in texts:
            texts[rel] = _read(root, rel)
    return texts


def cmd_check(root: Path) -> int:
    check_prereq(root)
    texts = _load_all(root)
    ok = True
    for rel, marker, _before, _after in patches():
        if marker in texts[rel]:
            print(f"[CHECK OK] {rel} corrigido (A-01).")
        else:
            print(f"[CHECK] {rel} ainda com bitmask por battler (A-01).",
                  file=sys.stderr)
            ok = False
    return 0 if ok else 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    check_prereq(root)
    texts = _load_all(root)

    # Pre-validacao total ANTES de qualquer escrita (fail-high).
    new_texts: dict[str, str] = dict(texts)
    changed: list[str] = []
    for rel, marker, before, after in patches():
        text = new_texts[rel]
        if marker in text:
            print(f"[SKIP] {rel} (ja aplicado: A-01).")
            continue
        count = text.count(before)
        if count != 1:
            print(f"[ERRO] Ancora em {rel} encontrada {count}x "
                  f"(esperado 1x): {before.splitlines()[0][:80]!r}. "
                  f"Abortando sem escrever nada.", file=sys.stderr)
            return 1
        new_texts[rel] = text.replace(before, after, 1)
        changed.append(rel)

    if not changed:
        print("[OK] Conserto ja aplicado (no-op, 0 linhas alteradas).")
        return 0

    if dry_run:
        for rel in sorted(set(changed)):
            print(f"[DRY-RUN] {rel}: aplicaria patch (A-01), 0 escritas.")
        print(f"[DRY-RUN OK] {len(set(changed))} arquivo(s) seriam "
              f"alterados, 0 escritas.")
        return 0

    for rel in sorted(set(changed)):
        dest = root / rel
        dest.write_text(new_texts[rel], encoding="utf-8")
        written = dest.read_text(encoding="utf-8")
        for r2, marker, _b, _a in patches():
            if r2 == rel and marker not in written:
                print("[ERRO] Falha na verificacao pos-escrita em "
                      f"{dest}: marcador ausente.", file=sys.stderr)
                return 1
        print(f"[OK] {rel} corrigido e verificado (A-01).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="1.7: megaUsed passa a flag por lado (A-01, v2).")
    parser.add_argument("--root", type=Path, default=Path("."),
                        help="Raiz da arvore (padrao: diretorio atual).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Mostra o que seria alterado sem escrever.")
    parser.add_argument("--check", action="store_true",
                        help="Verifica se os 3 sitios ja usam flag "
                             "por lado.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
