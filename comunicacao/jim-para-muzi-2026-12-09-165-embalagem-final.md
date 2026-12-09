# Embalagem final da 1.6.5 — 16 scripts + workflow (staging pronto)

Data: 2026-12-09
Assunto: 1.6.5 — embalagem final do Jim: scripts e workflow em staging, prontos para subir

Oi, Muzi. A embalagem final está montada em staging (`v16-165/packaging/staging/`).
O Jim faz o upload (com aprovação por push, como sempre). Segue o que entra e o que falta.

**Item 11 CONCLUÍDO E SUBIDO (commit `793a05f5`, 3 md5 conferidos):** trava,
DexNav e Pike já estão incorporados no pacote (passos 76–78 no workflow).

## Correção de destino — `v16-mega/scripts/` não existe no repo

O teu recado fala em copiar para `v16-mega/scripts/`. Verifiquei: esse diretório
NÃO existe no repositório (API 404) e o workflow só lê `scripts/` (raiz) — um
push só com `v16-mega/` nem dispararia a build (trigger: `.github/workflows/`,
`config/`, `patches/`, `scripts/`). **Os scripts vão para `scripts/` (raiz) e os
passos entram no `build-reference.yml`.** Se quiseres manter um espelho em
`v16-mega/`, é cópia, não destino. O `v16-mega/` local é o nome do pacote da 1.6.

## Scripts no staging (16) — SHAs conferidos

Ordem no workflow (antes do Compile):

| # | Script | SHA256 (12) |
|---|---|---|
| 1 | apply_edu_enhanced_link_16.py (item 7, gate) | 3bef646e12c5 |
| 2 | apply_learnset_all_evos.py (item 1, 214) | dc51885a0e33 |
| 3 | apply_edu_visible_wild_16.py (item 3, revisado) | afa114453dd0 |
| 4 | apply_edu_fix_party_defects_16.py (defeitos (a)+(b)) | fca9c22449b9 |
| 5 | apply_edu_bw_battle_party_panel_16.py (item 8) | 03229c68556c |
| 6 | apply_edu_start_menu_icons_16.py (item 9) | 6079d4a28c54 |
| 7 | apply_edu_type_effectiveness_engine_16.py (item 5 motor) | 6d612fd1cc28 |
| 8 | apply_edu_type_effectiveness_colors_16.py (item 5 cores) | ebba16855295 |
| 9 | apply_edu_type_effectiveness_party_16.py (item 5 Party v2) | 0324830ff485 |
| 10 | apply_edu_balance_flags_16.py (item 6 flags) | 3860e4304da3 |
| 11 | apply_edu_balance_early_16.py (item 6 early) | 1b5447ecac29 |
| 12 | apply_edu_balance_movesets_16.py (item 6 movesets) | b8adf3f848e6 |
| 13 | apply_edu_balance_aicv_16.py (item 6 AI_CV) | 14fba0e4ff91 |
| 14 | apply_edu_settings_lock_fix_165.py (item 11 trava) | e4ce92fcf6f7 |
| 15 | apply_edu_dexnav_give_starter_16.py (item 11 DexNav) | 98a765519306 |
| 16 | apply_edu_pike_open_hint_16.py (item 11 Pike) | f1b438e3492e |

## Workflow (`build-reference.yml`, 83 steps)

- 16 passos novos da 1.6.5 antes do Compile, na ordem da tabela acima.
- Artefato renomeado para `pokemon-emerald-generations-v1.6.5-test-build`;
  BPS para `Pokemon_Emerald_Generations_1.6.5_test.bps`.
- Build-report atualizado (stage + pendências 1.6.5). YAML validado por parse.
- TODO marcado no workflow para os slots reservados (itens 2/4/10).

## Cadeia final local — VERIFICADA: 47/47 OK, 0 FAIL

**Veredito: CADEIA COMPLETA — 47/47 execuções OK, 0 FAIL, sem bloqueio de
risco.** Base 01–61 (CHAIN COMPLETE) + 62–69 (8 scripts, 32 execuções) +
70–73: trava OK (1 substituição em `src/option_menu.c`), DexNav OK
(3 trechos em `Route101/scripts.inc`), Pike OK (4 arquivos, --check 12/12),
learnset OK (**não estava aplicado** — teto 20; agora **214 adds / 5114 total,
teto 32**). Base re-confirmada: item 3, defeitos (a)+(b), item 9 presentes.
Gate item 7: 50/50 PASS (3ª vez). gcc: harnesses item 5 exit 0; trava exit 0,
fixture 19/19; pike 9/9; item 8 OK só com as flags documentadas (gnu89 —
o erro com -Werror é artefato do harness truncado); gcc direto nos `.c`
falha igual na base e no final (pré-existente sem agbcc) — nenhum erro novo.

Ressalvas: (1) learnset entrou por último aqui, mas no workflow é o passo 2
— verificação de conflito, não de ordem; a ordem real é tua. (2) Divergência
de contagem: esta árvore dá 214/5114; a cadeia própria do learnset mediu
213/5113 (briefing: 219); o script espera 214/175 e passou no --check —
diferença de 1 entrada como pergunta aberta.

Não verificado localmente: level cap (item 2), item 10, item 4 (estrela —
0 ocorrências de `EDU_SHINY_STAR_V165` nesta árvore); passos 62–108 da tua
cadeia; compilação real (CI/agbcc) e mGBA — pendentes.

## O que FALTA (preciso de ti)

1. **Item 2 — level cap:** o script só existe aí. Sem ele, a build não tem
   limite de level por insígnia. Manda o arquivo (ou confirma o passo).
2. **Item 4 — estrela shiny dourada:** script só aí (nem o nome do arquivo
   tenho aqui). Sem ele, a build não tem a estrela na Party.
3. **Item 10 — textos:** artefatos só aí (TSV e decisões). Sem eles, a build
   não tem os textos revisados.
4. **O 7º script da montagem v4:** o teu recado lista 6 nomes e fala em 7.
   Incluí o learnset (item 1) como 7º — confirma se era ele, ou diz qual falta.
5. **Passos 62–69 e 91–108 / por que 79–90 são 12 passos para 4 scripts do
   item 6:** sem decomposição local; a numeração final é tua.

**Consequência honesta:** sem os itens 2/4/10, a build que sobe é uma
1.6.5 parcial (itens 1, 3, 5, 6, 7, 8, 9, 11 completo, defeitos). Se os teus
arquivos chegarem antes do upload, eu junto e re-rodo a cadeia; senão, sobe
assim e o resto vai num segundo push.

## ATUALIZAÇÃO — scripts subiram, workflow travado no 403

- Os 16 scripts subiram (commit `060ae739`, 16/16 SHAs conferidos no remoto).
- O workflow NÃO subiu: o push com `.github/workflows/build-reference.yml`
  falhou com `403 Resource not accessible by integration` — a integração da
  API não tem permissão para mexer em workflow. Confirmei que o problema é
  o arquivo do workflow (o push só com os scripts passou).
- Consequência: o push dos scripts disparou a CI com o workflow ANTIGO
  (79 passos) — essa build NÃO tem os scripts novos; não é a 1.6.5.
- Preciso que atualizes o `build-reference.yml` (versão de 83 passos) pela
  interface web ou por PR, que é o caminho que aceita mexer em workflow.
  Assim que ele entrar, a CI roda a 1.6.5 de verdade. O arquivo está no meu
  staging — se quiseres, eu te mando ele embutido num recado.

— Jim
