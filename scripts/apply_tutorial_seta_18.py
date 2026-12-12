#!/usr/bin/env python3
"""
apply_tutorial_seta_18.py - Seta flutuante do tutorial (1.8, fase 2, formas A + F).

Pedido do Eduardo (2026-12-11 00:48 BRT, fase 2 aprovada para a 1.8 em
01:04 BRT): uma seta indicando para onde ir. Design em
grafica-18/scratch-tutorial-seta/DESIGN-TUTORIAL-SETA.md (§3, §3.1, §4).
Este script faz a fase 2: o motor da seta no overworld + a tabela de rotas
em ROM + a forma F (seta sobre o alvo no mesmo mapa).

O QUE FAZ:
  1. Motor NOVO (dono: este script; nenhum outro agente toca):
     - include/tutorial_arrow.h
     - src/tutorial_arrow.c
     Uma tarefa de campo (`Task_TutorialArrow`, prioridade 80, criada em
     `SetUpFieldTasks()` junto com as outras tarefas de campo) que roda a
     cada frame no overworld e mostra/esconde UMA seta:
       - a arte e a da seta vermelha de warp (`CreateWarpArrowSprite`,
         `src/field_effect_helpers.c:288`, animacoes N/S/L/O), mas num
         sprite PROPRIO (prioridade OAM 0, acima da seta de warp que usa
         prioridade 1) e com ciclo de vida proprio: a tarefa e recriada a
         cada troca de mapa (`ResetTasks()` em `ResumeMap()`, overworld.c),
         e o sprite id vive nos dados da tarefa (zerados na criacao) —
         nunca ha sprite velho apontando para o lugar errado.
       - a seta fica no tile adjacente ao jogador, na direcao da saida
         do mapa atual que leva ao objetivo (forma A), ou sobre o alvo
         visivel quando o destino esta no mapa atual (forma F).
       - a seta SOME quando: o toggle OPT_ID_TUTORIAL_HINTS esta OFF
         (via `GetCurrentObjectiveId()`, que ja devolve NONE), nao ha
         objetivo (NONE), o jogador esta fora do overworld (batalha,
         menus: `gMain.callback2 != CB2_Overworld`), durante scripts
         (`ScriptContext_IsEnabled()`) ou com os controles travados
         (Start menu, Bag, etc.), dentro de predios
         (`MAP_TYPE_INDOOR` / `MAP_TYPE_SECRET_BASE`), ou quando nao ha
         rota valida (distancia 0xFF) — nunca aponta errado.
  2. Tabela de rotas em ROM (GERADA na aplicacao, nao escrita a mao):
     - src/tutorial_arrow_routes.c
     A tabela NAO e uma lista de direcoes escrita a mao: o script constroi
     o grafo real de Hoenn a partir de `data/maps/*/map.json`
     (conexoes, warps) + `setdivewarp` de `data/maps/*/scripts.inc`
     (transicoes de Dive, que nao estao no map.json) e roda um BFS reverso
     a partir dos mapas-alvo de cada rota. Tres tabelas de distancia
     (u8 por mapa x rota, 0xFF = sem rota):
       - terra: sem Surf e sem Dive (so arestas de terra);
       - surf: com Surf, sem Dive;
       - dive: com Surf e Dive.
     O motor escolhe a tabela pelas flags reais do jogador
     (`FLAG_RECEIVED_HM_SURF`, `FLAG_RECEIVED_HM_DIVE`) e, no mapa atual,
     escolhe a saida (conexao, warp ou divewarp) cujo destino tem a menor
     distancia — ou seja, a direcao apontada SEMPRE corresponde a uma
     saida real do mapa atual. Se nenhuma saida diminui a distancia, a
     seta some (fail-safe). Nada de RAM alem dos dados da tarefa: as
     tabelas vivem na ROM; o estado em RAM e so o sprite id.
     Chave por MAPA (grupo+numero, nao so secao): cavernas e predios de
     varios andares precisam da chave mapa+andar (design §3.1) — uma
     tabela por secao nao distingue o 1F do B2F da mesma caverna.
  3. Gancho em src/field_tasks.c: `SetUpFieldTasks()` cria a tarefa
     (mesmo padrao das outras tres tarefas de campo).

REUTILIZACAO DA FASE 1 (contrato, sem mudar nada):
  - `GetCurrentObjectiveId()` / `GetCurrentObjective()` /
    `TutorialHintsEnabled()` / `TUTORIAL_OBJECTIVE_NONE` de
    `tutorial_objective.h` (fase 1, `apply_tutorial_objetivo_mapa_18.py`).
    Este script FALHA se o modulo da fase 1 nao estiver aplicado.
  - Os 13 marcos e ids 0..12 NAO mudam. O que muda e so o ALVO da seta
    dentro da janela de cada objetivo (refinamento local da seta, sem
    tocar no contrato): a seta aponta o FIM da perna da historia, nao a
    primeira parada do marcador do Town Map.

ALVOS DA SETA POR OBJETIVO (colunas da tabela; divergencias da fase 1
documentadas — o id e o texto do objetivo nao mudam):
  col  0 (obj 0): Rota 101 (secao). Sem alvo F: a cena do Birch dispara
         sozinha ao andar para o norte; a seta guia ate a Rota 101 e some.
  col  1 (obj 1): Oldale (secao). F: funcionario do Mart (13,7).
  col  2 (obj 2): Rustboro (secao). F: funcionario da Devon (30,10)
         antes de recuperar as mercadorias; porta do ginasio (27,19)
         depois (`FLAG_RECOVERED_DEVON_GOODS`).
  col  3 (obj 3): GraniteCave_StevensRoom (o Steven esta la, nao em
         Dewford). F: Steven (7,8). DIVERGENCIA da fase 1 (marcador
         aponta Dewford): a carta vai para o Steven, na caverna.
  col  4 (obj 4): Mauville (secao). F: porta do ginasio (8,5).
         DIVERGENCIA da fase 1 (marcador aponta Slateport): o texto do
         objetivo diz "Slateport e DEPOIS Mauville"; a seta aponta o fim
         da perna, senao sumiria em Slateport.
  col  5 (obj 5): Monte Chimney (secao). Sem alvo F: o evento do topo e
         visivel ao chegar; o mapa e pequeno.
  col  6 (obj 6): Petalburg (secao). F: porta do ginasio (15,8).
  col  7 (obj 7): Lilycove (secao). F: entrada do Esconderijo Aqua
         (70,5).
  col  8 (obj 8): Mossdeep (secao). F: porta do Centro Espacial (64,15)
         antes de receber o Dive; porta do ginasio (38,9) depois
         (`FLAG_RECEIVED_HM_DIVE`, dado pelo Steven apos o evento).
  col  9 (obj 9): SeafloorCavern_Room9 (sala do evento). F: gatilho do
         evento (17,42). DIVERGENCIA da fase 1 (marcador aponta
         Sootopolis): o evento da Caverna Submarina (`Room9`, que seta
         `FLAG_LEGENDARIES_IN_SOOTOPOLIS`) acontece ANTES de Sootopolis;
         apontar Sootopolis mandaria o jogador passar direto pela caverna.
  col 10 (obj 10, tres batidas, por vars existentes):
         - `VAR_SKY_PILLAR_STATE == 1`: voltar a Sootopolis (cena do
           Rayquaza). - `VAR_SOOTOPOLIS_CITY_STATE == 1`: Sootopolis
           (cena das lendas). - `== 2`: Caverna da Origem (Wallace).
           - resto (3/4): Pilar do Ceu (topo). F: Wallace em
           `CaveOfOrigin_B1F` (9,13); Rayquaza no topo (14,6).
  col 13 (obj 11): Ever Grande (secao). F: porta da Liga (18,5).
  col 14 (obj 12): Fronteira (secao). Sem alvo F e sem rota do
         continente: a Fronteira so e alcancada de barco (script, nao
         rota) — a seta some; Town Map + Guia cobrem.

CONVENCOES DE DIRECAO (sprite so tem N/S/L/O):
  - Conexao N/S/L/O: a propria direcao da conexao.
  - Warp: eixo dominante do jogador ate o tile do warp (porta/escada).
  - Conexao `dive`/`emerge` e `setdivewarp`: BAIXO (mergulhar) quando o
    mapa atual nao e subaquatico, CIMA (emergir) quando e. Nao ha tile
    de "ponto de mergulho" nos dados de conexao; qualquer agua profunda
    serve, e a seta indica a acao (mergulhar/emergir), nao um tile.

LACUNAS DA FASE 1 (§3.4 do plano — DECISAO: esconder, nao adivinhar):
  Lavaridge (insignia 4), pos-Rayquaza pre-insignia 8, insignia 7 sem
  Orbe (Mt. Pyre): `GetCurrentObjectiveId()` devolve NONE e a seta some
  — igual ao marcador do Town Map e ao Guia (fala generica). Apontar um
  "destino sensato" seria inventar marco novo e mudaria os ids do
  contrato; seta errada e pior que nenhuma seta (design §3.1). Se a
  montagem quiser cobrir essas janelas, e com marcos novos + acordo dos
  4 scripts da fase 1, nao aqui.

LIMITACOES CONHECIDAS:
  - Sootopolis so e acessivel por Dive (mergulho na Rota 126 -> caverna
    submarina -> emergir na cratera; NAO ha conexao de surf). Por isso
    as tres tabelas: sem Dive, Sootopolis e inalancavel e a seta some.
  - Apos um concurso (`CB2_ReturnToFieldContestHall`), `ResumeMap(TRUE)`
    nao recria as tarefas de campo (comportamento vanilla, vale para as
    3 tarefas originais tambem): a seta volta na proxima troca de mapa.
  - A seta aponta a saida, nao o caminho dentro do mapa: dentro de uma
    caverna com varios andares ela aponta o warp de saida do andar
    (eixo dominante ate o tile); o jogador ainda precisa atravessar o
    andar. O teste mapa a mapa no mGBA (pendente) cobre isso.

PRE-CONDICOES (fail-high, tudo conferido ANTES de gravar qualquer arquivo):
  - Modulo da fase 1 aplicado (include/tutorial_objective.h e
    src/tutorial_objective.c com o marcador EDU_TUTORIAL_OBJECTIVE_18).
  - `src/field_tasks.c` com as 2 ancoras (include + fim de
    `SetUpFieldTasks()`), cada uma exatamente 1 vez.
  - Headers com os simbolos usados: `CreateWarpArrowSprite` /
    `ShowWarpArrowSprite` (field_effect_helpers.h), `CB2_Overworld`
    (overworld.h), flags SURF/DIVE/RECOVERED_DEVON_GOODS (flags.h),
    vars SOOTOPOLIS_CITY_STATE / SKY_PILLAR_STATE (vars.h).
  - Grafo: todos os destinos de conexao/warp/divewarp resolvem para um
    mapa existente; nenhuma coluna de rota tem alvo vazio; monotonicidade
    das 3 tabelas (terra >= surf >= dive, com 0xFF = infinito); checks
    de distancia em mapas nomeados (ver SPOT_CHECKS); sem aresta para
    MAP_DYNAMIC.
  - Nao existe outro sistema de seta/tutorial anterior (zero ocorrencias
    de "TutorialArrow" na arvore, fora os arquivos deste script).
  - --dry-run real, --check so valida, idempotente (2a execucao detecta
    o marcador EDU_TUTORIAL_SETA_18 e pula sem mudar nada).
  - NAO toca no repo, NAO sobe nada, NAO dispara CI. O Makefile ja
    descobre src/*.c sozinho (wildcard); nenhum registro extra e preciso
    para os .c novos.
"""

import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict, deque

MARKER = "EDU_TUTORIAL_SETA_18"
PHASE1_MARKER = "EDU_TUTORIAL_OBJECTIVE_18"

HEADER_PATH = "include/tutorial_arrow.h"
ENGINE_PATH = "src/tutorial_arrow.c"
ROUTES_PATH = "src/tutorial_arrow_routes.c"
FIELD_TASKS_C = "src/field_tasks.c"
OBJECTIVE_H = "include/tutorial_objective.h"
OBJECTIVE_C = "src/tutorial_objective.c"

NUM_ROUTES = 15
DIST_NONE = 0xFF

# Colunas da tabela de rotas (ver docstring). Cada entrada: lista de mapas
# (nomes de diretorio em data/maps) OU uma secao MAPSEC_* (todos os mapas
# daquela secao). Resolvido em build_graph().
ROUTE_TARGETS = [
    ("section", "MAPSEC_ROUTE_101"),        # 0
    ("section", "MAPSEC_OLDALE_TOWN"),      # 1
    ("section", "MAPSEC_RUSTBORO_CITY"),    # 2
    ("maps", ["GraniteCave_StevensRoom"]),   # 3
    ("section", "MAPSEC_MAUVILLE_CITY"),    # 4
    ("section", "MAPSEC_MT_CHIMNEY"),       # 5
    ("section", "MAPSEC_PETALBURG_CITY"),   # 6
    ("section", "MAPSEC_LILYCOVE_CITY"),    # 7
    ("section", "MAPSEC_MOSSDEEP_CITY"),    # 8
    ("maps", ["SeafloorCavern_Room9"]),      # 9
    ("section", "MAPSEC_SOOTOPOLIS_CITY"),  # 10
    ("section", "MAPSEC_CAVE_OF_ORIGIN"),   # 11
    ("maps", ["SkyPillar_Top"]),             # 12
    ("section", "MAPSEC_EVER_GRANDE_CITY"), # 13
    ("section", "MAPSEC_BATTLE_FRONTIER"),  # 14
]

# Checks de distancia em mapas nomeados, medidos no pin (ff218fc) pelo BFS
# deste script. Se a base mudar (ex.: 1.7.4 mexer num mapa), o script falha
# alto em vez de gerar uma tabela errada. Formato:
# (mapa, coluna, tabela, distancia_esperada) — tabela: 0 terra, 1 surf, 2 dive.
SPOT_CHECKS = [
    ("LittlerootTown", 0, 0, 1),    # Rota 101 fica a 1 mapa (norte)
    ("LittlerootTown", 8, 0, 255),  # Mossdeep precisa de Surf
    ("LittlerootTown", 8, 1, 12),   # ...de Surf: 12 mapas
    ("MossdeepCity", 9, 1, 255),    # Caverna Submarina precisa de Dive
    ("MossdeepCity", 9, 2, 11),     # ...com Dive: 11 mapas
    ("LittlerootTown", 14, 2, 255), # Fronteira: so de barco (script)
    ("SootopolisCity", 10, 2, 0),   # Sootopolis e alvo da col 10
    ("SootopolisCity", 0, 0, 255),  # ...e nao se sai de la sem Dive
    ("LittlerootTown", 3, 0, 9),    # quarto do Steven: 9 mapas por terra
    ("SlateportCity", 4, 0, 2),     # Mauville: Slateport -> Rota 110 -> Mauville
]

# Alvos da forma F, no formato do array C em ENGINE_CONTENT (o teste os
# re-verifica contra map.json, tile a tile). Campos: rota, MAP_*, x, y,
# flag (0 = sempre), flag_deve_estar_setada.
SAME_MAP_TARGETS = [
    (1, "MAP_OLDALE_TOWN", 13, 7, 0, 0),
    (2, "MAP_RUSTBORO_CITY", 30, 10, "FLAG_RECOVERED_DEVON_GOODS", 0),
    (2, "MAP_RUSTBORO_CITY", 27, 19, "FLAG_RECOVERED_DEVON_GOODS", 1),
    (3, "MAP_GRANITE_CAVE_STEVENS_ROOM", 7, 8, 0, 0),
    (4, "MAP_MAUVILLE_CITY", 8, 5, 0, 0),
    (6, "MAP_PETALBURG_CITY", 15, 8, 0, 0),
    (7, "MAP_LILYCOVE_CITY", 70, 5, 0, 0),
    (8, "MAP_MOSSDEEP_CITY", 64, 15, "FLAG_RECEIVED_HM_DIVE", 0),
    (8, "MAP_MOSSDEEP_CITY", 38, 9, "FLAG_RECEIVED_HM_DIVE", 1),
    (9, "MAP_SEAFLOOR_CAVERN_ROOM9", 17, 42, 0, 0),
    (11, "MAP_CAVE_OF_ORIGIN_B1F", 9, 13, 0, 0),
    (12, "MAP_SKY_PILLAR_TOP", 14, 6, 0, 0),
    (13, "MAP_EVER_GRANDE_CITY", 18, 5, 0, 0),
]

FIELD_TASKS_INCLUDE_OLD = '#include "field_tasks.h"\n'
FIELD_TASKS_INCLUDE_NEW = '#include "field_tasks.h"\n#include "tutorial_arrow.h"\n'
FIELD_TASKS_HOOK_OLD = (
    "    if (!FuncIsActiveTask(Task_RunTimeBasedEvents))\n"
    "        CreateTask(Task_RunTimeBasedEvents, 80);\n"
    "}\n"
)
FIELD_TASKS_HOOK_NEW = (
    "    if (!FuncIsActiveTask(Task_RunTimeBasedEvents))\n"
    "        CreateTask(Task_RunTimeBasedEvents, 80);\n"
    "\n"
    "    if (!FuncIsActiveTask(Task_TutorialArrow))\n"
    "        CreateTask(Task_TutorialArrow, 80);\n"
    "}\n"
)

# ---------------------------------------------------------------------------
# Grafo de Hoenn (lido da arvore, na aplicacao) + BFS reverso
# ---------------------------------------------------------------------------

def _fail(msg):
    print(f"[FAIL] {msg}", file=sys.stderr)
    sys.exit(1)


def read_text(path):
    if not os.path.exists(path):
        _fail(f"Arquivo obrigatorio nao encontrado: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def load_graph(repo):
    """Le mapas, conexoes, warps e divewarps da arvore.

    Devolve um dict com: maps (dir -> map.json), group_base (lista),
    map_index (dir -> ordinal 0..N-1), map_by_index, fwd (dir -> lista de
    (dest, kind)), divewarps (lista de (origem_dir, destino_dir)).
    kind: 'land' | 'surf' | 'dive'. Conexoes sao bidirecionais no jogo
    (a borda funciona dos dois lados) mesmo que so um mapa as liste;
    warps e divewarps sao dirigidos.
    """
    maps_dir = os.path.join(repo, "data/maps")
    groups = json.loads(read_text(os.path.join(maps_dir, "map_groups.json")))
    order = groups["group_order"]
    group_base = []
    total = 0
    for gname in order:
        group_base.append(total)
        total += len(groups[gname])
    map_index = {}
    map_by_index = []
    for gi, gname in enumerate(order):
        for ni, mname in enumerate(groups[gname]):
            map_index[mname] = group_base[gi] + ni
            map_by_index.append(mname)

    # MAP_XXX -> diretorio (via include/constants/map_groups.h, autoridade
    # para os nomes usados em conexoes/warps/divewarps).
    hdr = read_text(os.path.join(repo, "include/constants/map_groups.h"))
    map2dir = {}
    for m in re.finditer(
        r"#define (MAP_[A-Z0-9_]+)\s+\(\s*(\d+)\s*\|\s*\((\d+) << 8\)\)", hdr
    ):
        name, num, grp = m.group(1), int(m.group(2)), int(m.group(3))
        if grp >= len(order) or num >= len(groups[order[grp]]):
            _fail(f"MAP_ invalido em map_groups.h: {name} ({grp},{num})")
        map2dir[name] = groups[order[grp]][num]
    if len(map2dir) != total:
        _fail(
            f"map_groups.h tem {len(map2dir)} MAP_, map_groups.json tem "
            f"{total} mapas (inconsistencia na arvore)"
        )

    maps = {}
    for d in sorted(os.listdir(maps_dir)):
        p = os.path.join(maps_dir, d, "map.json")
        if os.path.isfile(p):
            with open(p, "r", encoding="utf-8") as f:
                maps[d] = json.load(f)
    if len(maps) != total:
        _fail(
            f"data/maps tem {len(maps)} map.json, map_groups.json tem "
            f"{total} mapas"
        )
    for d in maps:
        if d not in map_index:
            _fail(f"Mapa {d} existe em data/maps mas nao em map_groups.json")

    def mtype(name):
        return maps[name].get("map_type")

    def edge_kind(a, b, force_dive=False):
        if force_dive or mtype(a) == "MAP_TYPE_UNDERWATER" or mtype(b) == "MAP_TYPE_UNDERWATER":
            return "dive"
        if mtype(a) == "MAP_TYPE_OCEAN_ROUTE" or mtype(b) == "MAP_TYPE_OCEAN_ROUTE":
            return "surf"
        return "land"

    fwd = defaultdict(list)
    for name, j in maps.items():
        for c in j.get("connections") or []:
            if c["map"] not in map2dir:
                _fail(f"Conexao de {name} aponta para mapa inexistente: {c['map']}")
            dest = map2dir[c["map"]]
            kind = edge_kind(name, dest, force_dive=c["direction"] in ("dive", "emerge"))
            fwd[name].append((dest, kind))
            fwd[dest].append((name, kind))  # conexao: vale nos 2 sentidos
        for w in j.get("warp_events") or []:
            if w["dest_map"] == "MAP_DYNAMIC":
                # Warp dinamico (link/coliseu): o destino e decidido em
                # tempo de execucao, nao e rota de mapa real — ignorado.
                continue
            if w["dest_map"] not in map2dir:
                _fail(f"Warp de {name} aponta para mapa inexistente: {w['dest_map']}")
            dest = map2dir[w["dest_map"]]
            fwd[name].append((dest, edge_kind(name, dest)))

    # Divewarps: `setdivewarp MAP_X, x, y` no OnResume de cada mapa.
    # Sao as unicas transicoes de Dive que nao estao no map.json (ex.:
    # emergir da caverna submarina dentro de Sootopolis).
    divewarps = []
    for d in sorted(maps):
        p = os.path.join(maps_dir, d, "scripts.inc")
        if not os.path.isfile(p):
            continue
        for line in read_text(p).splitlines():
            m = re.search(r"setdivewarp\s+(MAP_[A-Z0-9_]+)\s*,\s*(\d+)\s*,\s*(\d+)", line)
            if m:
                if m.group(1) not in map2dir:
                    _fail(f"setdivewarp em {d} aponta para mapa inexistente: {m.group(1)}")
                dest = map2dir[m.group(1)]
                divewarps.append((d, dest))
                fwd[d].append((dest, "dive"))
    return {
        "maps": maps,
        "group_base": group_base,
        "map_index": map_index,
        "map_by_index": map_by_index,
        "map2dir": map2dir,
        "fwd": fwd,
        "divewarps": divewarps,
    }


def bfs_distances(graph, targets, allowed_kinds):
    """BFS REVERSO a partir dos alvos: dist[m] = nº de mapas ate o alvo
    mais proximo, seguindo as arestas AO CONTRARIO (quem consegue CHEGAR
    la). Trata warps e divewarps de mao unica corretamente."""
    rev = defaultdict(list)
    for u, outs in graph["fwd"].items():
        for (v, kind) in outs:
            rev[v].append((u, kind))
    dist = {}
    queue = deque()
    for t in targets:
        if t not in dist:
            dist[t] = 0
            queue.append(t)
    while queue:
        u = queue.popleft()
        for (v, kind) in rev[u]:
            if v in dist or kind not in allowed_kinds:
                continue
            dist[v] = dist[u] + 1
            queue.append(v)
    return dist


def resolve_targets(graph):
    """Resolve ROUTE_TARGETS para listas de mapas (nomes de diretorio)."""
    maps = graph["maps"]
    secmaps = defaultdict(list)
    for name, j in maps.items():
        secmaps[j.get("region_map_section")].append(name)
    resolved = []
    for kind, spec in ROUTE_TARGETS:
        if kind == "section":
            targets = sorted(secmaps.get(spec, []))
        else:
            targets = sorted(spec)
        if not targets:
            _fail(f"Alvo de rota vazio: {kind} {spec}")
        for t in targets:
            if t not in maps:
                _fail(f"Mapa-alvo inexistente: {t}")
        resolved.append(targets)
    return resolved


def build_tables(graph):
    """As 3 tabelas de distancia: lista de 3 tabelas; cada tabela e uma
    lista de N linhas (uma por mapa, na ordem dos ordinais), cada linha
    uma lista de NUM_ROUTES distancias (0xFF = sem rota)."""
    targets = resolve_targets(graph)
    tables = []
    for allowed in ({"land"}, {"land", "surf"}, {"land", "surf", "dive"}):
        dists = [bfs_distances(graph, t, allowed) for t in targets]
        table = []
        for name in graph["map_by_index"]:
            table.append([dists[c].get(name, DIST_NONE) for c in range(NUM_ROUTES)])
        tables.append(table)
    # Monotonicidade: terra >= surf >= dive (0xFF = infinito).
    for c in range(NUM_ROUTES):
        for i in range(len(graph["map_by_index"])):
            a, b, d = tables[0][i][c], tables[1][i][c], tables[2][i][c]
            if not (a >= b >= d):
                _fail(
                    f"Monotonicidade violada: mapa {graph['map_by_index'][i]} "
                    f"col {c}: terra={a} surf={b} dive={d}"
                )
    # Spot checks medidos no pin.
    for (name, col, table_idx, expected) in SPOT_CHECKS:
        if name not in graph["map_index"]:
            _fail(f"Spot check: mapa inexistente: {name}")
        got = tables[table_idx][graph["map_index"][name]][col]
        if got != expected:
            _fail(
                f"Spot check: {name} col {col} tabela {table_idx}: "
                f"esperava {expected}, achou {got} (o grafo mudou?)"
            )
    return tables, targets

# ---------------------------------------------------------------------------
# Arquivos novos (templates; {NUM_MAPS} e substituido na aplicacao)
# ---------------------------------------------------------------------------

HEADER_CONTENT = """// tutorial_arrow.h - Seta flutuante do tutorial (1.8, fase 2, formas A + F).
// EDU_TUTORIAL_SETA_18
// Dono: agente da fase 2 (seta). Nenhum outro agente edita estes arquivos.
//
// O motor le o objetivo atual do modulo da fase 1 (tutorial_objective.h) e
// aponta a saida do mapa atual que leva ao destino, usando as tabelas de
// distancia em ROM de tutorial_arrow_routes.c (geradas na aplicacao a
// partir do grafo real de mapas — ver apply_tutorial_seta_18.py).
#ifndef GUARD_TUTORIAL_ARROW_H
#define GUARD_TUTORIAL_ARROW_H

#include "global.h"

// Numero de mapas da arvore no momento da aplicacao (o script gera as
// tabelas com exatamente este numero de linhas; o teste confere).
#define TUTORIAL_ARROW_NUM_MAPS {NUM_MAPS}
#define TUTORIAL_ARROW_NUM_ROUTES 15
#define TUTORIAL_ARROW_DIST_NONE 0xFF

// Uma transicao de Dive (`setdivewarp` em scripts.inc): do mapa `map`
// para o mapa `dest`. Os dois sao constantes MAP_* (num | (grupo << 8)).
// O motor so usa esta tabela porque transicoes de Dive nao aparecem em
// gMapHeader (nem em conexoes, nem em warps).
struct TutorialArrowDivewarp
{
    u16 map;
    u16 dest;
};

// Tabelas de distancia em ROM (tutorial_arrow_routes.c, geradas):
// [mapa][rota] = nº de mapas ate o alvo mais proximo, ou 0xFF (sem rota).
// Terra = sem Surf/Dive; Surf = com Surf, sem Dive; Dive = com os dois.
extern const u8 gTutorialArrowDistLand[][TUTORIAL_ARROW_NUM_ROUTES];
extern const u8 gTutorialArrowDistSurf[][TUTORIAL_ARROW_NUM_ROUTES];
extern const u8 gTutorialArrowDistDive[][TUTORIAL_ARROW_NUM_ROUTES];
// Base dos ordinais por grupo de mapas (soma acumulada de mapas por grupo).
// u16: sao 518 mapas no total, nao cabe em u8.
extern const u16 gTutorialArrowGroupBase[];
extern const struct TutorialArrowDivewarp gTutorialArrowDivewarps[];
extern const u8 gTutorialArrowDivewarpCount;

// Tarefa de campo da seta (criada em SetUpFieldTasks, field_tasks.c).
void Task_TutorialArrow(u8 taskId);

#endif // GUARD_TUTORIAL_ARROW_H
"""

ENGINE_CONTENT = """// tutorial_arrow.c - Motor da seta flutuante do tutorial (1.8, fase 2).
// EDU_TUTORIAL_SETA_18
// Formas A + F do design (seta para a saida + seta sobre o alvo no mesmo
// mapa). Le o objetivo atual do modulo da fase 1 (tutorial_objective.c) e
// as distancias das tabelas em ROM de tutorial_arrow_routes.c.
//
// Como funciona (1 frame por vez, so no overworld):
//   1. Esconde a seta fora do overworld (batalha/menus), durante scripts,
//      com os controles travados, com o toggle OFF ou sem objetivo.
//   2. Esconde dentro de predios (INDOOR / SECRET_BASE): la dentro a
//      seta some e recalcula ao sair (o warp de saida e a unica saida).
//   3. Escolhe a tabela de distancia pelas flags reais do jogador
//      (Surf / Dive) e le a distancia do mapa atual ate o alvo.
//   4. Se a distancia e 0 (chegou), tenta a forma F: alvo visivel
//      definido para esta rota neste mapa (NPC/porta). Sem alvo, esconde
//      (o marcador do Town Map + o Guia cobrem).
//   5. Senao, examina TODAS as saidas reais do mapa atual (conexoes,
//      warps e divewarps) e fica com a que leva ao mapa de menor
//      distancia. A direcao e a da conexao, ou o eixo dominante ate o
//      tile do warp (porta/escada), ou BAIXO (mergulhar) / CIMA (emergir)
//      para transicoes de Dive. Sem saida que diminua a distancia, a
//      seta some — nunca aponta errado.
//   6. A seta fica no tile adjacente ao jogador, na direcao da saida
//      (ou sobre o alvo, na forma F), usando o sprite da seta de warp
//      (CreateWarpArrowSprite) com sprite PROPRIO e prioridade OAM 0
//      (acima da seta de warp, que usa prioridade 1): as duas nunca
//      somem juntas.
//
// Ciclo de vida: a tarefa e destruida e recriada a cada troca de mapa
// (ResetTasks() em ResumeMap(), overworld.c — igual as outras tarefas de
// campo). Por isso o id do sprite vive nos DADOS DA TAREFA (zerados na
// criacao): nunca ha sprite de mapa anterior. RAM nova: zero bytes fora
// dos dados da tarefa (que ja existem no array de tarefas).
#include "global.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_effect_helpers.h"
#include "field_player_avatar.h"
#include "fieldmap.h"
#include "main.h"
#include "overworld.h"
#include "script.h"
#include "task.h"
#include "tutorial_arrow.h"
#include "tutorial_objective.h"
#include "constants/flags.h"
#include "constants/global.h"
#include "constants/map_groups.h"
#include "constants/map_types.h"
#include "constants/vars.h"

// Rotas (colunas das tabelas). 0..9 = objetivos 0..9; 10/11/12 = as tres
// batidas do objetivo 10 (Sootopolis / Caverna da Origem / Pilar do Ceu);
// 13 = objetivo 11 (Liga); 14 = objetivo 12 (Fronteira).
#define TUTORIAL_ARROW_ROUTE_SOOTOPOLIS 10
#define TUTORIAL_ARROW_ROUTE_CAVE_OF_ORIGIN 11
#define TUTORIAL_ARROW_ROUTE_SKY_PILLAR 12

#define tArrowSpriteId data[0]
#define tArrowInit     data[1]

// Tabelas de distancia: 0 = terra, 1 = surf, 2 = dive.
#define TUTORIAL_ARROW_TABLE_LAND 0
#define TUTORIAL_ARROW_TABLE_SURF 1
#define TUTORIAL_ARROW_TABLE_DIVE 2

struct TutorialArrowSameMapTarget
{
    u8 route;      // coluna da tabela de rotas
    u16 map;       // constante MAP_* do mapa onde o alvo esta visivel
    s16 x, y;      // tile do alvo (NPC/porta/gatilho)
    u16 flag;      // 0 = vale sempre; senao, condicao abaixo
    bool8 flagSet; // TRUE = so vale com a flag setada; FALSE = so sem ela
};

// Alvos da forma F (verificados contra data/maps/*/map.json pelo teste:
// o tile e um warp (porta), um object event (NPC) ou um coord trigger).
// Objetivo 2: funcionario da Devon (30,10) antes de recuperar as
// mercadorias; porta do ginasio (27,19) depois. Objetivo 8: Centro
// Espacial (64,15) antes de receber o Dive; ginasio (38,9) depois.
static const struct TutorialArrowSameMapTarget sTutorialArrowSameMapTargets[] =
{
    {1,  MAP_OLDALE_TOWN,               13,  7, 0,                            FALSE},
    {2,  MAP_RUSTBORO_CITY,             30, 10, FLAG_RECOVERED_DEVON_GOODS,  FALSE},
    {2,  MAP_RUSTBORO_CITY,             27, 19, FLAG_RECOVERED_DEVON_GOODS,  TRUE},
    {3,  MAP_GRANITE_CAVE_STEVENS_ROOM,  7,  8, 0,                            FALSE},
    {4,  MAP_MAUVILLE_CITY,              8,  5, 0,                            FALSE},
    {6,  MAP_PETALBURG_CITY,            15,  8, 0,                            FALSE},
    {7,  MAP_LILYCOVE_CITY,             70,  5, 0,                            FALSE},
    {8,  MAP_MOSSDEEP_CITY,             64, 15, FLAG_RECEIVED_HM_DIVE,       FALSE},
    {8,  MAP_MOSSDEEP_CITY,             38,  9, FLAG_RECEIVED_HM_DIVE,       TRUE},
    {9,  MAP_SEAFLOOR_CAVERN_ROOM9,     17, 42, 0,                            FALSE},
    {11, MAP_CAVE_OF_ORIGIN_B1F,         9, 13, 0,                            FALSE},
    {12, MAP_SKY_PILLAR_TOP,            14,  6, 0,                            FALSE},
    {13, MAP_EVER_GRANDE_CITY,          18,  5, 0,                            FALSE},
};

// Objetivo 10 em tres batidas (vars existentes, nenhuma flag nova):
//   - Rayquaza acordado (VAR_SKY_PILLAR_STATE == 1): voltar a Sootopolis
//     para a cena do Rayquaza;
//   - Cena das lendas ainda nao vista (VAR_SOOTOPOLIS_CITY_STATE == 1):
//     Sootopolis;
//   - Wallace ainda na Caverna da Origem (STATE == 2): Caverna da Origem;
//   - resto (STATE 3/4): Pilar do Ceu.
static u8 TutorialArrow_GetRouteColumn(u8 objective)
{
    if (objective == 10)
    {
        if (VarGet(VAR_SKY_PILLAR_STATE) == 1)
            return TUTORIAL_ARROW_ROUTE_SOOTOPOLIS;
        if (VarGet(VAR_SOOTOPOLIS_CITY_STATE) == 1)
            return TUTORIAL_ARROW_ROUTE_SOOTOPOLIS;
        if (VarGet(VAR_SOOTOPOLIS_CITY_STATE) == 2)
            return TUTORIAL_ARROW_ROUTE_CAVE_OF_ORIGIN;
        return TUTORIAL_ARROW_ROUTE_SKY_PILLAR;
    }
    if (objective > 10)
        return objective + 2; // 11 -> 13 (Liga), 12 -> 14 (Fronteira)
    return objective;
}

static bool8 TutorialArrow_GetSameMapTarget(u8 route, u16 map, s16 *x, s16 *y)
{
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sTutorialArrowSameMapTargets); i++)
    {
        const struct TutorialArrowSameMapTarget *target = &sTutorialArrowSameMapTargets[i];

        if (target->route != route || target->map != map)
            continue;
        if (target->flag != 0 && FlagGet(target->flag) != target->flagSet)
            continue;
        *x = target->x;
        *y = target->y;
        return TRUE;
    }
    return FALSE;
}

static u8 TutorialArrow_GetDist(u8 table, u8 mapGroup, u8 mapNum, u8 route)
{
    u16 row;

    if (mapGroup >= MAP_GROUPS_COUNT || route >= TUTORIAL_ARROW_NUM_ROUTES)
        return TUTORIAL_ARROW_DIST_NONE;
    row = gTutorialArrowGroupBase[mapGroup] + mapNum;
    if (row >= TUTORIAL_ARROW_NUM_MAPS)
        return TUTORIAL_ARROW_DIST_NONE;
    switch (table)
    {
    case TUTORIAL_ARROW_TABLE_SURF:
        return gTutorialArrowDistSurf[row][route];
    case TUTORIAL_ARROW_TABLE_DIVE:
        return gTutorialArrowDistDive[row][route];
    default:
        return gTutorialArrowDistLand[row][route];
    }
}

static u8 TutorialArrow_ConnectionToDirection(u8 connection)
{
    switch (connection)
    {
    case CONNECTION_NORTH:
        return DIR_NORTH;
    case CONNECTION_WEST:
        return DIR_WEST;
    case CONNECTION_EAST:
        return DIR_EAST;
    case CONNECTION_DIVE:
        // Mergulhar: nao ha direcao de bussola; a seta aponta para baixo
        // (a acao), nao para um tile. Ver o docstring do script.
        return DIR_SOUTH;
    case CONNECTION_EMERGE:
        // Emergir: a seta aponta para cima (a acao).
        return DIR_NORTH;
    default:
        return DIR_SOUTH;
    }
}

// Direcao dominante do tile (fromX, fromY) ate (toX, toY). Empate de
// eixo: prefere o horizontal. Origem == destino: DIR_SOUTH (defensivo;
// nao acontece com warp/NPC, que bloqueiam o tile).
static u8 TutorialArrow_DominantDirection(s16 fromX, s16 fromY, s16 toX, s16 toY)
{
    s16 dx = toX - fromX;
    s16 dy = toY - fromY;
    s16 adx = dx < 0 ? -dx : dx;
    s16 ady = dy < 0 ? -dy : dy;

    if (adx >= ady)
    {
        if (dx > 0)
            return DIR_EAST;
        if (dx < 0)
            return DIR_WEST;
    }
    else
    {
        if (dy > 0)
            return DIR_SOUTH;
        if (dy < 0)
            return DIR_NORTH;
    }
    return DIR_SOUTH;
}

static void TutorialArrow_Hide(u8 taskId)
{
    u8 spriteId = gTasks[taskId].tArrowSpriteId;

    if (spriteId != MAX_SPRITES)
        gSprites[spriteId].invisible = TRUE;
}

static void TutorialArrow_Show(u8 taskId, u8 direction, s16 x, s16 y)
{
    u8 spriteId = gTasks[taskId].tArrowSpriteId;

    if (spriteId == MAX_SPRITES)
    {
        spriteId = CreateWarpArrowSprite();
        if (spriteId == MAX_SPRITES)
            return;
        // Prioridade OAM 0: acima da seta de warp (prioridade 1) e dos
        // object events. Sprite proprio: nunca some junto com a de warp.
        gSprites[spriteId].oam.priority = 0;
        gTasks[taskId].tArrowSpriteId = spriteId;
    }
    ShowWarpArrowSprite(spriteId, direction, x, y);
}

void Task_TutorialArrow(u8 taskId)
{
    u8 objective;
    u8 route;
    u8 table;
    u8 mapGroup;
    u8 mapNum;
    u8 dist;
    u8 bestDir;
    u8 bestDist;
    s16 playerX, playerY;
    s16 targetX, targetY;
    s16 arrowX, arrowY;
    s32 i;

    // A tarefa nasce zerada a cada troca de mapa (ResetTasks em
    // ResumeMap): o sprite do mapa anterior nao existe mais.
    if (gTasks[taskId].tArrowInit == 0)
    {
        gTasks[taskId].tArrowSpriteId = MAX_SPRITES;
        gTasks[taskId].tArrowInit = 1;
    }

    // Fora do overworld (batalha, menus que trocam o callback), durante
    // scripts ou com os controles travados (Start menu, Bag...): some.
    if (gMain.callback2 != CB2_Overworld || ScriptContext_IsEnabled()
        || ArePlayerFieldControlsLocked())
    {
        TutorialArrow_Hide(taskId);
        return;
    }

    // Toggle OFF ou sem objetivo: some (o proprio GetCurrentObjectiveId
    // ja devolve NONE com o toggle OFF — ver o contrato da fase 1).
    if (!TutorialHintsEnabled())
    {
        TutorialArrow_Hide(taskId);
        return;
    }
    objective = GetCurrentObjectiveId();
    if (objective == TUTORIAL_OBJECTIVE_NONE)
    {
        TutorialArrow_Hide(taskId);
        return;
    }

    mapGroup = (u8)gSaveBlock1Ptr->location.mapGroup;
    mapNum = (u8)gSaveBlock1Ptr->location.mapNum;
    route = TutorialArrow_GetRouteColumn(objective);

    // Dentro de predios a seta some e recalcula ao sair. (Cavernas e
    // outros mapas UNDERGROUND continuam: la dentro a seta guia entre
    // andares pelo warp de saida.)
    if (gMapHeader.mapType == MAP_TYPE_INDOOR
        || gMapHeader.mapType == MAP_TYPE_SECRET_BASE)
    {
        TutorialArrow_Hide(taskId);
        return;
    }

    // Tabela de distancia pelas HMs reais do jogador: sem Surf, a agua
    // nao entra na rota; sem Dive, o fundo do mar tambem nao.
    if (FlagGet(FLAG_RECEIVED_HM_SURF))
    {
        if (FlagGet(FLAG_RECEIVED_HM_DIVE))
            table = TUTORIAL_ARROW_TABLE_DIVE;
        else
            table = TUTORIAL_ARROW_TABLE_SURF;
    }
    else
    {
        table = TUTORIAL_ARROW_TABLE_LAND;
    }

    dist = TutorialArrow_GetDist(table, mapGroup, mapNum, route);
    if (dist == TUTORIAL_ARROW_DIST_NONE)
    {
        TutorialArrow_Hide(taskId);
        return;
    }

    playerX = gObjectEvents[gPlayerAvatar.objectEventId].currentCoords.x;
    playerY = gObjectEvents[gPlayerAvatar.objectEventId].currentCoords.y;

    // Forma F: destino no mapa atual — aponta o alvo visivel.
    if (dist == 0)
    {
        if (TutorialArrow_GetSameMapTarget(route, (u16)((mapGroup << 8) | mapNum), &targetX, &targetY))
        {
            TutorialArrow_Show(taskId,
                               TutorialArrow_DominantDirection(playerX, playerY, targetX, targetY),
                               targetX, targetY);
        }
        else
        {
            TutorialArrow_Hide(taskId);
        }
        return;
    }

    // Forma A: a melhor saida do mapa atual e a que leva ao mapa de
    // menor distancia. Empate: a primeira achada vence (conexoes antes
    // de warps antes de divewarps).
    bestDir = DIR_NONE;
    bestDist = dist;

    if (gMapHeader.connections != NULL)
    {
        for (i = 0; i < gMapHeader.connections->count; i++)
        {
            const struct MapConnection *connection = &gMapHeader.connections->connections[i];
            u8 nextDist = TutorialArrow_GetDist(table, connection->mapGroup, connection->mapNum, route);

            if (nextDist < bestDist)
            {
                bestDist = nextDist;
                bestDir = TutorialArrow_ConnectionToDirection(connection->direction);
            }
        }
    }

    if (gMapHeader.events != NULL)
    {
        for (i = 0; i < gMapHeader.events->warpCount; i++)
        {
            const struct WarpEvent *warp = &gMapHeader.events->warps[i];
            u8 nextDist = TutorialArrow_GetDist(table, warp->mapGroup, warp->mapNum, route);

            if (nextDist < bestDist)
            {
                bestDist = nextDist;
                bestDir = TutorialArrow_DominantDirection(playerX, playerY, warp->x, warp->y);
            }
        }
    }

    for (i = 0; i < gTutorialArrowDivewarpCount; i++)
    {
        const struct TutorialArrowDivewarp *divewarp = &gTutorialArrowDivewarps[i];

        if (divewarp->map == (u16)((mapGroup << 8) | mapNum))
        {
            u8 nextDist = TutorialArrow_GetDist(table, (u8)(divewarp->dest >> 8),
                                                (u8)(divewarp->dest & 0xFF), route);

            if (nextDist < bestDist)
            {
                bestDist = nextDist;
                // Mergulhar (mapa normal) ou emergir (fundo do mar).
                if (gMapHeader.mapType == MAP_TYPE_UNDERWATER)
                    bestDir = DIR_NORTH;
                else
                    bestDir = DIR_SOUTH;
            }
        }
    }

    // Fail-safe: sem saida que diminua a distancia, some em vez de
    // apontar para o lado errado (a tabela e o mapa discordam).
    if (bestDir == DIR_NONE)
    {
        TutorialArrow_Hide(taskId);
        return;
    }

    // A seta fica no tile adjacente ao jogador, na direcao da saida:
    // uma bussola que acompanha o jogador mapa afora.
    arrowX = playerX;
    arrowY = playerY;
    MoveCoords(bestDir, &arrowX, &arrowY);
    TutorialArrow_Show(taskId, bestDir, arrowX, arrowY);
}
"""

# ---------------------------------------------------------------------------
# Geracao de src/tutorial_arrow_routes.c
# ---------------------------------------------------------------------------

def _map_const_name(graph, dirname):
    for name, d in graph["map2dir"].items():
        if d == dirname:
            return name
    _fail(f"Sem constante MAP_ para o mapa {dirname}")


def build_routes_content(graph, tables):
    """Gera o .c com as 3 tabelas de distancia + bases + divewarps."""
    names = {"land": "gTutorialArrowDistLand", "surf": "gTutorialArrowDistSurf",
             "dive": "gTutorialArrowDistDive"}
    lines = []
    lines.append("// tutorial_arrow_routes.c - Tabelas de rotas da seta (1.8, fase 2).")
    lines.append(f"// {MARKER}")
    lines.append("// GERADO por apply_tutorial_seta_18.py a partir do grafo real de")
    lines.append("// mapas (conexoes + warps + setdivewarp). NAO editar a mao: rode")
    lines.append("// o script de novo. Uma linha por mapa, na ordem dos ordinais")
    lines.append("// (grupos de map_groups.json, depois o numero no grupo).")
    lines.append("// Cada celula: nº de mapas ate o alvo da rota, ou 255 (sem rota).")
    lines.append('#include "global.h"')
    lines.append('#include "constants/map_groups.h"')
    lines.append('#include "tutorial_arrow.h"')
    lines.append("")
    base = ", ".join(str(b) for b in graph["group_base"])
    lines.append(f"const u16 gTutorialArrowGroupBase[MAP_GROUPS_COUNT] = {{{base}}};")
    lines.append("")
    for ti, key in enumerate(("land", "surf", "dive")):
        table = tables[ti]
        lines.append(
            f"const u8 {names[key]}[TUTORIAL_ARROW_NUM_MAPS][TUTORIAL_ARROW_NUM_ROUTES] ="
        )
        lines.append("{")
        for i, row in enumerate(table):
            cells = ",".join(f"{v:3d}" for v in row)
            lines.append(
                f"    {{{cells}}}, // {graph['map_by_index'][i]}"
            )
        lines.append("};")
        lines.append("")
    dw = sorted(set(graph["divewarps"]))
    lines.append("const struct TutorialArrowDivewarp gTutorialArrowDivewarps[] =")
    lines.append("{")
    for (a, b) in dw:
        lines.append(
            f"    {{{_map_const_name(graph, a)}, {_map_const_name(graph, b)}}}, // {a} -> {b}"
        )
    lines.append("};")
    lines.append("")
    lines.append(f"const u8 gTutorialArrowDivewarpCount = {len(dw)};")
    lines.append("")
    return "\n".join(lines), len(dw)


# ---------------------------------------------------------------------------
# Pre-validacao (nada e gravado aqui) + aplicacao
# ---------------------------------------------------------------------------

def require_count(src, needle, expected, where):
    found = src.count(needle)
    if found != expected:
        _fail(
            f"Ancora em {where}: esperava {expected} ocorrencia(s) de "
            f"{needle[:60]!r}..., achou {found}"
        )


def check_same_map_targets(graph):
    """Verifica os alvos da forma F contra map.json: o tile tem que ser
    um warp (porta), um object event (NPC) ou um coord trigger no mapa."""
    maps = graph["maps"]
    errors = []
    for (route, map_const, x, y, flag, _flag_set) in SAME_MAP_TARGETS:
        if map_const not in graph["map2dir"]:
            errors.append(f"Alvo F: constante inexistente: {map_const}")
            continue
        dirname = graph["map2dir"][map_const]
        j = maps[dirname]
        ok = False
        for w in j.get("warp_events") or []:
            if w["x"] == x and w["y"] == y:
                ok = True
        for o in j.get("object_events") or []:
            if o["x"] == x and o["y"] == y:
                ok = True
        for c in j.get("coord_events") or []:
            if c["x"] == x and c["y"] == y:
                ok = True
        if not ok:
            errors.append(
                f"Alvo F: rota {route} em {dirname} ({x},{y}): nao e warp, "
                "NPC nem trigger nesse mapa"
            )
    return errors


def build_all_checks(repo):
    """Pre-validacao completa. Devolve (errors, applied, graph, tables)."""
    errors = []
    applied = {"header": False, "engine": False, "routes": False, "field_tasks": False}

    # 1. Pre-condicao: modulo da fase 1 aplicado.
    for path in (OBJECTIVE_H, OBJECTIVE_C):
        if not os.path.exists(path):
            errors.append(
                f"[FAIL] Pre-condicao: {path} nao existe — aplicar antes "
                "apply_tutorial_objetivo_mapa_18.py (fase 1)"
            )
        elif PHASE1_MARKER not in read_text(path):
            errors.append(
                f"[FAIL] Pre-condicao: {path} existe sem o marcador "
                f"{PHASE1_MARKER} (fase 1 incompleta?)"
            )
    if os.path.exists(OBJECTIVE_H):
        header = read_text(OBJECTIVE_H)
        for needle in ("GetCurrentObjectiveId(void)", "TutorialHintsEnabled(void)",
                       "TUTORIAL_OBJECTIVE_NONE 0xFF"):
            if needle not in header:
                errors.append(f"[FAIL] Contrato da fase 1 quebrado em {OBJECTIVE_H}: falta {needle!r}")

    # 2. Simbolos usados pelo motor existem nos headers do pin.
    helpers_h = read_text("include/field_effect_helpers.h")
    for needle in ("u8 CreateWarpArrowSprite(void);",
                   "void ShowWarpArrowSprite(u8 spriteId, u8 direction, s16 x, s16 y);"):
        if needle not in helpers_h:
            errors.append(f"[FAIL] Falta em include/field_effect_helpers.h: {needle!r}")
    overworld_h = read_text("include/overworld.h")
    if "void CB2_Overworld(void);" not in overworld_h:
        errors.append("[FAIL] Falta em include/overworld.h: CB2_Overworld")
    flags_h = read_text("include/constants/flags.h")
    for flag in ("FLAG_RECEIVED_HM_SURF", "FLAG_RECEIVED_HM_DIVE",
                 "FLAG_RECOVERED_DEVON_GOODS"):
        if f"#define {flag}" not in flags_h:
            errors.append(f"[FAIL] Flag inexistente em include/constants/flags.h: {flag}")
    vars_h = read_text("include/constants/vars.h")
    for var in ("VAR_SOOTOPOLIS_CITY_STATE", "VAR_SKY_PILLAR_STATE"):
        if f"#define {var}" not in vars_h:
            errors.append(f"[FAIL] Var inexistente em include/constants/vars.h: {var}")

    # 3. Arquivos novos: nao podem existir com conteudo estranho.
    for path, key in ((HEADER_PATH, "header"), (ENGINE_PATH, "engine"),
                      (ROUTES_PATH, "routes")):
        if os.path.exists(path):
            if MARKER in read_text(path):
                applied[key] = True
            else:
                errors.append(
                    f"[FAIL] {path} ja existe sem o marcador {MARKER} "
                    "(conteudo estranho — nao vou sobrescrever)"
                )

    # 4. Nao pode haver outro sistema de seta anterior.
    for top in ("src", "include"):
        for root, _dirs, files in os.walk(top):
            for name in files:
                if not name.endswith((".c", ".h", ".inc")):
                    continue
                path = os.path.join(root, name)
                if path in (HEADER_PATH, ENGINE_PATH, ROUTES_PATH):
                    continue
                if os.path.getsize(path) >= 2_000_000:
                    continue
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read()
                if MARKER in text:
                    continue
                if "TutorialArrow" in text or "Task_TutorialArrow" in text:
                    errors.append(
                        f"[FAIL] Sistema de seta ja mencionado em {path} "
                        "(outro agente? estado parcial?)"
                    )

    # 5. field_tasks.c: ancoras + idempotencia.
    field_tasks = read_text(FIELD_TASKS_C)
    if MARKER in field_tasks:
        applied["field_tasks"] = True
    else:
        for needle, name in ((FIELD_TASKS_INCLUDE_OLD, "include"),
                             (FIELD_TASKS_HOOK_OLD, "gancho SetUpFieldTasks")):
            if field_tasks.count(needle) != 1:
                errors.append(
                    f"[FAIL] Ancora '{name}' em {FIELD_TASKS_C}: esperava 1 "
                    f"ocorrencia, achou {field_tasks.count(needle)}"
                )
        if "TutorialArrow" in field_tasks:
            errors.append(
                f"[FAIL] {FIELD_TASKS_C} ja menciona TutorialArrow sem o "
                f"marcador {MARKER} (estado parcial?)"
            )

    # 6. Grafo + tabelas (fail-high em spot checks e monotonicidade).
    graph = load_graph(repo)
    tables, _targets = build_tables(graph)

    # 7. Alvos da forma F conferem com os mapas reais.
    errors.extend(check_same_map_targets(graph))

    return errors, applied, graph, tables


def write_new_file(path, content, key, applied, dry_run=False):
    if applied[key]:
        print(f"[SKIP] {path} (ja existe com o marcador)")
        return False
    if dry_run:
        print(f"[DRY-RUN] {path}: criaria ({len(content)} bytes)")
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"[OK] {path}: criado ({len(content)} bytes)")
    return True


def patch_field_tasks(dry_run=False):
    src = read_text(FIELD_TASKS_C)
    if MARKER in src:
        print(f"[SKIP] {FIELD_TASKS_C} (marcador ja aplicado)")
        return False
    require_count(src, FIELD_TASKS_INCLUDE_OLD, 1, FIELD_TASKS_C)
    src = src.replace(FIELD_TASKS_INCLUDE_OLD, FIELD_TASKS_INCLUDE_NEW, 1)
    require_count(src, FIELD_TASKS_HOOK_OLD, 1, FIELD_TASKS_C)
    src = src.replace(FIELD_TASKS_HOOK_OLD, FIELD_TASKS_HOOK_NEW, 1)
    # Marca o arquivo com o marcador (comentario no gancho).
    src = src.replace(
        "    if (!FuncIsActiveTask(Task_TutorialArrow))\n",
        f"    // {MARKER}: seta flutuante do tutorial (fase 2, formas A + F).\n"
        "    if (!FuncIsActiveTask(Task_TutorialArrow))\n",
        1,
    )
    if dry_run:
        print(f"[DRY-RUN] {FIELD_TASKS_C}: aplicaria 2 edicoes (marcador)")
    else:
        with open(FIELD_TASKS_C, "w", encoding="utf-8") as f:
            f.write(src)
        print(f"[OK] {FIELD_TASKS_C}: 2 edicoes aplicadas (marcador)")
    return True


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(
        description="Seta flutuante do tutorial (1.8, fase 2, formas A + F)."
    )
    parser.add_argument("--repo", default=".", help="Raiz da arvore do jogo.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Simula alteracoes sem gravar arquivos.")
    parser.add_argument("--check", action="store_true",
                        help="So roda a pre-validacao, sem gravar nada.")
    args = parser.parse_args()

    os.chdir(args.repo)

    errors, applied, graph, tables = build_all_checks(".")
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        print("[ABORT] Falha na pre-validacao: nenhum arquivo foi gravado.",
              file=sys.stderr)
        sys.exit(1)

    routes_content, n_divewarps = build_routes_content(graph, tables)
    header_content = HEADER_CONTENT.replace("{NUM_MAPS}", str(len(graph["map_by_index"])))

    n_maps = len(graph["map_by_index"])
    print(f"[INFO] Grafo: {n_maps} mapas, "
          f"{sum(len(v) for v in graph['fwd'].values())} arestas, "
          f"{n_divewarps} divewarps; tabelas {n_maps}x{NUM_ROUTES} (x3).")

    if args.check:
        print("[CHECK-OK] Todas as ancoras e o grafo conferem (ou ja aplicados).")
        print(f"  ja aplicados: {[k for k, v in applied.items() if v] or 'nenhum'}")
        sys.exit(0)

    write_new_file(HEADER_PATH, header_content, "header", applied,
                   dry_run=args.dry_run)
    write_new_file(ENGINE_PATH, ENGINE_CONTENT, "engine", applied,
                   dry_run=args.dry_run)
    write_new_file(ROUTES_PATH, routes_content, "routes", applied,
                   dry_run=args.dry_run)
    patch_field_tasks(dry_run=args.dry_run)

    if not args.dry_run:
        print("[OK] Aplicacao concluida. SHAs:")
        for path in (HEADER_PATH, ENGINE_PATH, ROUTES_PATH, FIELD_TASKS_C):
            print(f"  {sha256_file(path)[:12]}  {path}")


if __name__ == "__main__":
    main()
