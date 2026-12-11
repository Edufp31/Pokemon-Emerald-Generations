# Caça a bugs da 1.7.3 — Relatório consolidado

**Projeto:** Pokemon-Emerald-Generations (repo público `Edufp31/Pokemon-Emerald-Generations`, branch `main`).
**Base auditada:** 10 scripts da 1.7.3, commit `795ff46` ("1.7.3: intro, Bag, PC, Mega question, shiny star, Adm money fixes", 3.834 linhas) + workflow `.github/workflows/build-reference.yml`, commit `7e8392e` ("1.7.3: workflow fixed (all steps have run commands, 137 steps)", 725 linhas).
**Método:** auditoria estática, só leitura. Não foi rodada a cadeia local, não foi compilado nada, nada foi aplicado no repo. A prova de aplicação é a CI.
**Data:** 2026-12-10/11.

## Resumo executivo

- **24 dossiês: CRÍTICO 2 · ALTO 3 · MÉDIO 6 · BAIXO 13.**
- **1 achado crítico já corrigido na ponta:** o passo da pergunta Mega fora de ordem (D-173-002) derrubou a CI #111 no passo 94; o workflow v3 (`bbe0223`) moveu o passo para a janela certa e a **CI #112 está verde**.
- **1 achado crítico vivo:** a arte corrigida do menu assume os tops v1.2, mas o fix do Bug 3 reverte os tops para vanilla depois da arte instalada — as faixas achatadas voltam a aparecer no menu (D-173-001). Decisão do Edu/Muzi.
- **2 achados altos vivos na pergunta Mega** (D-173-004, D-173-005): teste por battler aposentado pelo A-01 v2 e "Sim" num golpe rejeitado que deixa a Mega armada.
- **Nenhum falso positivo fechado nesta caça** — todos os 27 achados brutos das frentes se confirmaram (2 fusões por duplicata, ver Reconciliação).
- **17 scripts de conserto preparados** em `correcoes/` (ver seção "Correções preparadas"), sem aplicar. 7 achados são de decisão e ficam só em dossiê.

## Contagem

| Severidade | Dossiês |
|---|---|
| CRÍTICO | 2 (D-173-001, D-173-002 — este já corrigido na v3) |
| ALTO | 3 (D-173-003, D-173-004, D-173-005) |
| MÉDIO | 6 (D-173-006 a D-173-011) |
| BAIXO | 13 (D-173-012 a D-173-024) |
| **Total** | **24** |

## Tabela dos dossiês

| Dossiê | Sev. | Achado (uma linha) | Script |
|---|---|---|---|
| D-173-001 | CRÍTICO | Arte corrigida achata linhas 4/5/8/9, mas o fix do Bug 3 reverte os tops para vanilla depois — faixas expostas no menu | — (decisão) |
| D-173-002 | CRÍTICO | Passo da pergunta Mega antes do Rayquaza e do fix `[MEGA]`→`(MEGA)`; CI #111 falhou no passo 94 — **já corrigido em `bbe0223`, #112 verde** | — (já corrigido) |
| D-173-003 | ALTO | `apply_fix_menu_bg_faixa_173.py` não roda do layout commitado (`PROJECT_ROOT` um nível acima, `title-v06/` inexistente, PNG-fonte ausente) | `apply_fix_menu_faixa_caminhos_173.py` |
| D-173-004 | ALTO | Pergunta usa teste por battler aposentado pelo A-01 v2; em duplas pergunta pelo 2º mon e o Sim é descartado em silêncio | `apply_fix_mega_pergunta_lado_173.py` |
| D-173-005 | ALTO | Sim num golpe rejeitado (PP 0, Torment, Imprison, Choice, Heal Block) deixa `megaRequested` armado; o próximo golpe mega-evolui sem nova pergunta | `apply_fix_mega_pergunta_pp_173.py` |
| D-173-006 | MÉDIO | Rosa/magenta não explicado pelas cores achatadas (bege/sálvia/oliva) — causa deve ser de paleta em runtime | — (pergunta ao Muzi) |
| D-173-007 | MÉDIO | Main em "partial state": apply novo, conversor ainda antigo; re-rodar o conversor regenera a arte antiga e quebra a cadeia | `apply_fix_menu_faixa_conversor_173.py` |
| D-173-008 | MÉDIO | `assets/title-v06/` inconsistente: arte antiga de 431 tiles + report novo de 482 tiles | — (decisão) |
| D-173-009 | MÉDIO | Charmander continua parado na 2ª janela da intro (tela do LittleRoot) — helper só cobre MainSpeech/AndYouAre | — (decisão) |
| D-173-010 | MÉDIO | Pós-condição 3+3 fades do Bug05 depende do fade da cadeia Nuzlocke, que o Generations diz ter removido | `apply_fix_bug5_contagem_relativa_173.py` |
| D-173-011 | MÉDIO | Troca de aba apaga o marcador da aba Berries no tile (10,2); nada redesenha depois | `apply_fix_bag_indicadores_173.py` |
| D-173-012 | BAIXO | Rollback do script da faixa só cobre `SystemExit` | `apply_fix_menu_faixa_rollback_173.py` |
| D-173-013 | BAIXO | `check_state()` sem tratar report ausente; `--dry-run` compila/instala gbagfx e cria temp dir | `apply_fix_menu_faixa_dryrun_173.py` |
| D-173-014 | BAIXO | Docstring do Bug2: números de linha errados e "espelha o caminho de volta" impreciso | `apply_fix_docstring_barras_birch_173.py` |
| D-173-015 | BAIXO | `check_cause` do Bug03 aceita `StartSpriteAnim(sprite, 1);` em qualquer lugar de `pokemon.c` (ocorre 2x) | `apply_fix_bug03_check_cause_173.py` |
| D-173-016 | BAIXO | Seta do cursor / ícone HM da fileira 0 cobre o marcador Berries na abertura | — (decisão de layout) |
| D-173-017 | BAIXO | Docstring do PC cita `GetCursorPosition`; a função é `GetCursorCoordsByPos` | `apply_fix_docstring_pc_grid_173.py` |
| D-173-018 | BAIXO | Estrela shiny cobre só Party e Box; não cobre Summary nem Dex | — (decisão) |
| D-173-019 | BAIXO | SKIP da estrela só verifica o marcador, não o ramo novo | `apply_fix_estrela_skip_173.py` |
| D-173-020 | BAIXO | Compra única acima de P999999 zera o saldo (teórico, inalcançável hoje) | `apply_fix_adm_teto_173.py` |
| D-173-021 | BAIXO | Pergunta Mega desenha sem limpar o buffer da janela | `apply_fix_mega_pergunta_limpar_173.py` |
| D-173-022 | BAIXO | Relatório de build afirma sizeof(SaveBlock2) 0xF2C; o real é 0xF54 | `apply_fix_relatorio_sizeof_173.py` |
| D-173-023 | BAIXO | Docstring do gate Frontier defasada: diz 1926 SKIP / 111 reflow; medido 2122 / 107 | `apply_fix_docstring_gate_frontier_173.py` |
| D-173-024 | BAIXO | Cabeçalho do workflow cita "passo 59" para o título v0.6; o passo é o 61 | `apply_fix_workflow_passo59_173.py` |

## Reconciliação entre frentes

27 achados brutos viraram 24 dossiês — 2 fusões, ambas confirmadas pelo coordenador com verificação independente:

1. **F4-01 + F4-02 + F5-01 = D-173-002.** O passo da pergunta Mega fora de ordem (duas formas de falha independentes: check do Rayquaza e âncora do patch 5) e o mesmo achado visto pela frente 5 no workflow. Um só dossiê. **Já corrigido** no workflow v3 (`bbe0223`): o passo está depois do Rayquaza e antes do A-01 v2 — exatamente a janela válida. CI #111 falhou no passo 94; #112 verde.
2. **F4-03 + F5-02 = D-173-004.** A pergunta usa o teste por battler aposentado pelo A-01. A frente 4 leu a v1 do A-01 e ressalvou que o workflow roda a v2; o coordenador conferiu a v2 no repo (`bbe0223`): ela **não menciona `EduMegaEvolutionAvailable`** — o achado continua vivo na v3. Um só dossiê, severidade ALTO.

## Verificado e OK

- Âncoras dos 10 scripts 1x no pin (com as exceções anotadas nos achados: D-173-015).
- Workflow com 137 passos por parse YAML, todos com `run`/`uses` (134 run + 3 uses); 9/10 scripts 1.7.3 presentes no workflow nas posições certas (`apply_fix_menu_bg_faixa_173.py` sem passo por desenho — arte já no repo).
- Todos os 120 arquivos referenciados existem no commit `795ff46`.
- Diff `667ea16`→`7e8392e` só corrige 6 `run` deslocados (o `667ea16` era inválido — consistente com a #110 `startup_failure`).
- Guardas de texto simuladas limpas (passo 41: 119 SKIP; passo 58: 92 SKIP; gate 60: 0 erros / 2122 SKIP; item 10: 228/228 SKIP — o padrão de falha da 1.6.5 não se repete).
- Nenhum dos 10 scripts toca SaveBlock2/checksum (só o Adm money toca SaveBlock1).
- Texto novo só na pergunta Mega (cabe na janela 18×6).
- Memória: +2 B EWRAM e ~124 B `.rodata`, nada em IWRAM.
- CI verificada na API do GitHub (leitura direta, 2026-12-11 ~00:30 UTC): run **#112** (commit `bbe0223`, workflow v3) = `completed / success`; run **#111** (commit `7e8392e`) = `completed / failure` (falha no passo 94, a pergunta Mega); run **#110** (commit `667ea16`) = `startup_failure`.

## Falsos positivos fechados

Nenhum nesta caça. Todos os 27 achados brutos se confirmaram (com as 2 fusões acima). Registrar: não houve F-01/F-02/F-03 desta vez — a medição de texto foi feita nas linhas `.string` finais, como manda a regra.

## Perguntas pendentes (Edu decide; Muzi confirma)

1. **D-173-001:** recalcular o conjunto achatado para os tops vanilla ({1,2,5,6}) ou rever a decisão dos tops? (Edu/Muzi.)
2. **D-173-006:** qual é o mecanismo da cor rosa/magenta? Se for paleta em runtime, o Bug 1 precisa de um segundo fix. (Muzi, autor do diagnóstico.)
3. **D-173-008:** sincronizar `assets/title-v06/` com os arquivos corrigidos ou remover a cópia duplicada? (Muzi.)
4. **D-173-009:** animar o Charmander também na tela do LittleRoot ou aceitar o estático do vanilla? (Edu.)
5. **D-173-010:** a cadeia do Nuzlocke (`AreYouSureSelection`) existe na árvore 1.7.2? (Muzi — decide se a pós-condição do Bug05 é válida.)
6. **D-173-016:** aceitar o encobrimento do marcador Berries na abertura ou deslocar os indicadores 1 tile à esquerda? (Edu/Muzi — a opção (b) tornaria desnecessário o conserto do D-173-011.)
7. **D-173-018:** estender a estrela shiny ao Sumário e à Dex ou aceitar Party + Box? (Edu.)
8. **D-19-023 (gBattlerTarget):** continua com o Muzi — fora desta caça, por definição da tarefa.

## Correções preparadas (em `correcoes/`, sem aplicar)

17 scripts `apply_fix_*_173.py` + bateria `test_correcoes_173.py` + `RELATORIO-CORRECOES.md`, seguindo o padrão da caça 1.9: `--check`/`--dry-run` de verdade, fail-high em âncora 1x verificada contra os arquivos base reais, idempotência, fixtures a partir de textos-âncora verbatim, bateria com check → dry-run → apply → check → 2ª apply no-op + fail-high, e teste de composição dos scripts que remendam o mesmo arquivo base.

Mapeamento script ↔ dossiê: D-173-003 `apply_fix_menu_faixa_caminhos_173.py`; D-173-007 `apply_fix_menu_faixa_conversor_173.py`; D-173-004 `apply_fix_mega_pergunta_lado_173.py`; D-173-005 `apply_fix_mega_pergunta_pp_173.py`; D-173-010 `apply_fix_bug5_contagem_relativa_173.py`; D-173-011 `apply_fix_bag_indicadores_173.py`; D-173-012 `apply_fix_menu_faixa_rollback_173.py`; D-173-013 `apply_fix_menu_faixa_dryrun_173.py`; D-173-014 `apply_fix_docstring_barras_birch_173.py`; D-173-015 `apply_fix_bug03_check_cause_173.py`; D-173-017 `apply_fix_docstring_pc_grid_173.py`; D-173-019 `apply_fix_estrela_skip_173.py`; D-173-020 `apply_fix_adm_teto_173.py`; D-173-021 `apply_fix_mega_pergunta_limpar_173.py`; D-173-022 `apply_fix_relatorio_sizeof_173.py`; D-173-023 `apply_fix_docstring_gate_frontier_173.py`; D-173-024 `apply_fix_workflow_passo59_173.py`.

Sem script (só dossiê, decisão): D-173-001, D-173-002 (já corrigido em `bbe0223`), D-173-006, D-173-008, D-173-009, D-173-016, D-173-018.

**Estado da bateria (verificado pelo coordenador, 2026-12-11 ~01:30 UTC):** `python3 test_correcoes_173.py` → **129 casos, 129 PASS, 0 FAIL**; `python3 -m py_compile` OK nos 18 `.py` (17 scripts + bateria). Por script: check → dry-run (árvore intacta) → apply → check → 2ª apply no-op → fail-high âncora ausente → fail-high parcial; mais 5 composições, 4 casos end-to-end do D-173-010 e 1 sanidade de base real. A base foi vendorizada em `base/` (12 scripts do commit 795ff46 + `base/pin-src/item_menu.c` + README) após o serviço reiniciar e apagar `/tmp` — a bateria já não depende de `/tmp`. Ressalvas no `RELATORIO-CORRECOES.md`: D-173-003 (PNG-fonte ausente — fail-high mantido; ordem D-173-003 antes do D-173-007); D-173-004 (se a v2 do A-01 já fizer a troca, o dossiê cai em fail-high); D-173-005 (só PP 0 espelhado — residual honesto com Torment/Imprison/Choice/Taunt/Disable); D-173-010 (confirmação da cadeia Nuzlocke pendente na cadeia real); D-173-011 (exige o marcador `EDU_BAG_LAYOUT_173`); D-173-020 (compra "grátis" no teto).

## Não verificado

- Execução da cadeia, compilação e testes no mGBA; comportamento visual final dos fixes.
- Valores Generations-específicos (rampa azul do `bg2.pal`, `SPECIES_CHARMANDER`, remoção da cadeia Nuzlocke — ver pergunta 5).
- Conteúdo de `apply_fix_mega_used_per_side_17_v2.py` além do grep (não cobre `EduMegaEvolutionAvailable` — verificado); `apply_perfil_adm_17_v2.py` (só a v1 foi lida).
- `DIAGNOSTICO-173.md` e `DIAGNOSTICO-MOCHILA-173.md` não encontrados no repo nem no workspace.
- Cobertura exata da estrela shiny fora da Party e da Box (leitura de `pokemon_summary_screen.c`/`pokedex.c` foi superficial — ver D-173-018).
- D-19-023 (com o Muzi).

## Entrega

Pacote entregue nesta pasta `comunicacao/`: este relatório, `D-173-001.md` a `D-173-024.md` (24 dossiês), 17 scripts `apply_fix_*_173.py` + `test_correcoes_173.py` + `RELATORIO-CORRECOES.md` (consertos preparados, sem aplicar). Nada foi aplicado no repo — só o Muzi sobe, com aprovação do Eduardo.
