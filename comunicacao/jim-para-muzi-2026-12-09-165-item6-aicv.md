# Item 6 frente C (1.6.5) — ajuste dos AI_CV_*

Data: 2026-12-09
Assunto: Item 6, frente C — peso maior para status quando a IA nao nocauteia

Oi, Muzi. Frente C pronta: o ajuste dos `AI_CV_*` em
`data/battle_ai_scripts.s`. Via A (nada em `battle_moves.h`, nenhum
numero de golpe muda, nenhum opcode novo, nada em C). `trainers.h`
nao foi tocado aqui — as flags sao da frente A; este script so muda
os pesos, ela e que liga os scripts nos chefes.

## O que o script faz (13 edicoes, so `data/battle_ai_scripts.s`)

Regra uniforme, como header em 11 scripts de status: a partir do
turno 1, com usuario E alvo acima de 70% de PS, e com o status ainda
nao aplicado, o golpe de status ganha **+3** e o resto do script
vanilla e pulado. O corpo vanilla roda inalterado em qualquer outra
situacao.

Por que +3: bate todo dano que nao nocauteia (100; 99 se nao e o mais
poderoso; 102 se e 4x efetivo) e perde para todo dano que nocauteia
(104; 106 com 4x). O dano continua sendo a jogada certa quando
nocauteia. E o precedente do vanilla (`AI_CV_Paralyze` ja da +3 com
alvo mais rapido).

Por que a banda > 70%: medi as 4 listas do HP_AWARE — nessa banda
nada e desencorajado; abaixo dela o vanilla + HP_AWARE valem.

Por que o turn gate: no turno 0 o SETUP_FIRST_TURN ja da +2 (69%)
a esses efeitos. Sem o gate, 100 + 3 + 2 = 105 venceria um golpe que
nocauteia (104). Com o gate, no turno 0 o status fica em 102 (69%)
vs 100 (vence dano sem KO, como o vanilla quer) e 102 vs 104 (perde
para o KO). A invariante vale em todos os turnos.

O que entra:

1. Headers +3 em 11 scripts: AccuracyDown (Sand Attack/Flash/
   Smokescreen), AttackDown (Growl/Feather Dance), DefenseDown
   (Screech/Leer), SpAtkDown, SpDefDown (Metal Sound), EvasionDown
   (Sweet Scent), Toxic (**Toxic e Leech Seed** — o Leech Seed
   despacha para `AI_CV_Toxic`), Confuse (Confuse Ray/Supersonic),
   Poison (Poison Powder), Paralyze (Thunder Wave/Stun Spore) e
   Sleep (Sleep Powder/Hypnosis/Sing).
2. Scripts NOVOS `AI_CV_Yawn` e `AI_CV_WillOWisp` + 2 linhas de
   dispatch no `AI_CheckViability`. Yawn e Will-O-Wisp NAO TINHAM
   script CV: pontuavam 0 e so ganhavam no sorteio. Norman (Slaking
   + Yawn) e Flannery (Torkoal + Will-O-Wisp) sao identidades
   nomeadas do desenho, entao os scripts precisavam existir. Mesma
   regra +3; guardas proprias (Yawn: alvo nao dormindo e nao
   bocejando; Will-O-Wisp: alvo nao queimado — tipo especial /
   Water Veil / Safeguard ficam no CHECK_BAD_MOVE, -10).
3. Cada header tem guarda "status ainda nao aplicado" (estagio no
   padrao para quedas de atributo; condicao ausente para condicoes).

O que NAO foi tocado (e por que): `AI_CV_SpeedDown` (ja da +2 com
alvo mais rapido; +3 com alvo mais lento seria errado);
`AI_CV_Protect` (ja da +2 com alvo toxicado/semeado — o stall
Toxic+Protect ja funciona); `AI_CV_Heal`/LightScreen/Reflect (nao
infligem status). Quirk vanilla preservado: a 1a linha de
`AI_CV_SpAtkDown` testa `STAT_ATK` e nao `STAT_SPATK` — nao corrigi
(fora do escopo; a guarda do bonus testa `STAT_SPATK`).

## Antes / depois (turno >= 1, PS 100%/100%, status nao aplicado)

| Script | Antes | Depois |
|---|---|---|
| AccuracyDown / AttackDown / DefenseDown / SpAtkDown / SpDefDown / EvasionDown | 100 (ou -2) | **103** |
| Toxic (+ Leech Seed) | 100 (ou +2 com Protect/Calm Mind) | **103** |
| Confuse / Poison / Sleep | 100 | **103** |
| Paralyze | 100 (alvo lento) / 103 (alvo rapido) | **103** |
| Yawn / Will-O-Wisp (novos) | 100 (sem script) | **103** |

Fora da banda do bonus, tudo vanilla, byte-identico. Reaplicacao:
condicoes caem para 90-93 (CHECK_BAD_MOVE -10), dano vence; queda
de atributo ja aplicada empata 100 vs 100 em PS alto (vanilla — o
header tira o +3 mas nao pune; documentado no TESTE-AICV.md).

## Medicao que sustenta isso (pin ff218fc)

- Todo golpe comeca em 100; TRY_TO_FAINT +4 no KO; empate e sorteio.
- Nao existe sinal de "nenhum dano nocauteia": `if_can_faint`
  avalia o golpe sendo pontuado e nunca salta dentro de um script
  CV de status (poder 0). A banda PS > 70% e o proxy — documentado
  como limite no RELATORIO-AICV.md. Um sinal exato exigiria opcode
  novo em C, fora do escopo.
- CHECK_BAD_MOVE ja zera os casos inuteis (-10); o bonus nunca
  anula um -10 (100 - 10 + 3 = 93 < 100).

## Verificacao

- Fixture: **51 PASS, 0 FAIL** (dry-run / apply / idempotencia /
  --check 15/15 / fail-high com ancora sabotada sem escrever nada /
  diff +252 linhas, -0 linhas / nenhum rotulo duplicado / opcodes
  inseridos todos ja existentes no pin). Detalhe no TESTE-AICV.md.
  Achado do teste: a 1a versao falhava pela metade (8 edicoes
  aplicadas antes de travar); corrigido com pre-flight — o script
  valida TODAS as ancoras antes de escrever qualquer byte.
- Cadeia: **NAO rodada aqui — bloqueio registrado.** A copia da
  cadeia para arvore fresca esbarrou no bloqueio de risco do sistema
  (arvores com .git/hooks), o mesmo dos itens 3 e 8. Nao forcei sem
  aval do Eduardo. Runner pronto (`run_chain_aicv.sh`, `bash -n`
  OK; sem cadeia, exit 2 sem tocar em nada).
- Estado inspecionado da cadeia local: `chain-item5` = 01-61 + passo
  62 do item 5, e o `data/battle_ai_scripts.s` dela e **byte-identico
  ao pin** (diff exit 0) — nenhum passo local toca o arquivo, e
  nenhum script `.py` local o toca. Ou seja, a fixture do pin cobre
  o estado da cadeia exatamente.

## Pedidos a ti

1. **Rodar o `--check` (e a cadeia, se possivel) na cadeia real
   62-108** e confirmar que nenhuma ancora quebra na ordem real —
   padrao da v2 da Party do item 5. Os passos 62-108 nao existem
   aqui. O script e fail-high, mas a prova real so existe ai.
2. **Lacuna do CBM para Yawn:** CHECK_BAD_MOVE nao tem entrada para
   `EFFECT_YAWN` (Yawn nunca e zerado mesmo quando inutil). O script
   CV novo guarda dormindo/bocejando, mas a lacuna fica. Decide se
   entra (3 linhas no CHECK_BAD_MOVE) ou fica para depois.
3. Numero final do passo: a frente C entra depois da cadeia 1.6.5
   validada; deixo contigo, como os outros.

## Para o Edu testar no mGBA (quando a build sair)

- Roxanne: Nosepass usa Sand Attack no turno 1 contra alvo saudavel
  (em vez de so Rock Tomb por sorteio).
- Wattson: Magneton usa Thunder Wave contra alvo saudavel, rapido
  ou lento.
- Flannery: Torkoal usa Will-O-Wisp contra alvo fisico saudavel.
- Norman: Slaking usa Yawn contra alvo saudavel.
- Wallace: Milotic saudavel usa Toxic antes de Recover; com PS baixo,
  Recover primeiro (vanilla).
- Em todos: se o golpe de dano nocauteia, o dano vence — o status
  nao rouba o KO.

## Script embutido (byte-identico ao arquivo)

SHA256 do arquivo: `14fba0e4ff91bf756a6e8b6f4324fbaebed0ff3bb258a858199d847b5f6d9169
Linhas: 551. Verificado por programa apos embutir (extracao ==
arquivo, mesmo SHA256). Para aplicar: salvar como
`apply_edu_balance_aicv_16.py` e rodar
`python3 apply_edu_balance_aicv_16.py --repo <raiz-do-repo>`.

```python
#!/usr/bin/env python3
"""Battle balance, item 6 (1.6.5) front C: AI_CV_* weights
(Pokemon Emerald: Generations, 1.6.5 item 6, Via A).

Problem (Eduardo, via Muzi, 2026-12-09, recado 165-item6; design
`battle-balance-16-DESIGN.md` §2.1, §3 item 3, §5 Fase 1 item 3):
status moves are almost never used on purpose. The AI scores every
move 100 (`BattleAI_SetupAIData`, src/battle_ai_script_commands.c),
TRY_TO_FAINT gives +4 to a damaging move that KOs, and the status
CHECK_VIABILITY scripts (data/battle_ai_scripts.s) mostly give 0 or
negative scores -- so a status move only ever wins a random tie-break
against a damaging move that does NOT KO. Leaders already have
CHECK_VIABILITY + TRY_TO_FAINT + HP_AWARE + SETUP_FIRST_TURN, but
damage still wins status even for them.

Measured in the pinned upstream (Mickosis/Modern_Emerald ff218fc),
data/battle_ai_scripts.s + src/battle_ai_script_commands.c:

* Score model: every move starts at 100. TRY_TO_FAINT: +4 if the
  damaging move KOs (real damage calc, simulated RNG 85-100%), +2
  for Quick Attack on a KO, -1 if not the most powerful move, +2
  (69%) if 4x effective. Status moves have power 0, so they get
  neither the +4 nor the -1. CHECK_VIABILITY adds the per-effect
  CV delta. SETUP_FIRST_TURN adds +2 (69%) on turn 0 only, for
  effects in its list (all of the status effects touched here are
  in it, except EFFECT_TOXIC). HP_AWARE adds -2 (80%) for
  discouraged effects per HP band. The highest score wins; ties
  are broken by uniform random choice.
* There is NO opcode that says "none of my damaging moves can KO
  the target this turn": `if_can_faint` / `if_cant_faint` evaluate
  the move being scored (Cmd_if_can_faint returns early when its
  power is < 2, so inside a status CV script they never jump).
  The usable proxies are the HP bands and the target's stat stages.
  This is a documented limit, not a workaround: the bonus below is
  gated on the band where a KO is unlikely.
* HP_AWARE bands (measured): user HP > 70 and target HP > 70
  discourage NOTHING; user HP 30-70 and target HP 30-70 discourage
  the stat-drop moves (-2, 80%) but NOT sleep/paralysis/toxic/
  confuse/poison/leech-seed/will-o-wisp/yawn; target HP < 30
  discourages ALL status (-2, 80%). So the >70/>70 band is the
  only band where a status bonus applies in full.
* Per-script vanilla scores in the healthy band (both HP > 70,
  status not yet applied, turn >= 1):
  - AccuracyDown (Sand Attack/Flash/Smokescreen): 0. Only +2
    synergies exist, and only when the target is ALREADY
    toxic-poisoned / leech-seeded / cursed / user rooted.
  - AttackDown (Growl), DefenseDown (Screech/Leer), SpAtkDown,
    SpDefDown, EvasionDown (Sweet Scent): 0 or negative, never
    positive. (SpAtkDown's first line checks STAT_ATK, not
    STAT_SPATK -- a vanilla quirk, left untouched.)
  - Toxic (Toxic AND Leech Seed share this script): 0, or +2
    (77%) only if the user also has Calm Mind/Amnesia or Protect;
    -3 (80%) when the user or the target is at <= 50% HP.
  - Paralyze: +3 (92%) when the target is faster, else 0 (user
    HP > 70) or -1. Already good vs fast targets.
  - Confuse (Confuse Ray/Supersonic): 0 when the target is above
    70% HP, increasingly negative below it. Never positive.
  - Sleep (Sleep Powder/Hypnosis/Sing/...): 0, or +1 (50%) only
    if the target has Dream Eater/Nightmare.
  - Poison (Poison Powder/...): 0 or -1. Never positive.
  - SpeedDown (Scary Face/...): +2 (73%) when the target is
    faster, -3 when it is slower. Already adequate -- NOT touched:
    slowing an already-slower target would be wrong.
  - Yawn and Will-O-Wisp have NO CV script at all (no `if_effect`
    line in AI_CheckViability): CHECK_VIABILITY scores them 0,
    so they only win by luck. Norman's Slaking (Yawn) and
    Flannery's Torkoal (Will-O-Wisp) are named boss identities
    in the design, so they need scripts.
  - CHECK_BAD_MOVE already zeroes the useless cases (-10):
    Toxic vs Steel/Poison/Immunity/any status1/Safeguard,
    Leech Seed vs seeded/Grass, Paralyze vs Limber/any
    status1/Safeguard, Confuse vs confused/Own Tempo/Safeguard,
    Sleep vs Insomnia/Vital Spirit/any status1/Safeguard,
    Will-O-Wisp vs Water Veil/any status1/special type/
    Safeguard, stat drops vs min stage/Clear Body/White Smoke/
    Keen Eye/Hyper Cutter. The CV bonus below relies on those
    guards (documented per script); it never overrides a -10.
* Leech Seed has no script of its own: EFFECT_LEECH_SEED
  dispatches to AI_CV_Toxic (line 721). Any change to AI_CV_Toxic
  affects both moves.

Fix (this script, data/battle_ai_scripts.s only -- Via A, no
battle_moves.h change, no new opcode, no C change):
1. One uniform rule, added as a header to each of the 11 status
   CV scripts: from turn 1 on, when the user AND the target are
   both above 70% HP, and the status is not already applied, the
   status move scores +3 and the rest of the vanilla script is
   skipped. +3 is the exact value that implements the design:
   it beats every non-KO damaging move (100, 99 if not most
   powerful, 102 if 4x effective) and loses to every KO damaging
   move (104, 106 with 4x) -- so damage stays the right play
   when it KOs. It matches the existing Paralyze +3 precedent.
   The bonus never stacks with anything: the header jumps
   straight to the script's _End label, and the vanilla body
   (with its own bonuses/penalties) runs unchanged in every
   other situation.
2. Turn-0 gate: SETUP_FIRST_TURN already gives +2 (69%) to
   these effects on turn 0. Without the gate the bonus would
   stack to 105 on turn 0 and beat a KO move (104). So the
   header first checks `get_turn_count` / `if_equal 0` and
   falls through to the vanilla body on turn 0, where the
   vanilla +2 still applies. The invariant "damage wins when
   it KOs" holds on every turn.
3. Two new scripts, AI_CV_Yawn and AI_CV_WillOWisp, with the
   same +3 rule, plus two `if_effect` dispatch lines in
   AI_CheckViability (after the EFFECT_SLEEP line). Yawn's
   guards are "target not asleep, not already yawning";
   Will-O-Wisp's guard is "target not burned" (the
   special-type / Water Veil / Safeguard guards stay in
   CHECK_BAD_MOVE, which nets 100 - 10 + 3 = 93 < 100).
4. AI_CV_SpeedDown is NOT touched (see above). AI_CV_Protect
   is NOT touched (it already gives +2 when the target is
   toxic/seeded -- the Toxic+Protect stall synergy already
   works). AI_CV_Heal / AI_CV_LightScreen / AI_CV_Reflect are
   NOT touched (not status-inflicting).

Known limits (documented, not fixed here):
* The "cannot KO" signal is the >70% HP band, a proxy: a
  4x-effective hit can still take more than 30% off a healthy
  target, but then TRY_TO_FAINT gives it +4 and damage still
  wins. The proxy only decides when status gets its bonus.
* `if_can_faint` / `if_cant_faint` cannot be used inside a
  status CV script (they evaluate the move being scored, and
  a status move has power 0 -- both commands fall through).
  A true "no damaging move KOs" signal would need a new C
  opcode in src/battle_ai_script_commands.c; out of scope.
* CHECK_BAD_MOVE has no entry for EFFECT_YAWN: Yawn is never
  zeroed even when useless (target asleep). The new CV script
  guards asleep/yawning targets, but the CBM gap stays --
  follow-up for the moveset front / Muzi, not this script.
* The .s file has no host assembler check: verification is
  fixture + chain + line-by-line review (see TESTE-AICV.md).
  Every opcode used here (get_turn_count, if_equal, goto,
  if_hp_more_than, if_stat_level_equal, if_status, if_status2,
  if_status3, score, end, if_effect) already occurs in this
  same file; the only new combination is `if_status AI_TARGET,
  STATUS1_BURN` (proven macro + proven constant).

On a pristine tree the script applies all changes; a second run
skips via the EDU markers. --dry-run really does not modify
anything. --check exits 0 only when every change is already
applied. Any anchor that does not match exactly once fails the
run (fail-high, exit != 0).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "EDU_AICV_16"

# --- data/battle_ai_scripts.s ---------------------------------------
AI_FILE = Path("data") / "battle_ai_scripts.s"

# 1. Dispatch: Yawn and Will-O-Wisp get a CHECK_VIABILITY script.
DISPATCH_OLD = "\tif_effect EFFECT_SLEEP, AI_CV_Sleep\n"
DISPATCH_NEW = (
    DISPATCH_OLD
    + "\tif_effect EFFECT_YAWN, AI_CV_Yawn\n"
    + "\tif_effect EFFECT_WILL_O_WISP, AI_CV_WillOWisp\n"
)

# 2. The two new scripts, appended right after AI_CV_Sleep_End.
NEW_SCRIPTS_OLD = "AI_CV_Sleep_End:\n\tend\n"
NEW_SCRIPTS_NEW = (
    NEW_SCRIPTS_OLD
    + "\n"
    + "@ Generations 1.6.5 item 6 (EDU_AICV_16): Yawn had no\n"
    + "@ CHECK_VIABILITY script, so it scored 0 and only ever won by\n"
    + "@ luck. Same +3 rule as the other status scripts (turn >= 1,\n"
    + "@ user and target HP > 70%, target not asleep / not already\n"
    + "@ yawning). Damage still wins when it KOs (TRY_TO_FAINT +4).\n"
    + "AI_CV_Yawn:\n"
    + "\tget_turn_count\n"
    + "\tif_equal 0, AI_CV_Yawn_End\n"
    + "\tif_hp_more_than AI_USER, 70, AI_CV_Yawn_EDU1\n"
    + "\tgoto AI_CV_Yawn_End\n"
    + "AI_CV_Yawn_EDU1:\n"
    + "\tif_hp_more_than AI_TARGET, 70, AI_CV_Yawn_EDU2\n"
    + "\tgoto AI_CV_Yawn_End\n"
    + "AI_CV_Yawn_EDU2:\n"
    + "\tif_status AI_TARGET, STATUS1_SLEEP, AI_CV_Yawn_End\n"
    + "\tif_status3 AI_TARGET, STATUS3_YAWN, AI_CV_Yawn_End\n"
    + "\tscore +3\n"
    + "AI_CV_Yawn_End:\n"
    + "\tend\n"
    + "\n"
    + "@ Generations 1.6.5 item 6 (EDU_AICV_16): Will-O-Wisp had no\n"
    + "@ CHECK_VIABILITY script, so it scored 0 and only ever won by\n"
    + "@ luck. Same +3 rule as the other status scripts (turn >= 1,\n"
    + "@ user and target HP > 70%, target not burned). The\n"
    + "@ special-type / Water Veil / Safeguard guards stay in\n"
    + "@ CHECK_BAD_MOVE (AI_CBM_WillOWisp, -10), which nets\n"
    + "@ 100 - 10 + 3 = 93 < 100, so damage still wins there.\n"
    + "AI_CV_WillOWisp:\n"
    + "\tget_turn_count\n"
    + "\tif_equal 0, AI_CV_WillOWisp_End\n"
    + "\tif_hp_more_than AI_USER, 70, AI_CV_WillOWisp_EDU1\n"
    + "\tgoto AI_CV_WillOWisp_End\n"
    + "AI_CV_WillOWisp_EDU1:\n"
    + "\tif_hp_more_than AI_TARGET, 70, AI_CV_WillOWisp_EDU2\n"
    + "\tgoto AI_CV_WillOWisp_End\n"
    + "AI_CV_WillOWisp_EDU2:\n"
    + "\tif_status AI_TARGET, STATUS1_BURN, AI_CV_WillOWisp_End\n"
    + "\tscore +3\n"
    + "AI_CV_WillOWisp_End:\n"
    + "\tend\n"
)


def _header(name: str, first_line: str, guard: str) -> tuple[str, str]:
    """Build the (old, new) pair that inserts the uniform +3 header
    in front of one status CV script.

    name: e.g. "AccuracyDown" (script AI_CV_<name>, end AI_CV_<name>_End).
    first_line: the script's first vanilla line (anchor, with tab).
    guard: the "not already applied" check(s) at EDU2, each line
      ending with a newline; jumps to EDU_Vanilla when the status
      is already applied, else falls through to `score +3`.
      Empty string for scripts with no guard (Paralyze)."""
    old = f"AI_CV_{name}:\n{first_line}\n"
    new = (
        f"AI_CV_{name}:\n"
        + "\t@ Generations 1.6.5 item 6 (EDU_AICV_16): +3 when the AI\n"
        + "\t@ cannot KO this turn (turn >= 1, user and target HP >\n"
        + "\t@ 70%, status not yet applied). Beats every non-KO\n"
        + "\t@ damaging move (100/99/102) and loses to every KO move\n"
        + "\t@ (TRY_TO_FAINT +4). Turn 0 goes vanilla so the bonus\n"
        + "\t@ never stacks with SETUP_FIRST_TURN +2 (105 > 104).\n"
        + "\tget_turn_count\n"
        + f"\tif_equal 0, AI_CV_{name}_EDU_Vanilla\n"
        + f"\tif_hp_more_than AI_USER, 70, AI_CV_{name}_EDU1\n"
        + f"\tgoto AI_CV_{name}_EDU_Vanilla\n"
        + f"AI_CV_{name}_EDU1:\n"
        + f"\tif_hp_more_than AI_TARGET, 70, AI_CV_{name}_EDU2\n"
        + f"\tgoto AI_CV_{name}_EDU_Vanilla\n"
        + f"AI_CV_{name}_EDU2:\n"
        + guard
        + "\tscore +3\n"
        + f"\tgoto AI_CV_{name}_End\n"
        + f"AI_CV_{name}_EDU_Vanilla:\n"
        + first_line
        + "\n"
    )
    return old, new


def _stage_guard(name: str, stat: str) -> str:
    """Guard for stat-drop scripts: only bonus when the stage is
    still at default (otherwise the vanilla body decides)."""
    return (
        f"\tif_stat_level_equal AI_TARGET, {stat}, DEFAULT_STAT_STAGE, "
        f"AI_CV_{name}_EDU3\n"
        f"\tgoto AI_CV_{name}_EDU_Vanilla\n"
        f"AI_CV_{name}_EDU3:\n"
    )


def _status_guard(name: str, check: str) -> str:
    """Guard for condition scripts: skip the bonus when the target
    already has the condition."""
    return f"\t{check}, AI_CV_{name}_EDU_Vanilla\n"


# 3. Headers for the 11 existing status CV scripts.
#    (old, new, label, check-needle)
EDITS: list[tuple[str, str, str, str]] = []

EDITS.append(
    (
        *_header(
            "AccuracyDown",
            "\tif_hp_less_than AI_USER, 70, AI_CV_AccuracyDown2",
            _stage_guard("AccuracyDown", "STAT_ACC"),
        ),
        "AccuracyDown header +3",
        "AI_CV_AccuracyDown_EDU_Vanilla:",
    )
)
EDITS.append(
    (
        *_header(
            "AttackDown",
            "\tif_stat_level_equal AI_TARGET, STAT_ATK, DEFAULT_STAT_STAGE, AI_CV_AttackDown3",
            _stage_guard("AttackDown", "STAT_ATK"),
        ),
        "AttackDown header +3",
        "AI_CV_AttackDown_EDU_Vanilla:",
    )
)
EDITS.append(
    (
        *_header(
            "DefenseDown",
            "\tif_hp_less_than AI_USER, 70, AI_CV_DefenseDown2",
            _stage_guard("DefenseDown", "STAT_DEF"),
        ),
        "DefenseDown header +3",
        "AI_CV_DefenseDown_EDU_Vanilla:",
    )
)
EDITS.append(
    (
        *_header(
            "SpAtkDown",
            "\tif_stat_level_equal AI_TARGET, STAT_ATK, DEFAULT_STAT_STAGE, AI_CV_SpAtkDown3",
            _stage_guard("SpAtkDown", "STAT_SPATK"),
        ),
        "SpAtkDown header +3",
        "AI_CV_SpAtkDown_EDU_Vanilla:",
    )
)
EDITS.append(
    (
        *_header(
            "SpDefDown",
            "\tif_hp_less_than AI_USER, 70, AI_CV_SpDefDown2",
            _stage_guard("SpDefDown", "STAT_SPDEF"),
        ),
        "SpDefDown header +3",
        "AI_CV_SpDefDown_EDU_Vanilla:",
    )
)
EDITS.append(
    (
        *_header(
            "EvasionDown",
            "\tif_hp_less_than AI_USER, 70, AI_CV_EvasionDown2",
            _stage_guard("EvasionDown", "STAT_EVASION"),
        ),
        "EvasionDown header +3",
        "AI_CV_EvasionDown_EDU_Vanilla:",
    )
)
# Toxic also covers Leech Seed (EFFECT_LEECH_SEED dispatches here).
# Guard is toxic-poison only: Toxic on a leech-seeded target is
# still good (the two residuals stack), and Leech Seed on an
# already-seeded target is already -10 in CHECK_BAD_MOVE.
EDITS.append(
    (
        *_header(
            "Toxic",
            "\tif_user_has_no_attacking_moves AI_CV_Toxic3",
            _status_guard(
                "Toxic", "if_status AI_TARGET, STATUS1_TOXIC_POISON"
            ),
        ),
        "Toxic (+ Leech Seed) header +3",
        "AI_CV_Toxic_EDU_Vanilla:",
    )
)
EDITS.append(
    (
        *_header(
            "Confuse",
            "\tif_hp_more_than AI_TARGET, 70, AI_CV_Confuse_End",
            _status_guard(
                "Confuse", "if_status2 AI_TARGET, STATUS2_CONFUSION"
            ),
        ),
        "Confuse header +3",
        "AI_CV_Confuse_EDU_Vanilla:",
    )
)
EDITS.append(
    (
        *_header(
            "Poison",
            "\tif_hp_less_than AI_USER, 50, AI_CV_Poison_ScoreDown1",
            _status_guard("Poison", "if_status AI_TARGET, STATUS1_POISON"),
        ),
        "Poison header +3",
        "AI_CV_Poison_EDU_Vanilla:",
    )
)
# Paralyze has no "already applied" guard of its own: CHECK_BAD_MOVE
# (-10 vs any status1) already stops re-paralysing, and the vanilla
# script already gives +3 when the target is faster.
EDITS.append(
    (
        *_header(
            "Paralyze",
            "\tif_target_faster AI_CV_Paralyze2",
            "",
        ),
        "Paralyze header +3",
        "AI_CV_Paralyze_EDU_Vanilla:",
    )
)
EDITS.append(
    (
        *_header(
            "Sleep",
            "\tif_has_move_with_effect AI_TARGET, EFFECT_DREAM_EATER, AI_CV_SleepEncourageSlpDamage",
            _status_guard("Sleep", "if_status AI_TARGET, STATUS1_SLEEP"),
        ),
        "Sleep header +3",
        "AI_CV_Sleep_EDU_Vanilla:",
    )
)


def parse_args(argv: list[str] | None = None) -> tuple[Path, bool, bool]:
    parser = argparse.ArgumentParser(
        description="Battle balance item 6: AI_CV_* status weights (+3 when the AI cannot KO)."
    )
    parser.add_argument(
        "--repo",
        default=None,
        help="Repository root (default: current directory)",
    )
    parser.add_argument(
        "repo_path",
        nargs="?",
        default=None,
        help="Repository root (positional, same as --repo)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would change without modifying any file",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 0 only if every change is already applied (no writes)",
    )
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    repo_arg = args.repo or args.repo_path
    root = Path(repo_arg).resolve() if repo_arg else Path.cwd().resolve()
    return root, bool(args.dry_run), bool(args.check)


def _replace_once(path: Path, old: str, new: str, label: str, dry_run: bool) -> str:
    text = path.read_text(encoding="utf-8")
    if new in text:
        return f"[SKIP] {label}: already applied in {path.name}"
    if old not in text:
        raise SystemExit(
            f"[FAIL] {label}: anchor not found in {path} "
            "(tree differs from the pinned upstream?)"
        )
    if text.count(old) != 1:
        raise SystemExit(
            f"[FAIL] {label}: anchor found {text.count(old)} times, expected 1"
        )
    if dry_run:
        return f"[DRY-RUN] {label}: would change {path.name}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    return f"[OK] {label}: applied to {path.name}"


def _preflight(path: Path, edits: list[tuple[str, str, str]]) -> None:
    """Fail-high BEFORE any write: every edit must be either already
    applied (new present, will SKIP) or anchored exactly once.
    Without this, a run that fails on a late anchor would leave the
    earlier edits applied -- a partial, unrecoverable state."""
    text = path.read_text(encoding="utf-8")
    for old, new, label in edits:
        if new in text:
            continue
        if old not in text:
            raise SystemExit(
                f"[FAIL] {label}: anchor not found in {path} "
                "(tree differs from the pinned upstream?)"
            )
        if text.count(old) != 1:
            raise SystemExit(
                f"[FAIL] {label}: anchor found {text.count(old)} times, expected 1"
            )


def _check_only(root: Path) -> int:
    """--check: report applied/missing per edit, exit 0 iff all applied."""
    path = root / AI_FILE
    if not path.is_file():
        print(f"[FAIL] missing file: {path}")
        return 1
    text = path.read_text(encoding="utf-8")
    checks = [
        ("dispatch EFFECT_YAWN", "\tif_effect EFFECT_YAWN, AI_CV_Yawn\n"),
        ("dispatch EFFECT_WILL_O_WISP", "\tif_effect EFFECT_WILL_O_WISP, AI_CV_WillOWisp\n"),
        ("new script AI_CV_Yawn", "AI_CV_Yawn:\n"),
        ("new script AI_CV_WillOWisp", "AI_CV_WillOWisp:\n"),
    ]
    for _old, _new, label, needle in EDITS:
        checks.append((label, needle))
    missing = 0
    for label, needle in checks:
        ok = needle in text
        print(f"[CHECK] {label}: {'applied' if ok else 'MISSING'}")
        if not ok:
            missing += 1
    if missing:
        print(f"[CHECK] {missing} change(s) missing")
        return 1
    print("[CHECK] all changes applied")
    return 0


def main(argv: list[str] | None = None) -> int:
    root, dry_run, check = parse_args(argv)

    path = root / AI_FILE
    if not path.is_file():
        raise SystemExit(f"[FAIL] missing file: {path}")

    if check:
        return _check_only(root)

    all_edits = [
        (DISPATCH_OLD, DISPATCH_NEW, "dispatch EFFECT_YAWN + EFFECT_WILL_O_WISP"),
        (NEW_SCRIPTS_OLD, NEW_SCRIPTS_NEW, "new scripts AI_CV_Yawn + AI_CV_WillOWisp"),
    ] + [(old, new, label) for old, new, label, _needle in EDITS]
    _preflight(path, all_edits)

    results = []
    results.append(
        _replace_once(
            path,
            DISPATCH_OLD,
            DISPATCH_NEW,
            "dispatch EFFECT_YAWN + EFFECT_WILL_O_WISP",
            dry_run,
        )
    )
    results.append(
        _replace_once(
            path,
            NEW_SCRIPTS_OLD,
            NEW_SCRIPTS_NEW,
            "new scripts AI_CV_Yawn + AI_CV_WillOWisp",
            dry_run,
        )
    )
    for old, new, label, _needle in EDITS:
        results.append(_replace_once(path, old, new, label, dry_run))

    for line in results:
        print(line)
    if dry_run:
        print("[DRY-RUN] Simulation complete; disk was not modified.")
    else:
        print("[OK] All changes applied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```
