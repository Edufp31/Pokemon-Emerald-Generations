# Indicador de efetividade de tipo na batalha — DESIGN

- **Ideia do Eduardo (2026-12-08 19:15 BRT, novo para a 1.6):** durante a batalha, contra líder ou treinador, mostrar qual Pokémon/golpe é fraco ou forte contra o Pokémon que o oponente está usando.
- **Status:** só design. Nada implementado, nada subido.
- **Base verificada:** árvore pristina do pin `ff218fc` (`v16-mega/build-test/ws/upstream`).

## 1. Isso já existe em outra hack ROM? Sim

Não é invenção nossa — é um recurso padrão dos jogos modernos e das hacks mais conhecidas. Comportamento apenas, sem copiar código de doador.

### Radical Red (FireRed + CFRU)
- Mostra **símbolos ao lado de cada golpe no menu de golpes**, indicando a efetividade daquele golpe contra o Pokémon alvo.
- Só leva em conta **tipo do golpe × tipos do alvo**. Não leva em conta a habilidade do alvo (Levitate, Flash Fire, Wonder Guard etc. não entram no cálculo do indicador).
- Fonte: changelog do Pokémon Emerald Imperium, que implementou o mesmo recurso e documenta: *"Added symbols indicating type effectiveness of moves when choosing a move in battle — Note this indicator only factors in the typing of the move vs the typing of the targeted Pokemon, it does NOT factor in the targeted Pokemon's ability — This functionality matches that of Rad Red"* (https://pokemonemeraldimperium.com/changelog/). O mesmo changelog registra um bug corrigido do indicador revelando o tipo real de um Pokémon sob Illusion — ou seja, o indicador é calculado a partir dos tipos reais do alvo, não da aparência.

### pokeemerald-expansion (base do PKMN-World)
- Lista "move effectiveness in battle" entre as mecânicas atualizadas do motor de batalha (https://github.com/rh-hideout/pokeemerald-expansion/blob/HEAD/FEATURES.md). É um recurso do motor, não de um script avulso.

### Jogos modernos (SwSh / ScVi)
- No menu de golpes, embaixo do nome do golpe aparece o texto de efetividade ("Super effective" / "Not very effective" / "No effect") **só quando o Pokémon alvo já foi registrado/encontrado na Pokédex**. Em batalhas competitivas (Battle Tower, online) mostra sempre, mesmo sem registro. Fonte: https://pokemondb.net/pokebase/373478/sword-shield-sometimes-indicate-effectiveness-moves-battles?show=373655
- Ou seja: os modernos **condicionam a informação ao "já viu"**; o Radical Red **mostra sempre**. É uma decisão de design (ver §6).

## 2. Estado atual no nosso código: não existe indicador

Verificado no pin `ff218fc` — não há nenhum indicador de efetividade voltado ao jogador:

- `grep` por `SUPER_EFFECTIVE` em `src/battle_controller_player.c` e `src/party_menu.c` só retorna as flags internas `MOVE_RESULT_*` do cálculo de dano. Nenhum desenho, nenhum texto.
- O que **já existe** é só o cálculo interno de dano e a IA:
  - `Cmd_typecalc` (`src/battle_script_commands.c:1361`): calcula a efetividade na hora do dano, lendo os tipos **atuais** do alvo em `gBattleMons[gBattlerTarget].type1/type2`, com casos especiais para Levitate (imunidade a Ground) e Wonder Guard.
  - `GetTypeEffectiveness(struct Pokemon *mon, u8 moveType)` (`src/battle_script_commands.c:10457`, declarado em `include/battle_script_commands.h:22`): devolve as flags combinadas dos dois tipos do mon (`MOVE_RESULT_SUPER_EFFECTIVE` / `NOT_VERY_EFFECTIVE` / `DOESNT_AFFECT_FOE`). Hoje só é usada em `src/event_object_movement.c:2510`. **Atenção:** ela usa os tipos **base da espécie** (`gSpeciesInfo[species].types`) + um caso especial de Levitate — não os tipos atuais do battler. Para o indicador em batalha, o certo é calcular a partir de `gBattleMons` (ver §5).
  - A IA já calcula efetividade (`Cmd_get_highest_type_effectiveness`, `Cmd_if_type_effectiveness`, `src/battle_ai_script_commands.c:1470` e `:211-212`). Só falta mostrar isso ao jogador.
  - A tabela de tipos é `gTypeEffectiveness[336]` (`extern` em `include/battle_main.h:85`), trios ataque/defesa/multiplicador, com os macros `TYPE_EFFECT_ATK_TYPE` / `TYPE_EFFECT_DEF_TYPE` / `TYPE_EFFECT_MULTIPLIER` (`include/battle_main.h:25-28`).

## 3. Onde cada superfície vive (pin `ff218fc`)

### (a) Menu de golpes — `src/battle_controller_player.c`
- `HandleInputChooseMove` (`:475`): a máquina de estados do menu de golpes. É chamada a cada turno e a cada movimento do cursor — o indicador desenhado aqui se atualiza sozinho quando o oponente troca ou quando muda o cursor.
- `MoveSelectionDisplayMoveNames` (`:1486`): imprime os 4 nomes nas janelas `B_WIN_MOVE_NAME_1..4` (`include/constants/battle.h:338-341`). É aqui que entra o marcador por golpe (todos os 4 de uma vez).
- `MoveSelectionDisplayMoveDescription` (`:1526`): imprime FOR / PREC / PRI + a descrição do golpe destacado, na janela `B_WIN_MOVE_DESCRIPTION`. É aqui que entra o texto explícito ("SUPER EFETIVO") do golpe destacado — o equivalente ao SwSh.
- `MoveSelectionDisplayMoveType` (`:1560`, aprox.): imprime o nome do tipo do golpe destacado na janela `B_WIN_MOVE_TYPE`.
- Geometria das janelas (`src/battle_bg.c`, `sStandardBattleWindowTemplates`):
  - Nomes: 8 tiles de largura × 2 de altura, em (2,55), (11,55), (2,57), (11,57) (`:192-224`). São 64 px de largura — o nome do golpe já ocupa quase tudo. **Não cabe um símbolo depois do nome sem medir antes**; o cursor do menu já ocupa a coluna de tiles 10 (ver `MoveSelectionCreateCursorAt`, que desenha em `9 * (cursorPosition & 1) + 1`).
  - PP e tipo: `B_WIN_PP` (21,55, 4×2), `B_WIN_PP_REMAINING` (25,55, 4×2), `B_WIN_MOVE_TYPE` (21,57, 8×2) (`:228-262`).
  - Descrição: `B_WIN_MOVE_DESCRIPTION` 18 tiles × 6, em (1,47) (`:381` e `:602`). Tem espaço para uma linha de efetividade.
  - Os dois conjuntos de templates (`:192` e `:422`) são o mesmo layout; o segundo é o da Battle Arena (`gBattleWindowTemplates`, `:614`).
- Interação com o que já existe na 1.6: as fatias BW da batalha **não mexem** nesse arquivo. A fatia 2 do movebox (`v15-final/scripts/apply_edu_bw_battle_movebox_slice2.py`) só aplica estilo visual em `battle_bg.c` (paleta dos cantos + distintivo "M-INFO" no botão L) — não muda a lógica nem a geometria do menu. O indicador entra em `battle_controller_player.c` e tem que ser conferido visualmente **contra a caixa já estilizada em BW**, não contra o layout vanilla.

### (b) Escolha de Pokémon durante a batalha — `src/party_menu.c` + `src/battle_controller_player.c`
- `PlayerHandleChoosePokemon` (`src/battle_controller_player.c:2735`): abre a Party no meio da batalha.
- `OpenPartyMenuInBattle` (`src/party_menu.c:6506`): `InitPartyMenu(PARTY_MENU_TYPE_IN_BATTLE, ...)`.
- Desenho das caixas: `RenderPartyMenuBoxes` (`src/party_menu.c:1570`); o pin já tem o layout SwSh (`sSwShPartyBoxInfoRects`, `:639`: nome em (28,0,56×8), level em (28,11), sexo em (96,0), PS em (60,12)/(79,12), barra de PS em (60,9,44 px)).
- **Atenção de ordem:** o redesenho da Party da 1.6 (`correcoes-party-152/apply_edu_fix_party_v16.py`) transforma esse arquivo para 6 caixas escuras 14×4 (112×32 px) em 2 colunas × 3 linhas. O indicador na Party tem que ser escrito **por cima do arquivo já redesenhado** — ou seja, depois do passo da Party na workflow. Escrever contra o layout do pin daria errado.
- O oponente ativo é acessível a partir da Party: os tipos vivem em `gBattleMons[]` (ver §5). Na implementação, conferir se `party_menu.c` já inclui o header que expõe `gBattleMons` e `GetBattlerAtPosition`.

## 4. As duas superfícies, avaliadas

### (a) Menu de golpes — RECOMENDADO PRIMEIRO
É a leitura direta do pedido do Eduardo ("qual golpe é fraco ou forte contra aquele que ele está usando") e é o que o Radical Red e os jogos modernos fazem. Mostra, para cada um dos 4 golpes, a efetividade contra o oponente ativo **antes** de escolher. É a superfície que decide o turno.

Proposta de apresentação (estilo BW + SwSh, sem asset novo):
1. **Texto explícito na janela de descrição** (estilo SwSh), só para o golpe destacado, na linha depois de FOR/PREC/PRI:
   - `SUPER EFETIVO` (verde)
   - `POUCO EFETIVO` (laranja/vermelho)
   - `SEM EFEITO` (cinza)
   - Neutro (1x): nada — a ausência de texto já diz que é neutro, como no SwSh.
   - Textos em pt-BR sem acento (nenhum deles precisa de acento). Usar os códigos de cor de texto já existentes no motor; **nunca** `TEXT_COLOR_BLACK` nem `COMPOUND_STRING` (regras do projeto).
2. **Marcador nos 4 nomes de uma vez** (estilo Radical Red), para comparar os golpes sem mover o cursor. Como a janela do nome tem só 8 tiles e o nome já ocupa quase tudo, a forma segura sem medir é **a cor do nome**: verde = super efetivo, vermelho/laranja = pouco efetivo, cinza = sem efeito, cor normal = neutro. Precedente no próprio menu: `SetPpNumbersPaletteInMoveSelection` já muda a paleta do PP quando está baixo.
   - Variante com glifo (↑ / ↓ / ✕ ao lado do nome, igual ao RR): só se a medição na implementação provar que cabe — o nome mais comprido + 1 tile de símbolo tem que caber nos 64 px. Se não couber, fica só a cor + o texto da descrição. Não inventar tile de fonte novo sem necessidade.

### (b) Escolha de Pokémon na batalha — FOLLOW-UP
Responde a outra leitura do pedido ("qual Pokémon é fraco ou forte contra aquele que ele está usando"): na tela da Party aberta no meio da batalha, cada caixa mostraria a vantagem daquele Pokémon contra o oponente ativo.

- **Definição de "vantagem" (decisão de design):** ofensiva — o melhor golpe daquele Pokémon contra os tipos atuais do oponente. Para cada mon do time, varrer os 4 golpes e pegar a melhor efetividade: se tem algum golpe super efetivo → verde (↑); se todos os golpes são resistidos → vermelho (↓); se todos são sem efeito → cinza (✕); resto → neutro. **Não** é a vantagem defensiva (quanto o mon aguenta dos golpes do oponente), porque os golpes do oponente não são conhecidos pelo jogador — calcular isso seria chute.
- **Onde desenhar:** na caixa redesenhada da Party (112×32 px). Candidatos: colorir o nome/level, ou um glifo pequeno no canto direito da caixa (perto do sexo, que fica em (96,0) no layout do pin). A posição exata tem que ser medida contra o layout redesenhado na implementação — o layout do pin não vale mais.
- **Custo:** um 2º script (~250–350 linhas) por cima do redesenho da Party + verificação própria. Fazer depois da superfície (a); não bloquear a (a) por ela.

## 5. Regras de cálculo (valem para as duas superfícies)

- **Alvo:** o oponente ativo. Em batalha simples, `GetBattlerAtPosition(B_POSITION_OPPONENT_LEFT)`. Os tipos são lidos de `gBattleMons[alvo].type1/type2` — os tipos **atuais**, não os da espécie. Isso respeita mudanças no meio da batalha (Transform, golpes que mudam tipo) e é o mesmo dado que `Cmd_typecalc` usa para o dano real.
- **Cálculo:** percorrer `gTypeEffectiveness` para os dois tipos do alvo e multiplicar os fatores (2x / 0,5x / 0x). Resultado final em {0x, 0,25x, 0,5x, 1x, 2x, 4x}. Um `0x` em qualquer dos dois tipos zera tudo (imunidade manda). 2x + 0,5x = 1x (neutro). 2x + 2x = 4x (mostrar como SUPER EFETIVO; se quiser distinguir, o helper devolve o multiplicador numérico, não só a flag).
- **Helper novo:** uma função pequena que recebe (tipo do golpe, battler alvo) e devolve o multiplicador combinado. Recomendado: função compartilhada em `battle_util.c` (declarada no header correspondente), usada pelas duas superfícies — em vez de duplicar o loop. **Não** reaproveitar `GetTypeEffectiveness()` direto: ela usa tipos base da espécie e tem o caso especial de Levitate embutido, que é lógica de dano, não de exibição.
- **Habilidades NÃO entram** (precedente do Radical Red, documentado): Levitate, Wonder Guard, Flash Fire, Volt Absorb, Thick Fat etc. não mudam o indicador. O jogador vê "SUPER EFETIVO" e o golpe pode falhar por habilidade — a mensagem da batalha explica o resultado real. Isso é uma limitação conhecida e igual à do RR; registrar na tela de ajuda não é necessário, mas o relatório de implementação deve deixar explícito.
- **Golpes sem dano não têm marcador:** golpes de status (poder 0), Struggle e golpes que miram o próprio time/campo não mostram nada.
- **Golpes de tipo variável:** o indicador usa o tipo listado do golpe (`gBattleMoves[move].type`). Hidden Power aparece como Normal — limitação conhecida da v1, documentar no relatório.
- **"Revelado" ou não (decisão, ver §6):** o motor sabe os tipos do oponente desde que ele entra em campo. O jogador vê a espécie e o sprite. Recomendado: mostrar sempre (modelo RR).
- **Atualização:** o indicador é recalculado toda vez que o menu abre e a cada movimento do cursor (`HandleInputChooseMove` redesenha nessas horas), então troca de oponente no meio da luta já aparece certa sem código extra. Na Party, calcular na abertura (`OpenPartyMenuInBattle`) e no redesenho das caixas.

## 6. Pontos de decisão para o Eduardo

1. **Mostrar sempre ou só depois de já ter visto o Pokémon (modelo SwSh)?** Recomendado: **sempre** — é o modelo do Radical Red, mais simples, e o pedido dele é sobre líderes/treinadores, onde o Pokémon está na cara. A variante SwSh usaria a flag de "visto" da Pokédex (`GetSetPokedexFlag(espécie, FLAG_GET_SEEN)`) para esconder o indicador de espécies nunca vistas. Se ele preferir preservar a descoberta, é uma condição a mais no helper, sem mudar o resto.
2. **Só o menu de golpes (a), ou também a Party na batalha (b)?** Recomendado: **(a) agora, (b) depois** — (b) depende do redesenho da Party e é um 2º script.
3. **Texto + cor, ou também os glifos ↑/↓/✕ do Radical Red?** Recomendado: **texto + cor** (sem asset novo); glifos só se couberem na medição da implementação.

## 7. Casos de borda

| Caso | Comportamento |
|---|---|
| Tipos duplos | Multiplicadores combinados (§5): 2x+2x=4x, 2x+0,5x=1x, 0,5x+0,5x=0,25x, qualquer 0x=0x |
| Imunidade | `SEM EFEITO` (cinza); o golpe pode ser escolhido mesmo assim — o indicador avisa, não bloqueia |
| Golpe sem tipo revelado | Não existe no nosso jogo: o tipo do golpe é dado do jogo, sempre conhecido |
| Golpe de status / Struggle | Sem marcador |
| Hidden Power | Mostra como Normal (tipo listado); limitação documentada da v1 |
| Transform (Ditto / oponente transformado) | Correto automaticamente: lê os tipos atuais de `gBattleMons` |
| Illusion | Não existe na Gen III (sem Zoroark nos 386); o bug que o Imperium corrigiu não se aplica aqui |
| Batalha dupla | **v1:** o indicador usa o oponente da esquerda (`B_POSITION_OPPONENT_LEFT`) como referência para os dois golpes — documentar. **Completo:** por alvo, na etapa de escolha de alvo (depois de escolher o golpe, o jogador escolhe em qual oponente bater; o indicador daquela etapa mostraria a efetividade contra o alvo sob o cursor). A v1 é o escopo recomendado; o completo é trabalho extra no fluxo de escolha de alvo |
| Batalha dupla, lado do jogador | Cada um dos dois Pokémon do jogador tem seu próprio menu de golpes; o indicador é por battler, com o mesmo alvo de referência da v1 |
| Batalha link / Frontier / Pike | Mesmo caminho de código — o indicador aparece em todo lugar onde o menu de golpes abre. Em link, a informação é simétrica (os dois lados veem o mesmo sobre o mon visível) |
| Oponente troca no meio do turno | O menu da próxima escolha já recalcula (§5); nada a fazer |
| Golpe com poder 0 mas que dá dano (ex.: golpes de dano fixo) | Mostrar pela efetividade de tipo normalmente (o tipo continua valendo para imunidade) |

## 8. Implementação (estimativa)

| Item | Esforço |
|---|---|
| (a) Menu de golpes: helper de efetividade + texto na descrição + cor nos nomes + `--dry-run` + idempotência | 1 script, ~300–400 linhas |
| (b) Party na batalha: melhor golpe por mon + marcador na caixa redesenhada | 1 script, ~250–350 linhas, **depois** do passo da Party |
| Workflow 1.6 | (a): 1 passo (ordem livre em relação às fatias BW, que não tocam `battle_controller_player.c` — mas a verificação visual é contra a caixa BW). (b): 1 passo logo depois do passo da Party |
| Verificação | Cadeia na ordem (reutilizar o runner de `correcoes-party-152/chain-ws/`): dry-run, aplicação, 2ª execução SKIPPED; `gcc -fsyntax-only` como aproximação (sem `arm-none-eabi-gcc` local); CI como porta. mGBA: 4 golpes com os 4 estados (2x, 0,5x, 0x, 1x) + tipos duplos (4x e 1x) + dupla |
| Tempo | (a) meio dia a um dia + CI + mGBA; (b) mais meio dia. Total 1–2 dias para as duas |

Regras do projeto a respeitar na implementação:
- Textos novos em pt-BR sem acento, com `_()`; nunca `TEXT_COLOR_BLACK` nem `COMPOUND_STRING`.
- Nada de `.c` novo fora do padrão do Makefile/linker; nada de `static` com inicializador em `src/*.c` (vai para `.data` e quebra o link — lição da build #72). O helper é função comum; se precisar de tabela, `static const`.
- Âncoras com checagem de contagem e falha barulhenta; `--dry-run`; idempotência; teste na ordem da cadeia, não só no pristino (lição da build #75). Provas de chamada por grep: o helper tem que ter chamador nas duas superfícies, e a docstring tem que dizer só o que foi ligado de verdade (lição das rodadas do Gemini).
- Não copiar código de doador (CFRU / expansion / Imperium): o comportamento é descrito aqui, a implementação é escrita do zero sobre o nosso pin.

## 9. Resumo para o Eduardo

Sim, já existe em hack ROM — o Radical Red mostra a efetividade dos golpes no menu de batalha, e os jogos modernos (SwSh) mostram o texto "super efetivo" no menu de golpes. A proposta é trazer isso para o Generations em duas partes: primeiro no menu de golpes (texto `SUPER EFETIVO` / `POUCO EFETIVO` / `SEM EFEITO` + cor no nome do golpe), depois na escolha de Pokémon durante a batalha (cada Pokémon do time mostra se tem um golpe forte contra o oponente). Só leva em conta o tipo — habilidade do oponente não entra, igual ao Radical Red.

## Decisão do Eduardo (2026-12-08 19:22 BRT)

Mostrar só depois de já ter visto o Pokémon que o oponente usou (modelo SwSh, via flag de "visto" da Pokédex) — mostrar sempre seria vantagem demais. Faltam decidir: só (a) agora ou (a)+(b); texto + cor ou também glifos.
