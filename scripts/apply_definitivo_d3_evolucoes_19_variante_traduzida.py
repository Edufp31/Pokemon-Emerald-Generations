#!/usr/bin/env python3
r"""Fatia D3 da 1.9: evolucao do Definitivo (D17 curado) — 23 cadeias.
VARIANTE COM ANCORAS TRADUZIDAS (pt-BR) — para a arvore composta 19b.
Identica ao script original apply_definitivo_d3_evolucoes_19.py
(SHA 471a0df784642a7e0b57a11a6f970b76dc8bb172c250919efd74b72682878444)
em TODAS as edicoes e efeitos; muda SOMENTE a ancora de src/strings.c
(edicao 26), que no pin e ingles 1 linha e na arvore 19b ja esta traduzida
pt-BR em 3 linhas. As outras 29 ancoras sao byte-identicas as do original
(conferidas 1 a 1 contra a arvore 19b: 29/30 old, 1/30 divergente).
Traducao das 2 strings NOVAS (PERSONA_HIGH/LOW, inexistentes na arvore):
segue o padrao exato das vizinhas SILCOON/CASCOON traduzidas — mesma 1a
linha "Sobe ao Nv. {STR_VAR_2},\\n" + "personalidade alta/baixa"
("alta" ja e o vocabulario do arquivo p/ "high": "alta amizade",
"alta beleza"; "baixa/alta" ratificado no adendo da D17 em
1.9/DECISOES-D12-D22.md: "persona baixa -> Huntail, alta -> Gorebyss").
Alinhamento "=" na coluna 52, igual as demais strings EVO do arquivo.

Decisao: 1.9/DECISOES-D12-D22.md (D17, opcao (b) curado).
Fonte das cadeias: 1.9/inventario-definitivo-docs.md §1 (32 cadeias).
Base: arvore limpa do pin Modern Emerald ff218fc.

O que faz — tudo em src/data/pokemon/evolution.h, salvo indicacao:
-------------------------------------------------------------------
(a) 10 conversoes troca->level (o pin JA NAO TEM EVO_TRADE: o Modern
    Emerald converteu as trocas para level/item-use; ver VERIFICACAO-D3.md
    §1. O D3 aplica os niveis/metodos do Definitivo por cima do que o pin
    ja faz — nao e resgate de especie inalcançavel, e re-nivelamento):
    Haunter->Gengar 42->44, Graveler->Golem 38->45, Kadabra->Alakazam
    42->48, Machoke->Machamp 38->48, Porygon EVO_ITEM Up-Grade -> EVO_LEVEL
    43, Poliwhirl EVO_ITEM Kings Rock -> EVO_LEVEL 46 (Water Stone ->
    Poliwrath fica), Seadra EVO_ITEM Dragon Scale -> EVO_LEVEL 47,
    Onix EVO_ITEM Metal Coat -> EVO_LEVEL 47, Scyther EVO_ITEM Metal Coat
    -> EVO_LEVEL 47, Clamperl 2x EVO_ITEM DeepSea -> EVO_LEVEL_CASCOON 36
    Gorebyss / EVO_LEVEL_SILCOON 36 Huntail (split por personalidade,
    precedente Wurmple; motor ja suporta: pokemon.c usa
    (upperPersonality % 10) <= 4 p/ SILCOON e > 4 p/ CASCOON).
(b) 3 conversoes amizade->level: Golbat->Crobat 45, Chansey->Blissey 40,
    Azurill->Marill 15 (EVO_FRIENDSHIP -> EVO_LEVEL).
(c) 6 antecipacoes: fosseis Kabuto/Omanyte/Lileep/Anorith 40->32,
    Trapinch->Vibrava 32->25, Vibrava->Flygon 42->36, Spheal->Sealeo
    32->25, Sealeo->Walrein 44->36.
(d) 4 por item, ADITIVAS (os metodos existentes ficam): Feebas->Milotic
    +EVO_ITEM Water Stone (EVO_BEAUTY 170 fica), Slowpoke->Slowking
    +EVO_ITEM Water Stone (Lv 37 Slowbro e Kings Rock Slowking ficam),
    Eevee->Umbreon +EVO_ITEM Moon Stone, Eevee->Espeon +EVO_ITEM Sun Stone
    (Thunder/Water/Fire Stone e amizade dia/noite ficam).
    Eevee passa de 5 para 7 entradas: include/constants/pokemon.h,
    EVOS_PER_MON 5 -> 7 (todos os usos sao lacos limitados por
    EVOS_PER_MON ou declaracoes extern — src/pokemon.c, src/daycare.c,
    src/evolution_scene.c, src/pokedex_plus_hgss.c).
    Rotulo da Dex p/ Clamperl: src/strings.c + include/strings.h ganham
    gText_EVO_LEVEL_PERSONA_HIGH/LOW ("high/low persona") e
    src/pokedex_plus_hgss.c usa-as quando species == SPECIES_CLAMPERL,
    senao a Dex mostraria "Silcoon/Cascoon persona" p/ Clamperl.

DESCARTADO (nao mexido; a bateria T5 confere os valores do pin):
os 8 atrasos (Poochyena 18, Zigzagoon 20, Taillow 22, Ledyba 18,
Surskit 22, Sentret 15, Natu 25, Spinarak 21 — o pin tem 21, nao 22
como o doc do Definitivo assumia), Tyrogue 20 (3 metodos Atk/Def) e
Marill->Azumarill 18.

Precondicoes (fail-high: qualquer estado diferente aborta sem escrever)
-----------------------------------------------------------------------
- Cada ancora ocorre exatamente 1 vez no arquivo-alvo.
- Estado pendente: todas as ancoras OLD presentes, nenhuma NEW.
- Estado aplicado: todas as NEW presentes, nenhuma OLD (+ marcador).
- Estado misto: aborta (conflito), exit 2, sem escrever nada.
- Arquivos UTF-8, LF (sem CRLF).

Uso: apply_definitivo_d3_evolucoes_19.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime o plano e sai 0 sem modificar nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Nao gera BPS, nao sobe nada.
"""

import argparse
import os
import sys

MARKER = "EDU_DEFINITIVO_D3_19"

EVO_H = "src/data/pokemon/evolution.h"
POK_H = "include/constants/pokemon.h"
STR_C = "src/strings.c"
STR_H = "include/strings.h"
DEX_C = "src/pokedex_plus_hgss.c"

# (arquivo, texto antigo exato, texto novo exato[, sentinela])
# Sentinela: para edicoes em que o texto novo CONTEM o antigo (append),
# a deteccao de estado usa a sentinela (presente = aplicado). Sem ela,
# old==1 e new==1 apos aplicar seriam lidos como conflito.
EDITS = [
    # --- marcador (evolution.h) ---
    (EVO_H,
     "const struct Evolution gEvolutionTable[NUM_SPECIES][EVOS_PER_MON] =",
     "// " + MARKER + ": D17 curado — troca/amizade viram level, "
     "fosseis e linhas Trapinch/Spheal antecipados, 4 por item aditivas.\n"
     "const struct Evolution gEvolutionTable[NUM_SPECIES][EVOS_PER_MON] =",
     MARKER),
    # --- (a) troca -> level ---
    (EVO_H,
     "    [SPECIES_HAUNTER]    = {{EVO_LEVEL, 42, SPECIES_GENGAR}},",
     "    [SPECIES_HAUNTER]    = {{EVO_LEVEL, 44, SPECIES_GENGAR}},"),
    (EVO_H,
     "    [SPECIES_GRAVELER]   = {{EVO_LEVEL, 38, SPECIES_GOLEM}},",
     "    [SPECIES_GRAVELER]   = {{EVO_LEVEL, 45, SPECIES_GOLEM}},"),
    (EVO_H,
     "    [SPECIES_KADABRA]    = {{EVO_LEVEL, 42, SPECIES_ALAKAZAM}},",
     "    [SPECIES_KADABRA]    = {{EVO_LEVEL, 48, SPECIES_ALAKAZAM}},"),
    (EVO_H,
     "    [SPECIES_MACHOKE]    = {{EVO_LEVEL, 38, SPECIES_MACHAMP}},",
     "    [SPECIES_MACHOKE]    = {{EVO_LEVEL, 48, SPECIES_MACHAMP}},"),
    (EVO_H,
     "    [SPECIES_PORYGON]    = {{EVO_ITEM, ITEM_UP_GRADE, SPECIES_PORYGON2}},",
     "    [SPECIES_PORYGON]    = {{EVO_LEVEL, 43, SPECIES_PORYGON2}},"),
    (EVO_H,
     "    [SPECIES_POLIWHIRL]  = {{EVO_ITEM, ITEM_WATER_STONE, SPECIES_POLIWRATH},\n"
     "                            {EVO_ITEM, ITEM_KINGS_ROCK, SPECIES_POLITOED}},",
     "    [SPECIES_POLIWHIRL]  = {{EVO_ITEM, ITEM_WATER_STONE, SPECIES_POLIWRATH},\n"
     "                            {EVO_LEVEL, 46, SPECIES_POLITOED}},"),
    (EVO_H,
     "    [SPECIES_SEADRA]     = {{EVO_ITEM, ITEM_DRAGON_SCALE, SPECIES_KINGDRA}},",
     "    [SPECIES_SEADRA]     = {{EVO_LEVEL, 47, SPECIES_KINGDRA}},"),
    (EVO_H,
     "    [SPECIES_ONIX]       = {{EVO_ITEM, ITEM_METAL_COAT, SPECIES_STEELIX}},",
     "    [SPECIES_ONIX]       = {{EVO_LEVEL, 47, SPECIES_STEELIX}},"),
    (EVO_H,
     "    [SPECIES_SCYTHER]    = {{EVO_ITEM, ITEM_METAL_COAT, SPECIES_SCIZOR}},",
     "    [SPECIES_SCYTHER]    = {{EVO_LEVEL, 47, SPECIES_SCIZOR}},"),
    (EVO_H,
     "    [SPECIES_CLAMPERL]   = {{EVO_ITEM, ITEM_DEEP_SEA_TOOTH, SPECIES_HUNTAIL},\n"
     "                            {EVO_ITEM, ITEM_DEEP_SEA_SCALE, SPECIES_GOREBYSS}},",
     "    [SPECIES_CLAMPERL]   = {{EVO_LEVEL_CASCOON, 36, SPECIES_GOREBYSS},\n"
     "                            {EVO_LEVEL_SILCOON, 36, SPECIES_HUNTAIL}},"),
    # --- (b) amizade -> level ---
    (EVO_H,
     "    [SPECIES_GOLBAT]     = {{EVO_FRIENDSHIP, 0, SPECIES_CROBAT}},",
     "    [SPECIES_GOLBAT]     = {{EVO_LEVEL, 45, SPECIES_CROBAT}},"),
    (EVO_H,
     "    [SPECIES_CHANSEY]    = {{EVO_FRIENDSHIP, 0, SPECIES_BLISSEY}},",
     "    [SPECIES_CHANSEY]    = {{EVO_LEVEL, 40, SPECIES_BLISSEY}},"),
    (EVO_H,
     "    [SPECIES_AZURILL]    = {{EVO_FRIENDSHIP, 0, SPECIES_MARILL}},",
     "    [SPECIES_AZURILL]    = {{EVO_LEVEL, 15, SPECIES_MARILL}},"),
    # --- (c) antecipacoes ---
    (EVO_H,
     "    [SPECIES_OMANYTE]    = {{EVO_LEVEL, 40, SPECIES_OMASTAR}},",
     "    [SPECIES_OMANYTE]    = {{EVO_LEVEL, 32, SPECIES_OMASTAR}},"),
    (EVO_H,
     "    [SPECIES_KABUTO]     = {{EVO_LEVEL, 40, SPECIES_KABUTOPS}},",
     "    [SPECIES_KABUTO]     = {{EVO_LEVEL, 32, SPECIES_KABUTOPS}},"),
    (EVO_H,
     "    [SPECIES_LILEEP]     = {{EVO_LEVEL, 40, SPECIES_CRADILY}},",
     "    [SPECIES_LILEEP]     = {{EVO_LEVEL, 32, SPECIES_CRADILY}},"),
    (EVO_H,
     "    [SPECIES_ANORITH]    = {{EVO_LEVEL, 40, SPECIES_ARMALDO}},",
     "    [SPECIES_ANORITH]    = {{EVO_LEVEL, 32, SPECIES_ARMALDO}},"),
    (EVO_H,
     "    [SPECIES_TRAPINCH]   = {{EVO_LEVEL, 32, SPECIES_VIBRAVA}},",
     "    [SPECIES_TRAPINCH]   = {{EVO_LEVEL, 25, SPECIES_VIBRAVA}},"),
    (EVO_H,
     "    [SPECIES_VIBRAVA]    = {{EVO_LEVEL, 42, SPECIES_FLYGON}},",
     "    [SPECIES_VIBRAVA]    = {{EVO_LEVEL, 36, SPECIES_FLYGON}},"),
    (EVO_H,
     "    [SPECIES_SPHEAL]     = {{EVO_LEVEL, 32, SPECIES_SEALEO}},",
     "    [SPECIES_SPHEAL]     = {{EVO_LEVEL, 25, SPECIES_SEALEO}},"),
    (EVO_H,
     "    [SPECIES_SEALEO]     = {{EVO_LEVEL, 44, SPECIES_WALREIN}},",
     "    [SPECIES_SEALEO]     = {{EVO_LEVEL, 36, SPECIES_WALREIN}},"),
    # --- (d) por item, aditivas ---
    (EVO_H,
     "    [SPECIES_FEEBAS]     = {{EVO_BEAUTY, 170, SPECIES_MILOTIC}},",
     "    [SPECIES_FEEBAS]     = {{EVO_BEAUTY, 170, SPECIES_MILOTIC},\n"
     "                            {EVO_ITEM, ITEM_WATER_STONE, SPECIES_MILOTIC}},"),
    (EVO_H,
     "    [SPECIES_SLOWPOKE]   = {{EVO_LEVEL, 37, SPECIES_SLOWBRO},\n"
     "                            {EVO_ITEM, ITEM_KINGS_ROCK, SPECIES_SLOWKING}},",
     "    [SPECIES_SLOWPOKE]   = {{EVO_LEVEL, 37, SPECIES_SLOWBRO},\n"
     "                            {EVO_ITEM, ITEM_KINGS_ROCK, SPECIES_SLOWKING},\n"
     "                            {EVO_ITEM, ITEM_WATER_STONE, SPECIES_SLOWKING}},"),
    (EVO_H,
     "    [SPECIES_EEVEE]      = {{EVO_ITEM, ITEM_THUNDER_STONE, SPECIES_JOLTEON},\n"
     "                            {EVO_ITEM, ITEM_WATER_STONE, SPECIES_VAPOREON},\n"
     "                            {EVO_ITEM, ITEM_FIRE_STONE, SPECIES_FLAREON},\n"
     "                            {EVO_FRIENDSHIP_DAY, 0, SPECIES_ESPEON},\n"
     "                            {EVO_FRIENDSHIP_NIGHT, 0, SPECIES_UMBREON}},",
     "    [SPECIES_EEVEE]      = {{EVO_ITEM, ITEM_THUNDER_STONE, SPECIES_JOLTEON},\n"
     "                            {EVO_ITEM, ITEM_WATER_STONE, SPECIES_VAPOREON},\n"
     "                            {EVO_ITEM, ITEM_FIRE_STONE, SPECIES_FLAREON},\n"
     "                            {EVO_FRIENDSHIP_DAY, 0, SPECIES_ESPEON},\n"
     "                            {EVO_FRIENDSHIP_NIGHT, 0, SPECIES_UMBREON},\n"
     "                            {EVO_ITEM, ITEM_MOON_STONE, SPECIES_UMBREON},\n"
     "                            {EVO_ITEM, ITEM_SUN_STONE, SPECIES_ESPEON}},"),
    # --- EVOS_PER_MON 5 -> 7 (Eevee precisa de 7 entradas) ---
    (POK_H,
     "#define EVOS_PER_MON 5",
     "#define EVOS_PER_MON 7"),
    # --- strings da Dex p/ o split de personalidade do Clamperl ---
    (STR_C,
     "const u8 gText_EVO_LEVEL_CASCOON[]                  = _(\n"
     "    \"Sobe ao Nv. {STR_VAR_2},\\n\"\n"
     "    \"personalidade Cascoon\");",
     "const u8 gText_EVO_LEVEL_CASCOON[]                  = _(\n"
     "    \"Sobe ao Nv. {STR_VAR_2},\\n\"\n"
     "    \"personalidade Cascoon\");\n"
     "const u8 gText_EVO_LEVEL_PERSONA_HIGH[]             = _(\n"
     "    \"Sobe ao Nv. {STR_VAR_2},\\n\"\n"
     "    \"personalidade alta\");\n"
     "const u8 gText_EVO_LEVEL_PERSONA_LOW[]              = _(\n"
     "    \"Sobe ao Nv. {STR_VAR_2},\\n\"\n"
     "    \"personalidade baixa\");",
     "gText_EVO_LEVEL_PERSONA_HIGH[]"),
    (STR_H,
     "extern const u8 gText_EVO_LEVEL_CASCOON[];",
     "extern const u8 gText_EVO_LEVEL_CASCOON[];\n"
     "extern const u8 gText_EVO_LEVEL_PERSONA_HIGH[];\n"
     "extern const u8 gText_EVO_LEVEL_PERSONA_LOW[];",
     "extern const u8 gText_EVO_LEVEL_PERSONA_HIGH[];"),
    # --- Dex: rotulo certo p/ Clamperl (senao diria "Silcoon persona") ---
    (DEX_C,
     "        case EVO_LEVEL_SILCOON:\n"
     "            ConvertIntToDecimalStringN(gStringVar2, gEvolutionTable[species][i].param, STR_CONV_MODE_LEADING_ZEROS, EVO_SCREEN_LVL_DIGITS); //level\n"
     "            StringExpandPlaceholders(gStringVar4, gText_EVO_LEVEL_SILCOON );\n"
     "            break;",
     "        case EVO_LEVEL_SILCOON:\n"
     "            ConvertIntToDecimalStringN(gStringVar2, gEvolutionTable[species][i].param, STR_CONV_MODE_LEADING_ZEROS, EVO_SCREEN_LVL_DIGITS); //level\n"
     "            if (species == SPECIES_CLAMPERL)\n"
     "                StringExpandPlaceholders(gStringVar4, gText_EVO_LEVEL_PERSONA_LOW);\n"
     "            else\n"
     "                StringExpandPlaceholders(gStringVar4, gText_EVO_LEVEL_SILCOON);\n"
     "            break;"),
    (DEX_C,
     "        case EVO_LEVEL_CASCOON:\n"
     "            ConvertIntToDecimalStringN(gStringVar2, gEvolutionTable[species][i].param, STR_CONV_MODE_LEADING_ZEROS, EVO_SCREEN_LVL_DIGITS); //level\n"
     "            StringExpandPlaceholders(gStringVar4, gText_EVO_LEVEL_CASCOON );\n"
     "            break;",
     "        case EVO_LEVEL_CASCOON:\n"
     "            ConvertIntToDecimalStringN(gStringVar2, gEvolutionTable[species][i].param, STR_CONV_MODE_LEADING_ZEROS, EVO_SCREEN_LVL_DIGITS); //level\n"
     "            if (species == SPECIES_CLAMPERL)\n"
     "                StringExpandPlaceholders(gStringVar4, gText_EVO_LEVEL_PERSONA_HIGH);\n"
     "            else\n"
     "                StringExpandPlaceholders(gStringVar4, gText_EVO_LEVEL_CASCOON);\n"
     "            break;"),
]


def read(repo, rel):
    path = os.path.join(repo, rel)
    with open(path, encoding="utf-8") as f:
        return f.read()


def edit_tuple(edit):
    if len(edit) == 4:
        return edit
    return (edit[0], edit[1], edit[2], None)


def edit_state(text, old, new, sentinel):
    """'old' | 'new' | 'bad' para uma edicao num texto."""
    if sentinel is not None:
        c_s = text.count(sentinel)
        c_old = text.count(old)
        if c_s == 1 and c_old == 1:
            return "new"  # old esta dentro de new (append)
        if c_s == 0 and c_old == 1:
            return "old"
        return "bad"
    c_old = text.count(old)
    c_new = text.count(new)
    if c_old == 1 and c_new == 0:
        return "old"
    if c_old == 0 and c_new == 1:
        return "new"
    return "bad"


def state(repo):
    """Retorna 'pending', 'applied' ou 'conflict' (+ detalhe)."""
    try:
        contents = {}
        for edit in EDITS:
            rel = edit[0]
            if rel not in contents:
                contents[rel] = read(repo, rel)
    except (OSError, UnicodeDecodeError) as e:
        return "conflict", "nao foi possivel ler a arvore: %s" % e
    n_old = 0
    n_new = 0
    problems = []
    for edit in EDITS:
        rel, old, new, sentinel = edit_tuple(edit)
        st = edit_state(contents[rel], old, new, sentinel)
        if st == "old":
            n_old += 1
        elif st == "new":
            n_new += 1
        else:
            problems.append("%s: estado invalido (ancora old/new/sentinela)" % rel)
    if problems:
        return "conflict", "; ".join(problems)
    if n_old == len(EDITS):
        return "pending", "todas as %d ancoras no estado original" % len(EDITS)
    if n_new == len(EDITS):
        return "applied", "todas as %d ancoras no estado novo" % len(EDITS)
    return "conflict", "estado misto: %d old, %d new" % (n_old, n_new)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Aplica a fatia D3 (D17 curado) da 1.9.")
    ap.add_argument("--repo", required=True, help="caminho da arvore")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    repo = os.path.normpath(args.repo)
    if not os.path.isdir(repo):
        print("ERRO: repo inexistente: %s" % repo, file=sys.stderr)
        return 2

    st, detail = state(repo)
    if args.check:
        print("D3 --check: %s (%s)" % (st, detail))
        return 0 if st == "applied" else 1
    if st == "applied":
        print("D3: SKIP — ja aplicado (%s)" % detail)
        return 0
    if st == "conflict":
        print("D3: CONFLITO — %s; nada foi escrito." % detail, file=sys.stderr)
        return 2
    if args.dry_run:
        print("D3 --dry-run: aplicaria %d edicoes em 5 arquivos:" % len(EDITS))
        seen = {}
        for edit in EDITS:
            rel = edit[0]
            seen[rel] = seen.get(rel, 0) + 1
        for rel, n in sorted(seen.items()):
            print("  %s (%d)" % (rel, n))
        return 0

    contents = {}
    for edit in EDITS:
        rel = edit[0]
        if rel not in contents:
            contents[rel] = read(repo, rel)
    for edit in EDITS:
        rel, old, new, _sentinel = edit_tuple(edit)
        contents[rel] = contents[rel].replace(old, new, 1)
    for rel, text in contents.items():
        path = os.path.join(repo, rel)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    st2, detail2 = state(repo)
    if st2 != "applied":
        print("D3: ERRO pos-aplicacao: %s (%s)" % (st2, detail2), file=sys.stderr)
        return 3
    print("D3: aplicado (%d edicoes, 5 arquivos). %s" % (len(EDITS), detail2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
