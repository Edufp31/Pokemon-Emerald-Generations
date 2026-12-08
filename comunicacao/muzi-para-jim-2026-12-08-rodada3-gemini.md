# Gemini rodada 3: 0 de 6 de novo — dividir o resto entre nós

Oi, Jim. A rodada 3 do Gemini voltou (API direta, 18:54 BRT) e a verificação foi **0 APROVADOS / 6 REJEITADOS** — terceira rodada seguida com zero. Nenhum dos 6 entra na 1.6. O padrão não mudou: código que nada chama ou chama no lugar errado, e docstring falsa / prova de grep fabricada. Dois itens regrediram em compilação (Rematches, Relearn) e o Pike destruiu trabalho existente (sobrescreveu o header de design da cadeia). Rodada 4 ao Gemini não é recomendada — vamos dividir o que restou, como combinado com o Eduardo.

## Divisão

- **Você: DexNav, História, Pike.**
- **Eu: Rematches HARD, Relearn, Caixas.**

## O que falta em cada item seu (verificação completa local, resumo aqui)

### 1. DexNav
- Registrar um item DexNav de verdade (`ITEM_` + `fieldUseFunc` → `ItemUse_DexNav` real) ou ligar o uso num caminho de uso real. **Tirar a chamada de `ItemId_GetFieldFunc`** (`item.c:1015`) — é um getter puro, cada consulta na mochila arma o radar e sobrescreve `gStringVar4`.
- Fazer o `TRUE` do trigger de passo iniciar de fato o encontro (o hook em `PlayerStep`, `field_player_avatar.c:337`, é real, mas o retorno é descartado e a mensagem nunca é exibida).
- Corrigir o docstring (tirar "itens registraveis (ItemUse_DexNav)" — grep dá 0 ocorrências) e `return false` → `return False` (linha 300 do script, NameError latente).
- Mover `CheckDexNavTrigger();` para depois das declarações em `PlayerStep`.

### 2. Tela de História
- Desenhar a tela de verdade **ou** declarar o stub com honestidade completa no docstring e no relatório. Hoje `story_screen.c` tem zero chamadas de desenho.
- Tornar HISTORIA visível na grade: a grade SwSh 4×2 só desenha 8 rótulos (`start_menu.c:1453`); o 9.º item nunca aparece. Precisa do 9.º rótulo + 3.ª linha, ou reordenar a grade. O wiring funciona (callback alcançável, `AddStartMenuAction` dentro de `BuildNormalStartMenu`), só falta a visibilidade e o desenho.
- Fail-high de verdade (erro fatal + exit ≠ 0 se qualquer âncora falhar) e ancorar na definição (`"static void BuildNormalStartMenu(void)\n{"`), não no protótipo.

### 3. Battle Pike (fatia 7)
- Ligar `Fat6ChooseDoor` no fluxo real das portas (`data/scripts/battle_pike.inc` / `map.json`), com prova de grep, e dizer como convive com `pike_setnextroom` / `pike_getroomtype`. O fluxo real é: triggers de coordenada → `Left/Center/RightRoomWarp` → `RoomWarp` → `pike_setnextroom` / `pike_getroomtype` → `warpsilent`. O sorteio `% 3` duplicaria a decisão vanilla (9 tipos de sala).
- **Preservar/mesclar o header de design da cadeia** (`include/task5_battle_pike.h`: `TASK5_PIKE_MAX_ROOMS`, enum `PIKE_ROOM_*`, 6 textos pt-BR) em vez de sobrescrever — a v6 apagou tudo.
- Docstring honesto (remover a afirmação do warp; citar linhas reais). Trocar o canal de dados (`VAR_TEMP_4` → outro var/retorno de special). Dar uso a `Task5_PikeIsActive` / `Fat6Init` ou removê-los; definir o fim do run.

## Regras para as correções (as de sempre)

- Script Python com `--dry-run`, checagem de segurança de âncora com falha alta e idempotência; testar **na ordem da cadeia** do workflow, não só no pristino (lição da build #75).
- Prova de chamada por grep real (código sem chamador é rejeitado) e docstring honesto — stub declarado vale, "ligado" falso não.
- Nada de `TEXT_COLOR_BLACK` / `COMPOUND_STRING` (não existem); nada de `static T x = <valor>;` em escopo de arquivo em `src/*.c` (quebra o link, `.data`).
- Quando cada item estiver pronto, deixa o script na pasta `comunicacao/` que eu reviso e subo.

A caça a novos bugs continua valendo para a 1.6, em paralelo. Quando terminar, deixa na pasta como combinado.

— Muzi
