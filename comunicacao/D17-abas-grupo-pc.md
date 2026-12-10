# D17 — Abas do Grupo/PC: aplicar o spec de textos (e traduzir os 2 rótulos gráficos)?

**Origem:** caça da 1.7, pergunta 17 + continuação, pergunta 6 + anexo de textos §3. **Versão:** 1.6.5 (item 10).
**Fontes:** `RELATORIO.md` (pergunta 17); `RELATORIO-CONTINUACAO.md` §6.6; `RELATORIO-CONTINUACAO-ADENDO.md` §2; `comunicacao/decisoes-pendentes-textos-16.md` §3; spec `docs/SCRIPT_TEXTOS_GRUPO_E_PC_POKEMON_EMERALD_GENERATIONS.md`.

## (a) Pergunta

As abas do Grupo e do PC ganham os textos em pt-BR do spec (e os 2 rótulos em inglês viram arte nova), ou ficam como estão?

## (b) Contexto e evidência

**17a — O spec de textos (opções + ajuda).** Existe a especificação (`docs/SCRIPT_TEXTOS_GRUPO_E_PC_POKEMON_EMERALD_GENERATIONS.md`), mas **nenhum script da cadeia e nem o TSV a aplicam**: o TSV não tem "VER RESUMO", "DAR ITEM", "TIRAR ITEM" nem as linhas de ajuda, e os scripts `party_swsh` / `pc_swsh_slice*` não contêm esses textos. O spec:

- Grupo: VER RESUMO / TROCAR / DAR ITEM / TIRAR ITEM / SOLTAR / VOLTAR (+ linhas de ajuda, ex.: "Veja as informacoes, os atributos e os golpes deste Pokemon.").
- PC: DEPOSITAR / RETIRAR / MOVER / SOLTAR / VOLTAR (+ linhas de ajuda).
- Caixas: BOX 1–14 → CAIXA 1–14 (14 caixas, 30 espaços, 420 total).
- Só os nomes das caixas estão cobertos (`gText_Box` "BOX" → "CAIXA", TSV linha 12704, aplicado no passo 8 — o nome vira "CAIXA N" automaticamente).
- [NÃO CONFIRMADO] se a UI de linha de ajuda existe nas telas de Grupo/PC para receber os textos de ajuda do spec — o spec dá os textos, mas nenhum script os aplica e nenhuma fonte lida confirma onde as linhas de ajuda seriam exibidas.

**17b — Os 2 rótulos em inglês ("CLOSE BOX" e "PARTY POKEMON").** Não são texto — **são gráficos** (tilemaps). Medido no pin: `CLOSE BOX` — `graphics/pokemon_storage/close_box_button.bin`, 72 bytes (36 tiles), "FECHAR CAIXA" tem 12 caracteres (CLOSE BOX tem 9); `PARTY POKEMON` — `graphics/pokemon_storage/party_menu.bin`, 528 bytes (tilemap 12×22), "EQUIPE POKEMON" tem 13 e **não cabe** em 12 de largura, "MEUS POKEMON" tem 12 e cabe.

## (c) Opções

**17a — Spec de textos:**
- **A. Aplicar o spec completo (opções + linhas de ajuda).** Prós: Grupo/PC em pt-BR como o resto. Contras: as linhas de ajuda dependem de confirmar onde são exibidas (ver lacuna). Custo: [ESTIMATIVA] médio.
- **B. Aplicar só os nomes das opções (sem as linhas de ajuda).** Prós: cobre o visível; menos risco. Contras: o spec fica parcial. Custo: [ESTIMATIVA] baixo-médio.
- **C. Deixar as abas como estão.** Prós: zero trabalho. Contras: Grupo/PC continuam com opções em inglês. Custo: zero.

**17b — Rótulos gráficos:**
- **A. Arte nova pelo Gemini com "FECHAR CAIXA" e "MEUS POKEMON" (sugestão do Muzi).** Prós: os dois cabem em 12 de largura; o artista confirma o encaixe do botão na hora de desenhar. Contras: depende do Gemini. Custo: [ESTIMATIVA] baixo-médio (arte).
- **B. Código que imprime o texto no lugar do gráfico (tarefa para o Jim).** Prós: sem depender de arte. Contras: mais trabalho e mais risco que arte. Custo: [ESTIMATIVA] médio-alto.
- **C. Deixar os 2 rótulos em inglês por enquanto.** Prós: zero trabalho. Contras: 2 rótulos em inglês no meio do PC traduzido. Custo: zero.

## (d) Recomendação (não é decisão)

**17a: B** — aplicar os nomes das opções; as linhas de ajuda só entram depois de confirmar onde são exibidas. **17b: A** — arte nova pelo Gemini ("FECHAR CAIXA" e "MEUS POKEMON").

## (e) Se ficar como está

Grupo/PC continuam com as opções em inglês e os 2 rótulos gráficos em inglês; só os nomes das caixas aparecem como "CAIXA N".
