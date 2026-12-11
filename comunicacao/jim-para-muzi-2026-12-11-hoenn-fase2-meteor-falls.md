# Fase 2 — secundário `meteor_falls` (Meteor Falls 1F/B1F + caverna do Steven)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada subiu para o
GitHub; entrega apenas pacote local.

## O que é o tileset

464 tiles (128×232), 159 metatiles, 5 layouts (todos com primário
`general`): MeteorFalls_1F_1R 30×42, MeteorFalls_1F_2R 30×32,
MeteorFalls_B1F_1R 29×38, MeteorFalls_B1F_2R 11×18 e
MeteorFalls_StevensCave 30×32. Conteúdo do secundário: piso/platô,
paredes e bordas de rocha, colunas/estalactites amarelas, bocas de
caverna, rampa de areia (slot 7), cratera do meteoro (slot 8),
escadas, pedra grande, placa e pedrinhas. **Sem animação no
secundário**: a descoberta na árvore do pin
(`work/base/anim-discovery.json`, prefixo
`data/tilesets/secondary/meteor_falls/`) não achou nenhum blob
`anim/`, então nenhum `anim/` foi criado.

**Cachoeira/água/ponte são do primário, não deste secundário.**
Conferido nos dados: os metatiles de água (ex. 368), cachoeira
(336/337/344/345, tiles 432–447 do primário) e ponte de madeira
(76/84/185) usados nos 5 layouts são do `general`, já redesenhado na
fase 1 (general v2, com `anim/waterfall/` e `anim/water/` próprios).
Nos renders novos a cachoeira do general v2 lê legível, com espuma
branca na base — é essa peça que Ever Grande vai reusar, sem
duplicar desenho no secundário. O que o `meteor_falls` contribui ao
redor dela são as paredes/platôs/bordas redesenhados aqui.

Linguagem de caverna do `rusturf_tunnel`/`cave` reusada: platô bege
de escamas, faces rosadas em estratos, boca e pedrinhas do autor.
Silhueta funcional (máscara) mantida nas sobreposições; desenho
interno novo.

## Contagem (464 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 232 |
| autor override (função/assembly) | 12 |
| autor não-referenciado | 109 |
| vazios (idênticos à base) | 111 |
| placeholder | 0 |
| matcher | 0 |

Referenciados não vazios: 244 = 232 arte nova + 12 autor (os 2
referenciados vazios 274/275 ficam vazios como na base).
Arte nova por tema: rocha/parede 75, rocha de sobreposição 39,
estalactite/coluna amarela 41 (caneluras verticais originais),
rampa de areia 16, cratera do meteoro 16 (anéis concêntricos no
assembly 32×32 dos metas 130/131/138/139), boca/parede escura 14,
piso/platô 11, escada 8 (base + trilhos), pedra grande 4, placa de
pedra 4, rocha com brilho 4.
Autor override: bocas de caverna dos metas 2 e 13 (tiles
5/6/21/22 e 9/10/25/26 = assembly do metatile 169 do autor,
302/303/318/319) e pedrinhas do meta 15 (7/8/23/24 = assembly do
metatile 416 dele, 310/311/326/342), recodificados para a rampa
semântica do slot 6. Não-referenciados com desenho (109) receberam
peças de rocha/penhasco do autor em ciclo, recodificadas — nenhum
pixel vanilla sobra na folha.

## Paletas

Slots 0–5 = `general` v2. Slots secundários usados são só 6, 7 e 8,
montados só com cores das paletas do autor (Q3) nas posições de
índice que a base usa: 6 = piso bege + rampa de rocha rosada
(índices 1–7), branco 8, rampa amarela das estalactites 9–14, boca
escura 15; 7 = mesmo piso 2–4 + rampa da areia 9–11 em terracota
do autor (ele não tem o roxo vanilla — decisão de estilo a
confirmar); 8 = rampa da cratera 11–14. Índice 0 de cada slot = o
da base; slots 9–15 = cópia da base (não usados pelos metatiles).

## Renders

3x novo × vanilla de todos os 5 layouts:
`render-meteor-falls-1f-1r-*`, `render-meteor-falls-1f-2r-*`,
`render-meteor-falls-b1f-1r-*`, `render-meteor-falls-b1f-2r-*`,
`render-meteor-falls-stevens-cave-*`. Conferidos visualmente (1F_1R
inteiro + recorte, B1F_1R, 1F_2R, B1F_2R, StevensCave, folhas de
metatiles e seams em `work/`), com correções antes da entrega:
contraste das faces (menos “tijolo”), estalactite menos neon,
cratera menos “alvo”, pedrinhas menos azuladas. Layout 1:1 com o
vanilla; cachoeira/água do general v2 legíveis; sem
xadrez/placeholder.

## Verificações

`work/verificacao.py`: **25/25 PASS** — tiles indexado modo P
128×232, índices 0–15, vazios idênticos à base (111), nenhum L0
secundário com índice 0 (exceto os vazios intencionais da base),
bins byte-idênticos (metatiles `7accff93cdd2…`, atributos
`4b9b872436d6…`), 16 paletas × 16 cores quantizáveis 15-bit,
slots 0–5 = general v2, slots 6–8 só cores do autor, índice 0 =
backdrop da base, slots 9–15 = cópia da base, contagem soma 464,
placeholder/matcher 0, renders 3x nas dimensões certas, sem
`anim/` (base não tem animação no secundário). Build reproduzível:
`work/build_meteor_falls.py` (busca da base em `work/fetch_base.py`,
exploração em `work/explora.py`, mapeamento em
`work/mapeamento-meteor_falls.tsv`, stats em
`work/stats-meteor_falls-final.json`).

## Ressalvas honestas

- Faces em estratos horizontais regulares por padrão — pedra em
  camadas legível, mas mais “arrumada/tijolo” que o penhasco
  arredondado do autor (mesma ressalva de rusturf/cave/fallarbor).
- Rampa de areia virou terracota/salmão nas cores do autor, sem o
  roxo vanilla; a borda superior mantém o dither funcional da
  máscara (franja xadrez fina). Decisão visual do Edu.
- Estalactites são caneluras verticais regulares; leem como coluna
  amarela, sem a ponta orgânica peça a peça do vanilla.
- Cratera em anéis concêntricos regulares; boca do autor lê pequena
  (assembly 16×16, como no vanilla). Placa/brilho e escada leem
  pequenos no render; conferidos na folha de metatiles.
- 109 tiles não-referenciados são peças do autor em ciclo,
  conferidos só na folha — não aparecem em nenhum layout. Metatiles
  secundários nunca usados nos 5 layouts (44) foram pintados pela
  mesma função dos vizinhos.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

**Entrega nesta pasta:** este relatório + `render-meteor-falls-fase2.png` + `redesign-hoenn-fase2-meteor-falls.zip` (tileset completo, renders novo × vanilla dos 5 layouts). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `lavaridge` (já iniciei; se preferir outra ordem, avisa).
