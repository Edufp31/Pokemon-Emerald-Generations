# Auditoria estática — Frente C: fix dos 9 iniciais + bonecos do GameCorner (1.7)

- **Data:** 2026-12-09 ~21:00 BRT. **Autor:** Jim (subagente de auditoria).
- **Escopo:** 8 scripts da cadeia da 1.7 (ver §0), só leitura — nenhum script foi
  executado, nada foi compilado, nada foi alterado.
- **Referências:** recado `muzi-para-jim-2026-12-09-caca-bugs-17.md`; árvore vanilla
  pinada `work/upstream/` (Modern Emerald, commit ff218fc); repo `work/repo/`.
- **Evidência de CI:** a run #94 passou os passos 1–131 e falhou no 132 (compile,
  Blazikenite — fora desta frente, Muzi já corrige). Logo, os 8 scripts desta
  frente **aplicaram sem abortar** no commit `865f9d6`. Os achados abaixo são
  de lógica/conteúdo que o compile não pega, não de falha de aplicação.

## §0 — Numeração dos passos (para não confundir)

A tarefa fala em "passos 108–115". Isso é a contagem de **execuções de
script python** no workflow: o fix da Rota 103 é a 108ª invocação `python3`.
Na contagem de steps `- name:` do
`.github/workflows/build-reference.yml` os 8 são **112–119**; na UI do
GitHub (que soma o "Set up job") seriam 113–120. Ordem de execução:

| #python | #step | Script | Alvo principal |
|---|---|---|---|
| 108 | 112 | `apply_fix_rival_route103_starter165.py` | `data/maps/Route103/scripts.inc` |
| 109 | 113 | `apply_fix_lilycove_starter166.py` | `data/maps/LilycoveCity/scripts.inc` |
| 110 | 114 | `apply_fix_birchlab_trades_starter166.py` | Birch Lab `scripts.inc` + `include/constants/trade.h` + `src/data/trade.h` |
| 111 | 115 | `apply_fix_route104_starter166.py` | `data/maps/Route104/scripts.inc` |
| 112 | 116 | `apply_fix_route110_starter166.py` | `data/maps/Route110/scripts.inc` |
| 113 | 117 | `apply_fix_route119_starter166_v2.py` | `data/maps/Route119/scripts.inc` |
| 114 | 118 | `apply_fix_rustboro_starter166.py` | `data/maps/RustboroCity/scripts.inc` |
| 115 | 119 | `apply_fix_gamecorner_doll_starter166.py` | GameCorner `scripts.inc` + 11 arquivos de decor/gfx + 4 assets |

**Ordem dos 9 iniciais confirmada na fonte** (`apply_generations.py`, passo 5,
tabela `sStarterMon`): 0=Bulbasaur, 1=Charmander, 2=Squirtle, 3=Chikorita,
4=Cyndaquil, 5=Totodile, 6=Treecko, 7=Torchic, 8=Mudkip. Todos os 8 scripts
assumem exatamente essa ordem — conferido. (Atenção: as citações
"starter_choose.c:209-222" nos 8 scripts descrevem o estado **pós-`apply_generations.py`**,
não o vanilla pinado, onde `sStarterMon` tem só os 3 de Hoenn.)

---

## Achados

### 1. [CRÍTICO] Birch Lab, troca 1: fall-through do `BrendanStarterMudkip1` executa uma SEGUNDA troca fantasma (May/Bulbasaur) — e se o jogador recusar, a troca 1 nunca mais completa

- **Script:** `scripts/apply_fix_birchlab_trades_starter166.py`, linhas 238–256
  (`_labels_anchor`, `_labels_after`) e 363–364 (a inserção).
- **Alvo:** `data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc`,
  linhas 686–692 do vanilla (bloco `BrendanStarterMudkip1`, sem `goto`, cai
  em `ChoseTradeMon` na linha 692) e o ponto de inserção logo depois dele.
- **O que está errado:** o script insere os 12 rótulos novos de cada troca
  **imediatamente após** o bloco `BrendanStarterMudkip` (`anchor + "\n" +
  _labels_after(trade)`). No vanilla isso era seguro porque o bloco do
  Brendan/Mudkip caía direto em `ChoseTradeMon` — a docstring do próprio
  script registra isso ("comportamento idêntico ao goto"). Depois da
  inserção, o fall-through cai no **primeiro rótulo novo**,
  `MayStarterBulbasaur1`, que executa `setvar VAR_0x8008,
  INGAME_TRADE_TORCHIC_MAY_BULBASAUR` + `call DoTrade1` — uma segunda
  troca completa, pedindo um Bulbasaur e oferecendo um Torchic. O mesmo
  vale para a troca 2 (`BrendanStarterMudkip2`, linhas 751–755 do vanilla,
  também sem `goto`, cai em `MayStarterBulbasaur2` → `DoTrade2` oferece
  MUDKIP pedindo BULBASAUR).
- **Quem é afetado:** só jogadora mulher (rival Brendan, via
  `checkplayergender` → `FEMALE` → `BrendanStarter`) que escolheu **Mudkip
  (índice 8)** — 1 das 18 combinações sexo × inicial por troca. Os outros
  11 rótulos antigos todos terminam com `goto ChoseTradeMon(2)`; só os
  dois do Brendan/Mudkip não têm o `goto`.
- **Como reproduzir (troca 1):** jogadora mulher, inicial Mudkip, pós-jogo,
  falar com o Brendan no Lab com um Mudkip na party (de preferência sem
  nenhum Bulbasaur). Aceitar a troca 1: o jogo troca o Mudkip por um
  Treecko e mostra "PleaseBeGoodToMyMudkip"; em seguida, **sem voltar ao
  mapa**, abre de novo o diálogo de troca (`Text_IllTradeIfYouWant`,
  "If you bring me a {STR_VAR_1}..." — agora pedindo Bulbasaur e
  oferecendo Torchic). O caminho normal do jogador (não tem Bulbasaur):
  responder NÃO → `DeclineTrade` (linhas 954–957 do vanilla: msgbox +
  `release` + `end`, **sem setar flag**); ou responder SIM e escolher
  outro mon → `NotRequestedMon` (linhas 959–962, idem, sem flag).
  Resultado: o **Mudkip já foi entregue** na primeira troca, mas
  `FLAG_RIVAL_TRADE_1_COMPLETED` **nunca é setada** (só `ChoseTradeMon`
  a seta). Na próxima fala, `RivalPostGame` oferece a troca 1 de novo,
  pedindo outro Mudkip — que o jogador não tem mais como obter (só
  cruzando um Mudkip com Ditto, e ele acabou de entregar o único).
  **Troca 1 travada para sempre; por consequência, troca 2 e a missão
  de presentes Kanto (`RivalGiveKantoMons`, que exige
  `FLAG_RIVAL_TRADE_2_COMPLETED`) também ficam inalcançáveis.** Se, ao
  contrário, a jogadora tiver um Bulbasaur e aceitar a troca fantasma,
  ela ganha um Torchic extra por um Bulbasaur — e a troca 2 depois
  oferece Torchic de novo (duplicata do mesmo oferecido).
- **Sugestão de correção:** antes (ou junto) de inserir os rótulos novos,
  adicionar o `goto ChoseTradeMon` / `goto ChoseTradeMon2` que falta no
  fim dos blocos `BrendanStarterMudkip1` e `BrendanStarterMudkip2`
  (ou, alternativamente, mudar o ponto de inserção para **depois** de
  `ChoseTradeMon(2)`). Corrigir nos dois blocos; qualquer uma das duas
  formas resolve. Recomendado: o `goto` explícito, porque deixa o
  fall-through impossível mesmo se a ordem dos rótulos mudar de novo.
- **Severidade: CRÍTICO** (perda de Pokémon único + travamento permanente
  de conteúdo pós-jogo numa combinação jogável).

### 2. [CRÍTICO] Birch Lab, troca 2: o mesmo fall-through (Brendan/Mudkip) trava a flag da troca 2 e os presentes Kanto

- **Script:** `scripts/apply_fix_birchlab_trades_starter166.py`, linhas
  238–256 e 363–364 (mesmo mecanismo do achado 1, `trade=2`).
- **Alvo:** `data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc`,
  linhas 751–755 do vanilla (`BrendanStarterMudkip2`, sem `goto`, cai em
  `ChoseTradeMon2` na linha 755).
- **O que está errado:** após a troca 2 legítima (oferece TORCHIC, pede
  MUDKIP — 2º exemplar), a execução cai em `MayStarterBulbasaur2`:
  `setvar INGAME_TRADE_MUDKIP_MAY_BULBASAUR` + `call DoTrade2` (oferece
  MUDKIP, pede BULBASAUR). Recusar ou errar o mon → `DeclineTrade` /
  `NotRequestedMon` → `end` sem setar `FLAG_RIVAL_TRADE_2_COMPLETED`.
- **Como reproduzir:** jogadora mulher, inicial Mudkip, com um 2º Mudkip
  (cruzado antes da troca 1, como o vanilla exige). Completar a troca 2 e
  recusar a troca fantasma seguinte. Resultado: a troca 2 é dada como não
  feita; `RivalPostGame` volta a oferecer a troca 2 (pedindo um 3º
  Mudkip); e `RivalGiveKantoMons` (presentes Bulbasaur/Charmander/
  Squirtle por missões) nunca abre, porque exige a flag 2.
- **Sugestão de correção:** mesma do achado 1 — `goto
  ChoseTradeMon2` no fim de `BrendanStarterMudkip2` (ou mudar o ponto
  de inserção). Ideal corrigir 1 e 2 juntos, no mesmo patch.
- **Severidade: CRÍTICO** (mesmo padrão, segunda trava permanente).

### 3. [ALTO] Petalburg City (Centro Pokémon 1F): a dica de tipo do inicial não existe para os índices 3–8 — nenhum dos 8 scripts cobre

- **Script:** nenhum (evento esquecido; fora dos 8 arquivos da frente).
- **Alvo:** `data/maps/PetalburgCity_PokemonCenter_1F/scripts.inc`,
  linhas 37–56 do vanilla (`SayStarterTypeInfo`).
- **O que está errado:** `SayStarterTypeInfo` só tem
  `call_if_eq VAR_STARTER_MON, 0 → SayTreeckoType`,
  `1 → SayTorchicType`, `2 → SayMudkipType`. Com inicial 3–8 nenhum
  `call_if_eq` casa: a mulher diz o texto genérico
  (`Text_ManyTypesOfPokemon`, "There are many types…") e depois…
  nada — o `IsStarterInParty` (via `GetStarterPokemon`, já com 9
  entradas pelo passo 5) retorna TRUE, o script entra em
  `SayStarterTypeInfo`, não chama nada e dá `release`/`end`. A fala
  promete um exemplo ("For example, your X is a Y type") que nunca
  vem, em 6 dos 9 iniciais. Não é crash nem softlock, é conteúdo
  ausente num diálogo que existe justamente para ensinar tipos.
- **Como reproduzir:** escolher Chikorita, Cyndaquil, Totodile,
  Bulbasaur, Charmander ou Squirtle; ir ao Centro Pokémon de Petalburg
  com o inicial na party; falar com a mulher (NPC que explica tipos).
  Com Treecko/Torchic/Mudkip ela dá a dica; com os outros 6, só o
  texto genérico.
- **Sugestão de correção:** novo script (ou extensão desta frente)
  acrescentando 6 `call_if_eq` (3–8) + 6 blocos `Say*Type` + 6 textos,
  reaproveitando o modelo por tipo: grama (Bulbasaur/Chikorita →
  texto do Treecko), fogo (Charmander/Cyndaquil → texto do Torchic),
  água (Squirtle/Totodile → texto do Mudkip), trocando só o nome da
  espécie. Textos em pt-BR sem acento, como o restante.
- **Severidade: ALTO** (visível em 6/9 playthroughs, promessa de
  conteúdo não cumprida, correção trivial e de baixo risco).

### 4. [MÉDIO] GameCorner: os bonecos novos de Kanto (121–123) não estão em nenhuma loja — 8 dos 9 bonecos são inalcançáveis por save

- **Script:** `scripts/apply_fix_gamecorner_doll_starter166.py` — cria as
  constantes, entradas e gfx dos 3 bonecos, mas não toca em nenhuma
  lista de loja.
- **Alvo:** `src/data/battle_frontier/battle_frontier_exchange_corner.h`
  (listas `sFrontierExchangeCorner_Decor1`/`Decor2`) — os bonecos de
  Johto (80–82) estão em `Decor1`; os de Hoenn (88–90) e os novos de
  Kanto (121–123) não estão em lista nenhuma.
- **O que está errado:** a menina do GameCorner entrega **um** boneco por
  save — o do inicial escolhido — e depois `FLAG_RECEIVED_STARTER_DOLL`
  (0xE2) bloqueia qualquer outra entrega. Os outros 8 bonecos passam a
  existir como decoração (constante + `gDecorations` + gfx + paleta),
  mas nada no jogo os concede ou vende. Para Johto existe o fallback
  do Exchange Corner (BP); para Kanto, nem isso. O `.price = 3000` das
  3 entradas novas (igual ao dos outros bonecos de inicial) não tem
  efeito sem uma loja que as venda. É coerente com o vanilla para
  Hoenn (Treecko/Torchic/Mudkip também só vinham da menina), mas a
  frente cria 9 bonecos e só 1 é obtível — e o script não registra
  essa decisão.
- **Como reproduzir:** jogar com qualquer inicial, pegar o boneco da
  menina, depois procurar os outros 8 bonecos no Exchange Corner da
  Battle Frontier e em qualquer loja: Bulbasaur/Charmander/Squirtle
  Doll não aparecem em lugar nenhum.
- **Sugestão de correção:** decisão do Edu — ou adicionar os 3 bonecos
  de Kanto a `sFrontierExchangeCorner_Decor1` (mesmo BP dos de Johto;
  preço em BP a confirmar — o script cita 40 BP sem apontar a tabela),
  ou registrar explicitamente que só o boneco do inicial é obtível
  por design (opção B). Se for para a loja, verificar também o
  `Decor1Descriptions` correspondente em `field_specials.c`.
- **Severidade: MÉDIO** (conteúdo morto, não quebra nada; precisa de
  decisão de design).

### 5. [MÉDIO] Fragilidade dos `BEFORE_MD5`: todos os 8 scripts validam contra o estado pós-tradução/pós-item-10, não contra o vanilla — qualquer mudança no TSV/renderer aborta o passo no meio da cadeia

- **Scripts:** todos os 8 (ex.: `apply_fix_rival_route103_starter165.py:90`,
  `BEFORE_MD5 = "5877e888…"`, contra md5 do vanilla
  `96f52fee…`; idem Lilycove, Birch Lab `scripts.inc`, Route 104/110/119,
  Rustboro e GameCorner `scripts.inc`; `src/data/trade.h` e
  `src/data/decoration/header.h`/`description.h` também divergem do
  vanilla. Só `include/constants/trade.h` e 9 dos 12 arquivos do
  GameCorner batem com o vanilla).
- **O que está errado:** não é um bug atual — a CI #94 passou os passos
  1–131, então os md5 estavam certos no commit `865f9d6`. Mas a
  validação é frágil por construção: os arquivos-alvo já foram
  reescritos pela tradução (passo 8) e pelo item 10 (passo 109), e o
  fail-high aborta o passo inteiro sem escrever nada se um único md5
  divergir. Isso **já mordeu uma vez nesta mesma frente**: a v1 da
  Rota 119 falhou na CI (run 48425713881, passo 118) porque o
  `BEFORE_MD5` dela descrevia o estado local, não o da CI — só a
  quebra de linha de um `.string` diferia (ver achado 7).
- **Como reproduzir:** alterar qualquer linha do TSV de tradução que
  toque um dos mapas da frente (ou o renderer de `apply_translation.py`,
  `MAX_LINE = 30`) e rodar a cadeia: o passo correspondente aborta
  com "conteúdo inesperado" antes de escrever.
- **Sugestão de correção:** nenhuma correção urgente; como processo,
  medir os `BEFORE_MD5` sempre a partir de uma reprodução da cadeia
  (como foi feito para a v2 da Rota 119) e, numa revisão futura,
  considerar validar por âncora em vez de md5 de arquivo inteiro nos
  scripts de `.inc` (o md5 inteiro é o que torna a tradução um
  pré-requisito silencioso).
- **Severidade: MÉDIO** (risco de processo, já demonstrado; hoje verde
  na CI #94).

### 6. [BAIXO] GameCorner: "BONECO CHARMAN" (14 caracteres) quando "BONECO CHARMAND" (15) caberia — truncado uma letra além do necessário

- **Script:** `scripts/apply_fix_gamecorner_doll_starter166.py`, linha 237
  (`_header_entry("DECOR_CHARMANDER_DOLL", "BONECO CHARMAN", …)`); a
  docstring (linhas 48–51) diz que os nomes foram "truncados para
  15 cada", mas "BONECO CHARMAN" tem 14.
- **Alvo:** `src/data/decoration/header.h`, entrada `[DECOR_CHARMANDER_DOLL]`
  (`.name`, campo `u8 name[16]`, máx. 15 + `\0`).
- **O que está errado:** o padrão dos outros bonecos é truncar a espécie
  em 8 letras: "BONECO BULBASAU" (15), "BONECO CHIKORIT" (15),
  "BONECO CYNDAQUI" (15). Para Charmander, 8 letras dariam "BONECO
  CHARMAND" (15, cabe exato); o script usou 7 letras ("CHARMAN", 14).
  Só cosmético — o nome aparece truncado no menu da base secreta/PC.
- **Sugestão de correção:** trocar para `"BONECO CHARMAND"`.
- **Severidade: BAIXO.**

### 7. [BAIXO] Rota 119 v1 morta em `scripts/` com `BEFORE_MD5` de um estado que a CI nunca produz

- **Script:** `scripts/apply_fix_route119_starter166.py` (v1) vs
  `apply_fix_route119_starter166_v2.py` (v2, em uso).
- **Alvo:** workflow `.github/workflows/build-reference.yml`, linha 535 —
  só a v2 é chamada; a v1 não é referenciada em lugar nenhum.
- **O que está errado:** o `diff` v1↔v2 mostra que só mudam a docstring e
  os dois md5 (`BEFORE 02c40c43… → 1501ed22…`, `AFTER b43f2e87… →
  15afe93a…`); a v2 cobre exatamente o que a v1 cobria (mesmas âncoras,
  mesmos 12 `case`). A v1 fica como arquivo morto com um `BEFORE_MD5`
  que abortaria se alguém a recolocasse no workflow — o estado que
  ele descreve (TSV antigo com "VOAR") não existe mais no repo.
- **Sugestão de correção:** remover a v1 de `scripts/` (ou renomear
  para `*.py.bak` fora do diretório de scripts) e deixar só a v2.
- **Severidade: BAIXO.**

### 8. [BAIXO] `include/constants/vars.h:53` — comentário desatualizado ("0=Treecko, 1=Torchic, 2=Mudkip")

- **Script:** nenhum (o comentário não foi atualizado por nenhum passo
  da cadeia, nem pelo passo 5 que criou os 9 iniciais).
- **Alvo:** `upstream/include/constants/vars.h:53`,
  `#define VAR_STARTER_MON 0x4023 // 0=Treecko, 1=Torchic, 2=Mudkip`.
- **O que está errado:** só o comentário — o valor e o uso estão certos.
  Quem ler o header para auditar os índices 0–8 vai achar que ainda
  são só 3.
- **Sugestão de correção:** atualizar para
  `// 0=Bulbasaur, 1=Charmander, 2=Squirtle, 3=Chikorita, 4=Cyndaquil,
  5=Totodile, 6=Treecko, 7=Torchic, 8=Mudkip`.
- **Severidade: BAIXO.**

### 9. [BAIXO] GameCorner: a menina diz "tenho BONECAS iguais", mas o item se chama "BONECO …" (origem: TSV de tradução, fora dos 8 scripts)

- **Script:** nenhum dos 8 — vem de `scripts/translations_ptbr_full.tsv`,
  linha 2622 (`Text_GotTwoOfSameDollWantOne`: "Eu cometi um erro e agora
  tenho BONECAS iguais. / Voce quer uma?").
- **Alvo:** `data/maps/MauvilleCity_GameCorner/scripts.inc`, texto
  `MauvilleCity_GameCorner_Text_GotTwoOfSameDollWantOne`.
- **O que está errado:** inconsistência de gênero entre a fala ("BONECAS")
  e o nome do item entregue ("BONECO BULBASAUR" etc., e "BONECO TREECKO"
  nos existentes). Só texto; não quebra nada.
- **Sugestão de correção:** uniformizar no TSV para "BONECOS iguais"
  (ou manter "BONECAS" e aceitar como coloquial — decisão de texto).
- **Severidade: BAIXO.**

---

## Verificado e OK

- **Cobertura total dos switches:** os 17 `switch VAR_STARTER_MON` do
  upstream (2 Rota 103, 2 Lilycove, 4 Birch Lab, 2 Rota 104, 2 Rota 110,
  2 Rota 119, 2 Rustboro, 1 GameCorner) são todos cobertos pelos 8
  scripts — nenhum switch 0–2 sobra. Todas as 9 combinações jogador ×
  rival (×2 rivais) casam um `case`.
- **Mapeamento por vantagem conferido nas parties:** amostragem em
  `src/data/trainer_parties.h` bate com o que os scripts afirmam —
  Rota 103 (Lv5: Torchic/Mudkip/Treecko), Rota 104 e Rustboro (Spoink
  Lv13 + inicial Lv15; as duas rotas usam os mesmos treinadores
  `TRAINER_*_RUSTBORO_*`, comportamento do vanilla), Rota 110 (Spoink
  20, apoio 18, evoluído 22: Combusken/Marshtomp/Grovyle), Rota 119
  (Grumpig 34, Kecleon 33, apoio 33, evoluído 35), Lilycove (Kecleon 36,
  Grumpig 37, apoios 36, evoluído 38: Blaziken/Swampert/Sceptile). Em
  todos, o rival fica com o inicial de vantagem sobre o do jogador
  (grama→fogo, fogo→água, água→grama). As ressalvas dos scripts
  procedem e são do vanilla: apoios Lv18 da Rota 110 são
  desfavorecidos contra o inicial do jogador, e os 4 apoios de
  Lilycove variam por sufixo — nada a corrigir.
- **Textos da rival:** os textos de desafio/derrota das 6 rotas são
  genéricos (um texto por rival, sem nome de espécie) — nenhum cita o
  inicial errado. Verificado na Rota 103 (`MayRoute103Pokemon`,
  `MayLetsBattle`, `MayDefeated`) e por busca de nomes de espécie nos
  `.string` dos 6 mapas (zero ocorrências).
- **Birch Lab — trocas 19–42:** IDs sequenciais 19–42 sem colisão
  (LOUDRED é o último, 18; nenhum outro script usa esses IDs); a
  geração (`NEW_TRADES`: por inicial 0–5, troca 1 antes da 2, May
  antes de Brendan) bate com as constantes e com os rótulos gerados;
  oferecido/pedido conferem com a tabela por tipo (grama→Torchic/
  Mudkip, fogo→Mudkip/Treecko, água→Treecko/Torchic; pedido = inicial
  do jogador) e com as 12 entradas de Hoenn existentes (ex.:
  `INGAME_TRADE_TORCHIC_MAY_TREECKO` oferece Torchic e pede Treecko);
  o template copiado é fiel (`ivs` por espécie oferecida, `otId`
  42424, `conditions {5,5,5,30,5}`, `personality 0x7F`, `sheen` 10,
  `otName` MAY/BRENDAN, `otGender` FEMALE/MALE — conferido contra a
  entrada existente); os 6 textos novos seguem o template dos 3
  existentes e respeitam o limite de 30 caracteres por `.string`
  (mesma regra do renderer de tradução, `MAX_LINE = 30`); os 4
  switches ganham `release` + `end` após os cases (fecha o
  fall-through entre os switches da troca 1 e 2, que era o problema
  1b documentado). Âncoras `TEXT_ANCHOR` (Torchic) e `DATA_ANCHOR`
  (Loudred) conferem com o estado pós-tradução (TSV linhas 2471–2473
  + re-wrap do renderer em 30 colunas).
- **GameCorner — cases e Give blocks:** re-apontamento 0/1/2 correto
  (Bulbasaur/Charmander/Squirtle em vez de Treecko/Torchic/Mudkip) e
  acréscimo 3–8 correto (Chikorita/Cyndaquil/Totodile/Treecko/Torchic/
  Mudkip); os 6 blocos `Give*Doll` novos seguem o formato exato dos 3
  existentes (`bufferdecorationname` → `checkdecorspace` →
  `NoRoomForStarterDoll` → `givedecoration` → `setflag
  FLAG_RECEIVED_STARTER_DOLL` → `ReceivedStarterDoll`).
- **GameCorner — IDs e tabelas:** DECOR 121–123 livres (último era
  Registeel 120, `NUM_DECORATIONS` 120→123); `OBJ_EVENT_GFX` 260/261
  livres (último Espeon 259, `NUM_OBJ_EVENT_GFX` 300); tags de paleta
  0x1136/0x1137 livres (última Deoxys Speed 0x1135); bonecos de Johto
  existem (DECOR 80/81/82); sprite do Squirtle existe
  (`OBJ_EVENT_GFX_UNUSED_SQUIRTLE_DOLL` 78, com gfx_info, pic e
  pic-table) e **a PLTE dele é byte-idêntica à `npc_1.pal`** (16/16
  cores) — o reuso do `PALSLOT_NPC_1` está certo. Todas as tabelas
  terminadas em Registeel foram estendidas (constants, tiles, header,
  description, icon); os usos de `NUM_DECORATIONS` são só checagens
  de limite (`decoration.c`, `secret_base.c`, `trader.c`). Nomes cabem
  em `name[16]` (máx. 15); preço 3000 igual ao dos outros bonecos de
  inicial; ícones `{NULL, NULL}` iguais aos de todos os bonecos
  pequenos; descrições "Um boneco de X." no mesmo formato das
  existentes. As 16 âncoras de texto do script ocorrem 1× no vanilla.
- **GameCorner — assets:** os 4 arquivos em
  `assets/edu_gamecorner_dolls/` têm md5 exatamente iguais aos do
  script (bulbasaur png `e64d9842…`, pal `de912c3a…`; charmander png
  `cb18d852…`, pal `9265f3e4…`); PNGs 16×16 4-bit colormap; `.pal`
  JASC-PAL de 16 cores; a PLTE de cada PNG é idêntica ao `.pal`
  correspondente (validação que o próprio script faz). Ressalva do
  script sobre a arte (render 3D suave, não pixel art) procede e não
  é bloqueador.
- **Rota 119 v2:** o `diff` v1↔v2 mostra que só mudam docstring e md5;
  a v2 cobre exatamente o que a v1 cobria; o workflow só chama a v2
  (linha 535).
- **Consistência entre os 8 scripts / ordem 108–115:** nenhum script
  reescreve a saída de outro; arquivos-alvo distintos, exceto o Birch
  Lab `scripts.inc`, que também é tocado antes por `dexnav` (passo
  107, insere chamada por volta das linhas 570–578) e `enhanced_link`
  (insere `ChooseJohtoStarter`) — regiões e rótulos diferentes dos
  da troca, sem sobreposição de âncoras; tradução (passo 8) e item 10
  (passo 109, só 2 linhas da Rota 119) rodam antes e os md5 da frente
  já os incorporam (CI #94 passou). Sem colisões de IDs com nenhum
  outro script do repo (tags, gfx, decor, trades verificados por
  busca em `scripts/`).
- **Regras gerais:** nenhum `TEXT_COLOR_BLACK` nem `COMPOUND_STRING`
  nos 8 scripts; nenhum símbolo inventado (todas as constantes,
  flags, rótulos e textos novos referenciam símbolos existentes ou
  criados pelo próprio script); textos novos em pt-BR sem acento;
  nomes de Pokémon em inglês; fail-high + idempotência (md5 ANTES/
  DEPOIS + âncoras 1× + no-op) presentes nos 8.

## Perguntas pendentes

1. **Edu:** os bonecos de Kanto (e os de Hoenn) entram no Exchange
   Corner da Battle Frontier por BP, ou fica só o boneco do inicial
   via menina do GameCorner (achado 4)? Se entrar, qual o preço em BP
   (o script cita 40 BP para os de Johto sem apontar a tabela — não
   conferi o valor)?
2. **Edu/Muzi:** confirmar o achado 1–2 (fall-through do
   Brendan/Mudkip) e onde corrigir: `goto` explícito nos dois blocos
   do Brendan/Mudkip, ou mudar o ponto de inserção dos rótulos novos
   para depois de `ChoseTradeMon(2)`?
3. **Edu:** aprova a correção do achado 3 (6 dicas de tipo em
   Petalburg, reaproveitando os 3 textos por tipo com o nome da
   espécie trocado)?
4. **Muzi:** o `BEFORE_MD5` da v1 da Rota 119 pode ser apagado junto
   com o arquivo (achado 7), ou a v1 fica guardada por algum motivo?
5. **Não verificado — precisa de execução:** md5 DEPOIS dos 8 scripts;
   teste em jogo (mGBA) de todos os achados; renderização visual dos
   bonecos de Kanto no jogo (a paleta própria por tag depende de
   `CreateObjectGraphicsSprite` carregar por tag — o script cita o
   precedente de Mewtwo/Jirachi/Celebi, não conferi em execução);
   leitura do cinza/contraste dos bonecos na base secreta.
6. **Observação fora da frente (só registro):**
   `apply_edu_dexnav_give_starter_16.py` aparece duas vezes no
   workflow (linhas 367 e 495) — verificar se é intencional (o script
   é idempotente, então a 2ª seria no-op, mas vale confirmar).
