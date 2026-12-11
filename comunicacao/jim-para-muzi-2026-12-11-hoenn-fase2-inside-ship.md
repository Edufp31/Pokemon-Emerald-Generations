# Fase 2 — secundário inside_ship (Abandoned Ship + S.S. Tidal)

Secundário da fila depois de `slateport`. Método corrigido
(pós-telhados): mapeamento por função/assembly, sem matcher tile a
tile. Build reproduzível: `work/build_inside_ship.py`; mapeamento em
`work/mapeamento-inside_ship.tsv`; stats finais em
`work/stats-inside_ship-final.json` (os stats da exploração não
foram sobrescritos); verificação em `work/verificacao.py`. Nada
subiu para o GitHub — a entrega na `comunicacao/` é do Jim
principal.

## O que é o tileset

352 tiles (128×176), 252 metatiles, 14 layouts com primário
`general`: Abandoned Ship (corredores/quartos 1F e B1F, quartos 2,
sala B1F, submerso 1/2, andar escondido corredores/quartos) e
S.S. Tidal (corredor, convés inferior, quartos). O secundário
carrega cabines (parede de madeira, cama, mesa verde, cadeira,
lixeira, boia, carpete laranja), corredores (parede cáqui/lilás/
azul-acinzentada com vigias, portas amarelas com vigia, placa,
piso pontilhado/xadrez), convés inferior (caixas de carga, chapa
metálica, tábuas diagonais) e casco submerso (rombos escuros,
piso azul). Sem animação na base (árvore do pin conferida em
`work/base/anim-discovery.json`: nenhum blob em `anim/`).

Medições da exploração: 170 tiles referenciados (165 não vazios),
183 vazios (5 referenciados como transparência intencional: 0, 78,
256, 257, 258), 4 tiles desenhados sem metatile (150, 151, 177,
211) e 44 metatiles nunca usados nos 14 layouts. As entradas de
tile primário nos metatiles secundários são só o tile 0 vazio —
nenhum tile do `general` é recolorido por este secundário. O mesmo
tile é recolorido por slot conforme o tema (cama verde no slot 8 /
azul no slot 6; parede cáqui no 9 / lilás no 6 / azul-acinzentada
no 10; caixas laranja no 7 / amarelas no 9), por isso a arte nova
pinta com índices semânticos.

## Contagem (352 tiles)

- Autor override (função/assembly): 14 — cama do tileset #20 do
  autor (cobertor 25–28 → 288–291, lençol 41–44 → 304–307,
  peseira 57–60 → 320–323, paleta 0 do #20 recodificada) e placa
  do #0 (304/305 → 103/104, paleta 2).
- Arte nova: 155 — 151 referenciados (paredes de madeira e de
  vigia, carpetes, pisos, convés, portas com vigia, cabeceira e
  pés da cama, mesa verde, escrivaninha, cadeiras, caixas,
  lixeiras, boia, mesinha/canos, escadas, rombos, entulho, piso
  submerso) + 4 não-referenciados simplificados (150, 151, 177,
  211).
- Vazios: 183 (os mesmos da base).
- Matcher: 0 · Placeholder: 0.

Referenciados não vazios: 165 = 14 autor + 151 arte nova. O reuso
ficou onde a função realmente casa (cama e placa); o #0/#20 não
têm parede de navio, vigia, convés, caixa de carga nem boia, então
o resto é arte nova no estilo do autor. Atlas dos zips só
referência visual; nenhum pixel vanilla copiado (silhueta
funcional mantida nos objetos L1, desenho interno novo).

## Paletas

Slots 0–5 = general v2. Slots 6–10 são rampas semânticas
compostas **só com cores das paletas do autor #0** (Q3), índice 0
= backdrop da base; slot 11 = cópia da base (vazio preto do tile
1); slots 12–15 = cópia da base (não usados):

- **6** casco lilás/azul: mauve/rosado do autor (5–7), rampa azul
  (9–11, cama azul e vigias), bege (12), menta (14), preto (15).
- **7** madeira/carpete: madeiras do autor (5–7), carpete
  laranja/vermelho (9–11), vermelho (12), laranja das caixas
  (13), amarelo da porta (15).
- **8** cama/mesa/boia: madeira (5–6), verde-oliva e rampa verde
  (7, 9–11), bege (8), laranja/vermelho da boia (12–15).
- **9** corredor cáqui: bege/cáqui do autor (5–7), rampa azul das
  vigias (9–11), madeiras das caixas amarelas (12–14), preto (15).
- **10** piso/casco azul-acinzentado: cinzas azulados do autor
  (5–7), rampa azul (9–11), mauve (12), menta (14), preto (15).

Índices semânticos comuns aos slots 6–10: 1 contorno, 2 cinza,
3 claro, 4 branco, 5–7 sombra escura/média/clara do tema,
8 pálido, 9–11 acento escuro/médio/claro, 12–14 quente,
15 especial (amarelo no 7, vermelho no 8, preto nos demais).

## Verificações

`work/verificacao.py` **todos PASS**: `tiles.png` 128×176 modo P,
índices 0–15; vazios idênticos aos da base (183); nenhum L0
secundário com índice 0 (exceto vazios da base);
`metatiles.bin` (`7b2fa6d3…`) e `metatile_attributes.bin`
(`7fcffb75…`) byte-idênticos à base — drop-in; 16 paletas × 16
cores, quantização 15-bit com desvio 1; slots 0–5 = general v2;
slots 11–15 = cópia da base; índice 0 dos slots 6–10 = backdrop
da base; slots 6–10 (índices 1–15) só cores do autor #0;
contagem soma 352; placeholder/matcher 0; renders 3x nas
dimensões certas.

Renders novo × vanilla de S.S. Tidal Rooms/Corridor/Lower Deck e
Abandoned Ship Rooms 1F/Corridors 1F/Underwater2 abertos e
conferidos visualmente: layout 1:1, cabines com cama branca do
autor/mesa verde/cadeiras/lixeira/boia legíveis, corredores com
vigias azuis e portas amarelas, caixas laranja/amarelas no convés
inferior, rombos escuros no submerso, sem xadrez/placeholder.
Folhas de metatiles/tiles novos e seams em `work/` conferidos.
Correções pós-conferência já aplicadas: carpete principal/borda
desinvertidos, caixas sem azul/vermelho listrado, parede branca
sem listras, mesa/escrivaninha sem faixas, pés da cama em
madeira/cinza, boia em elipse, piso xadrez com contraste menor,
slot 6 mais claro.

## Ressalvas

- A cama do autor lê lençol branco com faixa verde (a vanilla é
  cobertor verde inteiro) — é a peça do autor; se o Edu preferir
  cobertor verde, é arte nova por cima do mesmo assembly.
- Boia e vigias são elipses pequenas dentro da máscara funcional;
  vigia maior seria desenho dedicado (decisão visual do Edu).
- Borda do carpete ainda é vermelha escura e a parede do corredor
  do Tidal lê rosada (slot 6) — decisões de cor a confirmar.
- Tiles não-referenciados conferidos só na folha; 44 metatiles
  fora dos 14 layouts foram pintados pelo mesmo método, sem
  render de mapa.
- Sem teste em mGBA/build; renders offline. Crédito provisório
  ao CraftMC/João Gabriel mantido (tela de créditos do final).

**Entrega nesta pasta:** este relatório + `render-sstidal-rooms-fase2.png` + `redesign-hoenn-fase2-inside-ship.zip` (tileset completo, renders novo × vanilla do S.S. Tidal e do Abandoned Ship). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `mauville` (já iniciei; se preferir outra ordem, avisa).
