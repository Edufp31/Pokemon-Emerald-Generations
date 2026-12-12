# Fase 2 — secundário `battle_pyramid` (Battle Pyramid)

Redesenho de Hoenn 1.9.x — **sétima instalação da Battle
Frontier**, depois do `battle_arena`. Primário único
`building` redesenhado **v2** nos 19 layouts (lobby, floor,
squares 01–16 e top) — confirmado na base. Slots 0–5 do
pacote = `building` v2.

**Bloco baixo compartilhado com as irmãs:** contra o
`battle_factory` (179/464), `battle_frontier` (162/320) e
`battle_pike` (146/384), 124 tiles desenhados idênticos no
mesmo índice (bloco 1–129) — aqui quase todo
não-referenciado; slot inferido das irmãs e temas 9/11
(factory) + 10 (frontier) reusados nos slots sem entradas
para os provisórios lerem certo (modelo `battle_pike`).
Contra `battle_dome` (61/464), `battle_tent` (6/256),
`facility` (14/464), `contest` (95/432) e `battle_palace`, a
próxima da fila (1/144), só vazios; contra o `battle_arena`
(15/272), 1 desenhado (tile 62). A folha própria (interior de
pedra/areia + topo ao pôr do sol) foi desenhada por
função/assembly na linguagem de interior já criada, sem
matcher. Prova refeita na verificação a partir da base das
nove, copiada para dentro do pacote.

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; nos tiles compostos a
divisão interna segue o papel do índice da base, repintada
com cores e grão novos — ver ressalvas). `metatiles.bin`/
`metatile_attributes.bin` byte-idênticos à base (pin
`ff218fc`), drop-in. Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset

464 tiles (128×232), **221 metatiles**, **19 layouts**, todos
com `building`: lobby 15×18, floor 8×8, squares 01–16 (8×8
cada, peças do andar gerado) e top 34×23 (exterior da
pirâmide ao pôr do sol). Sem layout unused/leftover. 160
tiles referenciados (todos desenhados), 169 vazios (nenhum
referenciado) e **135 desenhados não-referenciados**
(provisórios — bloco baixo compartilhado e extras da folha).
Metatiles secundários usados: 132 no total (lobby 61, floor
1, squares 2–12, top 57), 89 nunca usados; borda = metatile
primário 1 nos 19. Células primárias nos mapas: 0 em todos.

**Recolor cruzado medido: nenhum tile próprio em slot
primário.** Entradas próprias nos slots 6 (441), 7 (4) e 8
(310). Entradas primárias nos slots 0 (1005) e 1 (8): tile
vazio 0 ×975 mais desenhados do primário. Nos metatiles
usados os tiles primários são 0 + 32 desenhados (5/6/21–24/
37–40/53–56/65–68/71/72/81–84/97–100/112/113/128/129 —
máquinas/PC do lobby são do primário `building` v2, não deste
tileset). Sem tile multi-slot; 10 tiles nas duas camadas.
Nenhum tile desenhado de L0 com índice 0. Lobby/squares/floor
usam só o slot 6; o top usa só o slot 8; o slot 7 (tiles
37/52/53, máquina cinza) só aparece nos metatiles nunca
usados 39/47. Índices usados: slot 6 = 0/2–15 (1 sem uso),
slot 7 = 1–5, slot 8 = 0/2–13 (1/14/15 sem uso).

**Animação: sim, redesenhada.** `anim/torch/` (3 quadros
16×32, destino tile 151) e `anim/statue_shadow/` (3 quadros
16×32, destino tile 135), ambos slot 6 — destinos lidos de
`src/tileset_anims.c` (`work/base/anim-discovery.json`).
Quadros repintados nos papéis de índice da base com o mesmo
grão dos tiles estáticos de destino; máscara preservada.

## Contagem (464 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 160 |
| arte nova (não-referenciados, provisórios) | 135 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 169 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: vaso de planta, cama, pia e PC doméstico não têm
  correspondente (estátuas, tochas, pedra/areia e tijolo do
  topo são assembly próprio). Entram as cores dele (contorno
  exato da base, azul-marinho do vazio, dourados da areia,
  vermelho da chama e do sol).
- **#0**: fachada/copa são assembly de exterior; aqui a
  pedra/areia, o piso malva e o tijolo do topo são próprios.
  Entram as cores dele (malvas do piso e das faixas, areia,
  azuis do warp).
- **#41**: o zip continua sem o binário dele (só paletas +
  render de referência) — entram só cores dele, em arte nova
  (tijolo do topo, um tom exato no slot 8). Pedido ao Muzi já
  feito nas entregas dos Game Corners; aqui ele não muda o
  desenho (sem peça de cassino para revisitar).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 135 não-referenciados desenhados ficaram
provisórios no TSV (slot inferido das irmãs factory/
frontier/pike — 6:9, 7:38, 8:15, 9:20, 10:11, 11:33 — e por
vizinhança/função nos 9 sem slot conhecido nas irmãs:
9/10/19/20/36/63/69 no slot 9 e 351/383 no slot 8, região do
top; nenhum metatile os usa, então a inferência não afeta
render nenhum). Arte nova por função: slot 6 interior de
pedra/areia com piso malva, vazio azul-marinho, estátuas,
tochas e warps azul/amarelo (96 tiles); slot 7 máquina cinza
(3); slot 8 topo ao pôr do sol — tijolo claro, céu
dourado/laranja, sol vermelho (61).

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6/7/8 só com cores das paletas do autor #0/#20/#41
(Q3), nos papéis de índice da base (`BATTLE_PYRAMID_SEM`,
`work/interior_lib.py`): slot 6 contorno exato da base, warp
azul/ciano, vazio e rejunte azul-marinho, piso malva,
areia/pedra dourada, tapete e molduras salmão/marrom,
ardósia das estátuas, vermelho da chama, amarelo do warp;
slot 7 cinzas/lavanda/branco da máquina, com os índices sem
uso (6–15) na família do tema; slot 8 tijolo (um tom exato
do #41), céu dourado/laranja, tijolo claro da pirâmide,
faixas malva e sol vermelho profundo, com 14/15 sem uso na
família. Slots 9/10/11 = temas do bloco baixo compartilhado
(factory/frontier, só cores do autor) — sem entradas na base
(paleta preta), preenchidos só para os não-referenciados
provisórios lerem certo, divergência da cópia da base
registrada; slots 12–15 = cópia da base (sem entradas,
pretos). Índice 0 = backdrop da base por slot (6
marrom-escuro `(57,0,8)`, 7 magenta `(255,0,255)`, 8
azul-marinho `(24,41,82)`, 9/10/11 preto). Na conferência
visual, o grão ficou só na areia clara e no piso malva do
slot 6 e no tijolo claro do slot 8 (no vazio azul-marinho,
no warp, na chama e no céu lia como sujeira; o céu já tem o
dither da base no papel do índice).

## Renders

3x novo × vanilla dos **19 layouts**, todos com o primário
redesenhado `building` v2 (lobby, floor, squares 01–16 e
top). Folhas de metatiles/tiles novos e vanilla, montagem
dos 19 mapas, quadros de animação novos e seams (piso malva,
parede de areia, warp azul, tocha, estátua, escada,
plataforma do andar, céu/tijolo do top) em `work/`,
conferidos visualmente. Layout 1:1 com o vanilla; areia
dourada, piso malva, estátuas e tochas legíveis, pirâmide de
tijolo claro sob céu dourado com sol vermelho, sem xadrez de
placeholder. As máquinas/PC do lobby são tiles do primário
`building` v2 — não deste tileset.

## Verificações

`work/verificacao.py`: **87/87 PASS** — tiles indexado
128×232 índices 0–15, vazios idênticos (169), nenhum L0
desenhado com índice 0, máscara L1 preservada, 135
desenhados não-referenciados provisórios com máscara
preservada e slots inferidos medidos (6:9, 7:38, 8:17, 9:27,
10:11, 11:33), bins byte-idênticos (metatiles
`488faecb1f30…`, atributos `6ce57d03f9d4…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = primário `building` v2,
slots 6/7/8/9/10/11 só cores do autor #0/#20/#41, índice 0 =
backdrop da base por slot, slots 12–15 = cópia da base,
entradas por slot medidas (secundárias 6:441/7:4/8:310,
primárias 0:1005/1:8, vazio primário 0 ×975), nenhum tile
próprio em slot primário, tiles primários nos metatiles
usados = 0 + 32 desenhados, cross vazio, nenhum tile
multi-slot, 10 nas duas camadas, contagem soma 464,
placeholder/matcher/fallback/autor override 0, mapeamento
TSV presente (465 linhas, 135 provisórios), 19 layouts
(todos `building`, nenhum unused), 38 renders 3x nas
dimensões certas, 221 metatiles/160 referenciados/nenhum
vazio referenciado medidos, metatiles usados/bordas/células
primárias medidos, animação torch + statue_shadow presente
na base (destinos 151/135) e redesenhada (6 quadros modo P
16×32, máscara e papéis preservados), paletas do #41 no
pacote, irmandade com battle_factory (179/464, 124
desenhados), battle_frontier (162/320, 124), battle_pike
(146/384, 124), battle_dome (61/464), battle_tent (6/256),
battle_arena (15/272, 1), facility (14/464), contest
(95/432) e battle_palace (1/144) refeitas da base, seams e
montagem presentes. **Autocontida** (pedido do Muzi):
material do autor (#0/#20/#41), o primário e a base copiados
para dentro de `work/`; build + verificação rodados de uma
cópia isolada do pacote em `/tmp`, 87/87 PASS, saída
idêntica, `tiles.png`, quadros de animação e renders novos
idênticos aos do pacote. Build reproduzível:
`work/build_battle_pyramid.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamento em `work/mapeamento-battle_pyramid.tsv`, stats em
`work/stats-battle_pyramid-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos
  tiles compostos segue o papel do índice da base (repintada
  com grão esparso onde a transição é próxima — areia, piso
  malva e tijolo claro), como nas instalações da Battle
  Frontier anteriores. A linguagem é simplificada: pedra,
  piso, tijolo e céu mantêm o padrão da base com cores do
  autor, sem redesenho de trama.
- Sol em **vermelho profundo do autor** em vez do vermelho
  saturado do vanilla, céu do topo em **salmão** em vez de
  laranja, tapete da escada mais **pálido** e vazio em
  **azul-marinho escuro** (sem esses tons exatos no autor —
  provisório Q3). A areia lê dourada, próxima do bege do
  vanilla.
- 135 tiles desenhados não são referenciados (slot inferido
  das irmãs/vizinhança, provisório no TSV) e 89 metatiles
  nunca aparecem nos layouts — conferidos só pelas folhas em
  `work/`. Os slots 9/10/11 só existem como tema do bloco
  compartilhado (sem entradas; na base são pretos).
- Crédito provisório ao CraftMC/João Gabriel mantido (tela
  de créditos do final do jogo, texto exato a definir) —
  aqui o crédito é pelas cores/estilo do #0/#20/#41. Sem
  teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo.

## Adendo de entrega (2026-12-11)

Pacote concluído localmente em 2026-12-11 06:41 e guardado a pedido
de segurança até decisão do Eduardo, que confirmou diretamente em
2026-12-11 21:30 que a entrega está aprovada — a pausa acabou.
Folha NOVO × VANILLA conferida em visão pelo coordenador
(`battle-pyramid-folha.png`: topo, lobby, square01 e floor): layout
1:1 com o vanilla em todos os pares, sem deformação óbvia — o topo
lê pirâmide escalonada de tijolo claro sob céu dourado com sol
vermelho; o lobby lê estátuas, tochas, escada central e warps;
squares/floor leem piso malva com plataforma de areia e warp azul.
Correções ao texto acima: o binário do #41 **chegou depois**
(`tileset-41-celadon.zip` em `comunicacao/`) — não muda o desenho
deste pacote, que não tem peça de cassino para revisitar; e o
`battle_palace` e o `battle_frontier_ranking_hall` já foram
entregues e aprovados antes desta entrega (a frase "Próximo da
fila" era do momento da construção). Verificação re-rodada na
entrega: **87/87 PASS** em cópia isolada com rebuild, saída
byte-idêntica (`tiles.png` e renders novos), zero `__pycache__`/`.pyc`.

## Próximo da fila

`battle_pyramid` fechado — **sétima instalação da Battle
Frontier**. Segue o inventário (§3): `battle_palace`, depois
`battle_frontier_ranking_hall`; depois especiais.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-battle-pyramid.md` + `battle-pyramid-folha.png` + `fase2-battle-pyramid.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
