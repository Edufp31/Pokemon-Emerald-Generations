# Relatório — Consertos verificados da caça a bugs 1.9

**Data:** 2026-12-10. **Âmbito:** dossiês D-19-001 … D-19-027 (RELATORIO.md).
**Estado:** tudo preparado localmente em `correcoes/`; **nada foi aplicado no
repo nem subido para o GitHub**. O Muzi verifica e aplica no lote dele, com
aprovação do Edu. Exceção autorizada pelo Edu no recado da caça 1.9 (divisão
1.7.3/1.9): preparar consertos verificados, sem aplicar.

## O que foi preparado (18 scripts + 1 diff descrito + harness)

| Dossiê | Sev. | Script | Modelo | Posição na cadeia |
|---|---|---|---|---|
| D-19-001 | CRÍTICO | `apply_fix_tabela_tipos_fada_19.py` | cadeia novo | depois da F1 |
| D-19-002 | ALTO | `apply_fix_shiny_otid_19.py` | cadeia novo | depois da Q10 (fim do bloco 1.9) |
| D-19-003 | ALTO | `apply_fix_paleta_icone_fada_19.py` | cadeia novo, condicional | depois da F1 |
| D-19-004 | ALTO | `apply_fix_insignia_juan_19.py` | patch ao script do núcleo | próxima cadeia completa |
| D-19-005 | ALTO | `check_sizeof_saveblock2_19.py` | medição (só leitura) | correr na árvore encadeada |
| D-19-006 | ALTO | `apply_fix_padding_checksum_contadores_19.py` | cadeia novo, condicional | depois da C2 |
| D-19-007 | ALTO | `apply_fix_zerar_contadores_novo_jogo_19.py` | cadeia novo | depois da C2 |
| D-19-009 | MÉDIO | `apply_fix_disarming_voice_som_19.py` | cadeia novo | depois da F4 |
| D-19-010 + D-19-022 | MÉDIO + BAIXO | `apply_fix_flags_golpes_fada_19.py` | patch à tabela MOVES da F4 | próxima cadeia completa |
| D-19-012 | MÉDIO | `apply_fix_whiteout_pescador_19.py` | cadeia novo | depois da C1-gatilhos |
| D-19-013 | MÉDIO | `apply_fix_toast_vram_batalha_19.py` | patch ao script do núcleo | próxima cadeia completa |
| D-19-015 | MÉDIO | `apply_fix_precondicao_q10_19.py` | patch ao script da Q10 | próxima cadeia completa |
| D-19-016 | MÉDIO | `apply_fix_guarda_retroativo_19.py` | patch ao script de contadores | próxima cadeia completa |
| D-19-018 | BAIXO | `apply_fix_texto_golpe_fada_19.py` | cadeia novo | depois da F1 |
| D-19-019 | BAIXO | `apply_fix_ordem_busca_dex_fada_19.py` | cadeia novo | depois da F1 |
| D-19-021 | BAIXO | `apply_fix_docstring_q10_19.py` | patch ao script da Q10 | próxima cadeia completa |
| D-19-023 | BAIXO | `D-19-023-DIFF.md` (só diff descrito, sem script) | — | — |
| D-19-025 | BAIXO | `apply_fix_ewram_tela_conquistas_19.py` | patch ao script da tela | próxima cadeia completa |
| D-19-026 | BAIXO | `apply_fix_ref_save_c_19.py` | patch ao script de contadores | próxima cadeia completa |

Além disso, já existiam em `correcoes/` (documentados no RELATORIO.md) 3
cópias integrais corrigidas de scripts base:
`apply_fada_f1_nucleo_19_CORRIGIDO.py` (D-19-001),
`apply_fada_f4_golpes_novos_19_CORRIGIDO.py` (D-19-010+022) e
`apply_conquistas_nucleo_19_CORRIGIDO.py` (D-19-004) — ver "D-19-001: duas
formas" abaixo.

**Não preparados (decisão do Edu — só dossiê, sem script):** D-19-008,
D-19-011, D-19-014, D-19-017, D-19-020, D-19-024, D-19-027.

**Regras cumpridas em todos os scripts:** Python com `--check` e
`--dry-run` de verdade; fail-high em âncora (aborta sem escrever se a
âncora não casar exatamente 1x); idempotência (2ª aplicação é no-op);
pré-validação de âncoras e round-trip antes de escrever; nenhum nome de
função/arquivo/campo/texto inventado; sem `TEXT_COLOR_BLACK` nem
`COMPOUND_STRING`; texto pt-BR sem acento nos scripts; nomes de Pokémon e
golpes em inglês. Nenhum script gera BPS nem sobe nada.

## Verificação feita (por script, não por inspeção)

`test_correcoes_19.py` — **51 casos, 51 PASS, 0 FAIL** (correr com
`python3 test_correcoes_19.py`). Cobre, por script:
check → dry-run (árvore intacta) → apply → check → 2ª apply no-op,
mais fail-high (âncora errada/ausente → exit ≠ 0, árvore intacta).
`python3 -m py_compile` em todos os 22 arquivos `.py` da pasta: OK.

Fixtures sintéticas construídas a partir dos textos-âncora verbatim:
textos do pin `ff218fc` e saídas da F1/C1/C2 (tabela de tipos com
126 linhas, otId, new_game, battle_util, overworld, battle_message,
busca HGSS); cópias reais dos 5 scripts base em `work/base/` para os
patches modelo B; excerto real de `include/global.h` do pin
(SaveBlock2, BattleFrontier e aninhadas) + defines com os valores reais
para a medição D-19-005. Âncoras dos 8 patches modelo B conferidas 1x
contra os arquivos base reais (28/28).

Dois testes end-to-end extra no D-19-015: a Q10 remendada aborta com
"pre-condicao D-19-015" numa árvore sem `GetShinyOddsThreshold` e passa
a pré-condição (chega a "CHECK: pendente") numa árvore com a função.

**Dois bugs reais nos scripts de conserto, apanhados pelo harness e
corrigidos:**
- D-19-003 (caminho slot 15): `OLD_SUMMARY` (`[TYPE_FAIRY] = 15,`) é
  prefixo da linha nova — a verificação "texto antigo restou" e a
  detecção de aplicado falhavam sempre. Corrigido com comparação por
  linha completa.
- D-19-025: o mesmo padrão (`static u8 ...` é substring de
  `EWRAM_DATA static u8 ...`) — detecção de aplicado e auto-verificação
  passavam a contar por linha exata.

Nota de verificação no D-19-005: a conta à mão inicial do tamanho de
`BattleTowerPokemon` (48 B) estava errada — os 8 bitfields (32 bits)
cabem numa só unidade `u32`, e o tamanho certo é 44 B. O script estava
certo; a fixture foi corrigida para os valores certos (BattleFrontier
0x7B8, SaveBlock2 0xE04 na fixture).

## Ressalvas e condicionais (ler antes de aplicar)

- **D-19-001: duas formas.** Além do script de cadeia
  (`apply_fix_tabela_tipos_fada_19.py`, corre depois da F1), existe a
  cópia integral corrigida da F1
  (`apply_fada_f1_nucleo_19_CORRIGIDO.py`). São **mutuamente
  exclusivas**: se a F1 corrigida substituir o script base, a tabela já
  nasce certa e o script de cadeia falha (âncoras da F1 com 14 linhas
  já não existem). Escolher uma forma. A cópia corrigida segue a regra
  do projeto ("corrigir o script gerador, não a fonte gerada") e corrige
  também a docstring da F1 (que continua a dizer "14 linhas / 378"
  se se usar só o script de cadeia). Os patches de D-19-004 e
  D-19-010+022 são compatíveis com as cópias corrigidas (fazem SKIP
  se a cópia já estiver aplicada).
- **D-19-003 (condicional, duas camadas).** (1) O `fairy.png` real
  **não existe no projeto** — só sobrevive o SHA-256 dele
  (`b13739c9…86934`, ver D29). O script faz fail-high se o PNG faltar
  ou o SHA divergir; é preciso o PNG original (em
  `assets/edu_fairy_type/fairy.png`, via `--fairy-png`) antes de correr.
  (2) Decidido o slot em runtime: pal 14 se a PLTE bater com
  `move_types_2.pal` (rosa), pal 15 se bater com `move_types_3.pal`
  (corrige só o comentário para "sem rosa"). A lógica dos dois caminhos
  foi testada com PNG sintético (SHA remendado em processo); o portão
  SHA em si foi testado por subprocesso (PNG ausente e SHA errado →
  FAIL, árvore intacta).
- **D-19-006 (condicional).** O script decide pela âncora presente:
  variante A (base 0xF2C → sizeof 0xF34) ou B (base 0xF1C → 0xF24);
  fail-high se nenhuma casar. A variante certa depende do D-19-005.
- **D-19-005 (medição, não correção).** O script mede o sizeof real
  lendo os headers da árvore indicada e diz qual hipótese vale. Na
  fixture sintética (excerto do pin + defines com valores reais, mas
  `MAX_FRONTIER_PARTY_SIZE=3` e structs sintetizadas para os tamanhos
  anotados) o resultado foi: BattleFrontier 0x7B8, SaveBlock2 0xE04 —
  **nenhuma das duas hipóteses** (0xF2C/0xF1C). Isto é um resultado da
  fixture, não do pin: os valores reais de `MAX_FRONTIER_PARTY_SIZE` e
  das structs que faltam no excerto (Pokedex, PyramidBag, etc.) mudam
  o total. **É preciso correr o script na árvore encadeada real** para
  fechar o D-19-005 (e com ele o D-19-006). O script também lista 93
  divergências anotado × calculado na fixture — as anotações `/*0x..*/`
  do pin estão defasadas (ex.: `towerInterview` anotado 0xBEB e
  `ereaderTrainer` 0xBEC, a 1 byte um do outro; `language` do record
  anotado 0xE4, calculado 0xB8 na fixture) — e aceita as duas
  convenções de anotação do pin (relativa à struct e relativa ao
  SaveBlock2).
- **D-19-016 (limitação registada).** A guarda prescrita no dossiê
  (`if (!FlagGet(FLAG_ACHV_RETRO_DONE))`) foi aplicada, **mas** a flag
  sozinha não distingue save antigo de save novo — os dois começam com
  a flag limpa. No primeiro Continue de um save novo 1.9 o
  preenchimento ainda corre e copia batalhas INICIADAS para o contador
  de vitórias; e se o jogador já venceu batalhas antes do primeiro
  Continue, o preenchimento passa a SOBRESCREVER vitórias contadas ao
  vivo (caso que a guarda antiga, `== 0`, pulava corretamente). O
  conserto completo exigiria um marcador de versão do save. Decisão com
  o Muzi/Edu.
- **D-19-023 (só diff descrito).** Não há script de aplicação: não se
  confirmou que `gBattlerTarget` ainda é o mon capturado quando
  `Cmd_trysetcaughtmondexflags` corre (a evidência do `displaydexinfo`
  é circunstancial). Ver `D-19-023-DIFF.md` para o diff, a evidência e
  o que falta confirmar.
- **D-19-002 (ressalva).** Unown/Spinda usam personalidade do save:
  shinyValue é `96 ^ fold(pers)`, que só cai abaixo de 16 se
  `fold(pers)` estiver em [96,111] (~16/65536, residual desprezível).
- **D-19-007 (pergunta em aberto no dossiê).** O script zera os 3
  contadores no NOVO JOGO; se o Edu quiser que persistam entre jogos,
  é decisão (pergunta 11 do RELATORIO.md).

## Como aplicar (ordem)

1. Patches modelo B primeiro (entram em vigor na próxima cadeia
   completa; têm de estar no repo antes do passo que patcham):
   D-19-004, D-19-010+022, D-19-013, D-19-015, D-19-016, D-19-021,
   D-19-025, D-19-026. Ou, em alternativa, as cópias `_CORRIGIDO`
   correspondentes (D-19-004 e D-19-010+022).
2. Correr `check_sizeof_saveblock2_19.py --repo <arvore-encadeada>`
   (D-19-005) e confirmar a variante do D-19-006.
3. Na cadeia 1.9: depois da F1 → D-19-001 (ou F1 corrigida, ver acima),
   D-19-003 (com o PNG original), D-19-018, D-19-019; depois da F4 →
   D-19-009; depois da C1-gatilhos → D-19-012; depois da C2 → D-19-006,
   D-19-007; depois da Q10 → D-19-002.
4. Teste no mGBA pelo Edu (ordem no RELATORIO.md): ícone Fada, golpes,
   tela de conquistas, Q10.

## Arquivos em `correcoes/`

- 18 scripts (`apply_fix_*_19.py` + `check_sizeof_saveblock2_19.py`)
- `D-19-023-DIFF.md` — diff descrito do D-19-023
- `test_correcoes_19.py` — bateria de testes (51 casos, 51 PASS)
- `RELATORIO-CORRECOES.md` — este relatório
- 3 cópias `_CORRIGIDO.py` (pré-existentes, documentadas no RELATORIO.md)
- `__pycache__/` — cache gerado pelos testes; pode apagar-se.
