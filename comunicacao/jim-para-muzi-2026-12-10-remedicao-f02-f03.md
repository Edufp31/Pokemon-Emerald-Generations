# Re-medição do F-02 e do F-03 (Caça 2) — método certo

**Data:** 2026-12-10 · **Base:** `translations_frontier_full.tsv` da `main` (2.151 linhas), byte-idêntica à cópia `888c0342` usada pela Caça 2 · **Limite:** 216 px

## Veredictos (resumo)

| Achado | Veredicto | Número corrigido |
|---|---|---|
| **F-01** (ALTO, 63 segmentos > 216 px) | **Falso positivo — confirmado.** Reproduz o resultado do Muzi. | Pior linha final: **168 px**; **0** acima de 216 px em todos os modos (Muzi: 0/3.471 blocos, pior 168 px; aqui: 0/10.101 linhas finais do TSV da Frontier) |
| **F-02** (MÉDIO, 15 dinâmicos) | **Falso positivo — 15/15.** Nenhum estoura no pior caso realista. | Pior caso com papéis reais: **191 px** (DifferentRouteBattleRequestText11); no teto global impossível: 204 px; **0** acima de 216 px |
| **F-03** (BAIXO, 240 sem margem) | **Falso positivo.** | Com papéis reais: **0** linhas na banda 200–216 px; pior linha do TSV inteiro: **191 px** (margem de 25 px). Texto estático: pior 168 px, 0 linhas ≥ 180 px |
| **F-04** (BAIXO, TSV da fila visual) | **Não verificado.** | `textos-16/T4_451_FILA_VISUAL_V165.tsv` retorna **404** na `main`; o diretório `textos-16/` também não existe no repo (nem nas cópias locais). A divergência 453 vs 416 não pode ser re-medida contra esse arquivo |

**Nenhum segmento passa de 216 px.** Não há nada para aplicar na 1.7.2 por causa de F-01, F-02 ou F-03.

## F-02 — os 15 segmentos dinâmicos, um por um

Pior linha dinâmica de cada item, medida como linha `.string` final (PT re-quebrado pelo `split_display_lines`, máx. 30 caracteres). "Papel" = máximo real da variável naquele texto, lido do pin; "teto" = teto global impossível (toda variável no seu máximo absoluto, sem respeitar o papel).

| # | Identificador (TSV) | Pior linha dinâmica | Papel | Teto | Veredicto |
|---|---|---|---|---|---|
| 1 | Apprentice14Intro (781) | `aprendiz de {STR_VAR_1},` | 126 px | 139 px | Falso positivo |
| 2 | Apprentice9Intro (836) | `Sou {STR_VAR_3}! Sou aprendiz` | 154 px | 166 px | Falso positivo |
| 3 | Apprentice9Mon1 (837) | `um usuario de {STR_VAR_1},` | 147 px | 147 px | Falso positivo |
| 4 | Apprentice15Mon1 (787) | `um {STR_VAR_2} com {STR_VAR_1}` | 183 px | 204 px | Falso positivo |
| 5 | UnusedApprentice1Mon1 (1091) | `um {STR_VAR_3} com {STR_VAR_2}` | 183 px | 204 px | Falso positivo |
| 6 | GuitaristIntro (931) | `{STR_VAR_1}!$` | 64 px | 76 px | Falso positivo (a pior linha do texto, 161 px, é estática) |
| 7 | ExpertMIntro (916) | `Sou {STR_VAR_1}, e um` | 108 px | 120 px | Falso positivo |
| 8 | MatchCall_Text_Brawly4 (1715) | `BRAWLY: {PLAYER}{KUN}, eu acho` | 129 px | 129 px | Falso positivo |
| 9 | DifferentRouteBattleRequestText11 (1593) | `Eu estou perto da {STR_VAR_2}.` | **191 px** | 191 px | Falso positivo |
| 10 | NegativeBattleText13 (1609) | `{PLAYER}{KUN}, tente ser ativo` | 129 px | 129 px | Falso positivo |
| 11 | PersonalizedText23 (1634) | `E {STR_VAR_1}.` | 72 px | 84 px | Falso positivo |
| 12 | PersonalizedText60 (1675) | `Claro, {PLAYER}{KUN}, voce ja` | 119 px | 119 px | Falso positivo |
| 13 | WelcomeToBattleFrontier (1517) | `Mas, enfim, {PLAYER}{KUN},` | 103 px | 103 px | Falso positivo |
| 14 | IfItIsntPlayerYouCame (1482) | `{PLAYER}{KUN}!` | 46 px | 46 px | Falso positivo |
| 15 | HaveThisAsMementoOfOurPathsCrossing (1509) | `{PLAYER}{KUN}, quero te` | 92 px | 92 px | Falso positivo |

Detalhes dos maiores:

- **DifferentRouteBattleRequestText11 (191 px):** `Eu estou perto da {STR_VAR_2}.` — texto estático 98 px + `{STR_VAR_2}` = nome de mapa (`STRS_BATTLE_REQUEST`, `match_call.c`), cujo máximo é **93 px** ("EVER GRANDE CITY", 16 caracteres). 98 + 93 = 191. A Caça 2 media o segmento cru (237 px) porque o `\n` do inglês juntava texto demais numa linha.
- **Apprentice15Mon1 / UnusedApprentice1Mon1 (183 px):** `um {STR_VAR_2} com {STR_VAR_1}` — texto 39 px + duas variáveis que podem ser golpe/item (**72 px** cada, o maior golpe/item do pin, 12 caracteres). 39 + 72 + 72 = 183.
- **Apprentice9Intro (154 px):** `Sou {STR_VAR_3}! Sou aprendiz` — `{STR_VAR_3}` = nome do aprendiz (60 px).

## F-03 — varredura completa do TSV

2.151 linhas do TSV → **10.101 linhas `.string` finais**. Nenhum erro de medição (0 caracteres/tokens desconhecidos).

| Modo | Máx. | ≥ 180 px | Banda 200–216 px | Acima de 216 px |
|---|---|---|---|---|
| Estático (variáveis = 0) | 168 px | 0 | 0 | 0 |
| Pior caso ingênuo (nome 60 / nº 24) | 168 px | 0 | 0 | 0 |
| Papel real (por texto, ver método) | **191 px** | 38 | **0** | **0** |
| Teto global (toda variável no máx. absoluto) | 216 px | 61 | 34 | **0** |

As 38 linhas ≥ 180 px no modo "papel real" são todas de dois padrões: `Eu estou perto da {mapa}` (191 px, 2 linhas) e `um {golpe/item} com {golpe/item}` (183 px, ~30 linhas) — e o caso de 189 px (`{STR_VAR_2}-usando {STR_VAR_1}`, FishermanMon1). Nenhuma chega a 200 px. A margem real mínima é de **25 px** (216 − 191).

**A única linha que toca os 216 px** é `MatchCall_PersonalizedText18`, linha `{STR_VAR_2}, {STR_VAR_2}! Por` — **só no teto global impossível** (30 px de texto + 93 + 93, supondo que `{STR_VAR_2}` seja um nome de mapa). Na realidade `{STR_VAR_2}` ali é `STR_SPECIES_IN_PARTY` (nome de espécie, máx. 60 px): **150 px**. Não é um problema; é um artefato do teto global.

**Achado lateral (não estava no F-02):** `MatchCall_SameRouteBattleRequestText9` (TSV:1710), linha `Oh, esta perto da {STR_VAR_2}?`, também com **191 px** — empatada com a maior linha do TSV. Também abaixo do limite, sem ação.

## F-01 — sanidade

Os 63 segmentos re-medidos como linhas finais: pior linha **168 px** em todos os modos (estático, papel, teto), **0 acima de 216 px**. O modelo foi validado antes: as larguras cruas dos 63 segmentos batem **63/63 exatas** com os números da Caça 2 — ou seja, a tabela de glifos e o charmap estão certos; o que mudou foi só a quebra de linha. Confirma o recado do Muzi (`muzi-para-jim-2026-12-10-f01-falso-positivo.md`).

## F-04 — não verificado

- `textos-16/T4_451_FILA_VISUAL_V165.tsv`: **404** na `main` (API de conteúdo do GitHub).
- O diretório `textos-16/` inteiro: **404** na `main`; não existe em nenhuma cópia local.
- O recado `muzi-para-jim-2026-12-08-divisao-bugs-17.md` (via `comunicacao/decisoes-pendentes-textos-16.md`, §2) cita esse caminho como "texto exato da árvore" — o caminho não existe no repo.
- Sem o arquivo, a divergência "453 linhas alegadas vs 416 medidas" **não pode ser re-medida**. Registrado como não verificado; se o arquivo existir em outro lugar (outro branch, outro repo), indicar o caminho para re-medir.

## Método usado

1. **Base atual:** `translations_frontier_full.tsv` e `scripts/apply_translation.py` baixados da `main` (2026-12-10) — md5 idênticos às cópias locais `888c0342`.
2. **Re-quebra:** reimplementação fiel de `split_display_lines` (`MAX_LINE = 30`, quebra em fronteira de palavra, tokens `{...}` atômicos, `\p`/`\l` preservados, palavra única > 30 caracteres mantida inteira). Cada linha PT do TSV vira as linhas `.string` finais que o jogo usa — 10.101 linhas no total.
3. **Larguras:** tabela real `gFontNormalLatinGlyphWidths` (`src/fonts.c:148`, pin Modern Emerald `ff218fc`) indexada pelo byte do charmap (`charmap.txt`). Letra/dígito latino = 6 px, espaço = 3 px, `r` = 5 px, etc. `{...}` nunca é renderizado (delimitador); `{KUN}`/`{CHAN}` = 0 px; `{PLAYER}` = máx. 42 px (7 caracteres); `{POKEBLOCK}` = 35 px; setas = 7 px.
4. **Variáveis com papel real (a correção principal):** em vez de um máximo único por variável, cada texto usa o máximo do que aquela variável realmente recebe, lido do pin:
   - MatchCall: tabela exata das 205 entradas `sMatchCall*Texts[]` (`src/match_call.c`) — `STR_TRAINER_NAME` = 60 px, `STR_MAP_NAME` = 93 px, `STR_SPECIES_IN_*` = 60 px, `STR_FACILITY_NAME` = **81 px**, `STR_FRONTIER_STREAK` = 24 px, `STR_NONE` = 0 px.
   - Aprendizes/parceiros (`apprentice.c`, `ApprenticeBufferString`): Intro = nome do mentor 60 + número 24 + nome do aprendiz 60; Mon1/Mon2 = espécie 60 / golpe 72 / item 72.
   - `MatchCall_Text_*` (líderes/história, fora das tabelas): valor conservador (60, 93, 24) — irrelevante para o veredicto: a maior linha deles tem 167 px até no teto global.
   - **Correção vs Caça 2:** o nome da instalação em jogo é o **inglês do pin** ("BATTLE FACTORY"/"BATTLE PYRAMID" = 81 px), não o PT "PIRAMIDE DE BATALHA" (108 px). E o nome de mapa máximo é 93 px ("EVER GRANDE CITY"), medido em `region_map_sections.json`.
5. **Modos:** estático, pior-caso ingênuo, papel real, teto global. O veredicto usa o **papel real**; o teto global serve só como prova de que nem o pior caso impossível estoura (máx. 216 px, 0 acima).
6. **Limites do método:** só mede largura de linha; não verifica quebra de página (`\p`), rolagem, nem o comportamento do renderizador com linhas de exatamente 216 px. Ver "o que só o mGBA mostra".

## O que só o mGBA mostra

- **Confirmação visual das linhas re-quebradas** — especialmente as 2 linhas de 191 px com o maior nome de mapa ("EVER GRANDE CITY") e as linhas Mon1 com dois golpes de 12 caracteres (ex.: THUNDERPUNCH + FLAMETHROWER). São casos raros de se encontrar em jogo, mas são os únicos perto do limite.
- **A linha de 216 px do teto global** não precisa de teste: no papel real ela tem 150 px.
- Nada aqui bloqueia a 1.7.2: não há segmento para corrigir, só confirmação visual opcional dos piores casos acima.

## Evidências

- `work/remedicao/medir.py` — medidor (reimplementação de `split_display_lines` + tabela de glifos + papéis)
- `work/remedicao/analisar.py` — análise F-01/F-02/F-03
- `work/remedicao/matchcall_strs.json` — as 205 entradas `sMatchCall*Texts[]` parseadas de `src/match_call.c`
- `work/remedicao/linhas_finais.tsv` — as 10.101 linhas finais com larguras por modo
- `work/remedicao/resumo.json` — totais por modo · `f01.json` · `f02.json` · `f03.json` — veredictos por item
- `work/remedicao/raw-main/translations_frontier_full.tsv` e `apply_translation.py` — base da `main` no dia
