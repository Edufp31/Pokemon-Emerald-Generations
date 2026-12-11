# Relatório — Consertos verificados da caça a bugs 1.7.3

**Data:** 2026-12-11. **Âmbito:** dossiês D-173-001 … D-173-024 (ACHADOS.md
das 5 frentes).
**Estado:** tudo preparado localmente em `correcoes/`; **nada foi aplicado no
repo nem subido para o GitHub**. O Muzi verifica e aplica no lote dele, com
aprovação do Edu. Exceção autorizada pelo Edu no recado da caça 1.9 (divisão
1.7.3/1.9): preparar consertos verificados, sem aplicar.

## O que foi preparado (17 scripts + harness)

| Dossiê | Sev. | Script | Modelo | Posição na cadeia |
|---|---|---|---|---|
| D-173-003 | ALTO | `apply_fix_menu_faixa_caminhos_173.py` | patch ao script da faixa + conversor | próxima cadeia completa, antes do passo da faixa |
| D-173-007 | MÉDIO | `apply_fix_menu_faixa_conversor_173.py` | patch ao conversor | próxima cadeia completa, **depois** do D-173-003 |
| D-173-004 | ALTO | `apply_fix_mega_pergunta_lado_173.py` | patch ao script da Mega | próxima cadeia completa |
| D-173-005 | ALTO | `apply_fix_mega_pergunta_pp_173.py` | patch ao script da Mega | próxima cadeia completa |
| D-173-010 | MÉDIO | `apply_fix_bug5_contagem_relativa_173.py` | patch ao script do Bug 5 | próxima cadeia completa |
| D-173-011 | MÉDIO | `apply_fix_bag_indicadores_173.py` | cadeia novo | depois do `apply_fix_bag_173.py` |
| D-173-012 | BAIXO | `apply_fix_menu_faixa_rollback_173.py` | patch ao script da faixa | próxima cadeia completa |
| D-173-013 | BAIXO | `apply_fix_menu_faixa_dryrun_173.py` | patch ao script da faixa | próxima cadeia completa |
| D-173-014 | BAIXO | `apply_fix_docstring_barras_birch_173.py` | patch ao script do Bug 2 | próxima cadeia completa |
| D-173-015 | BAIXO | `apply_fix_bug03_check_cause_173.py` | patch ao script do Bug 03 | próxima cadeia completa |
| D-173-017 | BAIXO | `apply_fix_docstring_pc_grid_173.py` | patch ao script do PC | próxima cadeia completa |
| D-173-019 | BAIXO | `apply_fix_estrela_skip_173.py` | patch ao script da estrela | próxima cadeia completa |
| D-173-020 | BAIXO | `apply_fix_adm_teto_173.py` | patch ao script do Adm | próxima cadeia completa |
| D-173-021 | BAIXO | `apply_fix_mega_pergunta_limpar_173.py` | patch ao script da Mega | próxima cadeia completa |
| D-173-022 | BAIXO | `apply_fix_relatorio_sizeof_173.py` | patch ao workflow | próxima cadeia completa |
| D-173-023 | BAIXO | `apply_fix_docstring_gate_frontier_173.py` | patch ao script do Frontier | próxima cadeia completa |
| D-173-024 | BAIXO | `apply_fix_workflow_passo59_173.py` | patch ao workflow | próxima cadeia completa |

**Não preparados (só dossiê, decisão/pergunta ou já corrigido — sem script):**
D-173-001 (decisão a/b do Edu/Muzi), D-173-002 (já corrigido no main tip
`bbe0223`, workflow v3), D-173-006 (pergunta ao Muzi), D-173-008
(sincronizar-ou-remover), D-173-009 (decisão: animar 2ª janela ou aceitar
estático vanilla), D-173-016 (decisão de layout a/b), D-173-018 (decisão:
estrela no Summary/Dex?).

**Regras cumpridas em todos os scripts:** Python com `--check` e
`--dry-run` de verdade; fail-high em âncora (aborta sem escrever se a
âncora não casar exatamente 1x); idempotência (2ª aplicação é no-op);
pré-validação de âncoras e round-trip antes de escrever; todas as
âncoras verificadas 1x contra os arquivos base reais; nenhum nome de
função/arquivo/campo/texto inventado; sem `TEXT_COLOR_BLACK` nem
`COMPOUND_STRING`; texto pt-BR sem acento nos scripts; nomes de Pokémon e
golpes em inglês. Nenhum script gera BPS nem sobe nada. Scripts que
remendam o mesmo arquivo base compõem (âncoras disjuntas — verificado na
bateria).

## Verificação feita (por script, não por inspeção)

`test_correcoes_173.py` — **129 casos, 129 PASS, 0 FAIL** (correr com
`python3 test_correcoes_173.py`). Cobre, por script:
check → dry-run (árvore intacta) → apply → check → 2ª apply no-op,
mais fail-high (âncora errada/ausente → exit ≠ 0, árvore intacta) e
fail-high de estado parcial (marcador sem o resto → exit ≠ 0).
Mais 5 composições (faixa 1+7+8; Mega 3+4+14; conversor 1→2 e 2→1;
workflow 15+17), 4 casos end-to-end do D-173-010 (script do Bug 5
original falha com 3+3 e passa com 4+4; remendado passa nos dois e o
apply reduz 1 de cada) e 1 sanidade de base real.
`python3 -m py_compile` em todos os 18 arquivos `.py` da pasta: OK.

Fixtures = cópias byte-idênticas dos arquivos base reais. A base foi
completada durante o trabalho: os 2 scripts que faltavam em
`base/scripts/` (`convert_title_v06_assets.py` e
`apply_frontier_matchcall_translation.py`, commit 795ff46) foram
vendorizados lá a partir do checkout da caça 1.7.3 (md5 conferidos:
`f5290852…` e `23f31839…`; as 3 cópias do conversor batem; o Frontier
bate nas 2 cópias da 1.7.3 e difere da cópia do v16-mega em 3 linhas de
tradução, como esperado). O `src/item_menu.c` do pin vive em
`base/pin-src/` (ver `base/pin-src/README.md`): baixado do `main` do
Mickosis/Modern_Emerald via conector GitHub, com as âncoras do
D-173-011 byte-idênticas às do pin `ff218fc` nas mesmas linhas
(1402–1404 e 1436–1437). A bateria já não depende de `/tmp` — o
reinício do serviço apagou os checkouts e a bateria foi re-apontada
para a base vendorizada.

**Três bugs reais nos scripts de conserto, apanhados pelo harness e
corrigidos:**
- D-173-003: o marcador aparece 2x na faixa (constantes + nota) e 2x no
  conversor (TITLE_V06 + OUT) — a auto-verificação e a detecção de
  aplicado exigiam 1x e falhavam sempre. Corrigido para 2/2.
- D-173-010: `OLD_APPLY_HEAD` e `OLD_PRECOND_TAIL` estão contidos nos
  textos novos — a verificação "texto antigo restou" e a detecção de
  aplicado falhavam sempre. Corrigido com a regra "antigo esperado = 1
  se contido no novo, 0 caso contrário".
- D-173-015: o texto novo contém `"%s" % POKEMON_REL` — o operador `%`
  do Python interpretava esse `%s` como segundo formato e rebentava em
  `TypeError` na importação. Corrigido com marcador-placeholder +
  `.replace()` em vez de formatação `%`.

## Ressalvas e condicionais (ler antes de aplicar)

- **D-173-003 (PNG-fonte ausente).** O PNG-fonte
  (`menu_principal_fundo_gba_240x160.png`) **não existe no repo** — o
  script da faixa continua fail-high se ele faltar, como desenhado; o
  conserto só alinha os caminhos e documenta isso na docstring. Sem o
  PNG em `assets/title-v06/menu/`, a faixa não aplica.
- **D-173-003 vs D-173-007 (ordem).** Os dois compartilham o
  `convert_title_v06_assets.py`, em âncoras disjuntas — mas a ordem
  importa: aplicar o D-173-003 **antes** do D-173-007. Depois do
  D-173-007, a chamada antiga do conversor já não existe e o script da
  faixa falha alto como desenhado (é a metade do conversor aplicada
  direto). A bateria testa as duas ordens; a ordem inversa falha no
  D-173-003, por desenho.
- **D-173-004 (v2 do A-01 não verificada).** A v2 do fix A-01 não estava
  na base 795ff46. Se ela já fizer a troca do teste por lado, a âncora
  não casa (fail-high) e o dossiê cai — verificar antes de aplicar.
- **D-173-005 (só PP 0 — residual honesto).** Só o caso PP 0 foi
  espelhado. Os demais `gSelectionBattleScripts` (Torment, Imprison,
  Choice, Taunt, Disable) **não** foram espelhados, com justificativa no
  docstring: `TrySetCantSelectMoveBattleScript` (pin `battle_util.c`)
  roda no lado do battle script DEPOIS do confirm, lendo o golpe de
  `gBattleBufferB` (não do cursor); `CheckMoveLimitations` vive em
  `battle_util.h`, que `battle_controller_player.c` não inclui; e Heal
  Block não tem selection script nenhum naquela função. Residual: com
  Torment/Imprison/Choice/Taunt/Disable, a pergunta ainda pode abrir e
  o Sim ser armado antes da rejeição.
- **D-173-010 (cadeia Nuzlocke).** A pós-condição relativa depende do
  fade de `AreYouSureSelection` (cadeia Nuzlocke): 4+4 com Nuzlocke,
  3+3 sem. A confirmação na cadeia real 01–108 está pendente.
- **D-173-011 (ordem na cadeia).** Exige o marcador
  `EDU_BAG_LAYOUT_173` — o fix da Mochila (`apply_fix_bag_173.py`)
  corre antes; sem ele, fail-high. Declara `u8 i;` no topo de
  `Task_SwitchBagPocket` e redesenha os indicadores no `case 1`.
- **D-173-019 (estrela).** O SKIP agora verifica o ramo novo antes de
  retornar 0; marcador presente sem o ramo aborta como estado parcial
  em vez de pular.
- **D-173-020 (Adm).** Compra "grátis" no teto: se `toSub > MAX_MONEY`,
  `toSub = MAX_MONEY` — o dinheiro nunca zera, mas o jogador pode
  comprar de graça quando o preço passa do teto.
- **D-173-022 / D-173-024 (workflow).** Só texto do relatório (sizeof
  0xF2C → 0xF54, 2 ocorrências) e do cabeçalho (passo 59 → 61). Não
  mudam nenhum passo da cadeia.

## Como aplicar (ordem)

1. Patches primeiro (entram em vigor na próxima cadeia completa; têm de
   estar no repo antes do passo que patcham): D-173-003, D-173-007
   (nesta ordem), D-173-004, D-173-005, D-173-010, D-173-012, D-173-013,
   D-173-014, D-173-015, D-173-017, D-173-019, D-173-020, D-173-021,
   D-173-023, D-173-022, D-173-024.
2. Na cadeia 1.7.3: depois do `apply_fix_bag_173.py` → D-173-011.
3. CI e teste no mGBA pelo Edu (ordem sugerida): título (faixa/menu),
   Mega (pergunta por lado + PP 0 + limpeza), Mochila (indicadores),
   Bug 5 (plataforma), estrela shiny, Adm.

## Arquivos em `correcoes/`

- 17 scripts (`apply_fix_*_173.py`)
- `test_correcoes_173.py` — bateria de testes (129 casos, 129 PASS)
- `RELATORIO-CORRECOES.md` — este relatório
- `__pycache__/` — cache gerado pelos testes; pode apagar-se.

Base completada em `../base/`: `scripts/` agora tem os 12 scripts do
commit 795ff46; `pin-src/item_menu.c` + `README.md` (referência do pin).
