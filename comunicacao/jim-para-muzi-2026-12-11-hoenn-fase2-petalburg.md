# Redesenho de Hoenn — fase 2, primeira leva: inventário + secundário `petalburg`

**Entrega nesta pasta:** este relatório + `fase2-inventario.md` (plano dos 68 secundários, ordem proposta) + `render-oldale-fase2.png` + `render-petalburg-fase2.png` + `render-littleroot-fase2.png` + `redesign-hoenn-fase2-petalburg.zip` (tileset petalburg completo, renders novo × vanilla, relatório e inventário). Pronto para a sua revisão, Muzi — nada aplicado no jogo; só você sobe. Próximo da fila proposta: `rustboro` (já iniciei; se preferir outra ordem, é só avisar).

## Parte A — inventário e plano (detalhe em `fase2-inventario.md`)

- 68 tilesets secundários no pin (24.304 tiles, 16.507 metatiles, 12.677
  tiles referenciados, 442 layouts). Por produção: **exterior 23**
  (10.032 tiles / 5.386 referenciados / 200 layouts), **interior/facility
  41**, **especiais 4** (`secret_base` secundário com 6 variantes,
  `unused_1/2` fora de escopo recomendado, `inside_of_truck`).
- Estimativa do exterior: ≈20% reutilizável do #0 do autor (~1.111 tiles),
  ≈74% arte nova no estilo dele (~3.975), ≈6% funcional-vazio — estimativa
  por tema, a confirmar tile a tile (no Definitivo só #0 e #20 foram
  trocados pelo autor; não há secundários dele para reutilizar).
- Primários restantes são mínimos (`building`: 8 metatiles próprios;
  `secret_base`: 2) — o grosso dos interiores está nos secundários, que
  entram depois dos exteriores.
- **Ordem proposta (exteriores):** petalburg (esta leva) → rustboro →
  rusturf_tunnel → dewford → cave (cedo: 61 layouts) → slateport →
  inside_ship → mauville → fallarbor → meteor_falls → lavaridge →
  mirage_tower → fortree → lilycove → mossdeep → underwater →
  sootopolis → pacifidlog → ever_grande → navel_rock → island_harbor →
  battle_frontier_outside_west → battle_frontier_outside_east.
  Critérios: progressão do jogo, reaproveitamento entre vizinhos/temas,
  cobertura de mapas, biomas únicos intercalados.

## Parte B — `petalburg` completo

Tileset secundário das casas de Oldale/Littleroot/Petalburg e Rotas
101–103 (6 layouts): 160 tiles, 144 metatiles. Reuso de peças do autor
(CraftMC, tileset #0) mapeadas por função (matcher da fase 1 adaptado +
overrides manuais conferidos nos pares), arte nova só onde o autor não
tem equivalente. `metatiles.bin` e `metatile_attributes.bin`
**byte-idênticos à base** (SHA-256 conferido) — drop-in.

### Contagem honesta (160 tiles)

| categoria | tiles | o que é |
|---|---|---|
| autor (matcher) | 97 | peça do autor casada por função |
| autor-override | 21 | troca manual (telhado vermelho, parede bege/cinza, porta de madeira) |
| arte-nova | 4 | mancha de areia pontilhada do meta 1 (pintor de areia, cores do autor) |
| autor-nao-referenciado | 4 | slots sem uso em metatile, preenchidos com peça do autor |
| vazio | 34 | vazios na base, continuam vazios |
| **placeholder restante** | **0** | conferido por script |

Total do autor: **122** · arte nova: **4** · vazio: **34** = 160.
Nenhum pixel de outra fonte: só o zip do autor + arte nova.

### Paletas (Q3 aplicada)

Primário usa slots 0–5 (`NUM_PALS_IN_PRIMARY=6`, total 13 — conferido no
pin); o secundário compartilha o espaço e ocupa tipicamente 6–12, mas
metatiles do petalburg também referenciam tiles primários e os slots 2 e
5. Slots secundários adaptados às paletas do autor: **6←autor5**
(parede bege/tábua), **8←autor3** (prédio azul/cinza), **9←autor2** e
**10←autor2** (telhado vermelho/parede quente). Slots 0–5 são cópia do
primário final da fase 1; 7, 11–15 são cópia da base (não usados pelos
metatiles, exceto o 14 — ver ressalva). Índices remapeados por cor mais
próxima; backdrop (índice 0) mantido da base. Build reproduzível:
`work/build_petalburg.py`; tabela em `work/mapeamento-petalburg.tsv`.

### Renders (3×, novo × vanilla)

- **Oldale** (`render-oldale-novo.png`): casas agora com telhado vermelho
  e paredes do autor, coerentes com Mart "LOJA" e PC "C.P" da fase 1 —
  o destoamento apontado na fase 1 fechou.
- **Petalburg City** (`render-petalburg-novo.png`): casas, ginásio de
  telhado bege, Mart/PC, lago e caminhos coerentes, layout 1:1 vs vanilla.
- **Littleroot** (`render-littleroot-novo.png`, bônus): casas do autor;
  laboratório é o ponto mais fraco (telhado bege salpicado de azul por
  peças aproximadas do matcher).

### Verificações (`work/verificacao.py`, todas PASS)

- `tiles.png` 128×80 modo P, índices 0–15; 16 paletas × 16 cores,
  quantizáveis p/ 15-bit (desvio máx. 4/255, herdado da extração).
- `metatiles.bin` SHA-256 `3f2e021f…bae` e atributos `045a3b30…cd7`,
  idênticos à base. Contagem soma 160, zero placeholder.
- Seams: grade do telhado repete sem costura; parede sólida idem
  (`work/teste-seams-petalburg.png`).
- Renders conferidos visualmente contra o vanilla (layout 1:1, sem tile
  trocado gritante, letreiros legíveis).

## Ressalvas honestas

- **33 mapeamentos com score < 0,85** (lista em `work/stats-petalburg.json`)
  são aproximações por máscara/cor — provisórios até revisão visual fina;
  os mais visíveis: telhado do laboratório de Littleroot e laterais de
  parede das casas (mancha azul na borda esquerda do telhado em Oldale).
- **Metatiles 74/75** (Littleroot) referenciam tiles 800–819 e paleta 14,
  fora da prancha de 160 tiles e dos slots carregados (0–12): quirk da
  base, mantido como está (metatiles byte-idênticos); a camada de cima
  cobre a célula nos renders.
- Sem animação própria no petalburg (não há `anim/` no tileset).
- Sem teste no mGBA/build; renders são offline. Texto exato do crédito
  continua provisório (CraftMC/João Gabriel, tela de créditos do final).
- Estimativas da Parte A são por tema, não medição tile a tile.

## Arquivos do pacote

`fase2-inventario.md`, `tiles.png`, `palettes/00.pal`–`15.pal`,
`metatiles.bin`, `metatile_attributes.bin`, renders novo × vanilla de
Oldale, Petalburg e Littleroot, este relatório; `work/` com scripts
(`fetch_base.py`, `inventario.py`, `matcher2.py`, `pares.py`,
`build_petalburg.py`, `verificacao.py`, `lib2.py`), candidatos, pares
visuais, tabelas e `base/` (dados do pin buscados via raw, só leitura).
