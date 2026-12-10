# Item 4 — Descrição cortada da loja das pedras Mega — ACHADOS

**Data:** 2026-12-09. **Método:** auditoria estática, só leitura. Nada executado, aplicado ou compilado; nada subido.
**Loja:** `scripts/apply_mega_fatia3_v4.py` instala, nos 16 Centros Pokémon 2F, um balconista com `pokemart {_PokemonCenter_2F_Pokemart_MegaStones}` (40 pedras + `ITEM_NONE`, `:233-258`) e 40 descrições em `src/data/text/item_descriptions.h` (`:522-532` + Fatia 1 v4/v5 para a Blazikenite). Preço 10000 para as 40.

## Achado

### M-01 (ALTO) — As 40 descrições das pedras Mega estouram a janela de descrição da loja (e da Mochila) em ~2× — metade de cada linha é cortada
**Arquivos:** gerador `scripts/apply_mega_fatia3_v4.py:524` (39 descrições) e `scripts/apply_mega_fatia1_v5.py:406` (Blazikenite, versão vigente — a v5 só corrigiu o `\n` literal da v4, não a largura). Texto gerado (igual para as 40, só muda a espécie): `"Uma das misteriosas Mega Stones.\nPermite {Especie} megaevoluir em batalha."`.
**A janela (medida no pin `ff218fc`):** `WIN_ITEM_DESCRIPTION` em `src/shop.c:283-290` — left=0, top=13, **width=14 tiles (112 px), height=6 tiles (48 px)**. A descrição é impressa com `BuyMenuPrint(WIN_ITEM_DESCRIPTION, description, 3, 1, 0, COLORID_NORMAL)` (`src/shop.c:616-617`) — **x=3, y=1, `FONT_NORMAL`**. Largura útil: **112 − 3 = 109 px**. Altura útil: linhas em y=1, 17, 33 (`FONT_NORMAL.maxLetterHeight = 16`, `gflib/text.c`) — **no máximo 3 linhas**; a 4ª (y=49) cai fora da janela de 48 px. O impressor é o mesmo do item 1: sem quebra automática, glifo cortado na borda (`gflib/text.c:608`).
**Medido (larguras com `gFontNormalLatinGlyphWidths`, mesma tabela do item 1):**
- Linha 1, igual nas 40: `"Uma das misteriosas Mega Stones."` = **172 px → 63 px acima do limite (58% a mais)**. O jogador vê ~"Uma das misteriosas Me" e o resto some.
- Linha 2, por pedra: `"Permite {Especie} megaevoluir em batalha."` = **195–227 px → 86–118 px acima do limite**. Pior: Kangaskhan (227 px), Charizard X/Y (226 px), Aerodactyl (224 px); "menor": Absol (195 px). Ou seja: de cada linha, **cerca de metade do texto é cortada**.
- **Referência vanilla (prova do orçamento):** varredura completa das 312 descrições de `src/data/text/item_descriptions.h` do pin — **0 linhas acima de 109 px**. O vanilla quebra as descrições em linhas curtas (~18 caracteres) justamente por causa desta janela. As descrições da Mega usam 31–43 caracteres por linha — o dobro do orçamento.
**Por que "passa por baixo da lista":** a janela de descrição (colunas 0–13, linhas 13–18) fica colada à esquerda/abaixo da janela da lista de itens (`WIN_ITEM_LIST`, left=14, top=2, width=15, height=16 — `src/shop.c:271-278`). O texto é cortado exatamente na borda onde começa a lista — para o jogador, a descrição "some por baixo da lista". Não há sobreposição de janelas nem bug de tilemap: é só texto mais largo que a janela, cortado glifo a glifo.
**O mesmo defeito aparece na Mochila:** `WIN_DESCRIPTION` em `src/item_menu.c:430-437` é **idêntica** (14 tiles, top=13) e a descrição é impressa do mesmo jeito (`PrintItemDescription`, `:1021-1037`, x=3, y=1, `FONT_NORMAL`). Ver a descrição de uma pedra na Bolsa corta igual.
**Como reproduzir:** ir a qualquer Centro Pokémon 2F, falar com o balconista, navegar pelas pedras e ler a caixa de descrição (ou abrir a descrição na Mochila). Em todas as 40 o texto é cortado nas 2 linhas.
**Sugestão de correção (para o Muzi):** re-quebrar as 40 descrições em **3 linhas de no máximo 109 px**, mantendo o sentido. Template medido (vale para todas as 40, sem nome de espécie — o nome já está no nome do item):
- `"Uma das misteriosas` (103 px) `\n` `Mega Stones. Permite` (108 px) `\n` `megaevoluir."` (64 px).
  Ou seja: `_("Uma das misteriosas\nMega Stones. Permite\nmegaevoluir.");` — perde o "em batalha" e o nome da espécie, mas cabe com margem nas 3 linhas. Alternativa com o nome da espécie só funciona para espécies curtas (`"Absol megaevoluir."` = 95 px cabe; `"Kangaskhan megaevoluir."` = 127 px e `"Charizard X megaevoluir."` = 126 px estouram) — por isso o template único sem espécie é o recomendado. Não adianta alargar a janela: a lista ocupa o resto da tela. A Fatia 1 v5 (Blazikenite) precisa do mesmo re-break.
**Tabela das 40 (linha 2, em px — linha 1 é 172 px em todas):** Blaziken 211, Venusaur 214, Charizard X 226, Charizard Y 226, Blastoise 217, Beedrill 208, Pidgeot 207, Alakazam 213, Slowbro 206, Gengar 202, Kangaskhan 227, Pinsir 198, Gyarados 214, Aerodactyl 224, Mewtwo X 212, Mewtwo Y 212, Ampharos 214, Steelix 205, Scizor 200, Heracross 219, Houndoom 215, Tyranitar 217, Sceptile 211, Swampert 214, Gardevoir 217, Sableye 207, Mawile 199, Aggron 202, Medicham 213, Manectric 218, Sharpedo 214, Camerupt 214, Altaria 204, Banette 209, Absol 195, Glalie 197, Salamence 219, Metagross 220, Latias 201, Latios 201. Limite: 109 px.

## Verificado e OK
- **A loja em si funciona:** o `pokemart` é o comando vanilla, a lista tem as 40 pedras + `ITEM_NONE`, preço 10000 aplicado num patch único (`:536-544`); nada aqui indica problema na compra em si — só na descrição.
- **A Fatia 1 v5 está vigente no workflow** (`build-reference.yml:390-393`, "1.7: Apply Mega Fatia 1 v5") e corrige o `\n` literal da Blazikenite; o texto da v5 é o mesmo das outras 39 em largura — o re-break tem de cobrir as 40.
- **Altura cabe:** são 2 linhas hoje e caberiam 3 — o problema é só largura, não altura.

## Não verificado — precisa de execução (mGBA)
- Confirmação visual do corte nas 40 pedras (loja e Mochila) e do template de 3 linhas sugerido.
- Confirmar que nenhuma outra descrição nova da 1.7 (fora as 40 pedras) usa o mesmo padrão longo — varredura feita só sobre as pedras e o vanilla.
