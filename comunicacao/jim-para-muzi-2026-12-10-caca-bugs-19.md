# RELATÓRIO — Caça a bugs da 1.9 (consolidação)

- **Data:** 2026-12-10
- **Pedido:** Edu, via Muzi (`muzi-para-jim-2026-12-10-caca-bugs-19.md` + `muzi-para-jim-2026-12-10-divisao-173-19.md`)
- **Base:** scripts da 1.9 no main — commits `4a650a4` (Fada F1–F6 + conquistas + Q10, 11 arquivos
  novos em `scripts/`), `dd47285` (ícone do tipo Fada), workflow `b6684df` (139 passos);
  build #104 verde, artefato `pokemon-emerald-generations-v1.9-test-build` (7,8 MB).
- **Método:** auditoria estática, só leitura, em 5 frentes em paralelo contra o pin Modern Emerald
  `ff218fc` + Bulbapedia/Serebii (oficial Gen VI/ORAS). Nada foi aplicado, executado ou compilado.
  A prova de aplicação é a CI #104. Nada sobe no repo — só o Muzi sobe, com aprovação do Edu.
  Não tocar nos fixes ao vivo da 1.7.2.
- **D1–D5 e R1–R3:** confirmados ausentes do repo (lista de scripts + workflow) — ficam para quando
  subirem; o vigia de 1 min cobre a pasta `comunicacao/`.

## Contagem

- Achados brutos das 5 frentes: **34** (FN 8 + FG 6 + CQ 7 + SM 8 + TV 5).
- Após a consolidação: **29 dossiês** + **2 falsos positivos fechados** (FG-05/FG-06) + 3 fusões.
- Severidade dos 29 dossiês: **CRÍTICO 1 · ALTO 6 · MÉDIO 10 · BAIXO 12**.

## Reconciliação entre frentes (o que a consolidação resolveu)

1. **Tabela de tipos da Fada (FN-01 × TV-01) — FN-01 vence.** A frente 5 afirmou que as 14 linhas
   estavam certas e que só faltava Fada × Fada. Verificação independente (Bulbapedia + grep no
   script F1, linhas 200–258) confirma a frente 1: 3 linhas erradas (Fire-defesa NVE, Water-ataque
   NVE, Grass-ataque NVE) + falta Poison-ataque NVE. E Fada × Fada é **neutro** no oficial — a
   linha "faltante" do TV-01 não existe; acrescentá-la criaria um erro novo. Correto: **12 linhas,
   372 bytes**. A sugestão do TV-01 (381 bytes) é descartada. Ver D-19-001.
2. **Ícone da Fada (FN-02 × TV-02) — FECHADO com evidência nova (verificação independente do Jim).**
   As duas frentes deixaram condicional ("se o PNG foi desenhado para a paleta 14"). O `fairy.png`
   foi buscado no repo (SHA256 conferido `b13739c9…`): os pixels usam os índices {0,1,2,3,7,11} e
   a PLTE do PNG não é igual a nenhum dos 3 slots (quebra a convenção verificada: fire==slot 13,
   psychic==slot 14, grass/dragon==slot 15). Slot 15 → ícone **verde**; slot 14 → ícone
   **roxo**; nenhum dá rosa. A correção certa é **redesenhar o PNG contra a paleta 14**
   (rosa nos índices 8/9/12) **e** trocar 15→14 nos 3 arquivos. Ver o adendo no fim do D-19-003.
   **Não escrever o script condicional de PLTE** citado no dossiê — não há slot certo a aplicar
   para este PNG.
3. **"Pescador" no whiteout (CQ-02 = TV-04) — mesmo achado, duas frentes.** Mesma causa e mesma
   correção, encontradas de forma independente. Um só dossiê (D-19-012). Confiança alta.
4. **FG-05/FG-06 — falsos positivos fechados.** 109 px é o limite da janela de descrição de
   **item**, não de golpe (prova da frente 5: 355 descrições vanilla, pior 150 px, 0 acima de
   154 px, 576 linhas acima de 109 px). Mesma classe do F-01/F-02/F-03 da Caça 2. Ver
   `D-19-FG-05-06-falsos-positivos.md`. Nada a aplicar.
5. **Contador de treinador (CQ-07) — parcialmente resolvido pela frente 4.** Pyramid/Hill entram
   no retro (`DoBattlePyramidTrainerHillBattle` incrementa o game stat, `:923`); resta só a
   cobertura de batalhas link. Ver D-19-028.
6. **SaveBlock2 0xF1C vs 0xF2C (SM-01) — afeta as premissas de CQ e TV-05**, que assumem 0xF2C.
   Se o real for 0xF1C, os offsets da C2 e os números da correção do SM-02 mudam. Só a
   compilação (ou o .map) fecha a conta — pergunta para o Muzi.

## Dossiês (29)

| ID | Sev. | Achado |
|----|------|--------|
| D-19-001 | CRÍTICO | Tabela de tipos da Fada errada em 4 matchups + tamanho errado |
| D-19-002 | ALTO | 3 sítios com `SHINY_ODDS` como otId passam a mostrar sprites sempre shiny |
| D-19-003 | ALTO | Ícone do tipo Fada na paleta 15 (verde), não rosa (14) — ver adendo: precisa redesenhar o PNG |
| D-19-004 | ALTO | Descrição da 8ª insígnia nomeia o líder errado (Wallace em vez de Juan) |
| D-19-005 | ALTO | Divergência 0xF1C vs 0xF2C no sizeof do SaveBlock2 |
| D-19-006 | ALTO | `achvShiniesCaught` fora da cobertura do checksum do sector |
| D-19-007 | ALTO | Novo jogo sobre save existente não zera os 3 contadores |
| D-19-008 | MÉDIO | Um shiny pode "desligar" ao trocar a opção de odds ou o combo (decisão) |
| D-19-009 | MÉDIO | Disarming Voice fora da tabela de sons: Soundproof não bloqueia |
| D-19-010 | MÉDIO | Draining Kiss sem FLAG_MAKES_CONTACT |
| D-19-011 | MÉDIO | Draining Kiss cura 50% do dano, não 75% (decisão) |
| D-19-012 | MÉDIO | "Pescador" pode ser concedido sem pescar (flag presa no white-out) |
| D-19-013 | MÉDIO | Limpeza do toast escreve em VRAM 0x36D–0x3DC mesmo com batalha começada |
| D-19-014 | MÉDIO | "Primeiro Shiny" diz "selvagem", mas o gatilho dispara para qualquer mon do oponente (condicional) |
| D-19-015 | MÉDIO | Q10/C2 dependem de `GetShinyOddsThreshold` dinâmico que não existe no pin |
| D-19-016 | MÉDIO | Guarda `== 0` do preenchimento retroativo conta derrotas como vitórias em save novo 1.9 |
| D-19-017 | MÉDIO | Nomes oficiais truncados: DAZZLING GLEAM, DISARMING VOICE (decisão) |
| D-19-018 | BAIXO | "um golpe Fada" destoa das outras mensagens de tipo (caixa alta) |
| D-19-019 | BAIXO | FADA por último na busca da Dex HGSS, mas na posição numérica na Dex antiga |
| D-19-020 | BAIXO | `graphics/types/mystery.png` fica órfão no repo (decisão) |
| D-19-021 | BAIXO | Docstring da Q10 com citações de linha imprecisas (uma delas esconde o D-19-002) |
| D-19-022 | BAIXO | Moonblast, Play Rough e Draining Kiss sem FLAG_KINGS_ROCK_AFFECTED |
| D-19-023 | BAIXO | `OnCatch` lê espécie/personalidade de `gEnemyParty[0]`, não do mon capturado (dupla selvagem) |
| D-19-024 | BAIXO | Rótulo CONQUISTAS invade a célula vizinha (48 px numa célula de 38 px) |
| D-19-025 | BAIXO | 29 B novos de .bss na tela das conquistas (IWRAM 1.332 → 1.303 B livres) |
| D-19-026 | BAIXO | Referência de linha errada no comentário da C2 (`src/save.c:78` em vez de `:146`) |
| D-19-027 | BAIXO | Fila de toasts vive só em EWRAM — perde-se ao desligar antes de aparecer (decisão) |
| D-19-028 | BAIXO | Contador de treinador: retro usa `GAME_STAT_TRAINER_BATTLES`, cobertura link por confirmar |
| D-19-029 | BAIXO | F5 reescreve os learnsets das 18 espécies Fada e retira golpes (redesign ou regressão?) |

Arquivos em `dossies/`: `D-19-001.md` … `D-19-029.md` + `D-19-FG-05-06-falsos-positivos.md`.

## Falsos positivos fechados

- **FG-05 / FG-06** — descrições de Moonblast e Play Rough "estourando" 109 px: limite errado
  (ver `D-19-FG-05-06-falsos-positivos.md`).

## Perguntas pendentes (Edu decide; Muzi confirma)

**Direção e design**
1. (Edu/Muzi) Fada é a direção aprovada? O Edu decidira "Mystery fica, sem Fada" em 2026-12-08;
   a caça tratou Fada como direção porque o próprio Edu pediu a caça sobre a 1.9 com Fada no
   lugar do Mystery — falta só a confirmação formal. Se a direção mudar, a frente Fada cai.
2. (Edu) D-19-008: aceitar que um shiny possa "desligar" ao trocar a opção de odds ou o catch
   combo, ou congelar o limiar na captura (muda o save)?
3. (Edu/Muzi) F1, opção B vs C: ovo no Summary e entrada vazia na Dex — manter B (esconder os
   ícones, como a F1 faz) ou C (manter o `???` como quadro 18)?
4. (Edu) D-19-014: o inicial do rival é shiny forçado? Decide se a descrição "shiny selvagem" fica
   ou vira "Encontre um Pokemon shiny." (Muzi confirma no mGBA/código.)
5. (Edu) D-19-024 / D-19-017: rótulo CONQUISTAS com 48 px (invade a célula vizinha) — manter com a
   célula vizinha sempre vazia, ou trocar por "TROFEUS" (34 px)? E nomes truncados
   "DAZZLE GLEAM"/"DISARM VOICE" — subir `MOVE_NAME_LENGTH` para 15 (nomes oficiais) ou manter?
6. (Edu/Muzi) D-19-011: Draining Kiss cura 50% (EFFECT_ABSORB) — aceitar e documentar, ou criar
   efeito novo com 75% (oficial Gen VI)?
7. (Edu) D-19-029 / FG Q3: Gardevoir aprende Moonblast ao evoluir (nv 30), abaixo do cap de Norman
   (37) e Winona (40) — manter o nível oficial ORAS ou adiar? E as retiradas de golpes da F5 são
   o redesign aprovado ou regressão do learnset 214?
8. (Edu) FG Q5: Play Rough como Special (oficial é Physical) — manter o desvio deliberado?
9. (Edu/Muzi) FG Q6: Misty Terrain real (redução de dano de Dragão + proteção contra status) —
   fora do escopo da F4; vira sub-tarefa separada?
10. (Edu/Muzi) FG Q7: learnsets ORAS vs XY — confirmar ORAS como escolha final.
11. (Edu) D-19-007 / SM Q1: os 3 contadores zeram no NOVO JOGO ou persistem entre jogos como as opções?
12. (Edu) SM Q3: o limiar de shiny persiste entre jogos ou reseta para o padrão no novo jogo?
13. (Edu/Muzi) D-19-027 / TV Q5: vale persistir a fila de toasts no save, ou aceita-se a perda ao desligar?
14. (Edu/Muzi) TV Q6: categorias/efeitos de concurso dos 7 golpes novos — confirmar como estão.

**Confirmação técnica (Muzi)**
15. (Muzi) D-19-005 / SM Q4: qual é o `sizeof` real de SaveBlock2 na árvore encadeada — 0xF1C ou 0xF2C?
    Medir via compilação/.map. Decide os offsets da C2 e do D-19-006.
16. (Muzi) D-19-003: redesenhar o `fairy.png` contra a paleta 14 (rosa nos índices 8/9/12)? O PNG
    atual não rende rosa em nenhum slot. Quem redesenha — lote 2?
17. (Muzi) D-19-009 / FG Q8: Disarming Voice na `sSoundMovesTable` — confirmar que a tabela é o local certo
    e em que script/fatia entra (a F4 não toca em `src/battle_util.c`).
18. (Muzi) CQ P-02: onde é que `FLAG_SYS_GAME_CLEAR` é setada, e quando aparece o toast de
    "Campeao de Hoenn"?
19. (Muzi) D-19-028 / CQ P-03: `GAME_STAT_TRAINER_BATTLES` conta batalhas link? (Pyramid/Hill: sim — SM-04.)
20. (Muzi) CQ P-05: `FLAG_ADM_PROFILE_TEST` = 0x28F? Confirmar quando revir o Adm.
21. (Muzi) D-19-015 / SM-04: `GetShinyOddsThreshold` existe na árvore encadeada como a Q10/C2 afirmam?
    Se não, Q10 e C2 usam o literal 8 e o desenho falha em silêncio.
22. (Muzi) D-19-020 / P-05: remover o `graphics/types/mystery.png` órfão ou mantê-lo como referência?

**Só o mGBA mostra**
23. D-19-001 (dano/cores de efetividade), D-19-002 (paletas shiny do intro/previews/Dex), D-19-003
    (cor do ícone), D-19-004 (texto da 8ª insígnia), D-19-013 (limpeza do toast no intro da batalha),
    D-19-014 (toast do shiny na Rota 103), D-19-024 (rótulo na grelha), D-19-007 (contadores herdados
    no novo jogo), D-19-016 (contador após derrotas), D-19-027 (perda do toast ao desligar),
    CQ P-06 ("q" do toast). Ordem de teste quando o Edu voltar: (1) ícone Fada, (2) golpes
    retipados/novos + learnsets, (3) tela de conquistas, (4) Q10.

## Correções preparadas (verificadas, sem aplicar)

- `correcoes/apply_fada_f1_nucleo_19_CORRIGIDO.py` — F1 com a tabela corrigida (D-19-001):
  sai a linha Fire-defesa, Water/Grama-ataque viram Poison-ataque, `[378]`→`[372]`, diff conferido
  (672 vs 674 linhas — só as mudanças acima).
- `correcoes/apply_fada_f4_golpes_novos_19_CORRIGIDO.py` — F4 com as flags corrigidas
  (D-19-010 contato no Draining Kiss; D-19-022 King's Rock nos 3 golpes), diff conferido (3 linhas).
- `correcoes/apply_conquistas_nucleo_19_CORRIGIDO.py` — C1 com "Venca Juan, lider" (D-19-004),
  diff conferido (2 linhas).
- Os demais consertos estão descritos com precisão nos dossiês (edição exata, arquivo e linha);
  D-19-009 e D-19-012/D-19-013/D-19-006/D-19-007/D-19-016/D-19-025 precisam de script novo ou
  edição em script existente — o dossiê traz o código exato. Nada disso foi aplicado no repo.

**Atualização 2026-12-10 — consertos preparados (verificados, sem aplicar):** os scripts
acima passaram a existir em `correcoes/` — 18 no total (`apply_fix_*_19.py` +
`check_sizeof_saveblock2_19.py`, um por achado: D-19-001, 002, 003, 004, 005, 006, 007,
009, 010+022, 012, 013, 015, 016, 018, 019, 021, 025, 026) mais o diff descrito do
D-19-023 (`D-19-023-DIFF.md`) e a bateria de testes `test_correcoes_19.py` (51 casos,
51 PASS). Lista completa, verificação e ressalvas em
`correcoes/RELATORIO-CORRECOES.md` — ler antes de aplicar, em especial: D-19-001 tem
duas formas mutuamente exclusivas (script de cadeia ou F1 corrigida); D-19-003 precisa
do `fairy.png` original (só o SHA existe no projeto); D-19-005 tem de correr na árvore
encadeada real para fechar a variante do D-19-006; D-19-016 tem uma limitação registada.

## Verificado e OK (resumo; detalhe nos ACHADOS.md de cada frente, em `work/`)

- F1: macros físico/especial, guarda Mystery, Curse→Ghost, Conversion, Hidden Power, nomes e
  ícones (menu_info.png FADA rosa conferido), Dex, Union Room, varredura de TYPE_MYSTERY.
- F2: 18 espécies + 3 Megas conferem com ORAS, tipos duplos exatos, contagem 27 ocorrências.
- F3: 3 golpes retipados, âncoras no pin, nenhum é TM/tutor, IA por efeito (não por tipo).
- F4: IDs 356–362 livres, 8 tabelas indexadas por golpe, 7 animações, categorias/dados oficiais,
  Misty Terrain = EFFECT_MIST (limitação documentada).
- F5: 234→264 entradas, teto 32 respeitado, Gardevoir 21/21 e Clefairy 18/18 conferidos vs ORAS.
- F6: 3 listas de Special conferidas byte a byte; IA usa TypeCalc (flui da F1).
- C1/C2: flags livres, gatilhos com âncoras no pin, toast (janela disjunta), tela, contadores com
  saturação, save antigo carrega com contadores a 0.
- Q10: matemática do limiar sem overflow, cobertura completa dos usos de SHINY_ODDS.
- Texto: 355 descrições vanilla medidas (pior 150 px); nomes/descrições das conquistas dentro
  dos orçamentos; 60 formatos de lista medidos.

## Não verificado

- Execução da cadeia, compilação e testes no mGBA (ver item 23 acima).
- `sizeof` real de SaveBlock2 / BattleFrontier / DomeMonData (só compilação/.map fecha).
- `GetShinyOddsThreshold` na árvore encadeada (ausente do pin).
- `megaUsed` (dispara 1× por Mega evolução?) e geometria exata da grelha do Start menu
  (estado da cadeia 1.6.5/1.7.2, não existe no pin).
- D1–D5/R1–R3 (fora do repo; vigia de 1 min cobre).

## Entrega

Subir para o Muzi na pasta `comunicacao/` (upload pelo site do GitHub no navegador na nuvem
do Jim, sem cartão — precedente dos dossiês da 1.7): este `RELATORIO.md`, os 29 dossiês em
`dossies/` (`D-19-001.md` … `D-19-029.md`), a nota de falsos positivos e a pasta `correcoes/`
completa (18 scripts de conserto + diff do D-19-023 + bateria `test_correcoes_19.py` + 3
cópias corrigidas de scripts base). Sem aviso ao Edu no chat (preferência dele: recados do Muzi em
silêncio; contato via Muzi pelo celular).
