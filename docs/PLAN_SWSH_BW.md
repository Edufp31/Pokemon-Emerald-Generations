# Plano — Menus Sword/Shield + Batalha Black/White + Configurações de início

Data: 2026-12-08. Plano e Fatia 1 prontos; **nada commitado**.
Pedido do Eduardo (2026-12-08 11:03 BRT): menus estilo Sword/Shield
(Bolsa, Grupo/Party, Resumo, PC, caixas de mensagem) e interface de
batalha estilo Black/White. Referências: imagem da Party SwSh enviada
por ele, prints do Pokémon Journey (Strey, FireRed, v1.0.3) e o
PKMN-World (doador dos ports).

Base: Modern Emerald fixado `ff218fcf…` (mecânicas 100% Gen III).
Doador: montmoguri/pokeemerald-expansion (suite SwSh) e
mudskipper13/pokeemerald (BW Battle UI), via PKMN-World 1.16.4 dev.
**Todo item é um port, não um interruptor de config** — o expansion
tem `include/config/` com dezenas de arquivos; o Modern Emerald não
tem esse sistema. Ordem: uma tela por vez, com CI e teste no mGBA
entre cada uma. Não tocar menu principal, título, inicial, tradução
nem fundos de batalha (outro agente está com o menu principal v1.1).

## 1. Party SwSh — Fatia 1 PRONTA (v1.2 proposta)

- **Entregável:** `scripts/apply_edu_party_swsh.py` + workflow v1.2 +
  docs. Ver `PARTY_SWSH_V1.2.md` e `PREPARE_V12.md`.
- **Conteúdo:** tema visual sobre o menu vanilla — fundo diagonal
  vermelha + Pokébola, paletas 1-2 remapeadas. Lógica, save e fluxo
  intactos. Arte gerada pelo script, sem arquivo doador.
- **Fatia 2 (depois):** port completo do layout doador
  (`src/swsh_party_menu.c`, 10.898 linhas na branch `swsh_party_menu`
  do montmoguri, + `comfy_anim` + 17 arquivos em
  `graphics/party_menu/swsh/`): lista à esquerda, sprite grande à
  direita, painel de golpes/habilidade em batalha, animações idle,
  acesso ao PC pela party (tecla R). Estimativa 1-2 semanas de port
  (o doador é expansion 1.15.0/1.16.2; o Modern Emerald não tem o
  sistema de config nem `comfy_anim`). Depende do diff Modern vs
  expansion. Atenção: o seletor de iniciais usa telas de escolha de
  Pokémon — coordenar para não mexer nas duas ao mesmo tempo.
- **Save:** nenhum impacto (Fatia 1 e 2). **ROM/VRAM:** Fatia 1
  desprezível (2 arquivos); Fatia 2 soma tileset + `comfy_anim` +
  fontes — conferir antes de prometer junto com os demais.

## 2. Bolsa SwSh

- **Doador:** branch `swsh_item_menu` do montmoguri (mesma suite).
  **NÃO copiar a Bolsa do Azure Emerald** — o Eduardo confirmou que
  ela é igual à nossa Bolsa atual (base Modern Emerald).
- **O que muda:** `src/item_menu.c` é substituído por
  `src/swsh_item_menu.c` (+ `comfy_anim`, fontes SwSh,
  `graphics/bag/swsh/`). Fundo rolante, info de TM/HM e berry, ações
  Usar/Dar dentro da Bolsa, barra de HP durante o uso, uso direto em
  batalha. A Bolsa clássica some — regressão ampla (campo, batalha,
  tutores).
- **pt-BR:** todos os textos da Bolsa nova chegam em inglês; traduzir
  sem acento e testar largura (nomes de itens já traduzidos na v0.8).
- **Save:** nenhum (só apresentação), mas capacidade (60 pilhas, 99
  key items no PKMN-World) e itens novos do Generations precisam de
  ícone/descrição. **Dificuldade:** difícil, 1-2 semanas.
- **Ordem:** depois da Party Fatia 2 (compartilham `comfy_anim` e
  fontes — fazer juntas o que for compartilhado, mas commitar uma por
  vez).

## 3. Resumo (Summary) SwSh

- **Doador:** branch `swsh_summary_screen` do montmoguri, baseada no
  BW Summary do RavePossum. Duas camadas: (a) barata, sobre o summary
  vanilla — cores de nature nos stats, notas de IV (A–S) e EVs,
  renomear (configs do expansion `P_SUMMARY_SCREEN_*`); (b) suite SwSh
  completa (`src/swsh_summary_screen.c`).
- **Ordem sugerida:** camada (a) antes ou junto com a Party Fatia 2
  (é a "fatia barata do summary" da Fase 1 que ficou pendente depois
  da roda de key items); suite completa depois da Bolsa.
- **Atenção:** o relearner expõe golpes de level-up/TM/tutor — respeitar
  "nomes de golpes em inglês, resto pt-BR" e learnsets Gen I–III.
  Mostrar IV/EV é compatível com o projeto (desafio por IA/moveset,
  não por grinding escondido). **Save:** nenhum. **Dificuldade:**
  média (3-5 dias) a camada (a); difícil (1-2 semanas) a suite.

## 4. PC SwSh

- **Doador:** branch `swsh_storage_system` do montmoguri
  (`src/swsh_storage_system.c`, `graphics/pokemon_storage/swsh/`).
  Substitui `src/pokemon_storage_system.c` (10.056 linhas na nossa
  base). Ordenação de boxes, paginação L/R, wallpapers, escolha de
  Pokémon do PC em tutores/trocas.
- **Risco maior do pacote:** é o sistema que guarda os 386 Pokémon —
  bug aqui perde save. Compatibilidade de save com boxes das versões
  anteriores precisa de teste explícito. **Save:** declarar quebra se
  mudar layout; se não mudar, declarar explicitamente que não muda.
- **Dificuldade:** difícil, 1-2 semanas. **Ordem:** depois de
  Bag/Party/Summary (é o último da suite SwSh).

## 5. Caixas de mensagem SwSh

- **Doador:** branch `swsh_message_box` do montmoguri (requer
  expansion 1.14.0; para name box, ver tutorial do mudskipper).
  Inclui o popup de nome de mapa Gen 8 (`OW_POPUP_GENERATION` GEN_8).
- **O que muda:** `textbox.png`, fontes e o desenho das janelas de
  texto do jogo inteiro — é a tela com mais texto do jogo, então a
  tradução pt-BR (13.947 strings, v0.8) precisa ser re-testada em
  largura nas janelas novas, que são mais estreitas.
- **Ordem:** junto com a suite (compartilha fontes SwSh); pode entrar
  como fatia pequena junto à Party Fatia 2 ou à Bolsa. **Save:**
  nenhum. **Dificuldade:** média.

## 6. Batalha Black/White — VEREDITO DE LICENÇA

- **Doador:** `mudskipper13/pokeemerald`, branch `feature/bwBattleUI`
  (commit `b798929811ec7d070616c7ef47e46cfc6a7f1501`, para expansion
  1.15.3+). Demake original da UI de BW1, código + arte + fontes com
  contorno, feito publicamente para o expansion.
- **Veredito (lido no CREDITS.md do PKMN-World, master, 2026-12-08):**
  *"The pinned donor tree has **no explicit standalone license found**
  for this component. The author's public feature listing documents its
  provenance; no blanket MIT/CC license is claimed."* Ou seja: **não
  há licença formal; há proveniência pública e o autor publica a
  branch para reuso pela comunidade**. O projeto pode usar com crédito
  a **Mudskip / mudskipper13** (e RHH/pret), como projeto de fã não
  comercial, sem venda — a página do autor diz *"NONE OF MY WORKS WILL
  EVER BE USED FOR SALE OR PROFIT!"*. Risco residual existe (sem
  licença escrita); se o Eduardo quiser risco zero, a alternativa
  segura é a **fatia visual**: redesenhar só healthboxes, textbox e
  caixa de comando no estilo BW sobre o motor vanilla, sem copiar o
  código do doador.
- **Referência exata (prints do Journey):** Petilil vs Pikachu — HP
  do inimigo no topo-esquerdo, HP do jogador embaixo-direita com barra
  de EXP, caixas de golpes embaixo (Tail Whip 30/30, Growl 40/40,
  Thunder Shock 15/30 destacado com cantos roxos, M-INFO no L).
- **O que muda no port completo:** `src/bw_battle_ui.c`,
  `src/battle_interface.c`, `src/battle_bg.c`,
  `src/battle_message.c`, `graphics/battle_interface/bw/`, fontes
  `latin_outlined*`. Depende de partes do expansion (ex.: popup de
  habilidade reformulado, `B_MOVE_REARRANGEMENT_IN_BATTLE >= GEN_4`).
  A UI é só apresentação, mas healthboxes e popup se entrelaçam com o
  motor de batalha — e o Modern Emerald promete mecânicas 100% Gen
  III. Fundos de batalha (v0.9) já estão feitos e são independentes.
- **Dificuldade:** difícil, 1-2 semanas (UI completa). **Ordem:**
  por último (Fase 5), depois da suite SwSh e depois de resolver a
  licença como acima. **Save:** nenhum. **VRAM:** healthboxes +
  indicadores + fontes com contorno competem com os sprites em
  batalhas duplas — conferir antes.

## 7. Menu de configurações no início do jogo (novo — referência Journey)

- **Referência exata (prints do Journey):** abas com L/R no topo
  (banner laranja "Features", verde "Difficulty"), lista de opções
  com valor à direita (setas ◀ ▶), linha de ajuda embaixo explicando
  a opção selecionada, botão "Next ▶" no fim da lista.
- **O que copiar:** SÓ A ESTRUTURA (abas, ajuda embaixo, valores à
  direita). O conteúdo é outro (abaixo).
- **Decisão do Eduardo (2026-12-08 11:11 BRT): NÃO** a lista de
  personalização do Journey — sem dificuldade mutável, sem Nuzlocke,
  sem Randomizador, sem Level Cap, sem Stat Editor, sem Megas
  permanentes, sem mudança de shiny rate. Dificuldade fica UMA, fixa,
  e mais difícil conforme o jogador progride — como já acordado desde
  a v0.1: treinadores mais fortes por IA/movesets/cura limitada, NÃO
  por nível inflado.
- **Conteúdo permitido (só QoL, a confirmar):** velocidade do texto,
  estilo de batalha, modo dos botões, moldura, Auto Run, atalho de
  correr, Shared Exp, textos instantâneos, Autosave — as opções que o
  PKMN-World já lista e o Eduardo já tinha gostado, sem tocar em
  dificuldade. Nada disso muda save de batalha; opções novas precisam
  de campo no save (declarar quebra se houver).
- **Onde entra:** depois do menu principal visual (v1.1), como item
  próprio, antes ou junto da suite SwSh. Não implementar sem a lista
  final de opções confirmada pelo Eduardo.

## 8. Features do Journey avaliadas — NÃO implementar

Lista colada pelo Eduardo (2026-12-08 11:11 BRT) e avaliação:

| Feature | Veredito | Motivo / o que mudaria |
|---|---|---|
| 58 opções de personalização | NÃO (como pacote) | Só a estrutura de abas + opções QoL (item 7). O resto conflita abaixo. |
| Dificuldade personalizada (Level Cap, IA, IVs/EVs do treinador) | NÃO — decisão explícita do Eduardo | Quebra a regra "uma dificuldade fixa, Normal". Level cap e IV/EV de treinador são seletor de dificuldade com outro nome. |
| Level scaling por insígnias/equipe | NÃO | Muda o balanceamento de treinadores (regra v0.1: força por IA/moveset/cura, não por nível). Exigiria reescrever as parties de treinadores. |
| Randomizador no jogo | NÃO | Quebra "386 espécies Gen I–III obtíveis em uma playthrough" (encontros embaralhados) e a auditoria de obtenção/evolução. Esforço: sistema de embaralhamento + seed no save. |
| Nuzlocke (Fácil/Normal/Difícil) | NÃO — decisão explícita do Eduardo | É um modo de dificuldade; exige regras de morte permanente e captura única por rota — muda o save e o fluxo do jogo. |

Se o Eduardo mudar de ideia sobre qualquer linha, é decisão dele
registrada antes de implementar — não implementar por conta própria.

## Sequência de versões proposta

- **v1.1** — menu principal visual (outro agente, em andamento).
- **v1.2** — Party SwSh Fatia 1 (este plano; tema visual).
- **v1.3** — Fatia barata do summary (cores de nature + IV/EV +
  renomear) + caixa de mensagem SwSh (compartilham fontes; re-teste
  de largura pt-BR).
- **v1.4** — Party SwSh Fatia 2 (layout completo do doador).
- **v1.5** — Bolsa SwSh.
- **v1.6** — Resumo SwSh completo.
- **v1.7** — PC SwSh.
- **v1.8** — Menu de configurações de início (só QoL).
- **v1.9** — Batalha BW (port completo ou fatia visual, conforme
  decisão de licença/risco).
- Depois: Enhanced Emerald (item 7 da ordem original), Pokédex HGSS
  (só após a auditoria das 386), 293 strings restantes da tradução.

Cada versão: um commit, CI, BPS + build-report, teste no mGBA pelo
Eduardo antes da próxima.
