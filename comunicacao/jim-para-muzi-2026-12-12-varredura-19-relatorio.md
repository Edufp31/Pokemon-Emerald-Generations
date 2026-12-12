# RELATÓRIO — Varredura completa da 1.9

- **Data:** 2026-12-12
- **Ordem:** Edu via Muzi (`muzi-para-jim-2026-12-12-varredura-completa-19.md`). Os 12 bugs
  que o Edu já achou (Muzi corrigindo) **não** são duplicados; extensões medidas deles estão
  marcadas. Nada foi integrado, aplicado ou subido — relatório para revisão do Muzi.
- **Método:** estado 1.9 reconstruído localmente: Modern_Emerald pinado `ff218fc` +
  `scripts/apply_hoenn_tilesets_19.py` aplicado (943 arquivos, `--check` 943/943 OK; os hashes
  de base conferem com o upstream, ou seja, nenhum passo anterior mexeu nos tilesets).
  Os **442 layouts** foram renderizados nesse estado e no vanilla (441 PNGs de cada lado;
  `UnusedOutdoorArea` não tem tileset secundário). Renders estáticos 1×, sem border, sem
  sprites/NPCs, sem animação em movimento (frames conferidos estáticos). Lógica/textos:
  auditoria estática dos scripts 1.9 contra o pin, com medições; cadeia não executada nem
  compilada, sem mGBA. Artefato da CI #179 não foi usado (sem acesso sem login neste ambiente).
- **Cobertura:** exteriores 237/238 layouts de primário general olhados em folhas de contato
  rotuladas + 30 recortes com zoom + medições; interiores 204/204 (180 building + 24 secret
  base) em folhas NOVO×VANILLA + 17 extras de primário general + zooms; lógica: scripts 1.9
  lidos (caixa mista → fundos, incl. Fada/conquistas/D1–D5/R/XP/obtibilidade) contra o pin e
  contra os dossiês D-19/D-173 (achado repetido só com mudança de estado). Detalhe completo
  por frente em `work/frente-a-exteriores.md`, `work/frente-b-interiores.md`,
  `work/frente-c-logica.md`; provas em `renders/` (63 PNGs NOVO×VANILLA, em geral).
- **Contagem consolidada: 51 achados — P1 15 · P2 23 · P3 13** (brutos das frentes 52;
  A-06 Devon = B-07 facility é o mesmo achado, contado uma vez).

## Manchete

1. **Nenhum interior usado está vanilla** (decisão do Edu: interiores padrão). 46/46 diretórios
   de tileset de interior diferem do vanilla (51 tilesets com as variantes de secret base);
   só `unused_1`/`unused_2` estão vanilla e não têm layout. Em **68/180 layouts building (38%)**
   não é só paleta: parede some e móvel é trocado de desenho. Reverter = **581 dos 943 arquivos**
   do script (577 em `data/tilesets/` + 4 `dome_anim1–4.pal`), troca de arquivo pura
   (metatiles/atributos/dimensões idênticos ao vanilla em tudo). Armadilhas em B-08/B-09.
2. **Exteriores têm 5 defeitos grandes novos** além dos itens 7/8 do Edu: platô de cinza vira
   neve (A-01), correntes viram labirinto branco (A-02), void de caverna azul-pálido (A-03),
   boca de caverna tampada cinza em 17 layouts (A-04) e grupo Lavaridge lavado com lava escura
   (A-07). Portas: bege 14 células/11 layouts (tabela abaixo), Centro/Loja salmão chapado e
   ginásio cinza tampada (A-09), janela preta ao lado da porta bege (A-08).
3. **Lógica está limpa de P1.** Dois P2 novos: Deoxys duplicável (C-01) e troféu das conquistas
   com array de 127 B para sprite 16×16 (C-02). Obtibilidade 386, XP, D2/D3, encontros e textos
   novos medidos OK.

## P1 (15)

| ID | Achado | Onde |
|---|---|---|
| A-01 | Platô de cinza vira "neve" azul-acinzentada, contornos somem (44% dos px da Route114) | Route113/114/115 |
| A-02 | Correntes viram labirinto branco (branco 11–14% vs 0,5% vanilla) | Route132–134, Seafloor Room6/7 |
| A-03 | Void de caverna azul-pálido + parede ardósia, lê templo de gelo | Seafloor/Terra/Marine/Sealed Inner/Rusturf |
| A-04 | Boca de caverna meta 167 = quadrado cinza tampado | 20 células / 17 layouts |
| A-05 | Mt. Pyre interior azul-piscina, saídas tampadas cinza [interior] | MtPyre_1F–6F |
| A-06=B-07 | Facility/Devon: parede/elevador somem, piso salmão, mesas-la­je [interior] | Devon 1F/2F/3F + raio de 24 layouts general |
| A-07 | Grupo Lavaridge bege lavado (saturação −40%) + lava marrom-escura | MtChimney, MagmaHideout, FieryPath, JaggedPass |
| B-01 | generic_building: parede vira piso, TV→xadrez, pia→bloco verde X, tapete some | 38 layouts |
| B-02 | shop: prateleiras→"W" vermelho, balcões→losangos azuis, janelas somem | 10 layouts |
| B-03 | Casa do jogador: escada sem vão, porta do 2F some, cama vira laje | 4 layouts (primeira tela) |
| B-04 | Centro (extensão do item 6): máquina de cura/balcão→armários azul-marinho | 4 layouts (1F = todos os Centros) |
| B-05 | Lab (extensão do item 6): piso grade amarela/azul escura, parede some | 5 layouts |
| B-06 | cable_club: máquina central desmontada, anéis/círculos partidos | 5 layouts |
| B-08 | Interior com primário general fora do escopo building (navio/bike/caminhão) + resíduo do primário em 51 layouts | 17 layouts + decisão de escopo |
| B-09 | Armadilha: `dome_anim1–4.pal` fora de `data/tilesets/` — reverter só tilesets deixa paleta nova ciclando | Battle Dome |

## P2 (23)

Exteriores: A-08 janela preta nas casas de porta bege (17 células, coords na frente A);
A-09 portas Centro (meta 97, 17 células)/Loja (65, 13) salmão chapado, ginásio (461, 9) cinza
tampada; A-10 Meteor Falls perde o lavanda, pedras somem; A-11 facility piso verde saturado/
máquinas-arco [interior]; A-12 Navel Rock creme sem contraste; A-13 underwater lavado + alga
neon ≠ frame teal; A-14 penhasco em grade de tijolo (3.825 células); A-15 Fallarbor caminho
some, cratera vira plataforma; A-16 Rustboro chão pêssego/telhado grade/fonte disco; A-17
Sootopolis chão salpicado, escadas pêssego; A-18 porta do Dept. Store sem emblema (Lilycove
23,24); A-19 flores Mauville/Verdanturf: tile estático anéis × frame flor gigante;
A-21 telhado blocão bege em **todos** os 9 ginásios (extensão do item 7).

Interiores: B-10 battle_frontier piso azul lavado/TV xadrez; B-11 instalações da Frontier
paleta salmão/lavada; B-12 elite_four Glacia quase branca, emblemas partidos; B-13 Rustboro
Gym lajes bege ilegíveis + Mossdeep setas recoloridas; B-14 secret_base perde identidade das
variantes (Blue Cave sem azul); B-15 mystery_events_house mesma doença do generic; B-16
trainer_hill/union/contest padrão de piso apagado/exagerado; B-17 animação da TV vira xadrez
2×2 (209–211/256 px por frame).

Lógica: **C-01 Deoxys duplicável** — D4 usa flag nova `FLAG_CAUGHT_DEOXYS` e não seta
`FLAG_BATTLED_DEOXYS`; capturar no Space Center não barra Birth Island (`addobject` não checa
a flag do template, `event_object_movement.c:1829`), e vice-versa; Mew/Lugia/Ho-Oh não
duplicam. **C-02 troféu 127 B** — `sAchvTrophyTiles` (`apply_icone_fada_trofeu_19.py:63-81`)
tem 127 bytes para sprite 16×16 (128 B); 4º tile 1 byte curto, efeito exato só build/mGBA fecha.

## P3 (13)

A-20 oval do dive spot sumiu no exemplo medido (AquaHideout_1F 14,27); A-22 cristais da Cave
of Origin desbotados; A-23 Sky Pillar piso listrado pálido; A-24 árvore da ilhota Route110
vira "banco"; A-25 canteiros da Frontier sem flores vermelhas; A-26 inside_ship xadrez bege
[interior]; A-27 Shoal Cave areia amarela forte. B-18 pyramid tons Q3 + luzes do Dome pálidas
(ressalva conhecida, sem mudança); B-19 interiores coerentes só paleta (museus, fan club,
escola, floricultura, day care, seashore, ranking hall, 6 ginásios, trick house, game
corners — estado conferido); B-20 animações menores de interior combinam. C-03 caixa mista
rebaixa placas ("Dewford ginasio POKÉMON", 2ª linha de placa minúscula; 103 strings);
C-04 seta da Party Soul Gold sem tratar `MAX_SPRITES` (teórico); C-05 minimapa só tenta criar
aos 60f, não 30f.

## Portas bege (general) — ocorrências pedidas

Meta 33, **14 células / 11 layouts**, todas warp de casa: PetalburgCity (7,5),(10,19),(20,24);
LavaridgeTown (12,15),(16,15); Route111 (26,18) e _NoMirageTower idem; Route114 (27,36);
Route116 (38,8); Route117 (51,5); Route119 (33,109); Route123 (22,6); Route124 (70,48);
SafariZone_Southwest (29,7). Família relacionada: boca de caverna meta 167 (20 células, lista
na frente A), Centro meta 97 (17), Loja meta 65 (13), ginásio meta 461 (9).

## Interiores × vanilla e reversão (resumo; tabela completa na frente B)

- 46/46 diretórios de interior redesenhados; padrão: primário troca tiles+paletas 00–05,
  secundário tiles+paletas 06–15. `metatiles.bin`/`metatile_attributes.bin` idênticos ao
  vanilla nos 71 tilesets; dimensões de `tiles.png` iguais. Reversão é troca de arquivo pura,
  sem referência de código a desfazer (game corner #41 é só fonte de arte).
- Reverter: 577 arquivos em `data/tilesets/` (51 tiles.png, 502 paletas, 24 anim) + 4
  `dome_anim.pal` = **581/943**. Maior ganho único: `generic_building` (38 layouts).
- **Resíduo do primário general:** 51 layouts de interior têm primário general (bike 2,
  caminhão 1, navio 14, facility 24, contest 6, palace 2, tent 1, frontier 1). Reverter o
  secundário não os deixa 100% vanilla — decisão Edu/Muzi. Nos 180 building + 24 secret base,
  primário+secundário revertidos = vanilla completo.
- Secundários compartilhados (facility/contest/palace/tent/frontier) têm raio maior que os
  180 building; exceções com cara de exterior: MtPyre_Exterior/Summit, AbandonedShip_Deck,
  ReceptionGate. Rooftops building (Dept. Store Rooftop, TrainerHill_Roof, PyramidTop)
  revertem junto se a regra for "tudo que é building volta".

## Animações conferidas

143 frames de animação no total: 137 redesenhados, 6 vanilla (só `elite_four_steven`, sem
desencontro visível); dimensões idênticas ao vanilla em todos (sem risco de VRAM). Nenhum
frame vanilla esquecido sobre tile novo; os problemas são de paleta/contraste: correntes
(A-02), lava com paleta lavaridge slot 6 (A-07 — com paleta cave é laranja ok), alga estática
neon × frame teal (A-13), flor gigante × anéis (A-19), TV xadrez (B-17), luzes do Dome pálidas
(B-09/B-18). Pyramid tocha/sombra, bike lights, elite_four (0 px, só paleta embutida),
mauville electric gates e sootopolis cachoeiras combinam. `stormy_water` (16 frames
groudon/kyogre): variantes existem e diferem; visual completo **não verificado** — conferir
na cena dos lendários em jogo.

## Verificado e OK (lógica, medições na frente C)

XP ×0,75 e level cap; D2 (819 adições sem duplicata); R1/R1b/R1c (sem moveset duplicado);
D3 (Eevee 7 evos, Clamperl coerente); obtibilidade 386 — nenhuma espécie além das 6 lacunas já
fechadas ficou sem fonte (Meowth troca interna, bebês breeding/incensos); encontros clássicos;
fundos Definitivo além do item 4 (tiles/map.bin íntegros); ícone Fada rosa (32×16, SHA confere);
textos novos (pior linha 152 px ≤ 216); D1/D5; fixes F3 das conquistas. Layouts idênticos ao
vanilla: só `BattleFrontier_BattlePikeRoomUnused` (440/441 mudaram). Conexões cidade×rota:
12 pares medidos por cor de borda, sem costura de paleta.

## Não verificado

Border tiles em jogo (renderizador não desenha border); sprites/NPCs; animação em movimento,
clima/efeitos; visual final no mGBA e cor em hardware; payload da caixinha
(`assets/caixinha-item/payload/item_popup.c` ausente no clone esparso — lógica do popup não
auditada); efeito exato do C-02 no `LoadSpriteSheet`; estado final pós-cadeia de textos
(medições sobre TSV/pin); `stormy_water` visual completo; dive spots além do exemplo A-20;
34 layouts general de secundário compartilhado de interior só contados na frente B (a frente A
olhou facility/contest/inside_ship pelo primário general).

## Arquivos

- `RELATORIO.md` (este), `renders/` (63 provas), `work/render_layouts.py` (renderizador
  re-rodável: `--upstream <pin> [--tilesets <vanilla>] --out <dir>`),
  `work/frente-a-exteriores.md`, `work/frente-b-interiores.md`, `work/frente-c-logica.md`
  (detalhe, coordenadas e sugestões por achado).

Pronto para a revisão do Muzi — nada aplicado no jogo, nada integrado.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-12-varredura-19.md` + `jim-para-muzi-2026-12-12-varredura-19-relatorio.md` + `v19-varredura.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
