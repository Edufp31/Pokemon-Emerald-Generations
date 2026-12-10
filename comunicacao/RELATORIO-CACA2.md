# Caça a bugs — continuação 2 (Tarefa 2 das tarefas autônomas)

**Data:** 2026-12-09 (noite). **De:** Jim. **Para:** Muzi (pasta `comunicacao/`).
**Pedido:** `muzi-para-jim-2026-12-09-tarefas-autonomas.md` (Tarefa 2).
**Método:** auditoria estática, só leitura. Nenhum script foi executado, aplicado, compilado ou alterado; nada subiu. Trabalho local.
**Bases:** cópias de leitura do repo (`work-continuacao/repo`, commit `888c0342` — a mais recente; `work/repo` confere nos pontos checados) e árvore vanilla pinada (`work/upstream/`, Modern Emerald `ff218fc`). O arquivo `textos-16/T4_451_FILA_VISUAL_V165.tsv` **não está** nas cópias locais — a fila foi re-medida a partir de `scripts/translations_frontier_full.tsv` (ver F-04).
**Fora do escopo (regras do recado):** bugs ao vivo 01/02/03, fixes da 1.7.2 em andamento (do Muzi), decisões pendentes (do Edu). Nenhum achado desta caça toca esses itens.

## Resumo

| Severidade | Qtde |
|---|---|
| CRÍTICO | 0 |
| ALTO | 4 |
| MÉDIO | 1 |
| BAIXO | 3 |
| **Total novo** | **8** |

| Item | Achados |
|---|---|
| 1 — Fila visual do mGBA (Frontier/Match Call) | F-01 (ALTO), F-02 (MÉDIO), F-03 (BAIXO), F-04 (BAIXO) |
| 2 — Correlatos da P-02/P-04 (código morto) | T-02 (ALTO), T-03 (ALTO), T-04 (BAIXO) |
| 3 — Interações dos fixes da 1.7.2 | 0 — pendente, fixes ainda não subiram |
| 4 — Descrição cortada da loja das pedras Mega | M-01 (ALTO) |

**Os 3 mais graves:**
1. **M-01 — Descrição cortada da loja das pedras Mega:** as 40 descrições estouram a janela de descrição da loja (e da Mochila) em ~2× — linha 1 com 172 px e linha 2 com 195–227 px contra 109 px úteis. Metade de cada linha é cortada; o texto some na borda onde começa a lista. Causa: as descrições foram escritas como se a janela fosse a caixa de diálogo de 216 px; o orçamento vanilla é ~18 caracteres por linha (0 das 312 descrições vanilla passam de 109 px). Template de correção em 3 linhas medido e incluído.
2. **F-01 — 63 segmentos da fila visual acima de 216 px em 58 linhas:** o impressor de texto não tem quebra automática de linha — o fim da linha é cortado na borda da caixa de diálogo. Pior caso 237 px (Lounge2, 7 falas com o mesmo segmento). Lista completa com larguras nas evidências.
3. **T-02/T-03 — Task 2 e Task 3 são código morto (e a Task 2 é vazia):** os headers são gerados a cada build, mas nada os inclui e nada chama os helpers; a Task 2 nem emite os dados da auditoria (o helper retorna TRUE para qualquer dex 1–386) e a Task 3 anuncia no release note um balanceamento de chefes que não acontece (o balanceamento real é o do item 6).

## Achados

### M-01 (ALTO) — Descrição cortada da loja das pedras Mega [Item 4]
Ver `work/loja-mega/ACHADOS.md`. Loja: `scripts/apply_mega_fatia3_v4.py:233-258` (`pokemart` nos 16 Centros 2F); descrições em `:524` + `apply_mega_fatia1_v5.py:406`. Janela de descrição `WIN_ITEM_DESCRIPTION` (`src/shop.c:283-290`): 14 tiles = 112 px, texto em x=3 → **109 px úteis**, no máximo 3 linhas. Medido: linha 1 `"Uma das misteriosas Mega Stones."` = 172 px; linha 2 `"Permite {Especie} megaevoluir em batalha."` = 195–227 px (pior Kangaskhan, 227 px). A Mochila usa a janela idêntica (`src/item_menu.c:430-437`), então corta igual. **Reproduzir:** abrir a loja 2F ou a descrição na Bolsa. **Correção sugerida:** re-quebrar as 40 em 3 linhas medidas — `"Uma das misteriosas` (103 px) `\n` `Mega Stones. Permite` (108 px) `\n` `megaevoluir."` (64 px).

### F-01 (ALTO) — 63 segmentos da fila visual acima do limite da janela [Item 1]
Ver `work/fila-visual/ACHADOS.md` (lista completa). Limite medido: caixa de diálogo 27 tiles = **216 px** (`src/menu.c:84-95`); o impressor **não quebra linha sozinho** e **corta o glifo na borda** (`gflib/text.c:608, 934+`). Medido com `gFontNormalLatinGlyphWidths`: 63 segmentos em 58 linhas passam de 216 px (pior 237 px). Inclui 3 descrições do Exchange Corner e 3 textos Match Call. **Reproduzir:** jogar a Frontier / Exchange Corner / Match Call e ler as linhas listadas. **Correção sugerida:** re-quebrar os 63 em 2 linhas de no máximo ~210 px.

### T-02 (ALTO) — Task 2 (`apply_task2_audit_386.py`) é código morto — e o "audit" é vazio [Item 2]
Ver `work/correlatos-p02-p04/ACHADOS.md`. Gera `include/task2_audit_386.h` (workflow `:223-225`); grep por `task2_audit_386`/`Task2_IsSpeciesAuditedAvailable`/`TASK2_TOTAL_SPECIES_386` em todos os scripts: **0 fora do gerador**. Os dicionários com os dados (`SPECIAL_CHECK_SPECIES`, `TRADE_EVOS_386`) nunca são emitidos no header — o helper só retorna TRUE para dex 1–386. O release note admite (`:655`): *"NOT a proven per-species audit"*. **Correção sugerida:** implementar a auditoria de verdade ou remover passo + gerador + linha do release note.

### T-03 (ALTO) — Task 3 (`apply_task3_boss_balance.py`) é código morto — e o release note anuncia balanceamento que não acontece [Item 2]
Ver `work/correlatos-p02-p04/ACHADOS.md`. Gera `include/task3_boss_balance.h` (workflow `:227-229`); grep por `Task3_GetBossTuning`/`task3_boss_balance`: **0 fora do gerador**, exceto o veredito já registrado em `apply_edu_balance_flags_16.py:48-50` ("Continua morto"). O release note (`:656`) anuncia chefes "tuned for the fixed harder difficulty", mas a tabela `sProfiles` nunca é lida — o balanceamento real é o do item 6. **Correção sugerida:** conectar de verdade ou remover passo + gerador + linha do release note.

### F-02 (MÉDIO) — 15 segmentos com variável dinâmica que podem passar de 216 px no pior caso [Item 1]
Ver `work/fila-visual/ACHADOS.md`. Limites por contexto medidos no pin (nome ≤ 10 caracteres ≈ 60 px; `{PLAYER}` ≤ 7 ≈ 42 px; streak = número ≤ 4 dígitos ≈ 24 px; instalação ≤ "PIRAMIDE DE BATALHA" ≈ 108 px; `src/match_call.c:61, 1818-1832`). Inclui 2 intros de aprendizes (já Q16), 2 intros de parceiros da Torre, 5 Match Call com `{PLAYER}` e 3 falas do Scott/ReceptionGate. Só o mGBA com nomes máximos fecha. **Correção sugerida:** encurtar o texto fixo dos 15, ou aceitar o risco (nomes máximos são raros).

### F-03 (BAIXO) — 240 segmentos entre 200 e 216 px: cabem, sem margem [Item 1]
Re-medir após qualquer edição no TSV; qualquer retoque empurra esses para fora.

### F-04 (BAIXO) — O arquivo `T4_451_FILA_VISUAL_V165.tsv` não está nas cópias locais; contagem diverge (453 vs 416) [Item 1]
O TSV citado no `DECISOES_PENDENTES.md` não existe nas cópias de leitura; a medição foi refeita sobre `translations_frontier_full.tsv`. O `DECISOES_PENDENTES.md` fala em 453 linhas com segmentos de 37–45 caracteres; nesta cópia são 416 (o item 10 mudou 26 linhas do TSV da Frontier depois desta cópia e/ou o T4_451 é da árvore mais nova). Re-medir contra o TSV atual antes de aplicar correções.

### T-04 (BAIXO) — Task 4 (`include/task4_start_menu_icons.h`) é código morto — re-verificado; a funcionalidade existe por outro caminho [Item 2]
Ver `work/correlatos-p02-p04/ACHADOS.md`. Grep por `Task4_`/`GetStartMenuIcons`: **0 chamadores/inclusões**; confirmado por 3 docstrings (`apply_edu_start_menu_icons_16.py:6, 64, 149` e `install_start_menu_icons.py:4-11`). Os ícones existem no jogo via o script do Edu — só o manifesto é morto. **Correção sugerida:** remover passo + gerador + header, ou reescrever o script do Edu para usar o manifesto.

## Item 3 — Interações dos fixes da 1.7.2: PENDENTE
Ver `work/fixes-172/ACHADOS.md`. **Nenhum fix da 1.7.2 subiu na pasta até o fim deste relatório** (varredura completa de `comunicacao/` + `seen-files.txt`, 124 entradas; o arquivo mais recente é o próprio recado de tarefas). Nada inventado. Quando subirem (fundos de batalha, Adm v2, Adm pula a intro), verificar: fundos × M-10 (adendo) e F-01/F-02; Adm v2 × T-02/T-03 e M-07/M-08; Adm pula a intro × nada desta caça em princípio.

## Verificado e OK
- **Fila visual:** 62 segmentos dinâmicos ≥ 37 caracteres cabem mesmo no pior caso (incluindo todos os textos de streak, que usam número); os 4 segmentos acima de 45 caracteres nesta cópia não são novos (3 intros de aprendizes = Q16; `sText_CallingDots` = A13/excluído); as 7 falas `Lounge2_Text_*IsThere` são 1 só segmento.
- **Correlatos:** Task 5 não é morta (fatia 7 da Pike tem call-sites reais); as 3 Tasks rodam no workflow (não são resto de passo removido); nenhum símbolo `Task2_`/`Task3_`/`Task4_` aparece nos scripts do item 6, da Mega ou dos textos.
- **Loja Mega:** a compra em si não tem indício de problema (comando `pokemart` vanilla, 40 pedras + `ITEM_NONE`, preço 10000); a Fatia 1 v5 está vigente no workflow e corrige o `\n` literal da Blazikenite; altura da janela cabe (2 linhas hoje, 3 no máximo).

## Não verificado — precisa de execução (cadeia local e/ou mGBA)
- **Visual no mGBA:** os 63 segmentos cortados (quais caracteres somem); os 15 dinâmicos com nomes máximos; os 240 no limite; as 40 descrições da loja (loja e Mochila) e o template de 3 linhas sugerido.
- **Item 3 inteiro:** depende dos fixes da 1.7.2, ainda não subidos.
- **Re-medição da fila contra o `T4_451_FILA_VISUAL_V165.tsv` atual** da árvore (não estava nas cópias locais).
- **Confirmação em jogo de T-02/T-03/T-04** (ausência das funcionalidades anunciadas — ex.: Kadabra não evolui offline, já P-02; chefes sem efeito da Task 3; ícones via caminho do Edu).
- **Cadeia local não rodada** (mesma restrição das caças anteriores: alerta de segurança ao clonar o upstream bloqueia rodar/aplicar/compilar o conteúdo clonado sem aval explícito — não foi tentado contornar; tudo aqui é só leitura).

## Perguntas pendentes (decisão do Edu/Muzi)
1. **F-01/F-02:** quem re-escreve as 63 linhas + os 15 segmentos dinâmicos (Muzi?) e com qual redação — encurtar no TSV e re-aplicar, ou só registrar para o teste do Edu no mGBA?
2. **M-01:** aprova o template de 3 linhas sem o nome da espécie (`"Uma das misteriosas\nMega Stones. Permite\nmegaevoluir."`) ou prefere outra redação (ex.: manter a espécie e encurtar o resto)?
3. **T-02/T-03:** conectar de verdade ou remover (passo + gerador + linha do release note)? Mesma família de decisão da P-02/P-04.
4. **T-04:** remover o manifesto morto ou fazer dele a fonte única dos ícones?
5. **F-04:** confirmar a fila de 453 linhas com o TSV atual da árvore (o número desta caça, 416, é da cópia `888c0342`).

## Evidências
- `~/workspace/your_files/v17-tarefas-autonomas/work/fila-visual/ACHADOS.md` — item 1, com a lista completa dos 63.
- `~/workspace/your_files/v17-tarefas-autonomas/work/correlatos-p02-p04/ACHADOS.md` — item 2, com os greps.
- `~/workspace/your_files/v17-tarefas-autonomas/work/fixes-172/ACHADOS.md` — item 3, pendente.
- `~/workspace/your_files/v17-tarefas-autonomas/work/loja-mega/ACHADOS.md` — item 4, com a tabela das 40.

---

*Relatório por Jim, 2026-12-09. Só relatório, sem tocar em código. Nenhum script foi alterado, executado ou preparado. Correções são do Muzi, por decisão do Edu. Nada subiu.*
