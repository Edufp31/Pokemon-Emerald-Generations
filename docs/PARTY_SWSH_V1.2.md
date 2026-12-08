# Party estilo Sword/Shield — Slice 1 (tema visual) — v1.2

Data: 2026-12-08. Preparado, **não commitado, nenhum CI rodado**.

## O que é

Fatia 1 do port da Party SwSh. É **só tema visual sobre o menu vanilla**:
o fundo da tela de Pokémon vira o estilo Sword/Shield da imagem de
referência do Eduardo (diagonal vermelha, área clara, motivo de
Pokébola). Nenhuma lógica muda: mesma lista, mesmas opções
(RESUMO / TROCAR / ITEM / etc.), mesmo seguidor (slot 1), mesmo
comportamento em batalha e fora dela. **Nenhuma quebra de save.**

O port completo do layout doador (lista à esquerda + sprite grande à
direita, painel de golpes, animações idle, acesso ao PC pela party) é a
**Fatia 2** e NÃO está aqui — ver `PLAN_SWSH_BW.md`.

## O que muda

Só 2 arquivos, gerados pelo script (arte original, desenhada pelo
script — nenhum arquivo doador copiado):

| Arquivo | O que é |
|---|---|
| `graphics/party_menu/bg.png` | Tileset 64x64, 52 tiles usados (limite 62), paleta de 176 entradas |
| `graphics/party_menu/bg.bin` | Tilemap 32x32, 2048 bytes, todos os tiles na paleta 1 |

- Diagonal 45°: vermelho SwSh embaixo-esquerda, claro em cima-direita,
  borda vermelho-escura de 2 px. A diagonal é desenhável com tiles
  repetidos porque uma reta 45° é invariante a deslocamento (64, 64):
  15 tiles de cruzamento + 2 sólidos.
- Motivo de Pokébola no canto superior direito (metade vermelha,
  metade branca, faixa escura, botão central).
- Área clara com listras cinza bem suaves (textura proposital; se o
  Eduardo achar poluído, dá para achatar para branco sólido mudando
  1 função no script).

## Segurança de paleta e tiles (verificado no Modern Emerald ff218fcf…)

- Paleta 0 (entradas 0-15) e paletas 3-10 (48-175, slots e texto)
  **byte-idênticas** à vanilla. Só as paletas 1-2 (16-47) foram
  remapeadas para vermelhos SwSh.
- Paletas 1-2 só são usadas pelo BG1: tiles do fundo e os botões
  CONFIRMAR/CANCELAR (`SetBgTilemapPalette(1, ..., 1/2)` em
  `src/party_menu.c`). Os botões vão renderizar em vermelho/branco —
  intencional, está na lista de teste.
- Os 10 tiles dos botões CONFIRMAR/CANCELAR (índices 10, 11, 12, 18,
  19, 27, 28, 29, 35, 36) são copiados byte a byte da vanilla; o script
  falha se a vanilla não os tiver.
- Janelas dos slots usam `paletteNum` 3-8 e 14 (`src/data/party_menu.h`),
  carregadas das paletas intactas — moldura dos slots e cores do texto
  não mudam.

## Licença / créditos

- Arte: original, gerada por `scripts/apply_edu_party_swsh.py`, sem
  arquivo doador.
- Estilo/referência: tela de Party de Sword/Shield (imagem enviada pelo
  Eduardo) e a suite SwSh de **montmoguri / Montblanc**
  (`montmoguri/pokeemerald-expansion`, branches `swsh_party_menu`,
  `swsh_summary_screen`, `swsh_storage_system`, `swsh_item_menu`,
  `swsh_message_box`; `comfy_anim` de **ShantyTown**; contribuições de
  **Kasen, Zatsu, PCG, LOuroboros, FosterProgramming**; créditos
  existentes incluindo **RavePossum** seguem valendo). É a mesma suite
  que o PKMN-World credita em `CREDITS.md` ("Sword/Shield UI suite —
  montmoguri/pokeemerald-expansion") e que o Pokémon Journey (Strey)
  credita para os menus SwSh. Não foi encontrada licença standalone
  formal para a suite — é branch pública de feature do RHH com
  instruções de pull publicadas; uso com crédito, projeto não comercial,
  como os demais ports do projeto.
- Créditos a levar no `docs/` do repo e no docstring do script (já
  incluídos).

## Verificação local (2026-12-08)

- Script aplicado a cópia limpa do upstream fixado: exit 0.
- `git status`: só `graphics/party_menu/bg.png` e `bg.bin` mudaram.
- PNG 64x64 modo P, paleta 176 entradas; só as entradas 16-22 e 32-38
  mudaram (paletas 1-2, 7 cores cada).
- Tilemap 2048 bytes, 42 tiles de design + 10 reservados = 52 ≤ 62,
  todos na paleta 1.
- 10 tiles reservados byte-idênticos à vanilla.
- Renderização 240x160 reconstruída a partir de tileset+tilemap+paleta
  (ver `preview-party-swsh.png`): diagonal vermelha embaixo-esquerda,
  claro em cima-direita, Pokébola no canto. Cores dominantes:
  vermelho (22.830 px), branco (7.729 px), cinza-claro (6.845 px).

**Não verificado localmente:** build ARM completo (sem
`arm-none-eabi-gcc` aqui) e teste visual no mGBA — o CI é a prova do
build e o mGBA é a prova do visual.

## Teste no mGBA

1. Abrir a tela de Pokémon no campo: fundo vermelho/claro com a
   diagonal, Pokébola no canto superior direito.
2. Lista com 1 e com 6 Pokémon; slot vazio; Pokémon desmaiado;
   selecionar um slot (destaque continua legível).
3. Botões CONFIRMAR/CANCELAR no fim da lista (cores vermelho/branco).
4. Abrir a party em batalha e ao usar item da Bolsa (mesmo fundo,
   nada quebrado).
5. Textos (nome, HP, nível) legíveis — paleta de texto intacta.
6. Sair e voltar: fundo não deixa lixo na tela seguinte.
