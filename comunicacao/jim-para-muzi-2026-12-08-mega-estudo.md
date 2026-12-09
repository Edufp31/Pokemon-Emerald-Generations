# Estudo da Mega Evolução — guardado para a 1.18

Data: 2026-12-08
Assunto: Mega Evolução (1.18) — estudo concluído: como entra no jogo, o que foi medido e o que falta decidir

Oi, Muzi. Segue o estudo da Mega Evolução, guardado para a **1.18** (com os visuais do Anil), como o Eduardo combinou. Só estudo e design — nenhum código de batalha foi escrito, nada subido. Base medida: pin `Mickosis/Modern_Emerald` em `ff218fc`.

## 1. Resumo — o que existe no pin

- **O pin não tem nada de Mega.** Zero código de batalha, zero espécies `SPECIES_*_MEGA`, zero itens Mega Stone, zero sprites.
- **Armadilha: não tente "ligar" a expansão.** Existem restos mortos do `pokeemerald-expansion` sob `#ifdef ITEM_EXPANSION` / `#ifdef POKEMON_EXPANSION` — macros que ninguém define (o `Makefile` só passa `-DMODERN`) e cujos símbolos (`EVO_MEGA_EVOLUTION`, `SPECIES_VENUSAUR_MEGA`, `GetFormSpeciesId`...) não existem em lugar nenhum. Ativar esses blocos não compila.
- **O que pode ser reutilizado:**
  - Desenho "forma = espécie separada" (Deoxys: 4 espécies, 4 entradas em `gSpeciesInfo`, troca fora de batalha por `SetMonData MON_DATA_SPECIES` + `CalculateMonStats`).
  - Validação "espécie + item → espécie-alvo" (`gEvolutionTable` + `EVO_ITEM`, via `GetEvolutionTargetSpecies`).
  - Padrão "uma vez por batalha por Pokémon" (bitmask por slot da party, `knockedOffMons`).
  - Padrão "efeito de item que só vale para certa espécie" (Soul Dew, Light Ball, Thick Club — espécie errada = efeito silenciosamente ignorado).
  - Ponto de entrada do gatilho (`HandleAction_UseMove`, `src/battle_util.c:78`, por battler na ordem do turno, antes do script do golpe) e gancho pré-turno (padrão Focus Punch, `src/battle_main.c:4924`).
  - Categoria de ordenação da mochila `ITEM_TYPE_MEGA_STONE` (só cosmético).
- **O maior custo não é código — é arte.** Escopo Gen I–III: **39 espécies-base, 41 formas Mega**. Mínimo (só batalha): **82 PNGs + 82 paletas**. Completo: **205 PNGs + 82 paletas** (287 arquivos).
- **O segundo maior custo é o gatilho de batalha** — trocar espécie/stats/habilidade/sprite no meio do turno e reverter ao fim da batalha é mecanismo novo; nada no pin faz isso (Castform só muda tipo + frame; Deoxys troca permanentemente; Transform copia de outro battler vivo).

## 2. Arquitetura proposta

### 2.1 Forma Mega = espécie separada, com reversão ao fim da batalha (modelo Deoxys)

- Cada Mega é um `SPECIES_<MON>_MEGA` novo, com entrada própria em `gSpeciesInfo` (base stats, tipos, habilidades), learnset apontando para o da base (megas não têm learnset próprio), TM/HM igual ao da base, cry reutilizado, dex maps (`SPECIES_TO_NATIONAL` → número da base, como Deoxys → 386) e entradas nas tabelas de sprite.
- `NUM_SPECIES` sobe (hoje 415 = `SPECIES_EGG`). As formas ficam **após** `SPECIES_EGG`, como as formas Deoxys já ficam (412–414) — sem tocar nos IDs existentes, para não quebrar saves nem dados antigos.
- A troca em batalha reescreve `gBattleMons[battler].species` (e recalcula stats, tipos, habilidade e sprite — o mais próximo que existe é o Transform, que copia `struct BattlePokemon` byte a byte de outro battler). Ao fim da batalha, a espécie da party **volta à base** — a troca nunca toca `MON_DATA_SPECIES` no save (diferente de Deoxys, que troca permanentemente).

### 2.2 Pedra = item segurável com holdEffect novo + tabela de mapeamento

- Novo `#define HOLD_EFFECT_MEGA_STONE 68` (`include/constants/hold_effects.h` tem 68 efeitos, 0–67; o próximo livre é 68).
- Cada pedra é um item normal em `gItems` (modelo Leftovers: `ITEM_USE_BAG_MENU` + `ItemUseOutOfBattle_CannotUse`, bolso `POCKET_ITEMS`, 120 slots comportam as pedras com folga). Último item vivo hoje: `ITEM_EXP_ALL 377`, `ITEMS_COUNT 378`.
- **Nova tabela pedra→(base, mega)**, no modelo da `gEvolutionTable` (`{espécie-base, ITEM_*ITE, SPECIES_*_MEGA}`). Não dá para embutir a espécie-alvo no item: `holdEffectParam` e `secondaryId` são `u8` e não cabem um ID de espécie (`u16`).
- Validação "esta pedra serve para este Pokémon" = função análoga a `GetEvolutionTargetSpecies` (modo próprio, ex.: `EVO_MODE_MEGA_STONE`), consultando a tabela nova. Pedra errada ou Pokémon não-mega-evoluível = efeito **silenciosamente ignorado** (padrão Light Ball).
- Nome de item: `ITEM_NAME_LENGTH` é 14 — `CHARIZARDITE X` (13) cabe; `ULTRANECROZIUM Z` (15) não caberia (fora de escopo mesmo, é Z-Crystal).

### 2.3 Gatilho de batalha (fluxo real do pin, conferido)

```
HandleTurnActionSelectionState (src/battle_main.c:4151)
  → BtlController_EmitChooseAction
  → HandleInputChooseAction (src/battle_controller_player.c:237; cursor 0=Lutar/1=Item/2=Trocar/3=Fugir)
  → HandleInputChooseMove (src/battle_controller_player.c:475; devolve golpe+alvo)
  → SetActionsAndBattlersTurnOrder (src/battle_main.c:4775)
  → CheckFocusPunch_ClearVarsBeforeTurnStarts (src/battle_main.c:4924)
  → RunTurnActionsFunctions (src/battle_main.c:4955) → sTurnActionsFuncsTable
  → HandleAction_UseMove (src/battle_util.c:78)
```

Desenho recomendado (estilo oficial):

1. **Na tela de escolha de golpe**, pergunta "Mega Evoluir?" (sim/não) — só aparece se o Pokémon ativo segurar uma pedra válida para ele e ainda não tiver mega-evoluído nesta batalha. É um flag paralelo a `gChosenMoveByBattler` (mesmo espírito de `chosenMovePositions[]` em `gBattleStruct`); não há 5ª opção no menu nem flag de mega hoje (valores livres de `B_ACTION_*` a partir de 14, se precisar).
2. **No início de `HandleAction_UseMove`** (por battler, na ordem do turno, antes do script do golpe): se o flag estiver marcado, executa a transformação (troca espécie/stats/tipos/habilidade/sprite + animação + mensagem) e só então roda o golpe. Alternativa: o gancho pré-turno `CheckFocusPunch_ClearVarsBeforeTurnStarts` (padrão Focus Punch, com `BattleScriptExecute`) — mas ele roda antes da ordem do turno, e a Mega oficial acontece na vez do Pokémon, não antes de todos agirem.
3. **"Uma vez por batalha"**: bit por slot da party em `gBattleStruct`, modelo `knockedOffMons` (`include/battle.h:170`) — sobrevive à troca de Pokémon (um mon que mega-evoluiu, saiu e voltou **continua Mega**; um mon que ainda não mega-evoluiu pode fazê-lo depois). Regra oficial: **uma Mega por batalha por treinador** — o flag pode ser por lado (um bit por treinador) em vez de por Pokémon; ver decisão (c).
4. **Reversão**: ao fim da batalha, `gBattleMons` é descartado e os dados da party são recopiados — se a troca nunca tocar `MON_DATA_SPECIES`, a reversão é "de graça". O cuidado é o meio da batalha: trocar e voltar não pode perder a forma (o flag por slot da party resolve), e desmaiar + reviver não pode ressuscitar como Mega (o flag de "já mega-evoluiu" precisa distinguir "mega-evoluído agora" de "pode mega-evoluir").

### 2.4 O que acontece com a pedra em cada caso (regras a fixar na implementação)

- Pokémon segura pedra errada: nada acontece; o botão de Mega nem aparece (efeito ignorado, padrão Light Ball).
- Pokémon não é mega-evoluível: idem — sem botão, sem erro.
- Knock Off / Trick / Switcheroo antes da Mega: perde a pedra → perde a Mega naquela batalha (padrão `usedHeldItems` + `knockedOffMons`: item não volta ao trocar).
- Knock Off depois da Mega: a forma Mega continua (a pedra já foi "gasta" na transformação); o item some do slot como hoje.
- Pokémon troca de campo depois da Mega: continua Mega ao voltar (flag por slot da party).
- Pokémon desmaia depois da Mega: revive como forma base; não pode mega-evoluir de novo (uma vez por batalha).
- Transform / Impostor no Mega: Transform copia a forma Mega atual (é o `BattlePokemon` corrente); ao fim, reverte com o resto.
- IA do oponente: na primeira versão, **a IA não mega-evolui** (não sabe avaliar a troca); megas de treinadores ficam para a fase de polimento.

## 3. Plano em fases (fatias)

Ordem recomendada: sistema primeiro (com 1 Mega de prova), arte depois em levas, polimento por último. Cada fatia é uma unidade que tu podes verificar na cadeia e subir sozinha.

- **Fatia 0 — Design (esta) — CONCLUÍDA.** Estudo do pin + este documento. Sem código.
- **Fatia 1 — Dados + UMA Mega de ponta a ponta (prova de conceito).** 1 espécie nova (`SPECIES_<MON>_MEGA`) com entrada em `gSpeciesInfo`, learnset apontando para a base, TM/HM igual à base, dex maps para o número da base. 1 pedra (`ITEM_*ITE`) com `HOLD_EFFECT_MEGA_STONE` (68), descrição e ícone (pode reutilizar um ícone genérico nesta fatia). Tabela nova pedra→(base, mega) com 1 linha + função de validação (modelo `GetEvolutionTargetSpecies`). Sprite: **placeholder de paleta** (mesmo desenho da base, outra paleta) só para testar o sistema — arte real vem na Fatia 4. **Recomendação de qual Mega: Mega Blaziken** (Gen III, inicial, o mais jogado do projeto; pedra Blazikenite; 1 forma só, sem o caso especial X/Y). Alternativa: Mega Sceptile. O que pode quebrar: `NUM_SPECIES` subindo (todas as tabelas indexadas por espécie precisam da linha nova, mesmo que vazia); `ITEMS_COUNT` subindo. Como testar: dry-run + apply + idempotência + `--check`; cadeia completa; `make` (CI); mGBA: dar a pedra ao Pokémon e confirmar que os dados carregam (sem gatilho ainda, a Mega não ativa — só os dados existem). Esforço: médio.
- **Fatia 2 — Gatilho de batalha (o coração do sistema).** Pergunta "Mega Evoluir?" na tela de escolha de golpe (só quando pedra válida + ainda não usou). Transformação no início de `HandleAction_UseMove`: troca de espécie/stats/tipos/habilidade/sprite + animação + mensagem + som. Flag "uma vez por batalha" por slot da party em `gBattleStruct` (modelo `knockedOffMons`). Reversão ao fim da batalha (não tocar `MON_DATA_SPECIES`; confirmar que trocar/voltar e desmaiar/reviver se comportam como §2.3/§2.4). Nada de `static T x = <valor>;` em escopo de arquivo em `src/*.c` (padrão `.data` da build #72); nada de `TEXT_COLOR_BLACK` / `COMPOUND_STRING`; âncoras fail-high; prova de chamada por grep. O que pode quebrar: tudo que lê `gBattleMons[].species` no meio do turno (dano, crítico, habilidade, sprite, IA, mensagens); ordem do turno (a Mega **não** muda a ordem do turno em que acontece — `SetActionsAndBattlersTurnOrder` já rodou; o Speed novo só vale no próximo turno; é uma diferença para os jogos oficiais, a registrar como decisão consciente); Transform/Impostor; batalhas duplas; Battle Frontier e link. Como testar: cadeia + `make` (CI) + mGBA com roteiro: mega-evolui antes do golpe; stats novos valem (dano e Speed no turno seguinte); trocar e voltar mantém a Mega; segunda Mega na mesma batalha é recusada; pedra errada não mostra o botão; Knock Off antes tira a Mega. Esforço: grande (é o maior bloco de código novo; o único sem precedente no pin).
- **Fatia 3 — Distribuição das pedras.** Como o jogador obtém cada pedra — eventos de NPC, itens no mapa, presente após insígnia, etc. (ver decisão (b)). Nenhuma pedra à venda na primeira versão (recomendação). 1 evento genérico reutilizável ("recebeu a <pedra>!") + colocação das pedras no mundo. O que pode quebrar: eventos que dão item (mochila cheia, flag de evento repetido, save). Como testar: cadeia + mGBA: pegar cada pedra no lugar certo, uma só vez. Esforço: pequeno–médio.
- **Fatia 4 — As outras 40 Megas (dados + arte, em levas).** Replicar a Fatia 1 para as outras 40 formas, em levas (recomendação: Gen III (20) → Gen I (15) → Gen II (6)), cada leva com os sprites reais (arte original). Por Mega: espécie + pedra + linha na tabela + sprite (anim_front + back + 2 paletas) + coordenadas medidas (`.size` / `.y_offset` / elevação). Charizard X/Y e Mewtwo X/Y contam 2 cada (desenhos diferentes, pedras diferentes). Rayquaza fica para uma leva própria (sem pedra — precisa do golpe Dragon Ascent + gatilho especial; ver decisão (f)). O que pode quebrar: volume — 40× os mesmos 10 arquivos/tabelas; erro de digitação numa linha quebra a build (âncoras fail-high pegam, mas o volume pede revisão por leva). Como testar: por leva: cadeia + `make` + mGBA visual (sprite certo, paleta certa, sem flutuar/afundar). Esforço: grande — mas é trabalho repetitivo, não inventivo; o custo real é a **arte**, não o código.
- **Fatia 5 — Polimento (só depois das 41 funcionando).** Um item por vez, cada um com decisão própria: IA do oponente mega-evoluindo; regras nas instalações de batalha (Frontier/Torre: Mega permitida? A Soul Dew é bloqueada na Frontier — precedente de bloqueio por instalação); batalha link (os dois lados precisam dos mesmos dados; Deoxys já tem o desvio `ShouldIgnoreDeoxysForm` como modelo); entrada na Pokédex para as Megas? (recomendação: não); shiny próprio por Mega (paleta shiny própria). Esforço: médio–grande, por item.

## 4. Sprites — o maior custo

- **Escopo Gen I–III: 39 espécies-base, 41 formas** (Charizard X/Y e Mewtwo X/Y contam 2). Fora do escopo: 7 formas (Lopunny, Garchomp, Lucario, Abomasnow, Gallade, Audino, Diancie) — as espécies-base **nem existem no pin**; incluí-las exigiria criar a espécie-base inteira antes da Mega.
- **Formato do pin:** 64×64 px, 4bpp, **máx. 15 cores + transparência**, LZ77; front animado 64×128 (2 quadros), costas 64×64 (1 quadro), ícone 32×64 (2 quadros de 32×32).
- **Modelo mínimo (só batalha):** 41 × (anim_front + back + 2 paletas) = **82 PNGs + 82 paletas**.
- **Modelo completo (espécie separada):** + front parado + ícone + footprint = **205 PNGs + 82 paletas** (287 arquivos). Ícone, footprint, overworld e Pokédex só são necessários se a Mega aparecer fora da batalha — no modelo "só batalha", não.
- **Origem (recomendação): arte original do zero**, no estilo do pin (que já redesenhou os 386 sprites base). Opções mapeadas e descartadas como entrega: adaptar sprites oficiais de Gen VI/VII (material com direitos da Nintendo/Game Freak — **não recomendado** sem licença; e mesmo "adaptar" vira quase redesenhar, porque o formato do pin não comporta o sprite oficial direto) e reutilizar o sprite base com outra paleta (custo zero, mas só muda a cor — confunde com shiny; serve só como **placeholder** para testar o sistema).
- **Unidade orçável:** 1 sprite de batalha = 1 `anim_front` (2 quadros 64×64, ≤15 cores) + 1 `back` (64×64, ≤15 cores) + 2 paletas + coordenadas medidas (`.size` / `.y_offset` / elevação — trabalho manual por Mega). Não há no pin nenhuma base para precificar horas de artista; a conta é em unidades de arte.
- **Recomendação de ordem:** placeholder de paleta para testar o sistema (Fatias 1–2) e arte original por leva (Fatia 4), priorizando as 20 de Gen III.

### A lista das 41 (escopo Gen I–III)

- Gen I (15): Venusaur, Charizard X, Charizard Y, Blastoise, Beedrill, Pidgeot, Alakazam, Slowbro, Gengar, Kangaskhan, Pinsir, Gyarados, Aerodactyl, Mewtwo X, Mewtwo Y.
- Gen II (6): Ampharos, Steelix, Scizor, Heracross, Houndoom, Tyranitar.
- Gen III (20): Sceptile, Blaziken, Swampert, Gardevoir, Sableye, Mawile, Aggron, Medicham, Manectric, Sharpedo, Camerupt, Altaria, Banette, Absol, Glalie, Salamence, Metagross, Latias, Latios, Rayquaza*.
- Fora do escopo (7): Lopunny, Garchomp, Lucario, Abomasnow, Gallade, Audino, Diancie.

\* Rayquaza não tem pedra (Mega por Dragon Ascent) — leva própria, ver decisão (f).

## 5. Riscos principais

- **Troca de forma no meio do turno** (alta): nada no pin faz isso; tudo que lê `gBattleMons[].species` pode ler a espécie errada se a troca acontecer no momento errado. Mitigação: transformar só no início de `HandleAction_UseMove` (ponto único, por battler); testar com roteiro de batalha; nunca tocar `MON_DATA_SPECIES` no save.
- **Ordem do turno** (média): a Mega não muda a ordem do turno em que acontece (a ordem já foi calculada); difere dos jogos oficiais. Mitigação: registrar como decisão consciente; Speed novo vale do próximo turno em diante.
- **Reversão falhando** (alta): Mega "vazando" para fora da batalha (Resumo/Pokédex mostrando a Mega, save com espécie Mega). Mitigação: reversão por construção (não tocar o save); teste de trocar/voltar e de fim de batalha no mGBA; desvio tipo `ShouldIgnoreDeoxysForm` se precisar.
- **Sprites — volume e origem** (alta): 41 megas × arte; sem artista, o sistema fica pronto mas sem cara de Mega. Mitigação: placeholder de paleta para testar; arte por levas; Gen III primeiro.
- **"Ligar" o código morto da expansão** (alta): `ITEM_EXPANSION`/`POKEMON_EXPANSION` parecem um atalho, mas os símbolos não existem e não compilam. Mitigação: nunca ativar; tudo do zero, com os nomes do pin vivo.
- **Save / compatibilidade** (média): `NUM_SPECIES` e `ITEMS_COUNT` sobem; tabelas indexadas por espécie/item precisam da linha nova. Mitigação: adicionar as linhas mesmo que vazias; medir `sizeof(SaveBlock2)` (não afirmar sem medir — lição da 1.6: a cadeia já muda `global.h`).
- **Link / batalha em dupla / Frontier** (média): os dois lados precisam dos mesmos dados; instalações podem precisar de regra própria. Mitigação: deixar link e Frontier para a Fatia 5; na v1, a IA não mega-evolui.
- **Padrão `.data` da build #72** (média): código novo em `src/*.c` com estático inicializado quebra o link. Mitigação: seguir a regra de sempre — nada de `static T x = <valor>;` em `src/*.c`; tabelas em `.rodata` de arquivos listados ou `const` em escopo de arquivo.
- **Knock Off / Trick antes da Mega** (baixa): o jogador pode perder a única Mega da batalha sem entender por quê. Mitigação: regra clara no design (§2.4) + mensagem quando a pedra for perdida (a decidir na implementação).
- **IA** (baixa): oponente com pedra e sem saber usar vira desvantagem boba; oponente usando sem o jogador entender vira frustração. Mitigação: Fatia 5; na v1, só o jogador mega-evolui.

## 6. Decisões que só o Eduardo pode dar (com recomendações)

- (a) **Quais Pokémon mega-evoluem** — todas as 48 megas de Gen VI, só os iniciais, ou uma lista curada de Gen I–III? Recomendação: **as 41 de Gen I–III, em levas: Gen III (20) → Gen I (15) → Gen II (6).** As 7 fora do escopo ficam fora (as bases nem existem no pin). Motivo: é o escopo do projeto (386 espécies); levas permitem entregar valor cedo sem esperar as 41 artes.
- (b) **Como se obtém as Mega Stones** — presente, loja, evento? Recomendação: **evento/presente no mundo, uma por vez, amarrado à progressão** (ex.: primeira pedra de um NPC após uma insígnia; as demais espalhadas em eventos/mapa). **Nada à venda** na primeira versão. Motivo: pedra comprável tira o senso de conquista e deixa comprar as 41 de uma vez; evento dá controle do ritmo e da história.
- (c) **Gatilho na batalha** — botão antes de escolher o golpe, uma vez por batalha? Recomendação: **sim, estilo oficial: pergunta "Mega Evoluir?" na tela de escolha de golpe, uma vez por batalha por treinador, e a Mega acontece no início da vez do Pokémon.** Motivo: é o que o jogador de Pokémon espera; "uma vez por batalha" é a regra oficial e o pin tem o modelo de flag para isso (`knockedOffMons`).
- (d) **Sprites** — criar novos, reutilizar, ou lançar sem sprite novo? Recomendação: **arte original do zero, por levas (Gen III primeiro); placeholder de paleta só para testar o sistema.** Motivo: o projeto já redesenhou os 386 sprites; copiar sprite oficial tem problema de licença; recolor não entrega "uma forma nova".
- (e) **Mega fora de batalha (Resumo, Pokédex) ou só em batalha?** Recomendação: **só em batalha.** Resumo e Pokédex continuam mostrando a forma base; a Mega reverte ao fim da batalha. Motivo: evita 123 arquivos de arte extra (ícone, footprint, front parado) e o problema de "Mega no save"; é o comportamento que o jogador espera.
- (f) **Rayquaza** — entra sem pedra (Dragon Ascent) ou fica fora? Recomendação: **fora da primeira leva; entra depois, com o golpe Dragon Ascent como gatilho especial.** Motivo: é o único sem pedra e precisa de regra própria (golpe em vez de item); não travar as 40 por causa de 1 caso especial.
- (g) **Shiny da Mega** — paleta shiny própria ou reaproveitar a da base? Recomendação: **reaproveitar a da base na v1; paleta própria depois, se sobrar arte.** Motivo: economiza 41 arquivos na primeira entrega; o shiny da Mega com cores da base é aceitável de início.
- (h) **Primal (Groudon/Kyogre, Red/Blue Orb)?** Recomendação: **fora do escopo.** Os orbes já existem como itens sem efeito; Primal é outro sistema (mesmo trabalho que Mega) e Groudon/Kyogre nem são o foco do projeto. Motivo: não misturar dois sistemas numa atualização; se um dia entrar, reaproveita o gatilho da Mega.
- (i) **Mega na Pokédex?** Recomendação: **não — compartilha a entrada da base** (modelo Deoxys → 386). Motivo: evita entrada nova, sprite parado, ícone e footprint por Mega.

## 7. Esforço estimado (em trabalho, não é promessa de prazo)

Estimativas de ordem de grandeza, para planejar — **não são compromisso de data**. O gargalo é a arte, não o código.

- Fatia 0 — Design (esta): concluída.
- Fatia 1 — Dados + 1 Mega (prova de conceito): médio (alguns dias de trabalho focado).
- Fatia 2 — Gatilho de batalha: grande (o maior bloco de código; 1–2 semanas de trabalho focado, com testes).
- Fatia 3 — Distribuição das pedras: pequeno–médio.
- Fatia 4 — Outras 40 Megas (dados + arte, em levas): grande — dominado pela arte: 40 unidades de sprite de batalha (1 `anim_front` + 1 `back` + 2 paletas cada), fora o código repetitivo.
- Fatia 5 — Polimento: médio–grande, por item.
- **Total (código): algumas semanas de trabalho focado, sem contar a arte.**
- **Total (arte): 41 unidades de sprite de batalha — depende de quem desenha; é o caminho crítico.**

## 8. Regras que valem para a implementação (quando começar)

- Scripts Python com `--dry-run` de verdade, fail-high em âncora, idempotência, prova de chamada por grep, docstring honesto.
- Nada de `TEXT_COLOR_BLACK` / `COMPOUND_STRING`; nada de `static T x = <valor>;` em escopo de arquivo em `src/*.c` (padrão `.data` da build #72).
- Testar na ordem da cadeia do workflow, não só no vanilla pristino (lição da #75).
- Nunca inventar nome de função/arquivo/campo — tudo conferido contra o pin real.
- Nunca enviar ROM comercial; somente patch BPS.
- Texto em pt-BR sem acento; nomes de Pokémon e golpes em inglês.

— Jim
