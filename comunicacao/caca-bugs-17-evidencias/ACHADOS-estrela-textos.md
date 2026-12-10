# Auditoria estática — Frente E: estrela shiny + lotes de batalha + R1 + speckles + textos (1.7)

Data: 2026-12-09 (noite). Origem: pedido do Muzi em
`muzi-para-jim-2026-12-09-caca-bugs-17.md` (CI da 1.7 #94 falhou no passo 132
por bug conhecido da Blazikenite — fora desta frente, ignorado).
Método: **só leitura** (`muse.read` + `grep`); nenhum script foi executado,
nada foi aplicado, compilado ou copiado. Âncoras conferidas contra a árvore
vanilla pinada (`work/upstream/`, Modern Emerald `ff218fc`).

## Nota sobre a numeração dos passos

A tarefa citava lotes nos passos 84–94, textos no 105, speckles no 106 e
estrela no 107. No arquivo lido
(`work/repo/.github/workflows/build-reference.yml`, 135 passos) a numeração é
**4 a mais**: lotes 88–98, textos 109, speckles 110, estrela 111 — e o Compile
é o passo **132**, conferindo com o recado do Muzi. A **ordem relativa é
idêntica** à citada na tarefa; uso abaixo a numeração do arquivo:

| Passo | Conteúdo |
|---|---|
| 88 | lote 1 (grass) — `apply_lote1_battle_grass_18.py` |
| 89 | lote 1-2 healthbox — `apply_lote1_l2_healthbox_18.py` |
| 90 | lote 1-2 expbar — `apply_lote1_l2_expbar_18.py` |
| 91 | lote 2 (tipos) — `apply_lote2_battle_types_exp_18.py` |
| 92 | lote 2-3 icons — `apply_lote2l3_icons_18.py` |
| 93 | lote 3 (msgbox) — `apply_lote3_battle_msgbox_18.py` |
| 94 | R1 ring — `apply_lote3r1_ring_18.py` |
| 95 | lote 4 (painéis) — `apply_lote4_battle_panels_18.py` |
| 96 | lote 5 (cave) — `apply_lote5_battle_cave_18.py` |
| 97 | lote 6 (water) — `apply_lote6_battle_water_18.py` |
| 98 | lote 7 (building) — `apply_lote7_battle_building_18.py` |
| 109 | textos item 10 — `apply_edu_textos_item10_165.py` |
| 110 | R1 speckles — `apply_lote3r1_speckles_jim_18.py` |
| 111 | estrela dentro da placa — `apply_edu_shiny_star_move_inside_17.py` |
| 132 | Compile |

Resumo: **0 CRÍTICO, 0 ALTO, 0 MÉDIO, 6 BAIXO.**

---

## Achados

### 1. [BAIXO] Estrela do oponente simples: ponta 2 px abaixo da borda da placa

- **Arquivo/linha (script):**
  `scripts/apply_edu_shiny_star_move_inside_17.py`, `TILES["orig_opp_singles_25"]`
  (bytes embutidos) e `sEduShinyStarTile[8]` (linhas do `build_new_block_1()`).
- **Arquivo-alvo:** `src/battle_interface.c` (`UpdateNickInHealthbox`, tile 25 do
  sprite esquerdo da placa do oponente simples) sobre
  `graphics/battle_interface/healthbox_singles_opponent.png`, tile 25.
- **O que está errado:** o problema apontado no recado do Muzi é **real**.
  Conferência byte a byte (sem executar nada): o tile original 25 do oponente
  simples é `33333333 33333333 22222222 55222222 66556666 88888888 00000000
  00000000` — linhas 0–4 preenchimento, linha 5 = borda inferior (índice 8),
  linhas 6–7 transparentes. A estrela tem pixels dourados nas linhas 1–7 do
  tile (`0x00099000, 0x00099000, 0x00999900, 0x99999999, 0x00999900, 0x00099000,
  0x00099000`); as linhas 6–7 (2 px, px 3–4) caem sobre o transparente, ou seja,
  **4 px dourados (2 linhas × 2 px) renderizam abaixo da borda inferior da
  placa, sobre o fundo de batalha**. O próprio script admite
  ("a ponta inferior 2 px abaixo da borda inferior da placa (4 px sobre o
  fundo)"). Jogador simples e duplas: 24/24 px dentro (conferido nos bytes dos
  4 tiles originais — ver "Verificado e OK").
- **Como reproduzir:** batalha simples contra um Pokémon selvagem ou de
  treinador **shiny** do lado do oponente; olhar a pontinha inferior da
  estrela dourada embaixo do nome, à esquerda da barra de HP.
- **Sugestão de correção:** redesenhar `sEduShinyStarTile` comprimida em 6
  linhas (linhas 0–5 do tile, sem ouro nas linhas 6–7) só para o oponente
  simples, ou aceitar o artefato (é cosmético, 4 px, e já está documentado no
  script). Não mover a estrela para outro tile sem medir: os vizinhos livres
  aparentes (ex.: tile 24) não têm bytes originais medidos no script.
- **Severidade:** BAIXO (cosmético).

### 2. [BAIXO] "Hiyah!" e "Yahoo!" mantidos em inglês em 4 falas novas do item 10

- **Arquivo/linha (script):** `scripts/apply_edu_textos_item10_165.py`,
  linhas 106, 107, 155, 156 (campo `new` das tuplas).
- **Arquivo-alvo:**
  `data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc` —
  `..._Text_BlackBeltAccept`, `..._Text_BlackBeltIntro`,
  `..._Text_HikerAccept`, `..._Text_HikerIntro`.
- **O que está errado:** os textos novos mantêm a interjeição em inglês
  (`'Hiyah!\\nVou registrar imediatamente!$'`,
  `'Hiyah!\\nSou o FAIXA PRETA {STR_VAR_1}.$'`,
  `'Yahoo!\\nVou fazer o registro, entao.$'`,
  `'Yahoo!\\nSou o TRILHEIRO {STR_VAR_1}!$'`), enquanto as demais falas do
  mesmo arquivo traduzem as interjeições (`Yeehaw!` → `Ihuu!`,
  `Gwaaah!` → `Aaaah!`, `Yippee!` → `Oba!`, `Yay-hey!` → `Isso ai!`).
  Não quebra nada (não há variável nem acento envolvido), é inconsistência de
  tradução.
- **Como reproduzir:** Torre de Batalha, sala de duplas, falar com o parceiro
  FAIXA PRETA ou TRILHEIRO e aceitar/recusar a dupla.
- **Sugestão de correção:** traduzir as 4 interjeições (ex.: `Hiyah!` →
  `E ai!`/`Opa!`, `Yahoo!` → `Ihuu!`, seguindo o padrão das demais falas do
  arquivo) e re-aplicar o item 10; ou registrar como decisão de estilo
  (manter o bordão em inglês).
- **Severidade:** BAIXO.

### 3. [BAIXO] `b_win_msg_tiles.png` (lote 3) fica órfão — arquivo morto no repo

- **Arquivo/linha (script):** `scripts/apply_lote3_battle_msgbox_18.py`
  (instala `graphics/battle_interface/b_win_msg_tiles.png`, 59 tiles) e
  `scripts/apply_lote3r1_ring_18.py` (declara que NÃO o remove e NÃO o usa).
- **Arquivo-alvo:** `graphics/battle_interface/b_win_msg_tiles.png` (novo,
  sem referência em nenhum `.c`, sem `INCBIN`, sem regra no `.mk`).
- **O que está errado:** com o R1, o campo texturizado interno do lote 3 se
  perde por desenho (o interior vira preenchimento sólido, tile 10) e o anel
  vive nos slots 33–53 do `textbox.png`. O tileset de 59 tiles não é carregado
  por nada: é peso morto no repo e confunde quem lê a cadeia (parece que a
  caixa de mensagem usa aqueles tiles). Não afeta o build (arquivo sem
  referência não entra na ROM).
- **Como reproduzir:** `grep -rn "b_win_msg_tiles" upstream/src upstream/include`
  → nenhuma referência.
- **Sugestão de correção:** nenhuma agora; registrar a remoção como limpeza
  futura (decisão do Muzi/Edu), como o próprio script do ring já sugere.
- **Severidade:** BAIXO.

### 4. [BAIXO] Placas de duplas (e Safari) mantêm a arte antiga com a paleta nova

- **Arquivo/linha (script):** `scripts/apply_lote1_l2_healthbox_18.py`,
  docstring "O que este script NAO instala" — `healthbox_doubles_opponent/
  player.png` e `healthbox_safari.png` não foram redesenhados.
- **Arquivo-alvo:** `graphics/battle_interface/healthbox_doubles_*.png` e
  `healthbox_safari.png` (vanilla), renderizados com a paleta L2
  (`ball_status_bar.png`).
- **O que está errado:** as placas de simples ganharam arte nova (tema escuro,
  canto L2 de 27 px); as de duplas/Safari mantêm a arte clara antiga, que com
  a paleta nova vira placa escura de **moldura verde** e canto antigo de 34 px
  (o script da estrela confirma: "As placas de duplas nao foram redesenhadas
  pela L2 e mantem o canto antigo"). O texto continua legível (15,59:1,
  segundo o docstring do L2), mas o visual fica inconsistente com as placas
  de simples — e o recado do Muzi ("duplas ainda no estilo claro antigo")
  está impreciso nesse ponto: a arte é antiga, mas a paleta já as escurece.
  A estrela em duplas funciona sobre essa arte (tiles 16/17 medidos; 1 px da
  estrela sobre a reentrância da borda esquerda do oponente duplas, admitido
  no script como irrelevante).
- **Como reproduzir:** qualquer batalha em duplas (ex.: duplas no início do
  jogo / Torre de Batalha) e comparar a placa com a de uma batalha simples;
  Safari Zone para a placa do Safari.
- **Sugestão de correção:** decisão do Edu/Muzi: redesenhar as placas de
  duplas/Safari no tema escuro (como as de simples) ou manter como está.
- **Severidade:** BAIXO (cosmético, documentado como pendente no L2).

### 5. [BAIXO] O RELATORIO do R1 descreve outro artefato que não a integração

- **Arquivo/linha:** `~/workspace/your_files/v18-r1-b-win-msg/RELATORIO.md`
  ("Slots extras em 33-41"; "textbox_map_new.bin difere do vanilla em 19
  entradas") vs `scripts/apply_lote3r1_ring_18.py` ("anel fatiado nos slots
  **33-53**"; "**68 entradas** alteradas (linhas 14-19, cols 0-29)").
- **O que está errado:** o RELATORIO descreve o build **local** do Jim (que
  reutilizava os tiles vanilla 3–17 e só criava 9 slots novos, 33–41); a
  integração usa 21 slots novos (33–53, arte do lote 3 fatiada) e outro mapa.
  Quem verificar a integração usando o RELATORIO vai achar divergência onde
  não há bug. O conteúdo funcional está certo nos dois (ver "Verificado e
  OK"); a divergência é só de documentação.
- **Como reproduzir:** comparar os MD5s citados (`textbox.png` novo
  `08aa4263…`, `textbox_map.bin` novo `d778ab4c…`) com os do RELATORIO
  (que não os cita — cita o `textbox_new.png`/`textbox_map_new.bin` locais).
- **Sugestão de correção:** acrescentar uma nota no RELATORIO (ou no
  `MAPPING.md`) dizendo que a integração fatiou o anel em 33–53 e mudou 68
  entradas, e que os números 33–41/19 entradas valem só para o build local.
- **Severidade:** BAIXO.

### 6. [BAIXO] Lote 4 troca os pixels do `ball_status_bar.png` — efeito visual não descrito

- **Arquivo/linha (script):** `scripts/apply_lote4_battle_panels_18.py`,
  `ASSETS["graphics/battle_interface/ball_status_bar.png"]`
  (novo md5 `e80e5cb5…`, priors vanilla `72bfc61e…` e L2 `fb72f842…`).
- **Arquivo-alvo:** `graphics/battle_interface/ball_status_bar.png`
  (16 tiles, 128×8), usado como `gBattleInterface_BallStatusBarGfx`
  (`src/battle_interface.c:641`, sprite da barra de resumo no início da
  batalha) e como fonte da paleta `TAG_HEALTHBOX_PAL`.
- **O que está errado:** o docstring do lote 4 não diz qual é o efeito
  visível da troca: a barra de resumo do início da batalha passa a usar a
  arte `party_team_bar_128x8_l2.png` no lugar dos pixels vanilla. A **paleta
  não muda** — conferido por leitura de texto: o chunk PLTE embutido no
  base64 do lote 4 é byte-idêntico ao do arquivo L2 (mesmo prefixo
  `AAAAMFBMVEUAAADf8tAJFR8RIzAbNkMqW0k3hE5btGSX2oj/5gAlOEgZJzUel08ysekWZaTvy2h9wktm`),
  o mesmo das placas L2 e do `expbar.png` — então HP, EXP e o dourado da
  estrela (slot 9) não mudam de cor e o preflight da estrela (passo 111)
  passa. Falta só confirmar visualmente que a barra nova fica certa na tela
  de início de batalha.
- **Como reproduzir:** iniciar qualquer batalha e observar a barra de resumo
  (a faixa que desliza no início mostrando os Pokébolas do time).
- **Sugestão de correção:** nenhuma no código; incluir o efeito na
  documentação do lote 4 e conferir no teste visual do mGBA.
- **Severidade:** BAIXO.

---

## Verificado e OK

### Estrela shiny dentro da placa
- **Tiles livres — conferido no vanilla** (`src/battle_interface.c`):
  nick escreve tiles 1–7 e 9–15 (oponente) e 2–7 e 10–15 (jogador)
  (`UpdateNickInHealthbox`, via `TextIntoHealthboxObject`); "Lv" vai para o
  sprite direito (tiles 32/33/64/65, `UpdateLvlInHealthbox`); números de HP
  vão para tiles 20–22 (oponente simples) e 31 (jogador simples, corrente)
  (`UpdateHpTextInHealthbox`); ícones de status vão para 17–19 (oponente),
  26–28 (jogador simples) e 18–20 (jogador duplas)
  (`UpdateStatusIconInHealthbox`, adders `0x11/0x1A/0x12`). Os tiles da
  estrela (25 simples, 17 jogador duplas, 16 oponente duplas) não colidem com
  nenhum deles — as faixas citadas no script estão certas.
- **Geometria da ponta (achado 1 à parte):** jogador simples e duplas 24/24 px
  dentro da placa (bytes dos tiles originais conferidos); oponente duplas com
  1 px sobre a reentrância da borda esquerda, como o script admite.
- **HP baixo não apaga a estrela:** o preenchimento da placa é estático; só
  o sprite separado da barra muda de cor (verde/amarelo/vermelho, via
  `hpbar.4bpp`); a estrela só é reescrita em atualização de nick e persiste.
- **Selvagem e treinador:** o hook fica em `UpdateNickInHealthbox`, chamado
  para os dois lados via `UpdateHealthboxAttribute` — vale para selvagem e
  treinador, simples e duplas.
- **Party:** não muda na 1.7 (só batalha), como o script diz — a estrela da
  Party continua a da 1.6.5 (`src/party_menu.c`,
  `DisplayPartyPokemonNickname` carimba a estrela depois do apelido, layout
  Gen16 2×3, shiny, não-ovo).
- **Sumário:** não há estrela — por desenho, não regressão: o vanilla também
  não tem indicador de estrela no Sumário (só muda a paleta de fundo do
  retrato, `pokemon_summary_screen.c:2784/2799`), e a decisão do Edu na 1.6.5
  era "dourada, batalha + Party".
- **Safari:** seguro — `PrintSafariMonInfo` não chama `UpdateNickInHealthbox`;
  o hook nunca toca a placa do Safari.
- **Dois bugs latentes da cadeia 1.7 corrigidos pelo próprio script:**
  (a) a placa L2 moveu o canto do jogador para o tile 0 e o código antigo o
  apagava a cada nick (`CpuFill32(0, …)` no não-shiny); (b) o canto embutido
  da 1.6.5 (34 px) não era mais o certo nas simples (L2: 27 px). O script
  restaura o tile 0 certo por placa em toda atualização.
- **Pré-voo do passo 111 é satisfazível na ordem da cadeia:** marcador
  `EDU_SHINY_STAR_V165` 2× (passo 68), placas L2 (passo 89), `ball_status_bar`
  com PLTE L2 (passos 89 e 95 — PLTE idêntica, ver achado 6), PNGs de duplas
  intocados por todos os passos entre 89 e 111.

### Lotes de batalha (1–7, healthbox, expbar, icons, msgbox, ring, panels)
- **Ordem 88–98 respeitada e sem reescrita entre lotes:** cada script escreve
  arquivos distintos (grama `tall_grass/`, placas, `expbar.png`, ícones
  `graphics/types/`, `textbox_*.pal` + `b_win_msg_tiles.png`, anel
  `textbox.png` + `textbox_map.bin`, painéis + `text.pal` +
  `ball_status_bar.png`, terrenos `cave/`/`water/`/`building/`). A única
  sobreposição é deliberada e com prior conhecido: o lote 4 aceita como prior
  de `ball_status_bar.png` o conteúdo instalado pelo L2 (md5 `fb72f842…`).
- **Nenhum lote assume a placa antiga depois da estrela:** os lotes rodam
  antes da estrela (88–98 < 111) e a estrela só toca `src/battle_interface.c`,
  não os PNGs — nada quebra depois dela.
- **Paletas L2 consistentes:** `healthbox_*` (placas), `ball_status_bar.png`
  (L2 e lote 4) e `expbar.png` carregam o **mesmo chunk PLTE** (base64
  idêntico); slot 9 dourado `(255, 230, 0)`, slot 1 glifo `(223, 242, 208)`,
  slot 2 fill `(9, 21, 31)`, slots 13/14 do EXP `(50, 177, 233)` /
  `(22, 101, 164)` — os valores que o script do expbar exige. O `--check` do
  expbar (passo 90) valida a paleta antes do lote 4 trocar o arquivo.
- **Lote 4 — blit sem over-read:** janelas medidas no vanilla
  (`src/battle_bg.c`, tabela padrão): `B_WIN_MOVE_NAME_*` 8×2 tiles = 512 B
  = `move_window.4bpp` (64×16); `B_WIN_PP` e `B_WIN_PP_REMAINING` 4×2 = 256 B
  = `pp_window.4bpp` (32×16); `B_WIN_MOVE_TYPE` 8×2 = 512 B =
  `type_window.4bpp` (64×16). `size` do blit é exato para os 3 painéis.
- **Lote 4 — texto síncrono:** as 7 janelas dos painéis têm `speed = 0` nas
  duas tabelas (Normal e Arena), então `AddTextPrinter` renderiza tudo antes
  do blit; o blit só age nessas 7 janelas (`default: return`).
- **Lote 4 — `x = 0 → 2` completo:** as 6 janelas com `x = 0` são deslocadas
  (Normal + Arena, 2 ocorrências cada); `B_WIN_PP_REMAINING` já tinha `x = 2`
  nas duas tabelas, por isso ficou fora da lista — correto.
- **Lote 4 — E5 (`var == 3` = PP cheio) correto:** `GetCurrentPpToMaxPpState`
  (`src/battle_message.c:3077`) retorna 3 quando `maxPp == currentPp`. O
  branco `0x7FFF` substitui o cinza `(74, 74, 74)` do `text_pp.pal` no slot
  12 da paleta 5; o menu de ação usa `fgColor = 13`, então não é afetado
  pela troca do slot 12 (o rótulo "PP" e os números, ambos `fg 12`, mudam
  juntos — comportamento vanilla da cor por estado de PP).
- **Lote 3 — paletas do textbox:** `textbox_0/1.pal` novas são pré-requisito
  com md5 conferido pelo script do ring (passo 94); a paleta da placa
  (sprites, `ball_status_bar.gbapal`) não é afetada; a paleta 5 dos painéis
  (`text.pal`) também não.
- **Terrenos:** as 4 paletas novas têm 48 cores (3×16), igual às vanilla
  (`JASC-PAL … 48`); nenhum script toca `src/` nem arquivos de outro lote.
- **Regras gerais:** scripts com `replace_exact` + contagem exata de âncoras
  (fail-high), `md5` pré-validado por destino, idempotentes (no-op na
  2ª execução — a cadeia 1.7 re-aplica scripts da 1.6.5 nos passos 99–108);
  nenhum `TEXT_COLOR_BLACK` nem `COMPOUND_STRING` em nenhum script-alvo;
  nenhum símbolo/texto inventado (todos os assets têm md5/SHA de origem).

### R1 + speckles
- **Ordem:** ring passo 94 → speckles passo 110 — o speckles roda depois do
  ring, como exigido. Nada entre 94 e 110 toca `textbox_map.bin` (passos
  95–109: painéis, terrenos, title OAM, OWE, painel do time, ícones,
  balanceamento, settings, DexNav, Pike, textos `.inc`/`.h`).
- **Pré-condição do speckles satisfeita:** o ring instala exatamente o mapa
  md5 `d778ab4c…` que o speckles exige.
- **Speckles fora do texto:** só a linha 19 (base do anel, y 40–47) muda; as
  linhas de texto y 9–23 e 25–39 (janela 26×4, linhas 15–18 do mapa) não são
  tocadas. Aritmética do port conferida: speckles de cols 3,7,10,11,14,18,21
  → 3,7,10,11,18,22,25 (posições 1,5,8,9,16,20,23 — o layout do Jim).
- **Slots 33–53 não colidem com a moldura de paleta 1 (slots 18–26):** sem
  sobreposição. A janela `B_WIN_MSG` (26×4, cols 2–27/linhas 15–18,
  `baseBlock 0x0090`, 104 tiles `0x90–0xF7`) fica dentro do anel; o mapa novo
  referencia no máximo o tile 53; o interior (tile 10) é preenchimento liso
  antes e depois da 1ª mensagem.
- **Loader do lote 3 desnecessário:** o anel usa só tiles < `0x90`, já
  carregados por `LoadBattleTextboxAndBackground` / `LoadChosenBattleElement`
  (conforme o docstring do ring).

### Textos — item 10 (228 linhas)
- **Variáveis preservadas:** comparação por linha (awk) de `old` vs `new` —
  **0 divergências** em `{STR_VAR_1}`, `{STR_VAR_2}`, `{STR_VAR_3}` e
  `{PLAYER}` nas 228 linhas. `{KUN}` preservado nas falas de Match Call.
- **pt-BR sem acento no `new`:** 0 ocorrências de caracteres acentuados no
  campo novo das 228 linhas (só comentários/docstring do script têm acento).
- **Apprentice no TSV:** as 382 linhas `Apprentice*` de
  `translations_ptbr_full.tsv` estão traduzidas e com os conjuntos de
  variáveis EN = PT (verificação por awk, 0 divergências) — elas entram pela
  tradução v1.2 (passo 8, `apply_translation.py`, TSV completo), não pelo
  item 10.
- **Re-quebra:** o script re-quebra em linhas `.string` de no máximo 32
  caracteres em fronteira de palavra, preservando `\n`, `\p`, `\l` e `$`.

---

## Não verificado — precisa de execução (ou teste visual no mGBA)

- **Lote 2 / L2-L3 — PLTE de cada ícone == `.pal` do grupo:** afirmado nos
  docs de verificação do lote 2/L3 (`VERIFICACAO-LOTE2.md`,
  `VERIFICACAO-LOTE2-L3.md`), que **não estão neste workspace**. Por leitura
  de texto confirmei só que os ícones são 32×16 com PLTE de 16 cores e que
  as 3 `.pal` têm 16 cores. Se algum ícone divergir da `.pal` do grupo, ele
  renderiza com cores trocadas no Sumário/Pokédex — checar decodificando as
  PLTEs ou no teste visual.
- **Terrenos (lotes 1/5/6/7) — mapas em ordem VRAM (L9) e anims:** afirmado
  nos docs de verificação, ausentes aqui. Se a ordem estivesse errada, o
  terreno sairia embaralhado; se o `anim_map` referenciar tiles fora do
  `anim_tiles`, sai lixo animado. Checar no teste visual (grama, caverna,
  água, cidade).
- **Anel R1 — conteúdo vanilla dos slots 42–53:** o RELATORIO só afirma que
  33–41 eram branco sólido (índice 0) no vanilla. Se algum mapa vanilla fora
  das linhas 14–19 referenciar tiles 42–53, o anel corromperia essa janela.
  Checar varrendo o `textbox_map.bin` vanilla (só leitura, fora desta
  auditoria).
- **Visuais em geral:** sobrevivência da moldura dos painéis do lote 4,
  leitura do cinza/estrela na Party, barra do lote 4 no início da batalha,
  placas de duplas com a paleta nova — tudo pendente do teste do Edu no mGBA
  (fila visual da 1.7).

---

## Perguntas pendentes

1. **7 falas dos aprendizes — quais são?** O documento citado no recado do
   Muzi (`textos-16/DECISOES_PENDENTES.md`) **não existe neste workspace**
   (busca em `~/workspace` não achou; `v16-mega/` e `textos-16/` ausentes).
   O script do item 10 tem **0 linhas** de Apprentice e o TSV já traduz as
   382 linhas com variáveis preservadas — então as 7 não são tradução
   faltante, e sim uma decisão pendente que não consegui identificar. Edu /
   Muzi: mandar o `DECISOES_PENDENTES.md` (ou listar as 7 falas) para
   conferir se são as mesmas.
2. **Abas do PC — continua pendente.** Existe a especificação
   `work/repo/docs/SCRIPT_TEXTOS_GRUPO_E_PC_POKEMON_EMERALD_GENERATIONS.md`
   (opções do Grupo: VER RESUMO / TROCAR / DAR ITEM / TIRAR ITEM / SOLTAR /
   VOLTAR; opções do PC: DEPOSITAR / RETIRAR / MOVER / SOLTAR / VOLTAR;
   linhas de ajuda; nomes CAIXA 1–14), mas **nenhum script da cadeia e nem
   o TSV a aplicam**: o TSV não tem "VER RESUMO", "DAR ITEM", "TIRAR ITEM"
   nem as linhas de ajuda, e os scripts `party_swsh` / `pc_swsh_slice*` não
   contêm esses textos. Só os nomes das caixas estão cobertos (`gText_Box`
   "BOX" → "CAIXA", TSV linha 12704, aplicado no passo 8 — o nome vira
   "CAIXA N" automaticamente). Edu: aprova aplicar o spec (e com quais
   textos de ajuda), ou as abas ficam como estão?
3. **Estrela no Sumário?** Nunca existiu (nem no vanilla). Edu quer a
   estrela dourada também no Sumário, ou mantém só batalha + Party?
4. **Numeração dos passos:** a tarefa citava lotes 84–94 / textos 105 /
   speckles 106 / estrela 107; o workflow lido tem lotes 88–98 / textos 109 /
   speckles 110 / estrela 111 (Compile 132 confere). A ordem relativa é a
   mesma — só confirmar que a referência da tarefa usava outra versão do
   workflow.
5. **Placas de duplas:** redesenhar no tema escuro (como as simples) ou
   manter a arte antiga com a paleta nova (moldura verde)? (Ver achado 4.)
6. **Ponta da estrela 2 px (achado 1):** aceitar o artefato ou redesenhar a
   estrela em 6 linhas?
