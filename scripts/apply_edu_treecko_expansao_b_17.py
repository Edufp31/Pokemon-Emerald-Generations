#!/usr/bin/env python3
r"""Expansao da animacao do Treecko, opcao B: loop dos 2 quadros da frente.

Decisao do Eduardo (2026-12-09 16:50 BRT): opcao B do relatorio
``grafica-18/treecko-prototipo/VERIFICACAO-EXPANSAO-17.md`` — so a
frente, sem arte nova. Cada tabela ``sAnim_*_1`` passa a repetir para
sempre o seu proprio ritmo (o ``ANIMCMD_END`` final vira
``ANIMCMD_JUMP(0)``); o mon alterna entre a pose de repouso e a pose
de salto, e o traseiro continua estatico. O Treecko mantem o
prototipo desenhado a mao (nao e tocado aqui).

O que muda
----------
1. ``src/data/pokemon_graphics/front_pic_anims.h``: o ``ANIMCMD_END``
   final de cada tabela ``sAnim_*_1`` elegivel vira
   ``ANIMCMD_JUMP(0)``. Nenhum quadro e acrescentado e nenhum ritmo
   e inventado: a sequencia de ``ANIMCMD_FRAME`` de cada tabela e
   preservada byte a byte (o ritmo de cada especie e medido antes de
   reescrever; ver ``--dry-run``). Uma linha de marcador
   (``EDU_TREECKO_EXPANSAO_B_17``) e acrescentada no topo do arquivo.
2. Nada mais muda: nenhum PNG, nenhum ``.c``, nenhuma tabela
   ``_0``/``_2``/``_3``/``_4`` (em especial as 53 tabelas ``_2``/``_3``
   que referenciam o quadro 2 nao sao tocadas) e nenhum mecanismo do
   traseiro.

Por que o loop e seguro (medido na cadeia 1.7)
----------------------------------------------
- As tabelas ``_1`` so referenciam os quadros 0 e 1 (os 2 quadros de
  ``anim_front.png``), com excecao do Treecko (prototipo, quadros
  2/3) e do Ovo (ver excecoes). O loop nao introduz nenhum indice de
  quadro novo: a animacao de um ciclo ja exibe os quadros 0 e 1 hoje
  (``BattleAnimateFrontSprite`` / ``PokemonSummaryDoMonAnimation``
  iniciam a animacao 1 para toda especie com ``HasTwoFramesAnimation``
  verdadeiro).
- Nenhum codigo espera o fim da animacao 1 do sprite do mon: a
  auditoria do prototipo do Treecko (``apply_edu_treecko_anim_4frames.py``)
  ja estabeleceu que ``battle_main.c`` le ``animEnded`` da animacao 0
  (antes da entrada comecar) e do sprite do treinador, que o Resumo
  so escreve ``animEnded = FALSE`` nos icones de tipo, e que
  Transform / Substitute / troca de forma chamam
  ``StartSpriteAnim(sprite, 0)``, o que troca para a animacao 0
  estatica e encerra o ciclo limpamente. O mesmo vale para todas as
  especies, porque sao os mesmos pontos de codigo.
- Efeito colateral conhecido e desejado: no Resumo o mon tambem
  anima sem parar (``PokemonSummaryDoMonAnimation`` usa a mesma
  tabela), como ja acontece com o Treecko.

Excecoes (tabelas ``_1`` que NAO entram, com o motivo medido)
-------------------------------------------------------------
- ``sAnim_Treecko_1``: ja e o prototipo (``JUMP(0)`` + quadros 2/3).
  Nunca e reescrito aqui.
- ``sAnim_Castform_1``: seletor de forma, nao ciclo — 1 quadro so
  (``FRAME(1,1)``); ``HasTwoFramesAnimation(CASTFORM)`` e falso.
- ``sAnim_Unown_1`` + 27 formas (28 tabelas): ``HasTwoFramesAnimation(UNOWN)``
  e falso — a tabela ``_1`` nunca e iniciada em batalha nem no Resumo,
  entao o loop nao teria efeito visivel.
- ``sAnim_Deoxys_1`` + Speed/Attack/Defense (4 tabelas): idem
  (``HasTwoFramesAnimation(DEOXYS)`` falso).
- ``sAnim_Egg_1``: ciclo 0-1-2-3 que referencia quadros 2 e 3, que
  nao existem no ``anim_front.png`` 64x128 atual; o Ovo nao batalha.
- ``sAnim_None_1``: ``SPECIES_NONE``, nunca exibido.
- Spinda: nao existe ``sAnim_Spinda_1`` (``sAnims_Spinda`` e so
  ``sAnim_GeneralFrame0``, animacao por manchas) — nada a reescrever.

Qualquer outra tabela ``_1`` cujo ritmo nao comporte o loop (quadros
fora de 0/1, ou menos de 2 quadros) vira excecao automatica com o
motivo medido, em vez de ganhar um ritmo inventado. Anomalias
estruturais (tabela sem terminador, comandos desconhecidos, tabela
esperada ausente, estado parcial) fazem o script falhar sem escrever
nada.

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- O arquivo tem exatamente 480 tabelas ``sAnim_*`` (418 ``_1``).
- Cada tabela ``_1`` elegivel termina em ``ANIMCMD_END`` e so usa
  quadros 0/1.
- ``MAX_MON_PIC_FRAMES == 4`` e ``ANIMCMD_JUMP`` existe.
- O marcador esta ausente (ou presente com todas as tabelas ja em
  ``JUMP(0)``, caso em que a segunda execucao imprime SKIP e sai 0).

Uso: apply_edu_treecko_expansao_b_17.py [--dry-run] --repo <repo>
  --dry-run: mede os ritmos, imprime o plano e as excecoes, sai 0
    sem modificar nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.7, depois das inclusoes da 1.6.5.
  Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import re
import sys
from collections import Counter

MARKER = "EDU_TREECKO_EXPANSAO_B_17"
ANIMS_REL = "src/data/pokemon_graphics/front_pic_anims.h"

TABLE_RE = re.compile(
    r"static const union AnimCmd (sAnim_\w+)\[\] =\n\{\n(.*?)\n\};", re.S)
FRAME_RE = re.compile(r"ANIMCMD_FRAME\((\d+),\s*(\d+)\)")
END_RE = re.compile(r"ANIMCMD_END")
JUMP_RE = re.compile(r"ANIMCMD_JUMP\((\d+)\)")

EXPECTED_TABLES = 480

UNOWN_1 = (["sAnim_Unown_1"]
           + ["sAnim_Unown%s_1" % c for c in "BCDEFGHIJKLMNOPQRSTUVWXYZ"]
           + ["sAnim_UnownEMark_1", "sAnim_UnownQMark_1"])
DEOXYS_1 = ["sAnim_Deoxys_1", "sAnim_Deoxys_Speed_1",
            "sAnim_Deoxys_Attack_1", "sAnim_Deoxys_Defense_1"]

# Excecoes fixas: nome -> motivo medido.
FIXED_EXCEPTIONS = {}
FIXED_EXCEPTIONS["sAnim_Castform_1"] = (
    "seletor de forma (1 quadro: FRAME(1,1)), nao um ciclo; "
    "HasTwoFramesAnimation(CASTFORM) falso — a tabela nunca e iniciada")
for name in UNOWN_1:
    FIXED_EXCEPTIONS[name] = (
        "HasTwoFramesAnimation(UNOWN) falso — a tabela _1 nunca e "
        "iniciada em batalha nem no Resumo; o loop nao teria efeito")
for name in DEOXYS_1:
    FIXED_EXCEPTIONS[name] = (
        "HasTwoFramesAnimation(DEOXYS) falso — a tabela _1 nunca e "
        "iniciada em batalha nem no Resumo; o loop nao teria efeito")
FIXED_EXCEPTIONS["sAnim_Egg_1"] = (
    "ciclo 0-1-2-3; quadros 2/3 nao existem no anim_front.png 64x128 "
    "atual; o Ovo nao batalha")
FIXED_EXCEPTIONS["sAnim_None_1"] = "SPECIES_NONE, nunca exibido"


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def parse_tables(text):
    """Devolve {nome: (span, [comandos])}; comando = ('FRAME', q, d)
    | ('END',) | ('JUMP', n) | ('OTHER', linha)."""
    tables = {}
    for m in TABLE_RE.finditer(text):
        name, body = m.group(1), m.group(2)
        if name in tables:
            fail("tabela duplicada: %s" % name)
        cmds = []
        for ln in body.splitlines():
            ln = ln.strip().rstrip(",")
            if not ln:
                continue
            fm = FRAME_RE.fullmatch(ln)
            if fm:
                cmds.append(("FRAME", int(fm.group(1)), int(fm.group(2))))
            elif END_RE.fullmatch(ln):
                cmds.append(("END",))
            elif JUMP_RE.fullmatch(ln):
                cmds.append(("JUMP", int(JUMP_RE.fullmatch(ln).group(1))))
            else:
                cmds.append(("OTHER", ln))
        tables[name] = ((m.start(), m.end()), cmds)
    return tables


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    repo = args.repo
    dry = args.dry_run

    anims_path = repo + "/" + ANIMS_REL
    try:
        raw = read_bytes(anims_path)
    except OSError:
        fail("arquivo nao existe: %s" % anims_path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % ANIMS_REL)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % ANIMS_REL)

    # --- precondicoes estaticas ---
    try:
        poke_h = read_bytes(repo + "/include/constants/pokemon.h").decode("utf-8")
    except OSError:
        fail("include/constants/pokemon.h nao existe")
    max_frames = None
    for line in poke_h.splitlines():
        line = line.strip()
        if line.startswith("#define MAX_MON_PIC_FRAMES"):
            max_frames = line.split()[-1]
    if max_frames != "4":
        fail("MAX_MON_PIC_FRAMES = %s, esperava 4" % max_frames)
    try:
        sprite_h = read_bytes(repo + "/gflib/sprite.h").decode("utf-8")
    except OSError:
        fail("gflib/sprite.h nao existe")
    if "ANIMCMD_JUMP" not in sprite_h:
        fail("ANIMCMD_JUMP nao existe em gflib/sprite.h")

    tables = parse_tables(text)
    if len(tables) != EXPECTED_TABLES:
        fail("tabelas sAnim_*: %d, esperava %d"
             % (len(tables), EXPECTED_TABLES))
    t1 = {n: v for n, v in tables.items() if n.endswith("_1")}
    if "sAnim_Treecko_1" not in t1:
        fail("sAnim_Treecko_1 ausente")
    if "sAnim_Spinda_1" in tables:
        fail("sAnim_Spinda_1 existe (esperava ausente: animacao por manchas)")
    if "sAnims_Spinda" not in text or "sAnim_GeneralFrame0" not in text:
        fail("sAnims_Spinda / sAnim_GeneralFrame0 ausentes")

    # Conjuntos de Unown/Deoxys tem que bater com a cadeia.
    unown_found = sorted(n for n in t1 if re.match(r"sAnim_Unown\w*_1$", n))
    if unown_found != sorted(UNOWN_1):
        fail("tabelas Unown _1 diferentes do esperado: %s"
             % sorted(set(unown_found) ^ set(UNOWN_1)))
    deoxys_found = sorted(n for n in t1 if n in DEOXYS_1)
    if deoxys_found != sorted(DEOXYS_1):
        fail("tabelas Deoxys _1 diferentes do esperado: %s"
             % sorted(set(deoxys_found) ^ set(DEOXYS_1)))

    # --- classificacao das _1 ---
    # O marcador e lido ANTES da classificacao: numa segunda execucao
    # as tabelas elegiveis ja estao em JUMP(0) e isso e o estado
    # esperado (SKIP), nao um estado parcial.
    marker_count = text.count(MARKER)
    if marker_count > 1:
        fail("marcador %s ocorre %d vezes" % (MARKER, marker_count))

    eligible = []
    exceptions = []  # (nome, motivo)
    treecko_state = None
    for name in sorted(t1):
        _span, cmds = t1[name]
        if name == "sAnim_Treecko_1":
            if cmds[-1] == ("JUMP", 0):
                treecko_state = "prototipo presente (JUMP(0))"
            elif cmds[-1] == ("END",):
                treecko_state = "prototipo ausente (END)"
            else:
                fail("sAnim_Treecko_1 com terminador inesperado: %r" % (cmds[-1],))
            continue
        if name in FIXED_EXCEPTIONS:
            if cmds[-1] != ("END",):
                fail("excecao %s com terminador inesperado: %r "
                     "(mudanca externa?)" % (name, cmds[-1]))
            if name == "sAnim_Egg_1":
                if [c for c in cmds] != [("FRAME", 0, 6), ("FRAME", 1, 6),
                                         ("FRAME", 2, 6), ("FRAME", 3, 6),
                                         ("END",)]:
                    fail("sAnim_Egg_1 com corpo diferente do esperado: %r" % (cmds,))
            elif name == "sAnim_Castform_1":
                if cmds != [("FRAME", 1, 1), ("END",)]:
                    fail("sAnim_Castform_1 com corpo diferente do esperado: %r" % (cmds,))
            elif any(c[0] == "FRAME" and c[1] > 1 for c in cmds):
                fail("excecao %s usa quadro >1: %r" % (name, cmds))
            exceptions.append((name, FIXED_EXCEPTIONS[name]))
            continue
        # Elegivel em principio: mede o ritmo antes de reescrever.
        if any(c[0] == "OTHER" for c in cmds):
            fail("tabela %s com comando desconhecido: %r" % (name, cmds))
        if cmds[-1] == ("JUMP", 0):
            if marker_count == 0:
                fail("tabela %s ja esta em JUMP(0) sem marcador "
                     "(estado parcial externo?)" % name)
            # Segunda execucao: valida o ritmo e conta como elegivel;
            # a deteccao de estado (SKIP vs parcial) vem depois.
            frames = [c for c in cmds if c[0] == "FRAME"]
            if any(c[1] > 1 for c in frames) or len(frames) < 2:
                fail("tabela %s em JUMP(0) com ritmo inesperado: %r"
                     % (name, cmds))
            eligible.append(name)
            continue
        if cmds[-1] != ("END",):
            fail("tabela %s com terminador inesperado: %r" % (name, cmds[-1]))
        frames = [c for c in cmds if c[0] == "FRAME"]
        if any(c[1] > 1 for c in frames):
            exceptions.append(
                (name, "ritmo usa quadro >1 (%r) — sem quadro 2/3 no "
                       "anim_front.png; excecao automatica" % (frames,)))
            continue
        if len(frames) < 2:
            exceptions.append(
                (name, "ritmo de 1 quadro so (%r) — nao e um ciclo; "
                       "excecao automatica" % (frames,)))
            continue
        eligible.append(name)

    # --- medicoes de ritmo (so elegiveis) ---
    rhythms = Counter()
    cycle_len = []
    for name in eligible:
        cmds = t1[name][1]
        rhythms[tuple(c for c in cmds[:-1])] += 1
        cycle_len.append(sum(c[2] for c in cmds if c[0] == "FRAME"))

    print("tabelas sAnim_*: %d (418 _1)" % len(tables))
    print("elegiveis para o loop: %d" % len(eligible))
    print("ritmos distintos entre as elegiveis: %d" % len(rhythms))
    print("duracao do ciclo (frames): min=%d max=%d media=%.1f"
          % (min(cycle_len), max(cycle_len),
             sum(cycle_len) / float(len(cycle_len))))
    print("ritmo mais comum: %d tabelas: %s"
          % (rhythms.most_common(1)[0][1],
             ", ".join("FRAME(%d,%d)" % (c[1], c[2])
                       for c in rhythms.most_common(1)[0][0])))
    print("Treecko: %s (nao tocado)" % treecko_state)
    print("excecoes (%d):" % (len(exceptions) + 1))
    print("  - sAnim_Spinda_1: nao existe (sAnims_Spinda = "
          "{sAnim_GeneralFrame0}, animacao por manchas)")
    for name, reason in exceptions:
        print("  - %s: %s" % (name, reason))

    # --- deteccao de estado / idempotencia ---
    if marker_count == 1:
        # Ja aplicado: todas as elegiveis tem que estar em JUMP(0).
        still_end = [n for n in eligible if t1[n][1][-1] == ("END",)]
        if still_end:
            fail("estado parcial: marcador presente mas %d tabelas "
                 "ainda terminam em END (ex.: %s)"
                 % (len(still_end), still_end[0]))
        print("SKIP: expansao B ja aplicada (marcador presente, %d "
              "tabelas em JUMP(0))" % len(eligible))
        return 0

    print("mudanca: %d tabelas _1: ANIMCMD_END -> ANIMCMD_JUMP(0) "
          "(ritmo de cada uma preservado); +1 linha de marcador no "
          "topo de %s" % (len(eligible), ANIMS_REL))
    print("sha256 antes: %s" % sha256_bytes(raw))
    if dry:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao (por tabela, via spans) ---
    new_text = text
    # Substituicao de tras para frente para nao invalidar os spans.
    replaced = 0
    for name in sorted(eligible, key=lambda n: t1[n][0][0], reverse=True):
        (start, end), cmds = t1[name]
        span = new_text[start:end]
        if span.count("ANIMCMD_END,") != 1:
            fail("tabela %s: %d ocorrencias de ANIMCMD_END, esperava 1"
                 % (name, span.count("ANIMCMD_END,")))
        new_span = span.replace("ANIMCMD_END,", "ANIMCMD_JUMP(0),", 1)
        new_text = new_text[:start] + new_span + new_text[end:]
        replaced += 1
    if replaced != len(eligible):
        fail("substituicoes: %d, esperava %d" % (replaced, len(eligible)))
    marker_line = ("// %s: expansao B da animacao (opcao B, 1.7) — "
                   "tabelas sAnim_*_1 em loop dos 2 quadros "
                   "(ANIMCMD_END -> ANIMCMD_JUMP(0)); ritmos preservados; "
                   "Treecko mantem o prototipo; excecoes: Castform, Unown, "
                   "Deoxys, Spinda, Ovo, None.\n" % MARKER)
    new_text = marker_line + new_text

    # --- auto-verificacao antes de escrever ---
    new_tables = parse_tables(new_text)
    if len(new_tables) != EXPECTED_TABLES:
        fail("auto-verificacao: %d tabelas apos a reescrita" % len(new_tables))
    for name in eligible:
        if new_tables[name][1][-1] != ("JUMP", 0):
            fail("auto-verificacao: %s nao terminou em JUMP(0)" % name)
        if new_tables[name][1][:-1] != t1[name][1][:-1]:
            fail("auto-verificacao: ritmo de %s mudou" % name)
    for name in exceptions:
        pass
    for name, _reason in exceptions:
        if new_tables[name][1] != t1[name][1]:
            fail("auto-verificacao: excecao %s mudou" % name)
    if new_tables["sAnim_Treecko_1"][1] != t1["sAnim_Treecko_1"][1]:
        fail("auto-verificacao: sAnim_Treecko_1 mudou")
    # Todas as tabelas nao-_1 e a _1 do Treecko tem que estar
    # byte-identicas (comparacao por span, nao so por comandos).
    for name, ((start, end), _cmds) in tables.items():
        if name in eligible:
            continue
        if text[start:end] not in new_text:
            fail("auto-verificacao: tabela %s nao esta byte-identica" % name)

    with open(anims_path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois: %s" % sha256_bytes(new_text.encode("utf-8")))
    print("APLICADO: %s (%d tabelas _1 em JUMP(0))"
          % (ANIMS_REL, len(eligible)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
