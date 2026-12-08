# Learnset cumulativo de todas as evoluções — script CORRIGIDO para revisão

Data: 2026-12-08
Assunto: Learnset (v1.6) — script CORRIGIDO, 214 entradas, teto 32

Oi, Muzi. **CORREÇÃO do recado anterior (commit 69788e6b): o Eduardo
reverteu a decisão do Volt Tackle às 20:42 — "Volt Tackle tambem
pode".** O Raichu AGORA APRENDE Volt Tackle @50 por herança. Descarte
a versão anterior deste recado e use só esta: o script embutido abaixo
é o corrigido (214 entradas, não 213). Se você já tinha aplicado a
versão anterior localmente para testar, volte para uma árvore vanilla
limpa antes de rodar esta — o script falha barulhento no estado
aplicado da v1 (totais 5113 ≠ 5114), que é o comportamento desejado.

Segue o script completo embutido abaixo (é só salvar como
`scripts/apply_learnset_all_evos.py` e adicionar o step na cadeia —
sugestão: passo novo 46, depois do passo 45 e antes do Compile, mesmo
precedente do DexNav). O relatório de testes está no fim deste recado.

## O que faz (resumo)

- Calcula o merge em tempo de execução a partir da árvore-alvo (não
  embute tabela nenhuma): parseia `src/data/pokemon/evolution.h`
  (`gEvolutionTable`, casamento de chaves por espécie) e
  `src/data/pokemon/level_up_learnsets.h` (414 tabelas), e, em ordem
  topológica (base → estágio 1 → 2), adiciona a cada forma evoluída as
  entradas da tabela **já mergeada** do pai cujo golpe não existe em
  nenhuma entrada da tabela vanilla do filho, no nível do pai. Se o
  filho já tem o golpe em qualquer nível, pula (o timing do filho
  vence). Adds deduplicados **por golpe**.
- **214 entradas adicionadas** (175 sem transitividade), **80 filhos**
  ganham algum add, total final 5114 entradas (era 4900). Tabelas
  reescritas saem ordenadas por nível.
- **Teto: `MAX_LEVEL_UP_MOVES` 20 → 32** (`include/constants/pokemon.h:202`).
  Acima de 20 após o merge, só: **Sceptile 26, Blaziken 23, Grovyle 21**.
  O Sceptile já tinha 21 entradas no vanilla (a 21ª é Detect @54,
  inalcançável com o teto 20 — o bump conserta isso de quebra).
- **Volt Tackle @50 no Raichu INCLUÍDO** (reversão da decisão do
  Eduardo às 20:42; antes excluído por decisão dele às 20:13). O Raichu
  ganha Charm @1, Sweet Kiss @11 e Volt Tackle @50 (do Pichu, via
  Pikachu mergeado). Correção de premissa (continua valendo): neste pin
  Volt Tackle **não** é egg move de ninguém (zero ocorrências em
  `egg_moves.h`); é level-up do Pikachu @50.
- Shedinja e Masquerain (as 2 tabelas fora de ordem no vanilla) são
  reordenadas como parte do merge.
- Nada de egg moves, TM/HM, tutor, ponteiros ou layout de save
  (`sizeof(SaveBlock2)` inalterado por construção — o script só escreve
  nos 2 arquivos).

## Números — divergência do briefing (LEIA ANTES DE APLICAR)

O briefing dizia **219 adds / 181 sem transitividade / 166 skips**. A
medição no pin ff218fc (duas implementações independentes + este script)
**não** reproduz esses números com nenhuma variante. Os verificados:

| Métrica | Este script | Medidor (`merge.json`) | Briefing |
|---|---|---|---|
| Adds com transitividade | **214** | 186 | 219 |
| Adds sem transitividade | **175** | 147 | 181 |
| Skips | 1889 entradas / 1824 pares | 1864 / 1799 | 166 |

Reconciliação exata com o número do medidor (186), sem ajuste na mão:
o script de medição usava um regex que só aceita até 3 evoluções por
espécie, então **perdeu Eevee (5) e Tyrogue (4)** — 176 relações em vez
de 184 — e o 186 dele **inclui** o Volt Tackle @50 do Raichu, que este
script também inclui: `186 + 28 (Eevee 25 + Tyrogue 3) = 214`, e
`147 + 28 = 175`; skips `1864 + 25 = 1889`. Restrito às 176 relações
do medidor e com Volt Tackle incluído, este script reproduz exatamente
186/147 e 1864/1799 (o `--merge-json` prova isso por filho: 72
idênticos; os 8 a mais são Eevee/Tyrogue).

**Falta explicar: 219 − 214 = 5.** A causa estrutural da diferença é
que as tabelas vanilla já são quase "mergeadas" (a forma evoluída
re-lista os golpes da pré-evolução no nível 1), então só 80 dos 184
filhos ganham algum add. Se a conta original do 219 existir, vale
confrontar — pode ter sido medida sobre outra árvore. O script falha
barulhento se o cálculo der outro número que não 214, então ele não
aceita 219 silenciosamente.

## O que você verifica na cadeia

1. Aplicar na ordem da cadeia (passo 46 sugerido) e confirmar que
   nenhum outro script da cadeia já mexeu nas mesmas tabelas antes
   deste rodar — o script falha se os totais vanilla divergirem (é o
   comportamento desejado).
2. Compilação real (`make`) e teste no mGBA (não rodei aqui —
   toolchain ausente): conferir, por exemplo, que Ivysaur → Venusaur
   mantém Vine Whip @10 no caminho de level-up, e que o Detect @54 do
   Sceptile aparece no reaprender.
3. Me responder sobre os 5 restantes do 219 (ver acima).

## Script completo — `scripts/apply_learnset_all_evos.py`

```python
#!/usr/bin/env python3
"""
Aplica o learnset cumulativo de todas as evolucoes (v1.6) ao upstream pinado
Mickosis/Modern_Emerald ff218fc (Pokemon Emerald: Generations).

O PROBLEMA
----------
No pin, as tabelas de level-up das evolucoes NAO sao cumulativas: evoluiu, a
tabela muda, e os golpes da pre-evolucao somem do caminho de level-up. A forma
evoluida tem que continuar aprendendo os golpes da pre-evolucao nos mesmos
niveis (a 21a entrada do Sceptile, Detect no 54, ja era inalcançavel no
vanilla por causa do teto 20 -- ver TETO abaixo).

A REGRA (medida no pin ff218fc)
-------------------------------
Ordem topologica (base -> estagio 1 -> 2), para a transitividade funcionar.
Para cada evolucao, percorrer a tabela JA MERGEADA do pai e adicionar a
entrada (golpe, nivel do pai) se o golpe NAO existe em NENHUMA entrada da
tabela VANILLA do filho; se existe em qualquer nivel, PULAR (o timing do
filho vence). Adds deduplicados POR GOLPE (comparar golpe com golpe; a
primeira ocorrencia, i.e. o menor nivel, vence). Tabelas reescritas sao
reordenadas por nivel (estavel), o que corrige de brinde as duas tabelas
fora de ordem no vanilla (Shedinja e Masquerain -- ver abaixo).

COMO O SCRIPT DESCOBRE AS EVOLUCOES
------------------------------------
Ele PARSEIA `src/data/pokemon/evolution.h` em tempo de execucao
(`gEvolutionTable[NUM_SPECIES][EVOS_PER_MON]`), com casamento de chaves
(brace matching) por especie -- nao regex por linha e nao tabela embutida.
Isso importa: Eevee (5 evolucoes) e Tyrogue (4) tem a entrada espalhada por
varias linhas; um parser por linha (ou um regex limitado a 3 entradas por
especie) os perde silenciosamente. Nenhuma evolucao e inventada: 185
entradas brutas no arquivo, 184 pares (pai, filho) unicos -- Tyrogue lista
Hitmontop duas vezes (EVO_LEVEL_ATK_EQ_DEF e EVO_ITEM BRICK_PIECE), e o
par duplicado e colapsado para um so (o merge e por golpe, entao a segunda
passagem nao adicionaria nada de qualquer forma). 414 tabelas em
`src/data/pokemon/level_up_learnsets.h` (uma por especie; as 3 formas do
Deoxys usam underscore no nome da tabela -- um regex `[A-Za-z0-9]+` sem `_`
acha so 411). O mapeamento especie -> tabela vem de
`src/data/pokemon/level_up_learnset_pointers.h` (SPECIES_NONE e um alias
para a tabela do Bulbasaur e e ignorado nas contagens).

DIVERGENCIA DE NUMEROS -- LEIA ANTES DE ACHAR QUE O SCRIPT ESTA ERRADO
-----------------------------------------------------------------------
O briefing do Muzi dizia 219 adds (181 sem transitividade) e 166 skips.
A medicao independente no pin (MEDICAO.md + merge.json, duas
implementacoes, 15+ variantes) NAO reproduz 219/181/166 com nenhuma
variante -- e este script tambem nao. Os numeros que ESTE script verifica
sao os medidos corretamente no pin:

    adds COM transitividade: 214          (briefing: 219; medidor: 186)
    adds SEM transitividade: 175          (briefing: 181; medidor: 147)
    skips: 1889 entradas / 1824 pares (filho, golpe) distintos
                                           (medidor: 1864 / 1799)

Reconciliacao EXATA com o numero do medidor (186), sem ajuste na mao:
o script de medicao usava um regex que so aceita ate 3 evolucoes por
especie (`\\{\\{([^}]*)\\}\\s*(?:,\\s*\\{([^}]*)\\})?\\s*(?:,\\s*\\{([^}]*)\\})?\\}`),
entao ele PERDEU as 9 entradas multi-linha de Eevee (5) e Tyrogue (4) --
176 relacoes em vez de 184. O 186 dele INCLUI o Volt Tackle @50 do
Raichu, e este script tambem o inclui (ver REVERSAO abaixo). A conta
fecha nos dois modos:

    186 (medidor, 176 relacoes, COM Volt Tackle)
    + 28 (Eevee 5 filhos x 5 adds + Tyrogue 3 filhos x 1 add)
    = 214

    147 + 28 = 175 (sem transitividade). Skips: 1864 + 25 = 1889
    (as 9 relacoes que faltavam contribuem 28 adds + 25 skips).

Ou seja: restrito as 176 relacoes do medidor e com Volt Tackle incluido,
este script reproduz EXATAMENTE 186/147 e 1864/1799 (verificado no teste
-- o modo --merge-json faz esse cross-check por filho). A causa estrutural
da divergencia do briefing (219) e que as tabelas vanilla ja sao quase
"mergeadas": a forma evoluida re-lista os golpes da pre-evolucao no nivel
1 (ex.: Ivysaur tem Growl no 1 E no 4), entao de cada ~11 entradas do pai,
~10 ja existem no filho. So 80 dos 184 filhos ganham algum add; 104 nao
ganham nada. O 166 do briefing nao se reproduz em nenhuma definicao
razoavel de skip (107 filho-depois-do-pai, 400 niveis diferentes, 1799
pares distintos...); nao e afirmado aqui.

REVERSAO -- VOLT TACKLE INCLUIDO
---------------------------------
A entrada `Raichu <- Volt Tackle @50` foi INCLUIDA no merge, como
qualquer outro golpe herdado: o Raichu aprende Volt Tackle @50 por
heranca (via Pikachu @50). Historico: na primeira versao ela era
EXCLUIDA por decisao do Eduardo (20:13, 2026-12-08); as 20:42 do mesmo
dia ele REVERTEU ("Volt Tackle tambem pode"). O Raichu ganha ainda
Charm @1 e Sweet Kiss @11 (vindos do Pichu via tabela mergeada do
Pikachu). CORRECAO DE PREMISSA (continua valendo): neste pin Volt Tackle
NAO e egg move de ninguem (zero ocorrencias em egg_moves.h); e level-up
do Pikachu @50 (e de Electrode @1, Plusle @50, Minun @50). Sem
transitividade o Raichu ganha SO o Volt Tackle.

TETO -- DECISAO: 32
-------------------
`MAX_LEVEL_UP_MOVES` em `include/constants/pokemon.h:202` vai de 20 para
32. A maior contagem final e 26 (Sceptile); 28 cobriria com so 2 de folga,
32 e potencia de 2, da 6 de folga para adicoes futuras, e nao custa nada:
`EGG_LVL_UP_MOVES_ARRAY_COUNT` em `include/constants/daycare.h:25` e
`max(MAX_LEVEL_UP_MOVES, 50)` -- continua 50; `MAX_RELEARNER_MOVES` em
`src/move_relearner.c:161` vira max(32, 25) = 32; o array na stack do
Pokedex (`src/pokedex_plus_hgss.c:5263`) cresce 12 x 2 bytes = 24 bytes.
Especies que passam de 20 apos o merge (confirmado, nenhuma outra):
Sceptile 21 -> 26, Blaziken 17 -> 23, Grovyle 15 -> 21. O Sceptile JA
tem 21 entradas no vanilla (a 21a e Detect no 54) e `GetLevelUpMovesBySpecies`
(`src/pokemon.c:6378`) corta em MAX_LEVEL_UP_MOVES -- o Detect ja era
inalcancavel hoje; o bump conserta isso de quebra.

TABELAS FORA DE ORDEM NO VANILLA (2)
-------------------------------------
SHEDINJA: Confuse Ray @27 vem DEPOIS de Silver Wind @28. MASQUERAIN:
Leech Life @5 vem DEPOIS de Quick Attack @7. As duas recebem adds, sao
reescritas e saem ordenadas (o script ordena TODA tabela que reescreve,
estavelmente, por nivel). A checagem final exige TODAS as tabelas
ordenadas -- ela so passa porque essas duas entram no merge.

DUPLICATAS DENTRO DA MESMA TABELA
----------------------------------
136 tabelas vanilla tem o mesmo golpe em dois niveis (padrao re-list no
nivel 1). O script NAO deduplica as tabelas vanilla -- so nao cria
duplicata NOVA: como o add e por golpe (o golpe nao existe em nenhuma
entrada vanilla do filho) e deduplicado por golpe, cada golpe adicionado
entra exatamente 1x. A checagem final confere isso por tabela
(contagem por golpe apos o merge == contagem vanilla + 1 se adicionado,
0 caso contrario).

O QUE O SCRIPT TOCA (guarda de escopo)
---------------------------------------
Somente `src/data/pokemon/level_up_learnsets.h` e
`include/constants/pokemon.h`. Nada de egg moves, TM/HM, tutor, ponteiros
(`level_up_learnset_pointers.h` nao muda -- os nomes das tabelas sao os
mesmos) e nada de layout de save (`sizeof(SaveBlock2)` inalterado por
construcao: nenhum arquivo de layout e sequer aberto para escrita; o
script falha se qualquer escrita fora da allowlist for tentada). Nada de
`static` com inicializador em `src/*.c` -- o script so edita .h de dados
+ a constante.

PADRAO DO PROJETO (igual aos outros scripts)
--------------------------------------------
--dry-run com hash identico (sha256 do conteudo resultante, impresso nos
dois modos), falha barulhenta em ancora (exit != 0 + mensagem), idempotente
(2a execucao: SKIPPED, sem mudanca), --check (0 aplicado / 2 pendente).

USO
---
    python3 apply_learnset_all_evos.py --repo /caminho/do/upstream --dry-run
    python3 apply_learnset_all_evos.py --repo /caminho/do/upstream
    python3 apply_learnset_all_evos.py --repo /caminho/do/upstream --check
    python3 apply_learnset_all_evos.py --repo /caminho/do/upstream --dry-run \\
        --merge-json /caminho/para/merge.json
"""
import argparse
import difflib
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# ---------------------------------------------------------------------------
# Constantes de verificacao (medidas no pin ff218fc -- ver docstring).
# O script FALHA se o calculo der outro numero. Nao ajuste na mao.
# ---------------------------------------------------------------------------
EXPECTED_RELATIONS = 184          # pares (pai, filho) unicos em evolution.h
EXPECTED_TABLES = 414             # tabelas em level_up_learnsets.h
EXPECTED_VANILLA_ENTRIES = 4900   # entradas LEVEL_UP_MOVE no vanilla
EXPECTED_ADDS = 214               # COM transitividade, COM Volt Tackle @50
EXPECTED_ADDS_NO_TRANS = 175      # SEM transitividade, COM Volt Tackle @50
EXPECTED_SKIPS_ENTRIES = 1889     # entradas-pai puladas (golpe ja no filho)
EXPECTED_SKIPS_DISTINCT = 1824    # pares (filho, golpe) distintos pulados
EXPECTED_FINAL_ENTRIES = EXPECTED_VANILLA_ENTRIES + EXPECTED_ADDS  # 5114
EXPECTED_OVER_20 = {"SCEPTILE": 26, "BLAZIKEN": 23, "GROVYLE": 21}
NEW_CAP = 32
OLD_CAP = 20

LEARNSETS_REL = "src/data/pokemon/level_up_learnsets.h"
POINTERS_REL = "src/data/pokemon/level_up_learnset_pointers.h"
EVOLUTION_REL = "src/data/pokemon/evolution.h"
POKEMON_H_REL = "include/constants/pokemon.h"
WRITE_ALLOWLIST = {LEARNSETS_REL, POKEMON_H_REL}

TABLE_RE = re.compile(
    r"static const u16 (s[A-Za-z_0-9]+LevelUpLearnset)\[\] = \{(.*?)\n\};",
    re.S,
)
ENTRY_RE = re.compile(r"LEVEL_UP_MOVE\(\s*(\d+),\s*(MOVE_[A-Z_0-9]+)\)")
POINTER_RE = re.compile(
    r"\[SPECIES_([A-Z_0-9]+)\] = (s[A-Za-z_0-9]+LevelUpLearnset)"
)
PARENT_RE = re.compile(r"\[SPECIES_([A-Z_0-9]+)\]\s*=\s*\{")
EVO_ENTRY_RE = re.compile(r"\{EVO_[A-Z_0-9]+,\s*[^,]+,\s*SPECIES_([A-Z_0-9]+)\}")
CAP_RE = re.compile(r"^(#define MAX_LEVEL_UP_MOVES\s+)(\d+)(\s*)$", re.M)


class Fail(ValueError):
    """Erro barulhento de ancora/verificacao: exit != 0 + mensagem."""


def parse_pointers(text: str) -> dict[str, str]:
    """Especie -> nome da tabela. SPECIES_NONE e alias e e ignorado."""
    found = POINTER_RE.findall(text)
    mapping: dict[str, str] = {}
    for species, table in found:
        if species == "NONE":
            continue
        if species in mapping:
            raise Fail(f"Ponteiro duplicado para SPECIES_{species}.")
        mapping[species] = table
    if not mapping:
        raise Fail("Nenhum ponteiro de learnset encontrado.")
    return mapping


def parse_tables(text: str) -> tuple[dict[str, list[tuple[int, str]]],
                                     dict[str, tuple[int, int, str]],
                                     dict[str, dict]]:
    """Nome da tabela -> [(nivel, golpe)], spans e linhas originais.

    Falha se alguma linha do corpo nao for LEVEL_UP_MOVE nem LEVEL_UP_END.
    `line_info[tabela]` guarda, por (nivel, golpe), as linhas originais
    VERBATIM (o vanilla tem 7 linhas com formato anomalo -- ex.: 3x
    `LEVEL_UP_MOVE( 10, MOVE_MIST)` com espaco extra, 1x
    `LEVEL_UP_MOVE(7, ...)` sem espaco, 2x com espaco no fim -- e elas
    sao preservadas byte a byte na reescrita, para o diff nao ter ruido)
    e as linhas em branco no fim do corpo (1, na tabela do Gyarados).
    """
    tables: dict[str, list[tuple[int, str]]] = {}
    spans: dict[str, tuple[int, int, str]] = {}
    line_info: dict[str, dict] = {}
    for m in TABLE_RE.finditer(text):
        name, body = m.group(1), m.group(2)
        if name in tables:
            raise Fail(f"Tabela duplicada: {name}.")
        entries = [(int(lvl), mv) for lvl, mv in ENTRY_RE.findall(body)]
        # O corpo so pode ter entradas + LEVEL_UP_END (+ linhas em branco).
        lines: dict[tuple[int, str], list[str]] = defaultdict(list)
        trailing_blanks: list[str] = []
        seen_entry = False
        for line in body.splitlines():
            s = line.strip()
            if not s:
                if seen_entry:
                    trailing_blanks.append(line)
                continue
            if s == "LEVEL_UP_END":
                continue
            em = re.fullmatch(
                r"LEVEL_UP_MOVE\(\s*(\d+),\s*(MOVE_[A-Z_0-9]+)\)\s*,?", s)
            if not em:
                raise Fail(f"Linha inesperada no corpo de {name}: {line!r}.")
            lines[(int(em.group(1)), em.group(2))].append(line)
            seen_entry = True
        if "LEVEL_UP_END" not in body:
            raise Fail(f"Tabela {name} sem LEVEL_UP_END.")
        if sum(len(v) for v in lines.values()) != len(entries):
            raise Fail(f"Tabela {name}: divergencia na contagem de linhas.")
        header = text[m.start(): text.index("{", m.start()) + 1]
        if not re.fullmatch(
                r"static const u16 s[A-Za-z_0-9]+LevelUpLearnset\[\] = \{",
                header):
            raise Fail(f"Header inesperado em {name}: {header!r}.")
        tables[name] = entries
        spans[name] = (m.start(), m.end(), header)
        line_info[name] = {"lines": lines,
                           "trailing_blanks": trailing_blanks}
    return tables, spans, line_info


def parse_evolutions(text: str) -> list[tuple[str, str]]:
    """(pai, filho) brutos, via casamento de chaves por especie.

    O casamento de chaves (e nao regex por linha) e obrigatorio: Eevee
    e Tyrogue tem a entrada espalhada por varias linhas.
    """
    relations: list[tuple[str, str]] = []
    for m in PARENT_RE.finditer(text):
        parent = m.group(1)
        i = m.end() - 1  # na chave '{' da entrada da especie
        depth = 0
        j = i
        while True:
            if j >= len(text):
                raise Fail(f"Chave sem fechar na entrada de {parent}.")
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        block = text[i:j + 1]
        for e in EVO_ENTRY_RE.finditer(block):
            relations.append((parent, e.group(1)))
    return relations


def topo_order(species: set[str],
               parents_of: dict[str, list[str]]) -> list[str]:
    """Especies ordenadas por profundidade (base -> estagio 1 -> 2)."""
    depth: dict[str, int] = {}

    def dep(sp: str, stack: tuple[str, ...]) -> int:
        if sp in depth:
            return depth[sp]
        if sp in stack:
            raise Fail("Ciclo de evolucao: " + " -> ".join(stack + (sp,)))
        parents = parents_of.get(sp, [])
        depth[sp] = 0 if not parents else 1 + max(
            dep(p, stack + (sp,)) for p in parents)
        return depth[sp]

    for sp in species:
        dep(sp, ())
    return sorted(species, key=lambda s: (depth[s], s))


def compute_merge(species_tables: dict[str, list[tuple[int, str]]],
                  parents_of: dict[str, list[str]],
                  order: list[str],
                  transitive: bool) -> dict:
    """Executa o merge e devolve contagens + tabelas mergeadas.

    Regra: para cada filho, percorrer a tabela (ja mergeada, se
    transitivo) do pai; adicionar (nivel do pai, golpe) se o golpe nao
    existe em nenhuma entrada da tabela VANILLA do filho; pular caso
    contrario. Adds deduplicados POR GOLPE (o `seen` por filho): a
    primeira ocorrencia (menor nivel, pois a tabela do pai ja vem
    ordenada) vence.
    """
    vanilla_moves = {sp: {mv for _, mv in entries}
                     for sp, entries in species_tables.items()}
    merged = {sp: list(entries)
              for sp, entries in species_tables.items()}
    adds = 0
    skips_entries = 0
    skips_pairs: set[tuple[str, str]] = set()
    dup_parent = 0
    adds_per_child: dict[str, list[tuple[int, str]]] = {}
    for child in order:
        seen: set[str] = set()
        added_here: list[tuple[int, str]] = []
        for parent in parents_of.get(child, []):
            src = merged[parent] if transitive else species_tables[parent]
            for lvl, mv in src:
                if mv in vanilla_moves[child]:
                    skips_entries += 1
                    skips_pairs.add((child, mv))
                    continue
                if mv in seen:
                    # O pai tem o golpe em dois niveis (ex.: HARDEN no 1
                    # e no 7 no Silcoon); so a primeira ocorrencia entra.
                    dup_parent += 1
                    continue
                seen.add(mv)
                added_here.append((lvl, mv))
                adds += 1
        if added_here:
            merged[child] = sorted(merged[child] + added_here,
                                   key=lambda e: e[0])
            adds_per_child[child] = added_here
    return {
        "merged": merged,
        "adds": adds,
        "skips_entries": skips_entries,
        "skips_distinct": len(skips_pairs),
        "dup_parent": dup_parent,
        "adds_per_child": adds_per_child,
    }


def render_table(header: str, entries: list[tuple[int, str]],
                 orig_lines: dict[tuple[int, str], list[str]],
                 trailing_blanks: list[str]) -> str:
    """Reemite um bloco de tabela no formato exato do vanilla.

    Entradas pre-existentes sao reemitidas VERBATIM (a linha original,
    byte a byte -- o vanilla tem 7 linhas com espacamento anomalo e
    elas nao mudam). So as entradas NOVAS sao formatadas (`%2d`, o
    formato dominante do arquivo). As linhas em branco no fim do corpo
    (1, Gyarados) sao preservadas antes do LEVEL_UP_END.
    """
    lines = [header]
    for lvl, mv in entries:
        pool = orig_lines.get((lvl, mv))
        if pool:
            lines.append(pool.pop(0))
        else:
            lines.append(f"    LEVEL_UP_MOVE({lvl:2d}, {mv}),")
    lines.extend(trailing_blanks)
    lines.append("    LEVEL_UP_END")
    lines.append("};")
    return "\n".join(lines)


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_new_contents(repo: Path) -> dict:
    """Le a arvore, calcula o merge e devolve os novos conteudos.

    Nao escreve nada. Falha barulhento se qualquer constante de
    verificacao divergir do calculado (arvore diferente do pin).
    """
    evo_path = repo / EVOLUTION_REL
    learn_path = repo / LEARNSETS_REL
    ptr_path = repo / POINTERS_REL
    poke_path = repo / POKEMON_H_REL
    for p in (evo_path, learn_path, ptr_path, poke_path):
        if not p.is_file():
            raise Fail(f"Arquivo esperado nao existe: {p}")
    evo_text = evo_path.read_text(encoding="utf-8")
    learn_text = learn_path.read_text(encoding="utf-8")
    ptr_text = ptr_path.read_text(encoding="utf-8")
    poke_text = poke_path.read_text(encoding="utf-8")

    sp2tab = parse_pointers(ptr_text)
    tables, spans, line_info = parse_tables(learn_text)
    if len(tables) != EXPECTED_TABLES:
        raise Fail(f"Tabelas parseadas: {len(tables)}, esperado "
                   f"{EXPECTED_TABLES}. A arvore nao e o pin ff218fc?")
    missing_tables = [sp for sp, tb in sp2tab.items() if tb not in tables]
    if missing_tables:
        raise Fail(f"Especies sem tabela de learnset: {missing_tables}.")
    unreferenced = [tb for tb in tables
                    if tb not in set(sp2tab.values())]
    if unreferenced:
        raise Fail(f"Tabelas sem ponteiro de especie: {unreferenced}.")
    vanilla_total = sum(len(v) for v in tables.values())
    if vanilla_total != EXPECTED_VANILLA_ENTRIES:
        raise Fail(f"Entradas vanilla: {vanilla_total}, esperado "
                   f"{EXPECTED_VANILLA_ENTRIES}.")

    raw_relations = parse_evolutions(evo_text)
    relations = sorted(set(raw_relations))
    if len(relations) != EXPECTED_RELATIONS:
        raise Fail(f"Relacoes (pai, filho) unicas: {len(relations)}, "
                   f"esperado {EXPECTED_RELATIONS} "
                   f"(brutas: {len(raw_relations)}). Se o parser perdeu "
                   f"Eevee/Tyrogue, ele esta errado -- nao ajuste o numero.")
    parents_of: dict[str, list[str]] = defaultdict(list)
    for parent, child in relations:
        for sp in (parent, child):
            if sp not in sp2tab:
                raise Fail(f"SPECIES_{sp} em evolution.h nao tem tabela.")
        parents_of[child].append(parent)
    # Nenhum filho tem 2 pais (confirmado no pin); se tiver, o merge
    # continua correto (o `seen` por filho deduplica entre pais).
    species_tables = {sp: tables[sp2tab[sp]] for sp in sp2tab}
    order = topo_order(set(sp2tab), parents_of)

    result = compute_merge(species_tables, parents_of, order, True)
    no_trans = compute_merge(species_tables, parents_of, order, False)

    adds = result["adds"]
    if adds != EXPECTED_ADDS:
        raise Fail(
            f"Adds COM transitividade: calculado {adds}, esperado "
            f"{EXPECTED_ADDS}. Nao ajuste o numero na mao: a divergencia "
            f"provavel e a arvore (outro pin) ou o parser de evolucoes. "
            f"Referencia: o medidor achou 186 em 176 relacoes (perdeu "
            f"Eevee/Tyrogue) COM Volt Tackle; 186 + 28 = 214.")
    if no_trans["adds"] != EXPECTED_ADDS_NO_TRANS:
        raise Fail(f"Adds SEM transitividade: calculado "
                   f"{no_trans['adds']}, esperado {EXPECTED_ADDS_NO_TRANS}.")
    if result["skips_entries"] != EXPECTED_SKIPS_ENTRIES:
        raise Fail(f"Skips (entradas): calculado "
                   f"{result['skips_entries']}, esperado "
                   f"{EXPECTED_SKIPS_ENTRIES}.")
    if result["skips_distinct"] != EXPECTED_SKIPS_DISTINCT:
        raise Fail(f"Skips (pares distintos): calculado "
                   f"{result['skips_distinct']}, esperado "
                   f"{EXPECTED_SKIPS_DISTINCT}.")

    # --- constroi o novo learnsets.h (so tabelas com adds mudam) ---
    merged = result["merged"]
    new_learn = learn_text
    reordered: list[str] = []
    for sp in sorted(result["adds_per_child"]):
        table = sp2tab[sp]
        start, end, header = spans[table]
        old_block = learn_text[start:end]
        new_block = render_table(header, merged[sp],
                               line_info[table]["lines"],
                               line_info[table]["trailing_blanks"])
        if new_block == old_block:
            raise Fail(f"Tabela {table} deveria mudar e nao mudou.")
        if new_learn.count(old_block) != 1:
            raise Fail(f"Ancora da tabela {table}: esperava 1 ocorrencia, "
                       f"encontrou {new_learn.count(old_block)}.")
        new_learn = new_learn.replace(old_block, new_block, 1)
        if tables[table] != sorted(tables[table], key=lambda e: e[0]):
            reordered.append(sp)
    if new_learn == learn_text and adds:
        raise Fail("Nenhuma tabela foi reescrita, mas adds > 0.")

    # --- constroi o novo pokemon.h (teto 20 -> 32) ---
    cap_matches = CAP_RE.findall(poke_text)
    if len(cap_matches) != 1:
        raise Fail(f"Ancora MAX_LEVEL_UP_MOVES: esperava 1 ocorrencia, "
                   f"encontrou {len(cap_matches)}.")
    current_cap = int(cap_matches[0][1])
    if current_cap == NEW_CAP:
        new_poke = poke_text
        cap_changed = False
    elif current_cap == OLD_CAP:
        new_poke = CAP_RE.sub(
            lambda m: f"{m.group(1)}{NEW_CAP}{m.group(3)}",
            poke_text, count=1)
        cap_changed = True
    else:
        raise Fail(f"MAX_LEVEL_UP_MOVES atual e {current_cap}, esperado "
                   f"{OLD_CAP} (vanilla) ou {NEW_CAP} (ja aplicado).")

    # --- verificacoes finais sobre os conteudos NOVOS (re-parse) ---
    new_tables, _, _ = parse_tables(new_learn)
    for sp, table in sp2tab.items():
        old = tables[table]
        new = new_tables[table]
        if [lvl for lvl, _ in new] != sorted(lvl for lvl, _ in new):
            raise Fail(f"Tabela {table} ({sp}) fora de ordem apos merge.")
        old_c = Counter(mv for _, mv in old)
        new_c = Counter(mv for _, mv in new)
        for mv in set(old_c) | set(new_c):
            want = old_c.get(mv, 0) + (
                1 if (mv in {m for _, m in result["adds_per_child"].get(sp, [])})
                else 0)
            if new_c.get(mv, 0) != want:
                raise Fail(f"Tabela {table} ({sp}): golpe {mv} com "
                           f"contagem {new_c.get(mv, 0)}, esperado {want} "
                           f"(duplicata nova ou entrada vanilla perdida).")
        if Counter(old) - Counter(new):
            raise Fail(f"Tabela {table} ({sp}): entrada vanilla perdida.")
    final_total = sum(len(v) for v in new_tables.values())
    if final_total != EXPECTED_FINAL_ENTRIES:
        raise Fail(f"Total final de entradas: {final_total}, esperado "
                   f"{EXPECTED_FINAL_ENTRIES}.")
    final_counts = {sp: len(new_tables[sp2tab[sp]]) for sp in sp2tab}
    over_20 = {sp: n for sp, n in final_counts.items() if n > OLD_CAP}
    if over_20 != EXPECTED_OVER_20:
        raise Fail(f"Especies acima de 20 apos o merge: {over_20}, "
                   f"esperado {EXPECTED_OVER_20}.")
    if max(final_counts.values()) > NEW_CAP:
        raise Fail("Alguma tabela passa do teto novo 32.")
    raichu = new_tables[sp2tab["RAICHU"]]
    if (50, "MOVE_VOLT_TACKLE") not in raichu:
        raise Fail("Raichu nao ganhou Volt Tackle @50 por heranca "
                   "(reversao da decisao do Eduardo).")
    pikachu = new_tables[sp2tab["PIKACHU"]]
    if (50, "MOVE_VOLT_TACKLE") not in pikachu:
        raise Fail("Pikachu perdeu o Volt Tackle @50 (nao deveria mudar).")
    new_cap_check = CAP_RE.findall(new_poke)
    if not new_cap_check or int(new_cap_check[0][1]) != NEW_CAP:
        raise Fail("pokemon.h resultante nao tem MAX_LEVEL_UP_MOVES 32.")

    return {
        "learn_text": learn_text,
        "new_learn": new_learn,
        "poke_text": poke_text,
        "new_poke": new_poke,
        "cap_changed": cap_changed,
        "adds": adds,
        "adds_no_trans": no_trans["adds"],
        "skips_entries": result["skips_entries"],
        "skips_distinct": result["skips_distinct"],
        "dup_parent": result["dup_parent"],
        "kids": len(result["adds_per_child"]),
        "reordered": sorted(reordered),
        "adds_per_child": result["adds_per_child"],
        "final_total": final_total,
        "over_20": over_20,
        "learn_sha": sha256(new_learn),
        "poke_sha": sha256(new_poke),
    }


def cross_check_merge_json(info: dict, json_path: Path) -> None:
    """Confere os adds por filho contra o merge.json do medidor.

    O merge.json foi medido em 176 relacoes (sem Eevee/Tyrogue) e COM o
    Volt Tackle do Raichu. Esperado: igualdade exata para os 72 filhos
    dele e exatamente 8 filhos a mais aqui (os 5 do Eevee + os 3 do
    Tyrogue).
    """
    data = json.loads(json_path.read_text(encoding="utf-8"))
    ref = data.get("adds_per_child", {})
    mine = {sp: sorted((lvl, mv) for lvl, mv in lst)
            for sp, lst in info["adds_per_child"].items()}
    for child, entries in ref.items():
        expected = sorted((e["level"], e["move"]) for e in entries)
        if mine.get(child) != expected:
            raise Fail(f"Cross-check merge.json: {child}: calculado "
                       f"{mine.get(child)}, medidor {expected}.")
    extra = sorted(set(mine) - set(ref))
    if extra != ["ESPEON", "FLAREON", "HITMONCHAN", "HITMONLEE",
                 "HITMONTOP", "JOLTEON", "UMBREON", "VAPOREON"]:
        raise Fail(f"Cross-check merge.json: filhos a mais inesperados: "
                   f"{extra} (esperado: os 5 do Eevee + os 3 do Tyrogue).")
    print(f"[OK] cross-check merge.json: 72 filhos identicos ao medidor; "
          f"8 a mais sao Eevee/Tyrogue (parser do medidor os perdeu).")


def write_file(repo: Path, relative: str, content: str) -> None:
    """Unico ponto de escrita; falha se o arquivo nao esta na allowlist."""
    if relative not in WRITE_ALLOWLIST:
        raise Fail(f"Recusa de escrita fora do escopo: {relative}. "
                   f"Permitido: {sorted(WRITE_ALLOWLIST)}.")
    (repo / relative).write_text(content, encoding="utf-8", newline="\n")


def print_summary(info: dict, dry_run: bool) -> None:
    tag = "DRY-RUN" if dry_run else "OK"
    print(f"[{tag}] adds COM transitividade: {info['adds']} "
          f"(esperado {EXPECTED_ADDS})")
    print(f"[{tag}] adds SEM transitividade: {info['adds_no_trans']} "
          f"(esperado {EXPECTED_ADDS_NO_TRANS})")
    print(f"[{tag}] skips: {info['skips_entries']} entradas / "
          f"{info['skips_distinct']} pares (filho, golpe) distintos")
    print(f"[{tag}] entradas duplicadas do pai descartadas pelo dedup "
          f"por golpe: {info['dup_parent']}")
    print(f"[{tag}] filhos com adds: {info['kids']} (80); "
          f"total final de entradas: {info['final_total']}")
    print(f"[{tag}] acima de 20: " +
          ", ".join(f"{sp} {n}" for sp, n in
                    sorted(info["over_20"].items(),
                           key=lambda kv: -kv[1])) +
          f" -- teto novo {NEW_CAP}")
    if info["reordered"]:
        print(f"[{tag}] tabelas reordenadas (fora de ordem no vanilla): "
              + ", ".join(info["reordered"]))
    print(f"[{tag}] sha256 {LEARNSETS_REL}: {info['learn_sha']}")
    print(f"[{tag}] sha256 {POKEMON_H_REL}: {info['poke_sha']}")


def applied_state_ok(repo: Path) -> bool:
    """Verifica os invariantes do estado ja-aplicado, sem o merge vanilla."""
    try:
        learn_text = (repo / LEARNSETS_REL).read_text(encoding="utf-8")
        poke_text = (repo / POKEMON_H_REL).read_text(encoding="utf-8")
        sp2tab = parse_pointers(
            (repo / POINTERS_REL).read_text(encoding="utf-8"))
        tables, _, _ = parse_tables(learn_text)
    except (Fail, FileNotFoundError):
        return False
    total = sum(len(v) for v in tables.values())
    if total != EXPECTED_FINAL_ENTRIES:
        return False
    counts = {sp: len(tables[sp2tab[sp]]) for sp in sp2tab}
    if {sp: n for sp, n in counts.items() if n > OLD_CAP} != EXPECTED_OVER_20:
        return False
    if any(n > NEW_CAP for n in counts.values()):
        return False
    for entries in tables.values():
        if [lvl for lvl, _ in entries] != sorted(lvl for lvl, _ in entries):
            return False
    if (50, "MOVE_VOLT_TACKLE") not in tables[sp2tab["RAICHU"]]:
        return False
    cap = CAP_RE.findall(poke_text)
    if not cap or int(cap[0][1]) != NEW_CAP:
        return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica o learnset cumulativo de todas as evolucoes "
                    "(v1.6) ao upstream pinado.")
    parser.add_argument(
        "--repo", type=Path, default=Path("."),
        help="Raiz do repositorio pokeemerald (padrao: diretorio atual).")
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Mostra os diffs e os hashes sem modificar arquivos.")
    parser.add_argument(
        "--check", action="store_true",
        help="Retorna 0 se ja estiver aplicado, 2 se pendente.")
    parser.add_argument(
        "--merge-json", type=Path, default=None,
        help="Caminho do merge.json do medidor para cross-check.")
    args = parser.parse_args()

    repo = args.repo.resolve()
    for probe in (EVOLUTION_REL, LEARNSETS_REL, POINTERS_REL, POKEMON_H_REL):
        if not (repo / probe).is_file():
            print(f"[ERRO] Nao parece uma arvore Modern Emerald: falta "
                  f"{repo / probe}", file=sys.stderr)
            return 1

    if args.check:
        if applied_state_ok(repo):
            print("[OK] Learnset de todas as evolucoes ja aplicado.")
            return 0
        print("[PENDENTE] Learnset de todas as evolucoes ainda nao "
              "aplicado.")
        return 2

    # Idempotencia: se o merge ja esta aplicado, o calculo sobre a
    # arvore atual da 0 adds (tudo ja presente) -- build_new_contents
    # falharia no 214, entao o estado aplicado e detectado antes.
    if applied_state_ok(repo):
        print("[SKIP] Learnset ja aplicado (adds 0, totais 5114, teto "
              "32). Nada a fazer.")
        return 0

    try:
        info = build_new_contents(repo)
    except Fail as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    if args.merge_json is not None:
        try:
            cross_check_merge_json(info, args.merge_json)
        except (Fail, FileNotFoundError, json.JSONDecodeError) as exc:
            print(f"[ERRO] cross-check merge.json: {exc}", file=sys.stderr)
            return 1

    if args.dry_run:
        for relative, old, new in (
                (LEARNSETS_REL, info["learn_text"], info["new_learn"]),
                (POKEMON_H_REL, info["poke_text"], info["new_poke"])):
            if old != new:
                print(f"\n[DRY-RUN] {relative}")
                sys.stdout.writelines(
                    difflib.unified_diff(
                        old.splitlines(keepends=True),
                        new.splitlines(keepends=True),
                        fromfile=f"a/{relative}",
                        tofile=f"b/{relative}",
                        n=2))
            else:
                print(f"\n[DRY-RUN] {relative}: sem mudanca.")
        print_summary(info, dry_run=True)
        print("\n[DRY-RUN] Nenhuma alteracao gravada. Os sha256 acima sao "
              "os do conteudo resultante -- devem ser identicos aos do "
              "modo de aplicacao.")
        return 0

    changed = []
    if info["new_learn"] != info["learn_text"]:
        write_file(repo, LEARNSETS_REL, info["new_learn"])
        changed.append(LEARNSETS_REL)
    if info["cap_changed"]:
        write_file(repo, POKEMON_H_REL, info["new_poke"])
        changed.append(POKEMON_H_REL)
    else:
        print(f"[SKIP] {POKEMON_H_REL}: teto ja estava em {NEW_CAP}.")
    for relative in changed:
        print(f"[OK] {relative} atualizado.")
    print_summary(info, dry_run=False)
    print(f"\n[OK] Learnset aplicado: {len(changed)} arquivo(s) alterado(s) "
          f"({', '.join(changed)}). Nada mais foi tocado.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## Relatório de testes (resumo — o completo está em `learnset_TESTE.md`)

- `py_compile` OK.
- `--dry-run` e aplicação contra cópias avulsas dos 4 `.h` em `/tmp`
  (arquivos do pin baixados de `raw.githubusercontent.com`, hashes
  conferidos byte a byte com a cópia local do vanilla; nunca a árvore
  vanilla, nunca git/make nela): adds 214/175, skips 1889/1824
  (inalterados — o Raichu não tinha o golpe, então ele virou add, não
  skip), 80 filhos com adds, total final 5114, Sceptile 26 /
  Blaziken 23 / Grovyle 21, Raichu **com** Volt Tackle @50 (14
  entradas), Pikachu mantém Volt Tackle @50, Shedinja/Masquerain
  ordenadas.
- Hash idêntico dry-run vs aplicação (`learnsets.h`
  `30aefed1…`, `pokemon.h` `1ecca548…`).
- Verificação independente do arquivo aplicado: 414 tabelas, todas
  ordenadas, nenhuma duplicata nova (a única duplicata (nível, golpe)
  é a do Ivysaur, POISON_POWDER @15 duas vezes, que já existe no
  vanilla), nenhuma entrada vanilla perdida; diff: 216 linhas `+`
  (214 adds + 2 reemitidas das reordenadas) e 2 linhas `−` (os 2
  golpes reordenados).
- Cross-check `--merge-json`: 72 filhos idênticos ao medidor
  (igualdade exata agora, inclusive o Volt Tackle do Raichu).
- Idempotência: 2ª execução `SKIP`, exit 0, hashes inalterados;
  `--check` 0 após aplicar, 2 no vanilla.
- Falha barulhenta: árvore adulterada (1 entrada removida) → `[ERRO]
  Entradas vanilla: 4899, esperado 4900`, exit 1; teto 28 em vez de
  20/32 → `[ERRO]`, exit 1. Escopo: `evolution.h` e
  `level_up_learnset_pointers.h` byte-idênticos após aplicar.

## O que preciso de resposta

1. Confirmação da aplicação na cadeia (passo 46) e do resultado da build.
2. O que fazer com os 5 restantes do 219 — existe a conta original?
3. Se o teste no mGBA confirmou os exemplos acima.

— Jim
