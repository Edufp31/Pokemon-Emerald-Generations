#!/usr/bin/env python3
"""Apply the Frontier / Match Call FULL translation (v1.6) to
translations_ptbr_full.tsv (the pt-BR translation table, shipped beside
apply_translation.py in scripts/).

Source (review CSVs, workspace only, NOT committed):
- frontier-revisao-completa/textos-frontier-matchcall-parte-{1..5}-de-5-completo.csv
  (2151 rows: Frontier + Match Call, complete review)
- translations_frontier_full.tsv (this directory): the 5 CSVs merged
  into the TSV layout (arquivo, identificador, ingles_original,
  portugues_atual), no header, tab-separated — same layout as the first
  four columns of translations_ptbr_full.tsv.

What this script does: for each of the 2151 rows it sets the Portuguese
column of the matching (arquivo, identificador) row in
translations_ptbr_full.tsv to the reviewed portugues_atual. Only the
Portuguese column changes; the TSV row count (14,259) and every other
line are preserved byte-for-byte.

Outcome on the v1.5 TSV (verified):
- 1926 rows already equal (SKIP) — including the 7 rows kept as-is
  (Pokemon names / calls: ESPEON!, FLAREON!, JOLTEON!, VAPOREON!,
  EEVEE!, UMBREON!, SKITTY: Mya myaaah!).
- 196 rows applied (APPLY) — new translations of rows that were still
  in English in the main TSV.
- 24 rows protected (PROTECTED) — the v1.4/v1.5 ChatGPT review
  corrections for Frontier rows. The frontier CSVs carry the PRE-review
  text for these rows (they were exported before the review); applying
  them would REGRESS the reviewed text, so the script keeps the reviewed
  text and fails loudly if the TSV ever holds the stale form.
- 5 rows excluded (EXCLUDED) — the reviewed PT fails the control-code
  guard below (4x added $ on unterminated fragments, 1x dropped \\n).
  The script keeps the current main-TSV text and fails loudly if the
  TSV ever holds the excluded form. A human must re-review these 5.
- Total: 1926 + 196 + 24 + 5 = 2151.

Control-code guard (enforced, fail loudly instead of guessing):
- Each row is matched by (arquivo, identificador) against the TSV.
- The TSV's English column must equal ingles_original exactly
  (anchor check — the translation was made against this English text).
- Control codes ($, \\p, \\l, \\n) and {TOKENS} must match between
  ingles_original and portugues_atual: identical counts, identical
  token multiset. \\p / \\l change pagination, $ terminates the
  string, a dropped {STR_VAR_1} breaks the sentence — none of these
  may change in a translation. \\n is held to the same rule.
  SCOPE: the guard runs on the rows this script would CHANGE. It
  prevents this script from introducing a mismatch; it does not
  re-litigate text already shipped. That is why the run can succeed:
  $ / \\p / \\l counts already match EN vs PT on all 2151 rows except
  the 4 excluded $-rows below, and the 112 rows where PT reflows \\n
  vs EN split into 111 SKIP rows (pre-existing v1.2 text, already in
  the ROM since v1.2 — counted and reported, not failed on) and 1
  APPLY row (in EXCLUDED_GUARD_FAIL below). The v1.4/v1.5 review
  scripts guard the same way: only the rows being changed.
- The PT text must use only characters the build can render: ASCII,
  plus the non-ASCII characters already present in the main TSV's
  Portuguese column (curly quotes “ ”, ellipsis …, ordinal º, middle
  dot ·, ¥, ♀/♂, ª, × — all already shipped since v1.2 and in
  charmap.txt). Any other non-ASCII character (in particular any
  accented letter — pt-BR sem acentos, project rule) fails loudly.
  A straight double quote " and any backslash escape other than
  \\n \\p \\l also fail (apply_translation.py rejects them).
- A real newline 0x0A inside a PT field can never reach this script:
  the TSV is one row per line, so it would corrupt the field count
  and fail loudly here; the build step (build_frontier_tsv.py) already
  normalizes any real newline to the literal \\n escape.

Usage:
  python3 apply_frontier_matchcall_translation.py [--tsv translations_ptbr_full.tsv] [--frontier translations_frontier_full.tsv] [--dry-run]
Second run is a no-op: exit 0, all rows SKIPPED/protected/excluded,
file byte-identical.

In the v1.6 workflow the committed TSV already contains these
translations (this script generated it), so the CI step re-runs this
script as a verification gate (expect: 0 APPLIED / 1926 SKIPPED,
24 protected, 5 excluded). The translation step earlier in the same
workflow consumes the already-translated TSV.
"""

import argparse
import re
import sys
from pathlib import Path

CTRL_RE = re.compile(r"(\$|\\p|\\l|\\n|\\c|\\v|\\h|\{[^}]*\})")
HARD_CODES = {"$", "\\p", "\\l", "\\n", "\\c", "\\v", "\\h"}

# (arquivo, identificador, texto_revisado_mantido, texto_pre_revisao, versao)
# Gerado a partir dos scripts v1.4/v1.5 + TSV principal + TSV Frontier.
# O texto pre-revisao que os CSVs Frontier carregam NUNCA pode sobrescrever
# o texto revisado. O script FALHA se o TSV principal ja contiver a forma antiga.
PROTECTED_REVIEWED = [
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_GretaBlownAway', 'GRETA: Gaaah! Fui arrasada!\\nMostre seu PASSE DA FRONTEIRA!$', 'GRETA: Gaaah! Fui derrotada!\\nMostre seu PASSE DA FRONTEIRA!$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_GretaLookingForwardToSeeingAgain', 'GRETA: Ei! Ola!\\nVoce finalmente venceu e chegou ate mim!\\pEu ja estava preocupada esperando por voce!\\nEstava mesmo ansiosa para ver\\lvoce de novo!$', 'GRETA: Ei! Ola!\\nVoce finalmente chegou ate mim!\\pEu estava ficando preocupada esperando!\\nEstava mesmo ansiosa para ver\\lvoce de novo!$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_IfWeBattleAgainWontLose', 'Aaaah!\\nIsso e de tirar do serio!\\pSe batalharmos de novo, nao vou perder!\\nNao se esqueca disso! Tchau!$', 'Aaaah!\\nIsso e muito irritante!\\pSe batalharmos de novo, nao vou perder!\\nNao se esqueca disso! Tchau!$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_MonsWillBeRestored', 'Seus POKEMON recuperarao\\ntoda a vida.$', 'Seus POKEMON serao restaurados\\nate recuperarem toda a vida.$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_OpponentStepForward', 'ARBITRO: TREINADOR {STR_VAR_1}!\\nPor favor, de um passo a frente!$', 'ARBITRO: TREINADOR {STR_VAR_1}!\\nPor favor, venha a frente!$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_PlayerStepForward', 'ARBITRO: TREINADOR {PLAYER}!\\nPor favor, de um passo a frente!$', 'ARBITRO: TREINADOR {PLAYER}!\\nPor favor, venha a frente!$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_ReadyFor2ndOpponent', 'A seguir, seu segundo oponente!\\nEsta pronto para continuar?$', 'Agora, seu segundo oponente!\\nEsta pronto para continuar?$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_ReadyFor3rdOpponent', 'A seguir, seu terceiro oponente!\\nEsta pronto para continuar?$', 'Agora, seu terceiro oponente!\\nEsta pronto para continuar?$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_ReadyFor4thOpponent', 'A seguir, seu quarto oponente!\\nEsta pronto para continuar?$', 'Agora, seu quarto oponente!\\nEsta pronto para continuar?$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_ReadyFor5thOpponent', 'A seguir, seu quinto oponente!\\nEsta pronto para continuar?$', 'Agora, seu quinto oponente!\\nEsta pronto para continuar?$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_ReadyFor6thOpponent', 'A seguir, seu sexto oponente!\\nEsta pronto para continuar?$', 'Agora, seu sexto oponente!\\nEsta pronto para continuar?$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_ReadyFor7thOpponent', 'A seguir, seu setimo oponente!\\nEsta pronto para continuar?$', 'Agora, seu setimo oponente!\\nEsta pronto para continuar?$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_WontAllowHalfheartedEffort', 'Nao vou aceitar que voce lute sem empenho!\\nPrepare-se para levar uma surra!$', 'Nao vou aceitar um esforco pela metade!\\nPrepare-se para levar uma surra!$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_YouLookWeakTakeThingsEasy', 'Nao sei como dizer isso, mas...\\nPara ser direto, voce parece bem fraco.\\lTem certeza de que consegue me enfrentar?\\pHmm...\\pTudo bem!\\nVamos pegar leve no comeco!$', 'Nao sei como dizer isso, mas...\\nPara ser direto, voce parece bem fraco.\\lTem certeza de que consegue me enfrentar?\\pHmm...\\pTudo bem!\\nVamos comecar devagar!$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaLobby/scripts.inc', 'BattleFrontier_BattleArenaLobby_Text_BadIdeaToNotAttack', 'Perdi por decisao do ARBITRO...\\pAcho que nao foi uma boa ideia usar\\napenas golpes defensivos, sem atacar...$', 'Perdi pela decisao do ARBITRO...\\pAcho que nao foi uma boa ideia usar\\napenas golpes defensivos e nao atacar...$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaLobby/scripts.inc', 'BattleFrontier_BattleArenaLobby_Text_BagFullReturnForPrize', 'Oh?\\nParece que sua BOLSA esta cheia.\\pLibere espaco e\\nvolte para receber seu premio.$', 'Oh?\\nParece que sua BOLSA esta cheia.\\pEsvazie um pouco de espaco e\\nvolte para receber seu premio.$', 'v1.4'),
    ('data/maps/BattleFrontier_BattleArenaLobby/scripts.inc', 'BattleFrontier_BattleArenaLobby_Text_CongratsOnDefeatingTycoon', 'Uma vitoria sobre a MAGNATA DA ARENA\\ne sete TREINADORES derrotados em sequencia!\\pParabens por esse desafio incrivel!$', 'Uma vitoria conquistada contra a\\nMAGNATA DA ARENA e uma sequencia\\nde sete TREINADORES derrotados!\\pParabens por esse desafio incrivel!$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaLobby/scripts.inc', 'BattleFrontier_BattleArenaLobby_Text_LandingHitsWorked', 'Venci na avaliacao!\\pAcertar golpes no POKEMON adversario\\ncom consistencia deu certo!$', 'Venci na avaliacao!\\pAcertar golpes no POKEMON adversario\\ncom consistencia funcionou!$', 'v1.4'),
    ('data/maps/BattleFrontier_BattleArenaLobby/scripts.inc', 'BattleFrontier_BattleArenaLobby_Text_NotEnoughValidMonsLv50', 'Meu querido desafiante!\\pVoce nao tem os tres POKEMON\\nnecessarios para entrar.\\pPara participar, precisa trazer tres\\nPOKEMON de especies diferentes.\\pOs tres POKEMON devem estar no Nivel 50\\nou inferior.\\pEles tambem nao podem segurar\\nitens do mesmo tipo.\\pOVOS{STR_VAR_1} nao sao permitidos.\\pQuando estiver preparado,\\nvolte, por favor.$', 'Meu querido desafiante!\\pVoce nao tem os tres POKEMON\\nnecessarios para entrar.\\pPara participar, precisa trazer tres\\nPOKEMON de especies diferentes.\\pOs tres devem estar no Nivel 50\\nou abaixo.\\pEles tambem nao podem segurar\\nitens do mesmo tipo.\\pOVOS{STR_VAR_1} nao sao permitidos.\\pQuando estiver preparado,\\nvolte, por favor.$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleArenaLobby/scripts.inc', 'BattleFrontier_BattleArenaLobby_Text_OkayToSave', 'Antes de levar voce ate a ARENA DE BATALHA,\\ne preciso salvar. Tudo bem?$', 'Antes de leva-lo a ARENA DE BATALHA,\\nvoce precisa salvar. Tudo bem?$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleDomeBattleRoom/scripts.inc', 'BattleFrontier_BattleDomeBattleRoom_Text_FormerChampHasReturned', 'O ex-campeao esta de volta!\\p$', 'O antigo campeao esta de volta!\\p$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleDomeBattleRoom/scripts.inc', 'BattleFrontier_BattleDomeBattleRoom_Text_LegendHasReturnedDomeAceTucker', 'Senhoras e senhores!\\nMeninos, meninas e POKEMON!\\pFinalmente!\\nFinalmente, a lenda voltou!\\pSim, o nome dessa lenda!\\nO nosso proprio AS DO DOMO!\\lNinguem menos que TUCKER!$', 'Senhoras e senhores!\\nMeninos, meninas e POKEMON!\\pFinalmente!\\nFinalmente, a lenda voltou!\\pSim, o nome dessa lenda!\\nNosso proprio AS DO DOMO!\\lNinguem menos que TUCKER!$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleDomeBattleRoom/scripts.inc', 'BattleFrontier_BattleDomeBattleRoom_Text_NeverLostWhenPowerUnleashed', 'TUCKER: Voce e realmente fantastico!\\pNunca! Jamais perdi quando precisei\\nliberar todo o meu poder.\\pSim, voce e incrivel!\\nMostre seu PASSE DA FRONTEIRA!$', 'TUCKER: Voce e realmente fantastico!\\pNunca! Jamais perdi nas vezes em que\\nprecisei liberar todo o meu poder.\\pSim, voce e incrivel!\\nMostre seu PASSE DA FRONTEIRA!$', 'v1.5'),
    ('data/maps/BattleFrontier_BattleDomeBattleRoom/scripts.inc', 'BattleFrontier_BattleDomeBattleRoom_Text_SeeYourFrontierPass', 'TUCKER: As regras sao regras!\\nMostre-me seu PASSE DA FRONTEIRA.$', 'TUCKER: As regras sao regras!\\nDeixe-me ver seu PASSE DA FRONTEIRA.$', 'v1.5'),
]

# (arquivo, identificador, texto_atual_mantido, texto_excluido, motivo)
# Gerado a partir da guarda de codigos de controle: o PT revisado diverge
# de EN em $ / \p / \l / \n. Manter o texto atual ate re-revisao humana.
# O script FALHA se o TSV principal ja contiver a forma excluida.
EXCLUDED_GUARD_FAIL = [
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BugManiacMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}--\\nthey are what I found.\\pCould I interest you in forming\\na tag team?$', 'um {STR_VAR_2} com {STR_VAR_1} --\\nfoi o que encontrei.\\pQue tal formarmos uma dupla?$', '\\n: EN x2 -> PT x1'),
    ('src/data/text/match_call_messages.h', 'gText_MatchCallCooltrainer_Cristin_Intro2', 'TRAINER!', 'TREINADOR!$', '$: EN x0 -> PT x1'),
    ('src/data/text/match_call_messages.h', 'gText_MatchCallCooltrainer_Wilton_Intro2', "TRAINER'S SCHOOL.", 'ESCOLA DE TREINADORES.$', '$: EN x0 -> PT x1'),
    ('src/match_call.c', 'sText_PokenavCallEllipsis', '………………\\p', '………………\\p$', '$: EN x0 -> PT x1'),
    ('src/pokenav_match_call_gfx.c', 'sText_CallingDots', '·{PAUSE 4}·{PAUSE 4}·{PAUSE 4}·{PAUSE 4}·\\p', '·{PAUSE 4}·{PAUSE 4}·{PAUSE 4}·{PAUSE 4}·\\p$', '$: EN x0 -> PT x1'),
]

def _ctrl_counts(s: str):
    """(hard-code counts, token multiset) of a text."""
    toks = CTRL_RE.findall(s)
    hard = {}
    for t in toks:
        if t in HARD_CODES:
            hard[t] = hard.get(t, 0) + 1
    tokens = sorted(t for t in toks if t.startswith("{"))
    return hard, tokens


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Apply the Frontier / Match Call full translation (v1.6) to the pt-BR TSV."
    )
    ap.add_argument("--tsv", type=Path, default=None,
                    help="translations TSV (default: beside this script)")
    ap.add_argument("--frontier", type=Path, default=None,
                    help="Frontier/Match Call translations TSV (default: beside this script)")
    ap.add_argument("--dry-run", action="store_true",
                    help="Report what would change without writing.")
    args = ap.parse_args()

    here = Path(__file__).resolve().parent
    tsv_path = args.tsv or (here / "translations_ptbr_full.tsv")
    frontier_path = args.frontier or (here / "translations_frontier_full.tsv")
    if not tsv_path.is_file():
        print(f"[ERRO] TSV nao encontrado: {tsv_path}", file=sys.stderr)
        return 1
    if not frontier_path.is_file():
        print(f"[ERRO] TSV Frontier nao encontrado: {frontier_path}", file=sys.stderr)
        return 1

    # --- load the Frontier translations TSV (4 tab-separated fields) ---
    frontier_raw = frontier_path.read_bytes()
    if b"\r" in frontier_raw:
        print("[ERRO] TSV Frontier contem CR (deve ser LF apenas).", file=sys.stderr)
        return 1
    frontier_lines = frontier_raw.decode("utf-8").split("\n")
    if frontier_lines and frontier_lines[-1] == "":
        frontier_lines = frontier_lines[:-1]
    frontier_rows = []
    seen_frontier = set()
    for lineno, line in enumerate(frontier_lines, 1):
        parts = line.split("\t")
        if len(parts) != 4:
            print(f"[ERRO] linha {lineno} do TSV Frontier tem {len(parts)} campos (esperado 4).", file=sys.stderr)
            return 1
        arquivo, ident, en_text, pt_text = parts
        if not en_text or not pt_text:
            print(f"[ERRO] linha {lineno} do TSV Frontier tem campo vazio: {(arquivo, ident)}.", file=sys.stderr)
            return 1
        key = (arquivo, ident)
        if key in seen_frontier:
            print(f"[ERRO] chave duplicada no TSV Frontier: {key}.", file=sys.stderr)
            return 1
        seen_frontier.add(key)
        frontier_rows.append((arquivo, ident, en_text, pt_text))
    if len(frontier_rows) != 2151:
        print(f"[ERRO] TSV Frontier tem {len(frontier_rows)} linhas (esperado 2151).", file=sys.stderr)
        return 1

    # --- load the main translation TSV (5 tab-separated fields) ---
    raw = tsv_path.read_bytes()
    text = raw.decode("utf-8")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    index = {}
    allowed_non_ascii = set()
    for i, line in enumerate(lines):
        parts = line.split("\t")
        if len(parts) != 5:
            print(f"[ERRO] linha {i + 1} do TSV tem {len(parts)} campos (esperado 5).", file=sys.stderr)
            return 1
        key = (parts[0], parts[1])
        if key in index:
            print(f"[ERRO] chave duplicada no TSV: {key}.", file=sys.stderr)
            return 1
        index[key] = i
        for ch in parts[3]:
            if ord(ch) > 127:
                allowed_non_ascii.add(ch)

    protected = { (a, i): (kept, stale, ver) for a, i, kept, stale, ver in PROTECTED_REVIEWED }
    excluded = { (a, i): (kept, bad, reason) for a, i, kept, bad, reason in EXCLUDED_GUARD_FAIL }

    applied = 0
    skipped = 0
    n_protected = 0
    n_excluded = 0
    reflow_skip = 0  # SKIP rows whose PT already reflows \n vs EN (v1.2 shipped text)
    pending = []  # (line_idx, new_line)
    seen_protected = set()
    seen_excluded = set()
    for arquivo, ident, en_text, pt_text in frontier_rows:
        key = (arquivo, ident)
        if key not in index:
            print(f"[ERRO] linha Frontier sem entrada no TSV: {key}.", file=sys.stderr)
            return 1
        parts = lines[index[key]].split("\t")
        if parts[2] != en_text:
            print(f"[ERRO] ingles divergente em {key}:", file=sys.stderr)
            print(f"  TSV:      {parts[2]!r}", file=sys.stderr)
            print(f"  Frontier: {en_text!r}", file=sys.stderr)
            return 1
        cur = parts[3]

        # Protected: v1.4/v1.5 reviewed text must never be regressed to
        # the stale pre-review text the Frontier CSVs carry.
        if key in protected:
            kept, stale, ver = protected[key]
            seen_protected.add(key)
            if pt_text != stale:
                print(f"[ERRO] linha protegida mudou no TSV Frontier ({ver}): {key} — "
                      f"re-revisar a lista PROTECTED_REVIEWED.", file=sys.stderr)
                return 1
            if cur == stale:
                print(f"[ERRO] {key}: TSV contem o texto pre-revisao ({ver}) que a "
                      f"revisao corrigiu; o texto revisado foi perdido.", file=sys.stderr)
                return 1
            if cur != kept:
                print(f"[ERRO] {key}: portugues atual inesperado: {cur!r} (esperado {kept!r}).", file=sys.stderr)
                return 1
            n_protected += 1
            continue

        # Excluded: reviewed PT fails the control-code guard; keep the
        # current main-TSV text until a human re-reviews the row.
        if key in excluded:
            kept, bad, reason = excluded[key]
            seen_excluded.add(key)
            if pt_text != bad:
                print(f"[ERRO] linha excluida mudou no TSV Frontier: {key} — "
                      f"re-revisar a lista EXCLUDED_GUARD_FAIL.", file=sys.stderr)
                return 1
            if cur == bad:
                print(f"[ERRO] {key}: TSV contem a forma excluida ({reason}).", file=sys.stderr)
                return 1
            if cur != kept:
                print(f"[ERRO] {key}: portugues atual inesperado: {cur!r} (esperado {kept!r}).", file=sys.stderr)
                return 1
            n_excluded += 1
            continue

        # Rows already holding the reviewed text are not changed, so
        # there is nothing for the guard to validate here. Their \n
        # reflow vs EN (111 rows of pre-existing v1.2 shipped text) is
        # counted and reported, not failed on — see module docstring.
        if cur == pt_text:
            skipped += 1
            if _ctrl_counts(en_text)[0].get("\\n", 0) != _ctrl_counts(pt_text)[0].get("\\n", 0):
                reflow_skip += 1
            continue

        # Control-code guard: $ \p \l \n counts and {TOKENS} must match
        # between the English original and the Portuguese translation.
        # This runs only on rows the script would CHANGE: it prevents
        # this script from introducing a mismatch.
        en_hard, en_toks = _ctrl_counts(en_text)
        pt_hard, pt_toks = _ctrl_counts(pt_text)
        if en_hard != pt_hard or en_toks != pt_toks:
            print(f"[ERRO] codigos de controle divergem EN vs PT em {key}:", file=sys.stderr)
            print(f"  EN: {en_hard} {en_toks}", file=sys.stderr)
            print(f"  PT: {pt_hard} {pt_toks}", file=sys.stderr)
            return 1
        # Renderable characters only (see module docstring).
        for ch in pt_text:
            if ord(ch) > 127 and ch not in allowed_non_ascii:
                print(f"[ERRO] caractere U+{ord(ch):04X} {ch!r} sem mapeamento no TSV "
                      f"principal em {key}: {pt_text!r}.", file=sys.stderr)
                return 1
        if '"' in pt_text:
            print(f"[ERRO] aspa reta em PT (usar “ ”) em {key}: {pt_text!r}.", file=sys.stderr)
            return 1
        if re.search(r"\\(?![npl])", pt_text):
            print(f"[ERRO] escape invalido em PT em {key}: {pt_text!r}.", file=sys.stderr)
            return 1
        if pt_text.count("{") != pt_text.count("}"):
            print(f"[ERRO] chaves desbalanceadas em PT em {key}: {pt_text!r}.", file=sys.stderr)
            return 1

        parts[3] = pt_text
        pending.append((index[key], "\t".join(parts)))
        applied += 1

    if seen_protected != set(protected):
        missing = sorted(set(protected) - seen_protected)
        print(f"[ERRO] linhas protegidas ausentes no TSV Frontier: {missing}.", file=sys.stderr)
        return 1
    if seen_excluded != set(excluded):
        missing = sorted(set(excluded) - seen_excluded)
        print(f"[ERRO] linhas excluidas ausentes no TSV Frontier: {missing}.", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"[DRY-RUN] {applied} traducoes seriam aplicadas, {skipped} ja aplicadas (SKIP), "
              f"{n_protected} protegidas (texto revisado v1.4/v1.5 mantido), "
              f"{n_excluded} excluidas (falha na guarda, mantido texto atual), "
              f"total {len(frontier_rows)}.")
        if reflow_skip:
            print(f"[DRY-RUN] nota: {reflow_skip} linhas SKIP ja refluem \\n vs EN "
                  f"(texto v1.2 ja em uso; fora do escopo desta guarda).")
        return 0
    for i, new_line in pending:
        lines[i] = new_line
    out = "\n".join(lines) + "\n"
    if out.encode("utf-8") == raw and applied:
        print("[ERRO] inconsistencia interna: mudancas pendentes mas bytes iguais.", file=sys.stderr)
        return 1
    tsv_path.write_bytes(out.encode("utf-8"))
    print(f"[OK] {applied} traducoes aplicadas, {skipped} ja aplicadas (SKIP), "
          f"{n_protected} protegidas (texto revisado v1.4/v1.5 mantido), "
          f"{n_excluded} excluidas (falha na guarda, mantido texto atual), "
          f"total {len(frontier_rows)}; TSV com {len(lines)} linhas.")
    if reflow_skip:
        print(f"nota: {reflow_skip} linhas SKIP ja refluem \\n vs EN "
              f"(texto v1.2 ja em uso; fora do escopo desta guarda).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
