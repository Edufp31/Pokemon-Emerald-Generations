#!/usr/bin/env python3
r"""Fix do Bug 02 da 1.7: reverte o loop da expansao B (e do prototipo).

Causa raiz (medida, 2026-12-09 21:16 BRT)
----------------------------------------
A expansao B (``apply_edu_treecko_expansao_b_17.py``) trocou o
``ANIMCMD_END`` final de 382 tabelas ``sAnim_*_1`` por
``ANIMCMD_JUMP(0)``, e o prototipo do Treecko ja terminava em
``JUMP(0)``. A animacao 1 passou a repetir para sempre, e o
``animEnded`` do sprite nunca e setado. Isso trava o intro de TODA
batalha, antes do mon do jogador aparecer — por isso o Eduardo
confirmou (21:15 BRT) que QUALQUER inicial falha, nao so o
Cyndaquil e nao so o Treecko:

1. ``OpponentHandleLoadMonSprite`` (batalha selvagem) carrega o
   Zigzagoon e chama ``DoMonFrontSpriteAnimation``: ``StartSpriteAnim
   (sprite, 1)`` (``HasTwoFramesAnimation(ZIGZAGOON)`` e verdadeiro)
   + ``LaunchAnimationTaskForFrontSprite(ANIM_H_SLIDE)``.
2. ``Task_HandleMonAnimation`` (``pokemon_animation.c``) poe o
   callback do sprite em ``Anim_HorizontalSlide`` -> ``HorizontalSlide``
   (40 frames) -> ``WaitAnimEnd``.
3. ``WaitAnimEnd`` (unico leitor de ``animEnded`` em
   ``pokemon_animation.c``) espera ``sprite->animEnded`` — que nunca
   acontece, porque a animacao 1 esta em loop.
4. ``TryShinyAnimAfterMonAnim`` (``battle_controller_opponent.c``)
   espera ``callback == SpriteCallbackDummy`` para chamar
   ``OpponentBufferExecCompleted()`` — nunca acontece.
5. ``gBattleControllerExecFlags`` nunca zera, e
   ``BattleIntroDrawPartySummaryScreens`` (``battle_main.c``) fica
   esperando para sempre: nenhuma mensagem ("O Zigzagoon selvagem
   apareceu!"), nenhum arremesso da Poke Bola, nenhum mon do jogador,
   nenhuma placa do jogador. O Zigzagoon continua animando (o loop)
   e a placa dele ja apareceu por um callback de sprite independente
   — exatamente a captura do Eduardo.

A auditoria de seguranca da expansao B estava errada: ela verificou
``battle_main.c`` (que le ``animEnded`` da animacao 0) mas nao
``pokemon_animation.c``, onde 131 das 151 funcoes de animacao de
frente terminam (direta ou indiretamente) em ``WaitAnimEnd``. Ou
seja: praticamente todo oponente selvagem trava o intro, nao so o
Zigzagoon.

Segundo travamento (Treecko): ``BattleAnimateBackSprite``
(``pokemon.c``) faz ``StartSpriteAnim(sprite, 1)`` so para o Treecko,
e ``SpriteCB_WaitForBattlerBallReleaseAnim``
(``battle_gfx_sfx_util.c``) espera ``animEnded`` do sprite de costas
— que tambem nunca acontece com o loop do prototipo. Por isso este
script reverte TAMBEM a tabela do Treecko. Sem isso, 8 iniciais
voltariam e o Treecko continuaria travando no arremesso.

O que muda
----------
1. ``src/data/pokemon_graphics/front_pic_anims.h``: o
   ``ANIMCMD_JUMP(0)`` final de 383 tabelas ``_1`` volta a ser
   ``ANIMCMD_END`` — as 382 da expansao B + ``sAnim_Treecko_1``.
   Nenhum quadro e acrescentado e nenhum ritmo e inventado: a
   sequencia de ``ANIMCMD_FRAME`` de cada tabela e preservada byte a
   byte. O prototipo do Treecko mantem os 4 quadros (0,1,2,3); so o
   loop some — a animacao passa a tocar uma vez e parar, como o
   original. O loop continuo volta na 1.8, com o fix do sistema de
   animacao (``WaitAnimEnd`` nao pode depender de ``animEnded`` de
   uma animacao em loop).
2. A linha de marcador da expansao B (``EDU_TREECKO_EXPANSAO_B_17``,
   primeira linha do arquivo) e removida e substituida por uma linha
   de marcador deste revert (``EDU_BUG02_REVERT_EXPANSAO_B_17``).
3. Nada mais muda: nenhum PNG, nenhum ``.c``, nenhuma tabela
   ``_0``/``_2``/``_3``/``_4``, nenhum mecanismo do traseiro, e o
   marcador do prototipo do Treecko (``EDU_TREECKO_ANIM_4FRAMES``)
   continua presente — re-rodar o script do prototipo depois deste
   revert imprime SKIP (marcador presente) e NAO reintroduz o loop.

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- O arquivo tem exatamente 480 tabelas ``sAnim_*`` (418 ``_1``).
- O marcador da expansao B esta presente exatamente 1 vez e o
  marcador deste revert esta ausente (ou: revert ja aplicado —
  marcador do revert presente, B ausente, 383 tabelas em END —
  segunda execucao imprime SKIP e sai 0).
- As 382 tabelas da expansao B terminam em ``ANIMCMD_JUMP(0)`` e
  so usam quadros 0/1, com 2+ quadros; ``sAnim_Treecko_1`` termina
  em ``JUMP(0)`` com os quadros 0,1,2,3 do prototipo.
- As 35 excecoes (Castform, Unown x28, Deoxys x4, Ovo, None)
  terminam em ``ANIMCMD_END`` e nao mudam.
- ``MAX_MON_PIC_FRAMES == 4`` e ``ANIMCMD_JUMP`` existe.

Uso: fix_bug02_revert_expansao_b_17.py [--dry-run] --repo <repo>
  --dry-run: mede os ritmos, imprime o plano e as excecoes, sai 0
    sem modificar nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.7, depois da expansao B (passo 121).
  Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import re
import sys
from collections import Counter

MARKER_B = "EDU_TREECKO_EXPANSAO_B_17"
MARKER_FIX = "EDU_BUG02_REVERT_EXPANSAO_B_17"
MARKER_PROTO = "EDU_TREECKO_ANIM_4FRAMES"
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

# Excecoes fixas da expansao B: nome -> motivo (nao mudam aqui).
FIXED_EXCEPTIONS = {}
FIXED_EXCEPTIONS["sAnim_Castform_1"] = (
    "seletor de forma (1 quadro: FRAME(1,1)), nao um ciclo; "
    "HasTwoFramesAnimation(CASTFORM) falso")
for name in UNOWN_1:
    FIXED_EXCEPTIONS[name] = (
        "HasTwoFramesAnimation(UNOWN) falso — a tabela _1 nunca e "
        "iniciada em batalha nem no Resumo")
for name in DEOXYS_1:
    FIXED_EXCEPTIONS[name] = (
        "HasTwoFramesAnimation(DEOXYS) falso — a tabela _1 nunca e "
        "iniciada em batalha nem no Resumo")
FIXED_EXCEPTIONS["sAnim_Egg_1"] = (
    "ciclo 0-1-2-3; quadros 2/3 nao existem no anim_front.png 64x128 "
    "atual; o Ovo nao batalha")
FIXED_EXCEPTIONS["sAnim_None_1"] = "SPECIES_NONE, nunca exibido"

# Ritmo exato do prototipo do Treecko (4 quadros desenhados a mao).
TREECKO_FRAMES = [("FRAME", 0, 6), ("FRAME", 1, 12),
                  ("FRAME", 2, 15), ("FRAME", 3, 6)]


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

    # --- marcadores: B aplicado? revert ja aplicado? ---
    # (ordem: primeiro o estado B/revert, para o diagnostico mais
    # claro; depois o marcador do prototipo, que tem que existir
    # porque o revert tambem toca a tabela do Treecko.)
    b_count = text.count(MARKER_B)
    fix_count = text.count(MARKER_FIX)
    if b_count > 1:
        fail("marcador B %s ocorre %d vezes" % (MARKER_B, b_count))
    if fix_count > 1:
        fail("marcador do revert %s ocorre %d vezes" % (MARKER_FIX, fix_count))
    if b_count == 0 and fix_count == 0:
        fail("nem o marcador B nem o do revert presentes — a expansao B "
             "nao parece aplicada; nada a reverter")
    if b_count == 1 and fix_count == 1:
        fail("marcadores B e do revert presentes ao mesmo tempo "
             "(estado parcial?)")
    proto_count = text.count(MARKER_PROTO)
    if proto_count != 1:
        fail("marcador do prototipo %s ocorre %d vezes (esperava 1; "
             "nao vou tocar no prototipo sem ele)" % (MARKER_PROTO, proto_count))

    # A linha do marcador B tem que ser a primeira linha do arquivo
    # (a expansao B a prependeu); o revert a remove e poe a sua.
    first_line = text.split("\n", 1)[0]
    if b_count == 1 and MARKER_B not in first_line:
        fail("marcador B nao esta na primeira linha do arquivo "
             "(layout inesperado)")

    # --- classificacao das _1 (espelho da expansao B) ---
    to_revert = []    # (nome, motivo) — JUMP(0) -> END
    exceptions = []   # (nome, motivo) — ficam em END
    treecko_state = None
    for name in sorted(t1):
        _span, cmds = t1[name]
        if name == "sAnim_Treecko_1":
            if cmds[:-1] != TREECKO_FRAMES:
                fail("sAnim_Treecko_1 com quadros diferentes do prototipo: %r"
                     % (cmds,))
            if cmds[-1] == ("JUMP", 0):
                treecko_state = "prototipo presente (JUMP(0))"
            elif cmds[-1] == ("END",):
                treecko_state = "prototipo sem loop (END)"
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
        # Em principio, tabela da expansao B: mede o ritmo.
        if any(c[0] == "OTHER" for c in cmds):
            fail("tabela %s com comando desconhecido: %r" % (name, cmds))
        frames = [c for c in cmds if c[0] == "FRAME"]
        if any(c[1] > 1 for c in frames):
            if cmds[-1] != ("END",):
                fail("tabela %s (quadro >1) com terminador inesperado: %r"
                     % (name, cmds[-1]))
            exceptions.append(
                (name, "ritmo usa quadro >1 (%r) — nunca entrou no loop; "
                       "excecao automatica" % (frames,)))
            continue
        if len(frames) < 2:
            if cmds[-1] != ("END",):
                fail("tabela %s (1 quadro) com terminador inesperado: %r"
                     % (name, cmds[-1]))
            exceptions.append(
                (name, "ritmo de 1 quadro so (%r) — nunca entrou no loop; "
                       "excecao automatica" % (frames,)))
            continue
        if cmds[-1] == ("JUMP", 0):
            to_revert.append((name, "loop da expansao B"))
        elif cmds[-1] == ("END",):
            if b_count == 1:
                fail("tabela %s ja esta em END com o marcador B presente "
                     "(estado parcial externo?)" % name)
            # Revert ja aplicado: END e o estado esperado.
            to_revert.append((name, "ja em END (revert aplicado)"))
        else:
            fail("tabela %s com terminador inesperado: %r" % (name, cmds[-1]))

    # --- medicoes de ritmo (so tabelas a reverter, sem o Treecko) ---
    rhythms = Counter()
    cycle_len = []
    for name, _reason in to_revert:
        cmds = t1[name][1]
        rhythms[tuple(c for c in cmds[:-1])] += 1
        cycle_len.append(sum(c[2] for c in cmds if c[0] == "FRAME"))

    print("tabelas sAnim_*: %d (418 _1)" % len(tables))
    print("tabelas a reverter (JUMP(0) -> END): %d" % len(to_revert))
    if cycle_len:
        print("ritmos distintos entre elas: %d" % len(rhythms))
        print("duracao do ciclo (frames): min=%d max=%d media=%.1f"
              % (min(cycle_len), max(cycle_len),
                 sum(cycle_len) / float(len(cycle_len))))
    print("Treecko: %s (4 quadros preservados; so o loop sai)" % treecko_state)
    print("excecoes que ficam em END (%d):" % (len(exceptions) + 1))
    print("  - sAnim_Spinda_1: nao existe (sAnims_Spinda = "
          "{sAnim_GeneralFrame0}, animacao por manchas)")
    for name, reason in exceptions:
        print("  - %s: %s" % (name, reason))

    # --- deteccao de estado / idempotencia ---
    if fix_count == 1:
        # Ja revertido: todas tem que estar em END.
        still_jump = [n for n, _r in to_revert if t1[n][1][-1] == ("JUMP", 0)]
        if still_jump:
            fail("estado parcial: marcador do revert presente mas %d "
                 "tabelas ainda terminam em JUMP(0) (ex.: %s)"
                 % (len(still_jump), still_jump[0]))
        if t1["sAnim_Treecko_1"][1][-1] != ("END",):
            fail("estado parcial: marcador do revert presente mas "
                 "sAnim_Treecko_1 ainda termina em JUMP(0)")
        print("SKIP: revert do Bug 02 ja aplicado (marcador presente, "
              "%d tabelas em END + Treecko em END)" % len(to_revert))
        return 0
    # B aplicado, revert pendente: exatamente 382 + Treecko.
    if len(to_revert) != 382:
        fail("tabelas da expansao B em JUMP(0): %d, esperava 382 "
             "(estado diferente da cadeia 1.7?)" % len(to_revert))
    if treecko_state != "prototipo presente (JUMP(0))":
        fail("Treecko em estado inesperado: %s" % treecko_state)

    print("mudanca: %d tabelas _1 + sAnim_Treecko_1: ANIMCMD_JUMP(0) -> "
          "ANIMCMD_END (ritmos preservados); marcador B removido, "
          "marcador do revert adicionado no topo de %s"
          % (len(to_revert), ANIMS_REL))
    print("sha256 antes: %s" % sha256_bytes(raw))
    if dry:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao (por tabela, via spans) ---
    new_text = text
    # Substituicao de tras para frente para nao invalidar os spans.
    targets = [n for n, _r in to_revert] + ["sAnim_Treecko_1"]
    replaced = 0
    for name in sorted(targets, key=lambda n: t1[n][0][0], reverse=True):
        (start, end), cmds = t1[name]
        span = new_text[start:end]
        if span.count("ANIMCMD_JUMP(0),") != 1:
            fail("tabela %s: %d ocorrencias de ANIMCMD_JUMP(0), esperava 1"
                 % (name, span.count("ANIMCMD_JUMP(0),")))
        new_span = span.replace("ANIMCMD_JUMP(0),", "ANIMCMD_END,", 1)
        new_text = new_text[:start] + new_span + new_text[end:]
        replaced += 1
    if replaced != len(targets):
        fail("substituicoes: %d, esperava %d" % (replaced, len(targets)))
    # Remove a linha do marcador B (primeira linha) e poe a do revert.
    if not new_text.startswith(first_line + "\n"):
        fail("primeira linha mudou durante a reescrita (inesperado)")
    new_text = new_text[len(first_line) + 1:]
    marker_line = ("// %s: fix do Bug 02 da 1.7 — revert do loop da "
                   "expansao B (ANIMCMD_JUMP(0) -> ANIMCMD_END em 382 "
                   "tabelas sAnim_*_1 + sAnim_Treecko_1); o loop travava "
                   "o intro de toda batalha (WaitAnimEnd espera "
                   "animEnded que nunca chega); ritmos e os 4 quadros do "
                   "prototipo do Treecko preservados; o loop continuo "
                   "volta na 1.8 com o fix do sistema de animacao.\n"
                   % MARKER_FIX)
    new_text = marker_line + new_text

    # --- auto-verificacao antes de escrever ---
    new_tables = parse_tables(new_text)
    if len(new_tables) != EXPECTED_TABLES:
        fail("auto-verificacao: %d tabelas apos a reescrita" % len(new_tables))
    for name in targets:
        if new_tables[name][1][-1] != ("END",):
            fail("auto-verificacao: %s nao terminou em END" % name)
        if new_tables[name][1][:-1] != t1[name][1][:-1]:
            fail("auto-verificacao: ritmo de %s mudou" % name)
    for name, _reason in exceptions:
        if new_tables[name][1] != t1[name][1]:
            fail("auto-verificacao: excecao %s mudou" % name)
    if new_text.count(MARKER_B) != 0:
        fail("auto-verificacao: marcador B ainda presente")
    if new_text.count(MARKER_FIX) != 1:
        fail("auto-verificacao: marcador do revert != 1")
    if new_text.count(MARKER_PROTO) != 1:
        fail("auto-verificacao: marcador do prototipo != 1")
    # Todas as tabelas nao-_1 e as excecoes tem que estar
    # byte-identicas (comparacao por span, nao so por comandos).
    for name, ((start, end), _cmds) in tables.items():
        if name in targets:
            continue
        if text[start:end] not in new_text:
            fail("auto-verificacao: tabela %s nao esta byte-identica" % name)

    with open(anims_path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois: %s" % sha256_bytes(new_text.encode("utf-8")))
    print("APLICADO: %s (%d tabelas _1 + Treecko em END)"
          % (ANIMS_REL, len(to_revert)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
