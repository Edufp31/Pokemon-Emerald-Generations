# Item 10 (1.6.5) — Textos: decisões pendentes para o Eduardo

Data: 2026-12-09
O que já foi aplicado está em `textos-16/RELATORIO.md`. Aqui só o que precisa
de decisão tua ou de teste visual teu — nada foi adivinhado.

## 1. As 7 falas dos aprendizes da Torre (T4, variáveis dinâmicas)

**O quê:** 7 falas de apresentação dos aprendizes na Battle Tower
(`BattleTowerMultiPartnerRoom_Text_Apprentice{2,4,5,13,14,15,16}Intro`) têm
segmentos acima de 45 caracteres. O ChatGPT propôs versões encurtadas, mas
elas ficam com 41–44 caracteres e têm `{STR_VAR_1}` — o nome do treinador
é substituído na hora. Sem o nome substituído não dá para fechar se cabe
na caixa.

**Opções:**
- (a) **Aplicar as 7 encurtadas junto com as 26** (sugestão do Muzi): são
  estritamente mais curtas que o texto atual (que passa de 45), então só
  podem melhorar; o teste no mGBA mostra se alguma estoura e aí volta
  só aquela.
- (b) Manter o texto atual (mais de 45) e só checar no mGBA.
- (c) Deixar as 7 longas para sempre (não recomendado — são as mais longas
  da Frontier).

## 2. Fila visual de 453 linhas (Frontier/Match Call)

**O quê:** 453 falas da Frontier/Match Call com segmentos de 37 a 45
caracteres (`textos-16/T4_451_FILA_VISUAL_V165.tsv`, texto exato da árvore).
Ninguém encurtou essas — sem a largura exata de cada janela não é seguro
encurtar no escuro. Precisam de **conferência visual no mGBA** (jogar a
Frontier e ver se alguma corta).

**Opções:**
- (a) Tu confere jogando a Frontier na 1.6.5 e anota as que cortarem
  (sugestão do Muzi — é o teste que já existe para a 1.6.5).
- (b) Deixar para depois da 1.6.5 (as falas continuam como estão na 1.6).

## 3. Abas do PC em inglês — "CLOSE BOX" e "PARTY POKEMON"

**O quê:** os 2 rótulos que tu viu em inglês no teste do mGBA não são texto —
são gráficos (tilemaps). Traduzir exige **arte nova** ou código que imprima
texto no lugar do gráfico. Medido no pin:

- `CLOSE BOX` — `graphics/pokemon_storage/close_box_button.bin`, 72 bytes
  (36 tiles). "FECHAR CAIXA" tem 12 caracteres (CLOSE BOX tem 9).
- `PARTY POKEMON` — `graphics/pokemon_storage/party_menu.bin`, 528 bytes
  (tilemap 12×22). "EQUIPE POKEMON" tem 13 caracteres — **não cabe** em
  12 de largura. "MEUS POKEMON" tem 12 e cabe.

**Opções:**
- (a) **Arte nova pelo Gemini** com os rótulos "FECHAR CAIXA" e
  "MEUS POKEMON" (sugestão do Muzi — os dois cabem em 12 de largura; o
  artista confirma o encaixe do botão na hora de desenhar).
- (b) Código que imprime o texto no lugar do gráfico (tarefa para o Jim,
  mais trabalho e mais risco que arte).
- (c) Deixar os 2 rótulos em inglês por enquanto.

## 4. Informativo — sem decisão (já está no jogo desde a 1.6)

- **As 407 linhas "extras"** (196 falas que estavam em inglês + 211
  paráfrases + 70 descrições de itens corrigidas) já estão na 1.6 que tu
  testou — a tabela do ChatGPT foi a que subiu na embalagem. Não há nada
  para decidir; se alguma paráfrase soar errada no teste do mGBA, a gente
  corrige como correção pontual de texto depois.
- **As 211 paráfrases** nunca foram lidas uma a uma por humano. É um risco
  conhecido e aceito na 1.6; o teste no mGBA é o filtro.
