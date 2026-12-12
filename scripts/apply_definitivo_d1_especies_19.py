#!/usr/bin/env python3
r"""Fatia D1 da 1.9: Definitivo — dados de especies (stats + habilidades).

O que faz (1.9/DECISOES-D12-D22.md, D14 + D15)
------------------------------------------------
Edita UM arquivo, `src/data/pokemon/species_info.h`, por sitio, nunca
por rename global. Nao toca em `.types` nem em `genderRatio` (D6/D16:
nada de tipos, nada de generos).

D14 — stats, regra fixa: adotar so blocos com Δ total <= +50 E total
final <= 480, E somente onde os 6 stats antigos do doc batem com os da
arvore. Motivo medido: o Modern Emerald (pin ff218fc) JA tem stats
proprios, diferentes do Fire Red vanilla do doc — aplicar o bloco novo
por cima de outra base seria nerf disfarcado em varias especies
(ex.: Magcargo 80 Atk -> 60, Minun 70 HP -> 60). Lote aplicado: 9
especies (Butterfree, Beedrill, Raticate, Tangela, Persian, Granbull,
Breloom, Lanturn, Sandslash). As outras 84 linhas-especie nao foram
aplicadas: 83 descartadas (28 so pela regra, 18 so pela base
divergente, 37 pelos dois motivos) + 1 bloco ambiguo ("Dusclop"). Detalhe em
VERIFICACAO-D1.md §2.

D15 — habilidades, regra de slot (adendo da coordenacao,
1.9/DECISOES-D12-D22.md, D15): adotar as 20 linhas listadas + as 7
atribuicoes †, CONFIRMADAS no XML do docx (ordem texto-antes-dos-
sprites do proximo paragrafo + mapeamento 1:1; ver VERIFICACAO-D1.md
§3). Total: 27 linhas, 55 especies. Excluidas: Drizzle, Drought,
Huge Power, Speed Boost. Regra de slot: a habilidade nova vai para
o slot 1 (ou os dois slots, na ordem listada, quando o doc traz
"/"); o slot 2 existente e PRESERVADO, exceto se duplicar a nova
(vira ABILITY_NONE) — neste lote nenhum slot 2 duplica a nova, entao
o caso nao ocorre. A troca do Definitivo e da habilidade primaria,
nao um apagao: o slot 1 antigo sai (perda conhecida e aceita, ex.:
Growlithe perde Intimidate e fica {FLAME_BODY, FLASH_FIRE}), mas o
slot 2 antigo fica (ex.: Ledyba mantem Early Bird, Ralts mantem
Trace, Nosepass mantem Magnet Pull, Chansey mantem Serene Grace,
Chinchou/Lanturn mantem Illuminate, Tropius mantem Chlorophyll,
Spoink/Grumpig mantem Own Tempo, Heracross mantem Guts,
Magnemite mantem Sturdy, Staryu mantem Natural Cure, Voltorb mantem
Static, Abra mantem Inner Focus, Rhyhorn/Aron mantem Rock Head,
Natu mantem Early Bird).

Casos especiais:
- Qwilfish: Speed "470" do doc e typo; o bloco seria aplicado com
  Speed mantido (85) — mas a base da arvore diverge do doc
  (75/95/85/65/75/85), entao o bloco foi DESCARTADO pela base.
- "Dusclop" (455 -> 475): ambiguo, nao bate com Dusclops — NAO
  aplicado, registrado como descartado.
- Blocos de grupo: aplicados so onde os valores antigos batem; o
  bloco Cubone/Marowak foi descartado inteiro (Cubone 50/50/95/40/
  50/35 e Marowak 65/80/110/50/80/45; o doc traz 60/80/110/50/80/45,
  que nao bate com nenhum dos dois).

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- `src/data/pokemon/species_info.h` existe, UTF-8, LF (sem CRLF).
- `include/constants/abilities.h` existe e define todas as
  constantes ABILITY_* usadas (verificacao em tempo de execucao).
- Cada bloco de especie ocorre exatamente 1 vez (fail-high).
- Cada especie do lote esta no estado pendente (valores antigos
  exatos) ou no estado aplicado (valores novos exatos); qualquer
  estado misto aborta (conflito) sem escrever.
- O marcador ocorre 0 vezes (pendente) ou 1 vez (aplicado).
- `.types` e `.genderRatio` de cada bloco editado sao lidos e
  comparados antes/depois: nao podem mudar.

Uso: apply_definitivo_d1_especies_19.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime o plano e sai 0 sem modificar nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.9, D1 (dados de especies). Nao gera BPS,
  nao sobe nada.
"""

import argparse
import os
import re
import sys

MARKER = "EDU_DEFINITIVO_D1_19"
SPECIES_FILE = "src/data/pokemon/species_info.h"
ABILITIES_FILE = "include/constants/abilities.h"

# Ordem dos campos no struct: HP, Atk, Def, SpA, SpD, Spe.
FIELDS = ["baseHP", "baseAttack", "baseDefense",
          "baseSpAttack", "baseSpDefense", "baseSpeed"]

# --- D14: especie -> (stats antigos [HP,Atk,Def,SpA,SpD,Spe],
#                      {campo: valor novo}) ---
STATS = {
    "BUTTERFREE": ([60, 45, 50, 80, 80, 70],
                   {"baseHP": 70, "baseAttack": 65, "baseDefense": 70}),
    "BEEDRILL": ([65, 80, 40, 45, 80, 75],
                 {"baseDefense": 80, "baseSpeed": 85}),
    "RATICATE": ([55, 81, 60, 50, 70, 97],
                 {"baseHP": 65, "baseDefense": 72, "baseSpAttack": 75}),
    "TANGELA": ([65, 55, 115, 100, 40, 60],
                {"baseHP": 75, "baseSpDefense": 75}),
    "PERSIAN": ([65, 70, 60, 65, 65, 115],
                {"baseHP": 75, "baseAttack": 90, "baseDefense": 70}),
    "GRANBULL": ([90, 120, 75, 60, 60, 45],
                 {"baseSpAttack": 70, "baseSpDefense": 70,
                  "baseSpeed": 55}),
    "BRELOOM": ([60, 130, 80, 60, 60, 70],
                {"baseSpDefense": 80}),
    "LANTURN": ([125, 58, 58, 76, 76, 67],
                {"baseDefense": 78}),
    "SANDSLASH": ([75, 100, 110, 45, 55, 65],
                  {"baseSpAttack": 55, "baseSpDefense": 65}),
}

# --- D15: especie -> (hab1 antiga, hab2 antiga, hab1 nova, hab2 nova)
# "NONE" = ABILITY_NONE. Regra de slot (adendo D15): linha simples ->
# {NOVA, slot2 antigo} (slot2 vira NONE so se duplicar a nova — nao
# ocorre neste lote); linha com "/" -> {NOVA1, NOVA2} na ordem listada.
ABILITIES = {
    # 20 linhas adotadas (decisao D15).
    "SWABLU": ("NATURAL_CURE", "NONE", "CLOUD_NINE", "NONE"),
    "ALTARIA": ("NATURAL_CURE", "NONE", "CLOUD_NINE", "NONE"),
    "PIDGEY": ("KEEN_EYE", "NONE", "PRESSURE", "NONE"),
    "PIDGEOTTO": ("KEEN_EYE", "NONE", "PRESSURE", "NONE"),
    "PIDGEOT": ("KEEN_EYE", "NONE", "PRESSURE", "NONE"),
    "SPEAROW": ("KEEN_EYE", "NONE", "KEEN_EYE", "HUSTLE"),
    "FEAROW": ("KEEN_EYE", "NONE", "KEEN_EYE", "HUSTLE"),
    "BARBOACH": ("OBLIVIOUS", "NONE", "RAIN_DISH", "NONE"),
    "WHISCASH": ("OBLIVIOUS", "NONE", "RAIN_DISH", "NONE"),
    "PARAS": ("EFFECT_SPORE", "NONE", "NATURAL_CURE", "NONE"),
    "PARASECT": ("EFFECT_SPORE", "NONE", "NATURAL_CURE", "NONE"),
    "LEDYBA": ("SWARM", "EARLY_BIRD", "NATURAL_CURE", "EARLY_BIRD"),
    "LEDIAN": ("SWARM", "EARLY_BIRD", "NATURAL_CURE", "EARLY_BIRD"),
    "SPINARAK": ("SWARM", "INSOMNIA", "EFFECT_SPORE", "INSOMNIA"),
    "ARIADOS": ("SWARM", "INSOMNIA", "EFFECT_SPORE", "INSOMNIA"),
    "NOSEPASS": ("STURDY", "MAGNET_PULL", "VITAL_SPIRIT", "MAGNET_PULL"),
    "RHYHORN": ("LIGHTNING_ROD", "ROCK_HEAD", "STURDY", "ROCK_HEAD"),
    "RHYDON": ("LIGHTNING_ROD", "ROCK_HEAD", "STURDY", "ROCK_HEAD"),
    "ARON": ("STURDY", "ROCK_HEAD", "BATTLE_ARMOR", "ROCK_HEAD"),
    "LAIRON": ("STURDY", "ROCK_HEAD", "BATTLE_ARMOR", "ROCK_HEAD"),
    "AGGRON": ("STURDY", "ROCK_HEAD", "BATTLE_ARMOR", "ROCK_HEAD"),
    "NATU": ("SYNCHRONIZE", "EARLY_BIRD", "BATTLE_ARMOR", "EARLY_BIRD"),
    "XATU": ("SYNCHRONIZE", "EARLY_BIRD", "BATTLE_ARMOR", "EARLY_BIRD"),
    "ELEKID": ("STATIC", "NONE", "VOLT_ABSORB", "NONE"),
    "ELECTABUZZ": ("STATIC", "NONE", "VOLT_ABSORB", "NONE"),
    "CHINCHOU": ("VOLT_ABSORB", "ILLUMINATE", "SWIFT_SWIM", "ILLUMINATE"),
    "LANTURN": ("VOLT_ABSORB", "ILLUMINATE", "SWIFT_SWIM", "ILLUMINATE"),
    "CHANSEY": ("NATURAL_CURE", "SERENE_GRACE", "CUTE_CHARM", "SERENE_GRACE"),
    "BLISSEY": ("NATURAL_CURE", "SERENE_GRACE", "CUTE_CHARM", "SERENE_GRACE"),
    "KANGASKHAN": ("EARLY_BIRD", "NONE", "OWN_TEMPO", "EARLY_BIRD"),
    "TROPIUS": ("THICK_FAT", "CHLOROPHYLL", "OVERGROW", "CHLOROPHYLL"),
    "WINGULL": ("KEEN_EYE", "NONE", "TORRENT", "NONE"),
    "PELIPPER": ("KEEN_EYE", "NONE", "TORRENT", "NONE"),
    "SPOINK": ("THICK_FAT", "OWN_TEMPO", "TRACE", "OWN_TEMPO"),
    "GRUMPIG": ("THICK_FAT", "OWN_TEMPO", "TRACE", "OWN_TEMPO"),
    "GROWLITHE": ("INTIMIDATE", "FLASH_FIRE", "FLAME_BODY", "FLASH_FIRE"),
    "ARCANINE": ("INTIMIDATE", "FLASH_FIRE", "FLAME_BODY", "FLASH_FIRE"),
    "HOUNDOUR": ("EARLY_BIRD", "FLASH_FIRE", "FLASH_FIRE", "INTIMIDATE"),
    "HOUNDOOM": ("EARLY_BIRD", "FLASH_FIRE", "FLASH_FIRE", "INTIMIDATE"),
    # 7 atribuicoes † — confirmadas no XML do docx (VERIFICACAO-D1 §3).
    "MACHOP": ("GUTS", "NONE", "LIMBER", "NONE"),
    "MACHOKE": ("GUTS", "NONE", "LIMBER", "NONE"),
    "MACHAMP": ("GUTS", "NONE", "LIMBER", "NONE"),
    "HERACROSS": ("SWARM", "GUTS", "COMPOUND_EYES", "GUTS"),
    "MAGNEMITE": ("MAGNET_PULL", "STURDY", "LEVITATE", "STURDY"),
    "MAGNETON": ("MAGNET_PULL", "STURDY", "LEVITATE", "STURDY"),
    "STARYU": ("ILLUMINATE", "NATURAL_CURE", "LEVITATE", "NATURAL_CURE"),
    "STARMIE": ("ILLUMINATE", "NATURAL_CURE", "LEVITATE", "NATURAL_CURE"),
    "VOLTORB": ("SOUNDPROOF", "STATIC", "COMPOUND_EYES", "STATIC"),
    "ELECTRODE": ("SOUNDPROOF", "STATIC", "COMPOUND_EYES", "STATIC"),
    "ABRA": ("SYNCHRONIZE", "INNER_FOCUS", "PRESSURE", "INNER_FOCUS"),
    "KADABRA": ("SYNCHRONIZE", "INNER_FOCUS", "PRESSURE", "INNER_FOCUS"),
    "ALAKAZAM": ("SYNCHRONIZE", "INNER_FOCUS", "PRESSURE", "INNER_FOCUS"),
    "RALTS": ("SYNCHRONIZE", "TRACE", "INSOMNIA", "TRACE"),
    "KIRLIA": ("SYNCHRONIZE", "TRACE", "INSOMNIA", "TRACE"),
    "GARDEVOIR": ("SYNCHRONIZE", "TRACE", "INSOMNIA", "TRACE"),
}

# Especies com stats E habilidades (a ordem de aplicacao nao importa:
# os dois campos vivem no mesmo bloco e sao editados juntos).
ALL_SPECIES = sorted(set(STATS) | set(ABILITIES))

BLOCK_PAT = (r"(\[SPECIES_%s\] =\s*\n    \{\n)(.*?)(\n    \},)")


def block_re(name):
    return re.compile(BLOCK_PAT % name, re.S)


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def parse_block(name, body):
    """Extrai os 6 stats, as 2 habilidades, .types e .genderRatio
    do corpo de um bloco de especie. Falha se algum campo faltar."""
    vals = {}
    for field in FIELDS:
        m = re.search(r"\." + field + r"\s*=\s*(\d+)\s*,", body)
        if not m:
            fail("bloco %s sem o campo .%s" % (name, field))
        vals[field] = int(m.group(1))
    m = re.search(r"\.abilities\s*=\s*\{(\w+),\s*(\w+)\}", body)
    if not m:
        fail("bloco %s sem .abilities" % name)
    ab = (m.group(1).replace("ABILITY_", ""),
          m.group(2).replace("ABILITY_", ""))
    m = re.search(r"\.types\s*=\s*\{[^}]+\}", body)
    if not m:
        fail("bloco %s sem .types" % name)
    types = m.group(0)
    m = re.search(r"\.genderRatio\s*=\s*[^,]+,", body)
    if not m:
        fail("bloco %s sem .genderRatio" % name)
    gender = m.group(0)
    return vals, ab, types, gender


def new_stats(name):
    old, changes = STATS[name]
    out = list(old)
    for field, val in changes.items():
        out[FIELDS.index(field)] = val
    return out


def apply_block(name, body):
    """Aplica as edicoes de stats/habilidades no corpo do bloco.
    Devolve o corpo novo. Falha se algum valor esperado nao casar."""
    new_body = body
    if name in STATS:
        for field, val in STATS[name][1].items():
            pat = re.compile(r"(\." + field + r"\s*=\s*)\d+(\s*,)")
            m = pat.search(new_body)
            if not m:
                fail("bloco %s: campo .%s sumiu" % (name, field))
            new_body = pat.sub(lambda mm: mm.group(1) + str(val)
                               + mm.group(2), new_body, count=1)
    if name in ABILITIES:
        _o1, _o2, n1, n2 = ABILITIES[name]
        pat = re.compile(r"(\.abilities\s*=\s*\{)\w+,\s*\w+(\})")
        m = pat.search(new_body)
        if not m:
            fail("bloco %s: .abilities sumiu" % name)
        new_body = pat.sub(lambda mm: mm.group(1) + "ABILITY_" + n1
                           + ", ABILITY_" + n2 + mm.group(2),
                           new_body, count=1)
    return new_body


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    # --- precondicoes: arquivos existem, UTF-8, LF ---
    path = repo + "/" + SPECIES_FILE
    try:
        raw = read_bytes(path)
    except OSError:
        fail("arquivo nao existe: %s" % path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % SPECIES_FILE)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % SPECIES_FILE)
    try:
        ab_raw = read_bytes(repo + "/" + ABILITIES_FILE).decode("utf-8")
    except OSError:
        fail("arquivo nao existe: %s" % ABILITIES_FILE)
    defined = set(re.findall(r"#define (ABILITY_\w+)", ab_raw))
    used = set()
    for name in ALL_SPECIES:
        if name in ABILITIES:
            for ab in ABILITIES[name]:
                used.add("ABILITY_" + ab)
    missing = sorted(used - defined)
    if missing:
        fail("constantes de habilidade ausentes em %s: %s"
             % (ABILITIES_FILE, ", ".join(missing)))
    # Regra de slot (adendo D15): nenhuma especie pode terminar com a
    # mesma habilidade nos dois slots — duplicata vira ABILITY_NONE.
    for name in ALL_SPECIES:
        if name in ABILITIES and ABILITIES[name][2] == ABILITIES[name][3]:
            fail("regra de slot: [SPECIES_%s] com habilidade duplicada "
                 "%s nos dois slots" % (name, ABILITIES[name][2]))

    # --- estado atual, por especie ---
    marker_count = text.count(MARKER)
    blocks = {}
    states = {}
    for name in ALL_SPECIES:
        m = block_re(name)
        hits = list(m.finditer(text))
        if len(hits) != 1:
            fail("bloco [SPECIES_%s] ocorre %d vezes (esperava 1)"
                 % (name, len(hits)))
        head, body, tail = hits[0].group(1), hits[0].group(2), hits[0].group(3)
        blocks[name] = (hits[0].start(), hits[0].end(), head, body, tail)
        vals, ab, _types, _gender = parse_block(name, body)
        old_stats = (name in STATS and
                     [vals[f] for f in FIELDS] == STATS[name][0])
        new_stats_ok = (name in STATS and
                        [vals[f] for f in FIELDS] == new_stats(name))
        old_ab = (name in ABILITIES and
                  ab == ABILITIES[name][:2])
        new_ab = (name in ABILITIES and
                  ab == ABILITIES[name][2:])
        want_stats = name in STATS
        want_ab = name in ABILITIES
        if ((not want_stats or old_stats) and
                (not want_ab or old_ab)):
            states[name] = "pendente"
        elif ((not want_stats or new_stats_ok) and
                (not want_ab or new_ab)):
            states[name] = "aplicado"
        else:
            states[name] = "conflito"
    n_pend = sum(1 for s in states.values() if s == "pendente")
    n_appl = sum(1 for s in states.values() if s == "aplicado")
    n_conf = sum(1 for s in states.values() if s == "conflito")

    all_applied = (n_appl == len(ALL_SPECIES) and marker_count == 1)
    all_pending = (n_pend == len(ALL_SPECIES) and marker_count == 0)
    if all_applied:
        print("SKIP: D1 ja aplicada (%d especies, marcador presente)"
              % len(ALL_SPECIES))
        return 0
    if not all_pending:
        for name in ALL_SPECIES:
            if states[name] == "conflito":
                fail("estado parcial: [SPECIES_%s] nem com os valores "
                     "antigos nem com os novos" % name)
        if marker_count not in (0, 1):
            fail("estado parcial: marcador ocorre %d vezes" % marker_count)
        if n_appl:
            fail("estado parcial: %d especies aplicadas, %d pendentes, "
                 "marcador=%d" % (n_appl, n_pend, marker_count))
        fail("estado parcial nao diagnosticado (marcador=%d)"
             % marker_count)

    n_stat_edits = sum(len(v[1]) for v in STATS.values())
    print("especies: %d (%d com stats, %d com habilidades, %d com ambos)"
          % (len(ALL_SPECIES), len(STATS), len(ABILITIES),
             len(set(STATS) & set(ABILITIES))))
    print("edicoes de stats: %d campos em %d especies"
          % (n_stat_edits, len(STATS)))
    print("edicoes de habilidades: %d especies" % len(ABILITIES))
    print("arquivo: %s (1 arquivo; .types e .genderRatio intactos)"
          % SPECIES_FILE)
    if args.check:
        print("CHECK: pendente (marcador ausente, valores antigos)")
        return 1
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao (em memoria), com round-trip ---
    new_text = text
    # Editar de tras para frente para nao deslocar as posicoes.
    for name in sorted(blocks, key=lambda n: blocks[n][0], reverse=True):
        start, end, head, body, tail = blocks[name]
        new_body = apply_block(name, body)
        # Round-trip: reverter as edicoes reproduz o corpo original.
        rt_body = new_body
        if name in STATS:
            for field, val in STATS[name][1].items():
                old_val = STATS[name][0][FIELDS.index(field)]
                pat = re.compile(r"(\." + field + r"\s*=\s*)" +
                                 str(val) + r"(\s*,)")
                rt_body = pat.sub(lambda mm: mm.group(1) + str(old_val)
                                  + mm.group(2), rt_body, count=1)
        if name in ABILITIES:
            o1, o2, _n1, _n2 = ABILITIES[name]
            pat = re.compile(r"(\.abilities\s*=\s*\{)\w+,\s*\w+(\})")
            rt_body = pat.sub(lambda mm: mm.group(1) + "ABILITY_" + o1
                              + ", ABILITY_" + o2 + mm.group(2),
                              rt_body, count=1)
        if rt_body != body:
            fail("auto-verificacao: round-trip nao reproduz o original "
                 "em [SPECIES_%s]" % name)
        # .types e .genderRatio nao podem mudar.
        _v, _a, types_old, gender_old = parse_block(name, body)
        _v2, _a2, types_new, gender_new = parse_block(name, new_body)
        if types_old != types_new or gender_old != gender_new:
            fail("auto-verificacao: .types/.genderRatio mudou em "
                 "[SPECIES_%s]" % name)
        new_text = new_text[:start] + head + new_body + tail + new_text[end:]

    # Marcador: antes de `const struct SpeciesInfo gSpeciesInfo[] =`.
    anchor = "const struct SpeciesInfo gSpeciesInfo[] =\n{"
    if new_text.count(anchor) != 1:
        fail("auto-verificacao: ancora do marcador ocorre %d vezes "
             "(esperava 1)" % new_text.count(anchor))
    marker_line = ("/* %s: D1 da 1.9 - stats (D14, 9 especies) e "
                   "habilidades (D15, 55 especies) do Definitivo; "
                   ".types e .genderRatio intactos. */\n" % MARKER)
    new_text = new_text.replace(anchor, marker_line + anchor, 1)

    # --- auto-verificacao do texto novo antes de escrever ---
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a aplicacao")
    for name in ALL_SPECIES:
        m = block_re(name)
        hits = list(m.finditer(new_text))
        if len(hits) != 1:
            fail("auto-verificacao: bloco [SPECIES_%s] ocorre %d vezes "
                 "apos a aplicacao" % (name, len(hits)))
        vals, ab, _t, _g = parse_block(name, hits[0].group(2))
        if name in STATS and [vals[f] for f in FIELDS] != new_stats(name):
            fail("auto-verificacao: stats novos nao conferem em "
                 "[SPECIES_%s]" % name)
        if name in ABILITIES and ab != ABILITIES[name][2:]:
            fail("auto-verificacao: habilidades novas nao conferem em "
                 "[SPECIES_%s]" % name)

    # --- escrita ---
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("APLICADO: D1 da 1.9 — Definitivo, dados de especies "
          "(%d especies em %s)" % (len(ALL_SPECIES), SPECIES_FILE))
    return 0


if __name__ == "__main__":
    sys.exit(main())
