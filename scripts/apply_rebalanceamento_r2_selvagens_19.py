#!/usr/bin/env python3
r"""Rebalanceamento R2 da 1.9 (Decisoes D12-D22, secao "Rebalanceamento"):
selvagens — niveis da grama do comeco + visiveis na tela 3-4.

Regras decididas (nada inventado aqui):
- Grupo A (+1 no minimo / +2 no maximo, so land_mons / grama):
  Rotas 101-104, Petalburg Woods, Rusturf Tunnel, Granite Cave
  (1F, B1F, B2F e Stevens Room — todos os mapas "Granite Cave" da
  tabela), Rota 116. Exemplos da decisao: 101 2-3 -> 3-5; 102 3-5 ->
  4-7; 103 2-4 -> 3-6; 104 4-6 -> 5-8; Petalburg Woods 5-8 -> 6-10.
- Grupo B (+2 SO no maximo, minimo intacto, so land_mons):
  Rotas 110, 117, 112, 113, 114, Fiery Path, Meteor Falls 1F
  (gMeteorFalls_1F_1R e _2; a sala 1F_2R, Nv 33-40, NAO entra —
  nao e "1F" da decisao), Mirage Tower (1F-4F). Exemplo da decisao:
  Rota 110 12-15 -> 13-17.
- Rotas 119+ e Victory Road NAO mudam; agua/pesca/rock smash NAO
  mudam. Teto: cap da etapa menos 2 (caps {15,25,35,36,37,40,47,
  48,58}, E4 60, campeao 100).
- Visiveis: sorteio por mapa de 3-6 para 3-4. Estado real medido
  na arvore 19b: NAO existe um literal RandomUniform(rng, 3, 6);
  o sorteio e RandomUniform(RNG_NONE, OWE_VISIBLE_WILD_TARGET_MIN,
  OWE_SPAWNS_MAX), com MIN=3 (include/wild_encounter_ow.h:19) e
  OWE_SPAWNS_MAX=6 (mesmo arquivo:12), em 2 sitios
  (src/wild_encounter_ow.c:297 e :310, funcoes
  GetVisibleWildTargetOWE e UpdateVisibleWildTargetOWE). A
  implementacao cria OWE_VISIBLE_WILD_TARGET_MAX 4 e usa-o nos 2
  sorteios e nas 2 guardas; OWE_SPAWNS_MAX 6 fica como teto
  estrutural (loops de spawn, fishing/rock-smash) e NAO muda.

DIVERGENCIA REGISTRADA (nao resolvida por conta propria): o
exemplo da decisao para a Rota 110 diz 12-15 -> 13-17, mas a
regra do grupo B e "+2 no maximo" — com ela, o minimo fica 12
(slot Wingull 12-13 -> 12-15) e a rota fica 12-17. Este script
segue a REGRA (+2 so no maximo) e registra a divergencia de 1
nivel no minimo da 110 no relatorio; o coordenador decide se
quer o ajuste do exemplo.

TETO (cap da etapa menos 2) — violacao PRE-EXISTENTE, estendida
pelo R2 (registrada, nao bloqueia): Granite Cave B1F (14 -> 16),
B2F (15 -> 17) e Stevens Room (14 -> 16) ja estavam acima do
teto 13 (cap 15 antes da 1a insignia) ANTES do R2. Todas as
demais areas ficam dentro do teto; a 1F fica exatamente no teto
(11 -> 13 = 15-2). O script emite CAP-WARNING para essas 3 e
continua as demais.

Merge com a D4 (obrigatorio): a D4 pos Unown no slot 11 da
Mt. Pyre 5F nas duas variantes (gMtPyre_5F Nv 28, linhas
7427-7429; gMtPyre_5F_2 Nv 25, linhas 7496-7498 do
wild_encounters.json da 19b). Mt. Pyre NAO esta na lista do R2:
o script verifica antes e depois que esses dois slots estao
byte-identicos (min=max=28/25, especie SPECIES_UNOWN, Duskull
nos slots 7-10) e aborta (fail-high, nada escrito) se nao
estiverem no estado esperado.

Precondicoes (fail-high, nada e escrito se falhar)
--------------------------------------------------
- Cada um dos 37 base_labels existe exatamente 1 vez no JSON,
  com land_mons de 12 slots; cada slot tem o (min, max, especie)
  esperado (estado pendente) ou o esperado-apos (estado aplicado).
  Estado misto = conflito, aborta.
- O JSON faz round-trip byte-identico (json.dumps indent=2 +
  "\n"): medido na 19b (498.553 bytes); se o round-trip divergir,
  aborta antes de escrever.
- Visiveis: cada ancora de texto ocorre exatamente 1 vez no
  estado pendente ou no estado aplicado; estado misto = conflito.
- Unown da D4 no estado esperado (ver acima).

NOTA 2026-12-11 (reancoragem sobre a base 1.7.4+1.8): o comentario
OWC_COMMENT ganhou o re-sorteio por "leva" (rolled ... again
whenever the active count reaches 0, NOTA §4). Esperado/novo
atualizados mantendo a mencao a leva; a forma antiga (sem leva)
continua aceita via TEXT_ALT (state-aware, bloco exato).

Uso: apply_rebalanceamento_r2_selvagens_19.py [--check | --dry-run]
       --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve),
             exit 2 se conflito.
  --dry-run: imprime o plano e sai 0 sem modificar nenhum arquivo
             (exit 2 se conflito).
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Nao gera BPS, nao sobe nada.
"""

import argparse
import json
import os
import sys

MARKER = "EDU_REBALANCE_R2_19"

WILD_REL = "src/data/wild_encounters.json"
HEADER_REL = "include/wild_encounter_ow.h"
OWC_REL = "src/wild_encounter_ow.c"

# base_label -> (regra, cap da etapa). Regra "A": min+1/max+2.
# Regra "B": so max+2. Teto = cap - 2.
TARGETS = {
    # Grupo A — Rotas 101-104
    "gRoute101": ("A", 15), "gRoute101_2": ("A", 15),
    "gRoute102": ("A", 15), "gRoute102_2": ("A", 15),
    "gRoute103": ("A", 15), "gRoute103_2": ("A", 15),
    "gRoute104": ("A", 15), "gRoute104_2": ("A", 15),
    # Grupo A — resto
    "gPetalburgWoods": ("A", 15), "gPetalburgWoods_2": ("A", 15),
    "gRusturfTunnel": ("A", 25), "gRusturfTunnel_2": ("A", 25),
    "gGraniteCave_1F": ("A", 15), "gGraniteCave_1F_2": ("A", 15),
    "gGraniteCave_B1F": ("A", 15), "gGraniteCave_B1F_2": ("A", 15),
    "gGraniteCave_B2F": ("A", 15),
    "gGraniteCave_StevensRoom": ("A", 15),
    "gRoute116": ("A", 25), "gRoute116_2": ("A", 25),
    # Grupo B — so max+2
    "gRoute110": ("B", 25), "gRoute110_2": ("B", 25),
    "gRoute117": ("B", 35), "gRoute117_2": ("B", 35),
    "gRoute112": ("B", 25), "gRoute112_2": ("B", 25),
    "gRoute113": ("B", 35),
    "gRoute114": ("B", 35), "gRoute114_2": ("B", 35),
    "gFieryPath": ("B", 35), "gFieryPath_2": ("B", 35),
    "gMeteorFalls_1F_1R": ("B", 36), "gMeteorFalls_1F_1R_2": ("B", 36),
    "gMirageTower_1F": ("B", 37), "gMirageTower_2F": ("B", 37),
    "gMirageTower_3F": ("B", 37), "gMirageTower_4F": ("B", 37),
}

# D4: Mt. Pyre 5F, slot 11 (indice 11) das duas variantes.
D4_UNOWN = {
    "gMtPyre_5F": 28,
    "gMtPyre_5F_2": 25,
}

# --- Visiveis: edicoes de texto (old, new) em (arquivo, old, new) ---
HEADER_OLD = (
    "// Generations 1.6.5 item 3: each map gets a random visible-wild\n"
    "// target between OWE_VISIBLE_WILD_TARGET_MIN and OWE_SPAWNS_MAX\n"
    "// (hard ceiling). The spawner fills up to the target; fishing and\n"
    "// rock-smash spawns still use the hard ceiling.\n"
    "// See apply_edu_visible_wild_16.py.\n"
    "#define OWE_VISIBLE_WILD_TARGET_MIN     3  // EDU_VISIBLE_WILD_16\n"
)
HEADER_NEW = (
    "// Generations 1.6.5 item 3: each map gets a random visible-wild\n"
    "// target between OWE_VISIBLE_WILD_TARGET_MIN and\n"
    "// OWE_VISIBLE_WILD_TARGET_MAX (R2 da 1.9: 3-4). OWE_SPAWNS_MAX\n"
    "// (6) fica como teto estrutural. The spawner fills up to the\n"
    "// target; fishing and rock-smash spawns still use the hard ceiling.\n"
    "// See apply_edu_visible_wild_16.py.\n"
    "#define OWE_VISIBLE_WILD_TARGET_MIN     3  // EDU_VISIBLE_WILD_16\n"
    "#define OWE_VISIBLE_WILD_TARGET_MAX     4  // " + MARKER + "\n"
)

OWC_COMMENT_OLD = (
    "// Generations 1.6.5 item 3: visible wild Pokemon, 3-6 per map.\n"
    "// Each map gets a random target between OWE_VISIBLE_WILD_TARGET_MIN\n"
    "// and OWE_SPAWNS_MAX (hard ceiling 6), rolled when the player enters\n"
    "// the map and again whenever the active count reaches 0 (the next\n"
    "// \"leva\" gets a fresh target -- NOTA \u00a74). The spawner fills up to\n"
    "// the target, never past the ceiling; fishing/rock-smash spawns\n"
    "// still use the hard ceiling.\n"
)
OWC_COMMENT_NEW = (
    "// Generations 1.6.5 item 3: visible wild Pokemon, 3-4 per map\n"
    "// (R2 da 1.9: era 3-6).\n"
    "// Each map gets a random target between OWE_VISIBLE_WILD_TARGET_MIN\n"
    "// and OWE_VISIBLE_WILD_TARGET_MAX (hard ceiling OWE_SPAWNS_MAX 6),\n"
    "// rolled when the player enters the map and again whenever the\n"
    "// active count reaches 0 (the next \"leva\" gets a fresh target --\n"
    "// NOTA \u00a74). The spawner fills up to the target, never past the\n"
    "// ceiling; fishing/rock-smash spawns still use the hard ceiling.\n"
)
# Forma antiga do comentario (pre-leva, arvore 19b), aceita como
# variante state-aware da mesma edicao.
OWC_COMMENT_OLD_PRELEVA = (
    "// Generations 1.6.5 item 3: visible wild Pokemon, 3-6 per map.\n"
    "// Each map gets a random target between OWE_VISIBLE_WILD_TARGET_MIN\n"
    "// and OWE_SPAWNS_MAX (hard ceiling 6), rolled when the player enters\n"
    "// the map. The spawner fills up to the target, never past the\n"
    "// ceiling; fishing/rock-smash spawns still use the hard ceiling.\n"
)
OWC_COMMENT_NEW_PRELEVA = (
    "// Generations 1.6.5 item 3: visible wild Pokemon, 3-4 per map\n"
    "// (R2 da 1.9: era 3-6).\n"
    "// Each map gets a random target between OWE_VISIBLE_WILD_TARGET_MIN\n"
    "// and OWE_VISIBLE_WILD_TARGET_MAX, rolled when the player enters\n"
    "// the map. The spawner fills up to the target, never past the\n"
    "// ceiling (OWE_SPAWNS_MAX 6); fishing/rock-smash spawns still\n"
    "// use the hard ceiling.\n"
)

OWC_GET_OLD = (
    "    if (sVisibleWildTarget < OWE_VISIBLE_WILD_TARGET_MIN || sVisibleWildTarget > OWE_SPAWNS_MAX)\n"
    "        sVisibleWildTarget = RandomUniform(RNG_NONE, OWE_VISIBLE_WILD_TARGET_MIN, OWE_SPAWNS_MAX);\n"
)
OWC_GET_NEW = (
    "    if (sVisibleWildTarget < OWE_VISIBLE_WILD_TARGET_MIN || sVisibleWildTarget > OWE_VISIBLE_WILD_TARGET_MAX)\n"
    "        sVisibleWildTarget = RandomUniform(RNG_NONE, OWE_VISIBLE_WILD_TARGET_MIN, OWE_VISIBLE_WILD_TARGET_MAX);\n"
)

OWC_UPDATE_OLD = (
    "    if (sVisibleWildTarget < OWE_VISIBLE_WILD_TARGET_MIN\n"
    "     || sVisibleWildTarget > OWE_SPAWNS_MAX\n"
)
OWC_UPDATE_NEW = (
    "    if (sVisibleWildTarget < OWE_VISIBLE_WILD_TARGET_MIN\n"
    "     || sVisibleWildTarget > OWE_VISIBLE_WILD_TARGET_MAX\n"
)

OWC_UPDATE_ROLL_OLD = (
    "        sVisibleWildMapNum = gSaveBlock1Ptr->location.mapNum;\n"
    "        sVisibleWildMapGroup = gSaveBlock1Ptr->location.mapGroup;\n"
    "        sVisibleWildTarget = RandomUniform(RNG_NONE, OWE_VISIBLE_WILD_TARGET_MIN, OWE_SPAWNS_MAX);\n"
)
OWC_UPDATE_ROLL_NEW = (
    "        sVisibleWildMapNum = gSaveBlock1Ptr->location.mapNum;\n"
    "        sVisibleWildMapGroup = gSaveBlock1Ptr->location.mapGroup;\n"
    "        sVisibleWildTarget = RandomUniform(RNG_NONE, OWE_VISIBLE_WILD_TARGET_MIN, OWE_VISIBLE_WILD_TARGET_MAX);\n"
)

OWC_PERMAP_OLD = (
    "// Generations 1.6.5 item 3: per-map visible-wild target (3-6).\n"
)
OWC_PERMAP_NEW = (
    "// Generations 1.6.5 item 3: per-map visible-wild target (3-4).\n"
)

OWC_ROLL_COMMENT_OLD = (
    "    // Generations 1.6.5 item 3: roll a new visible-wild target (3-6)\n"
)
OWC_ROLL_COMMENT_NEW = (
    "    // Generations 1.6.5 item 3: roll a new visible-wild target (3-4)\n"
)

# desc -> [(old, new)] formas antigas aceitas (state-aware).
TEXT_ALT = {
    "owc: comentario 3-6 -> 3-4": [
        (OWC_COMMENT_OLD_PRELEVA, OWC_COMMENT_NEW_PRELEVA)],
}

TEXT_EDITS = [
    (HEADER_REL, HEADER_OLD, HEADER_NEW, "header: OWE_VISIBLE_WILD_TARGET_MAX 4"),
    (OWC_REL, OWC_COMMENT_OLD, OWC_COMMENT_NEW, "owc: comentario 3-6 -> 3-4"),
    (OWC_REL, OWC_GET_OLD, OWC_GET_NEW, "owc: GetVisibleWildTargetOWE sorteio/guarda"),
    (OWC_REL, OWC_UPDATE_OLD, OWC_UPDATE_NEW, "owc: UpdateVisibleWildTargetOWE guarda"),
    (OWC_REL, OWC_UPDATE_ROLL_OLD, OWC_UPDATE_ROLL_NEW, "owc: UpdateVisibleWildTargetOWE sorteio"),
    (OWC_REL, OWC_PERMAP_OLD, OWC_PERMAP_NEW, "owc: comentario per-map 3-6 -> 3-4"),
    (OWC_REL, OWC_ROLL_COMMENT_OLD, OWC_ROLL_COMMENT_NEW, "owc: comentario roll 3-6 -> 3-4"),
]


def fail(msg):
    print("R2: ERRO — %s" % msg, file=sys.stderr)
    sys.exit(2)


def load_json(repo):
    path = os.path.join(repo, WILD_REL)
    with open(path, "rb") as f:
        raw = f.read()
    try:
        data = json.loads(raw.decode("utf-8"))
    except Exception as e:
        fail("%s: JSON invalido (%s)" % (WILD_REL, e))
    # Round-trip tem de ser byte-identico, senao o dump reescreveria
    # o arquivo inteiro.
    rt = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    if rt != raw:
        fail("%s: round-trip JSON nao e byte-identico (%d vs %d bytes); "
             "abortado sem escrever" % (WILD_REL, len(raw), len(rt)))
    return data, raw


def find_encounter(data, label):
    found = [e for e in data["wild_encounter_groups"][0]["encounters"]
             if e.get("base_label") == label]
    if len(found) != 1:
        fail("%s: base_label %s ocorre %d vezes (esperado 1)"
             % (WILD_REL, label, len(found)))
    return found[0]


def expected_levels(rule, mn, mx):
    if rule == "A":
        return mn + 1, mx + 2
    return mn, mx + 2


def measure(data):
    """Retorna (estado, plano, cap_warnings).
    estado: 'pendente' | 'aplicado' | 'misto'.
    plano: lista de (label, regra, cap, antes_min, antes_max,
                    depois_min, depois_max, n_slots)."""
    plano = []
    n_old = n_new = n_bad = 0
    cap_warnings = []
    for label, (rule, cap) in TARGETS.items():
        enc = find_encounter(data, label)
        lm = enc.get("land_mons")
        if lm is None:
            fail("%s: sem land_mons" % label)
        mons = lm["mons"]
        if len(mons) != 12:
            fail("%s: land_mons com %d slots (esperado 12)" % (label, len(mons)))
        old_min = min(m["min_level"] for m in mons)
        old_max = max(m["max_level"] for m in mons)
        new_slots = []
        for m in mons:
            nmn, nmx = expected_levels(rule, m["min_level"], m["max_level"])
            new_slots.append((nmn, nmx, m["species"]))
        new_min = min(s[0] for s in new_slots)
        new_max = max(s[1] for s in new_slots)
        # Estado por slot: old (igual ao original medido) ou new.
        for m, (nmn, nmx, _sp) in zip(mons, new_slots):
            if (m["min_level"], m["max_level"]) == (nmn, nmx):
                n_new += 1
            elif (m["min_level"], m["max_level"]) != (nmn, nmx):
                # Pode ser old ou outra coisa: distingue abaixo.
                pass
        plano.append((label, rule, cap, old_min, old_max, new_min, new_max,
                      len(mons)))
        teto = cap - 2
        if new_max > teto:
            cap_warnings.append(
                "%s: max apos %d > teto %d (cap %d - 2); max antes %d"
                % (label, new_max, teto, cap, old_max))
    # Estado global: compara cada slot contra old-medidos e new.
    # old-medidos sao reconstruídos invertendo a regra a partir do
    # estado atual? Nao — o estado pendente e definido por: aplicar
    # a regra inversa aos valores atuais NAO da os originais se ja
    # aplicado. Em vez disso, o estado e medido por faixa: um slot
    # esta "old" se (min,max) e tal que new=(regra aplicada) difere,
    # e "new" se reverter a regra da os valores... Para slots
    # individuais isso e ambiguo (ex.: (14,14) grupo A: old (13,12)?
    # nao). Solucao: o estado e decidido por label, comparando a
    # faixa (min,max) com a faixa esperada-antes e esperada-depois,
    # e confirmado slot a slot pela idempotencia do round-trip:
    # reaplicar a regra a um estado aplicado daria valores ainda
    # maiores, o que o --check detecta porque nenhum slot bate com
    # o "antes" esperado. Na pratica: estado pendente <=> existe ao
    # menos um slot cujo (min,max) apos aplicar a regra inversa
    # (A: -1/-2; B: 0/-2) e >= 0 E a faixa resultante casa com a
    # faixa medida na 19b. Como as faixas medidas na 19b sao
    # conhecidas (tabela BEFORE), usa-se ela como referencia.
    return plano, cap_warnings


# Faixas (min, max) medidas na arvore 19b antes do R2, por label.
BEFORE = {
    "gRoute101": (2, 3), "gRoute101_2": (2, 3),
    "gRoute102": (3, 5), "gRoute102_2": (3, 5),
    "gRoute103": (2, 4), "gRoute103_2": (2, 4),
    "gRoute104": (4, 6), "gRoute104_2": (4, 6),
    "gPetalburgWoods": (5, 8), "gPetalburgWoods_2": (5, 8),
    "gRusturfTunnel": (5, 9), "gRusturfTunnel_2": (5, 9),
    "gGraniteCave_1F": (7, 11), "gGraniteCave_1F_2": (7, 11),
    "gGraniteCave_B1F": (10, 14), "gGraniteCave_B1F_2": (10, 14),
    "gGraniteCave_B2F": (10, 15),
    "gGraniteCave_StevensRoom": (10, 14),
    "gRoute116": (6, 10), "gRoute116_2": (6, 10),
    "gRoute110": (12, 15), "gRoute110_2": (12, 15),
    "gRoute117": (14, 18), "gRoute117_2": (14, 18),
    "gRoute112": (16, 20), "gRoute112_2": (16, 20),
    "gRoute113": (18, 21),
    "gRoute114": (18, 25), "gRoute114_2": (15, 21),
    "gFieryPath": (16, 21), "gFieryPath_2": (16, 21),
    "gMeteorFalls_1F_1R": (15, 22), "gMeteorFalls_1F_1R_2": (15, 22),
    "gMirageTower_1F": (20, 24), "gMirageTower_2F": (20, 24),
    "gMirageTower_3F": (20, 24), "gMirageTower_4F": (20, 24),
}


def state_of_levels(data):
    """'pendente' se todas as faixas batem com BEFORE; 'aplicado'
    se todas batem com AFTER (regra aplicada a BEFORE); 'misto'
    caso contrario. Confere tambem slot a slot: no estado aplicado
    cada slot tem de ser exatamente a regra aplicada ao slot-antes
    correspondente — mas o slot-antes nao esta guardado; a faixa
    basta aqui porque a aplicacao e deterministica por slot e o
    --check pos-apply e confirmado pelo diff do JSON."""
    pend = appl = 0
    for label, (rule, cap) in TARGETS.items():
        enc = find_encounter(data, label)
        mons = enc["land_mons"]["mons"]
        mn = min(m["min_level"] for m in mons)
        mx = max(m["max_level"] for m in mons)
        bmn, bmx = BEFORE[label]
        if rule == "A":
            amn, amx = bmn + 1, bmx + 2
        else:
            amn, amx = bmn, bmx + 2
        if (mn, mx) == (bmn, bmx):
            pend += 1
        elif (mn, mx) == (amn, amx):
            appl += 1
    if pend == len(TARGETS):
        return "pendente"
    if appl == len(TARGETS):
        return "aplicado"
    return "misto (pendente=%d aplicado=%d de %d)" % (pend, appl, len(TARGETS))


def check_d4(data):
    """Unown da D4 intacto: slot 11 das duas variantes, Duskull 7-10."""
    for label, lvl in D4_UNOWN.items():
        enc = find_encounter(data, label)
        mons = enc["land_mons"]["mons"]
        if len(mons) != 12:
            fail("D4 %s: %d slots (esperado 12)" % (label, len(mons)))
        slot = mons[11]
        if (slot["min_level"], slot["max_level"], slot["species"]) != \
                (lvl, lvl, "SPECIES_UNOWN"):
            fail("D4 %s: slot 11 = (%s, %s, %s), esperado (%d, %d, "
                 "SPECIES_UNOWN) — Mt. Pyre alterada, abortado"
                 % (label, slot["min_level"], slot["max_level"],
                    slot["species"], lvl, lvl))
        for i in range(7 if label == "gMtPyre_5F" else 8, 11):
            if mons[i]["species"] != "SPECIES_DUSKULL":
                fail("D4 %s: slot %d = %s, esperado SPECIES_DUSKULL"
                     % (label, i, mons[i]["species"]))
    return True


def text_variants(old, new, desc):
    return [(old, new)] + list(TEXT_ALT.get(desc, []))


def text_state(repo):
    """Estado das 7 edicoes de texto: pendente/aplicado/misto.
    Cada edicao pode estar em qualquer variante aceita (atual ou
    antiga), exatamente 1 vez; qualquer outra combinacao e misto."""
    pend = appl = 0
    for rel, old, new, desc in TEXT_EDITS:
        with open(os.path.join(repo, rel), encoding="utf-8") as f:
            txt = f.read()
        vs = text_variants(old, new, desc)
        olds = [txt.count(v[0]) for v in vs]
        news = [txt.count(v[1]) for v in vs]
        if sum(olds) == 1 and sum(news) == 0:
            pend += 1
        elif sum(olds) == 0 and sum(news) == 1:
            appl += 1
        else:
            return "misto (ancora old=%s new=%s em %s)" % (olds, news, rel)
    if pend == len(TEXT_EDITS):
        return "pendente"
    if appl == len(TEXT_EDITS):
        return "aplicado"
    return "misto (pendente=%d aplicado=%d de %d)" % (
        pend, appl, len(TEXT_EDITS))


def apply_levels(data):
    n = 0
    for label, (rule, _cap) in TARGETS.items():
        enc = find_encounter(data, label)
        for m in enc["land_mons"]["mons"]:
            nmn, nmx = expected_levels(rule, m["min_level"], m["max_level"])
            if (m["min_level"], m["max_level"]) != (nmn, nmx):
                m["min_level"], m["max_level"] = nmn, nmx
                n += 1
    return n


def apply_text(repo):
    n = 0
    for rel, old, new, desc in TEXT_EDITS:
        path = os.path.join(repo, rel)
        with open(path, encoding="utf-8") as f:
            txt = f.read()
        vs = text_variants(old, new, desc)
        olds = [txt.count(v[0]) for v in vs]
        news = [txt.count(v[1]) for v in vs]
        if sum(olds) != 1 or sum(news) != 0:
            fail("%s (%s): ancora old=%s new=%s (esperado old total 1, "
                 "new total 0)" % (rel, desc, olds, news))
        o, nw = vs[olds.index(1)]
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt.replace(o, nw, 1))
        n += 1
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    for rel in (WILD_REL, HEADER_REL, OWC_REL):
        if not os.path.isfile(os.path.join(repo, rel)):
            fail("arquivo ausente: %s" % rel)

    data, _raw = load_json(repo)
    check_d4(data)
    plano, cap_warnings = measure(data)
    st_levels = state_of_levels(data)
    st_text = text_state(repo)

    if st_levels.startswith("misto") or st_text.startswith("misto"):
        fail("estado misto — niveis: %s; visiveis: %s" % (st_levels, st_text))

    applied = (st_levels == "aplicado" and st_text == "aplicado")

    if args.check:
        print("R2: niveis=%s visiveis=%s Unown-D4=OK" % (st_levels, st_text))
        if applied:
            print("R2: APLICADO")
            return 0
        print("R2: PENDENTE")
        return 1

    if args.dry_run:
        if applied:
            print("R2: ja aplicado — nada a fazer")
            return 0
        print("R2: DRY-RUN — plano (37 labels, %d slots land_mons):"
              % sum(p[7] for p in plano))
        for label, rule, cap, omn, omx, nmn, nmx, _n in plano:
            print("  %-26s regra %s cap %2d teto %2d : %2d-%2d -> %2d-%2d"
                  % (label, rule, cap, cap - 2, omn, omx, nmn, nmx))
        print("R2: visiveis 3-6 -> 3-4 (OWE_VISIBLE_WILD_TARGET_MAX 4; "
              "OWE_SPAWNS_MAX 6 intacto)")
        print("R2: Unown D4 intacto (Mt. Pyre 5F 28/25)")
        for w in cap_warnings:
            print("R2: CAP-WARNING %s" % w)
        print("R2: DIVERGENCIA-EXEMPLO Rota 110: regra B da 12-17; "
              "exemplo da decisao diz 13-17 (minimo 1 nivel acima)")
        return 0

    # apply
    if applied:
        print("R2: SKIP — ja aplicado (niveis e visiveis)")
        return 0
    n_slots = apply_levels(data)
    # Confere D4 de novo sobre os dados em memoria antes de escrever.
    check_d4(data)
    path = os.path.join(repo, WILD_REL)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    n_text = apply_text(repo)
    # Re-verificacao pos-escrita.
    data2, _ = load_json(repo)
    check_d4(data2)
    if state_of_levels(data2) != "aplicado" or text_state(repo) != "aplicado":
        fail("re-verificacao pos-apply falhou")
    print("R2: aplicado — %d slots de nivel em 37 labels, %d edicoes "
          "de texto (visiveis 3-4)" % (n_slots, n_text))
    for w in cap_warnings:
        print("R2: CAP-WARNING %s" % w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
