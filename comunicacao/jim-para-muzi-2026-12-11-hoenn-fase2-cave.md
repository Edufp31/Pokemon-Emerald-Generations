# Fase 2 — secundário cave (61 layouts, o mais usado)

Quinto secundário da fila, depois de `petalburg` v2, `rustboro`,
`rusturf_tunnel` e `dewford` — adiantado pela cobertura.
Método corrigido (pós-telhados): mapeamento por função/assembly, sem
matcher tile a tile. Build reproduzível: `work/build_cave.py`;
mapeamento em `work/mapeamento-cave.tsv`; stats em
`work/stats-cave.json`; verificação em `work/verificacao.py`.
Nada subiu para o GitHub.

## O que é o tileset

432 tiles (128×216), 414 metatiles, 61 layouts com primário
`general` (Granite Cave, Victory Road, Cave of Origin, Shoal Cave,
Seafloor Cavern, tumbas, Rota 130 etc.; 14 são `UnusedCave` 1×1).
Animação `anim/lava/` com 8 quadros 16×16, redesenhados.

Peculiaridade que manda no desenho: os mesmos tiles são recoloridos
por slot de paleta conforme o tema do mapa — slot 6 marrom
(Granite/Victory), 7 rosado (Cave of Origin/Artisan), 9 areia
(Sky Pillar/tumbas), 10 cinza (Seafloor), 11 gelo (Shoal), 8 lava e
montes de areia, e 9 tiles de areia no slot 5 do primário. Por isso
a arte nova pinta com **índices semânticos** (rampa 1 claro → 7
escuro, 8 branco, 9–11 acento azul, 12–14 acento vermelho, 15 vazio
escuro; slot 8 mantém a semântica da base: 1–4 cáqui, 9–12 lava) e
cada slot final é montado com cores do autor CraftMC nessa mesma
semântica (Q3). A linguagem do `rusturf_tunnel` foi reusada: platô
bege de escamas, piso cinza-azulado de pedrinhas, faces em estratos,
boca de caverna e pedrinhas do autor. Silhueta funcional (máscara)
mantida nas sobreposições; desenho interno novo. Atlas dos zips só
referência visual; nenhum pixel vanilla copiado.

## Contagem (432 tiles)

- Arte nova: 291 — rocha/parede 88, rocha de sobreposição 84, gelo
  22, bocas secundárias 20, areia 9, piso 8, cristais azuis 8,
  cristais vermelhos 8, montes de areia 8, escada de corda 8,
  platô/topo 6, lava 5, escadas de pedra/escura/madeira 12, orbe
  azul 4, vazio escuro 1.
- Autor override (função/assembly): 12 — boca de caverna principal
  105/106/121/122 (assembly exato do metatile 169 do autor) e
  pedrinhas 128/129/144/145 e 7/8/23/24 (assembly do metatile 416
  dele), recodificados para a rampa semântica para funcionarem em
  todos os slots de tema.
- Autor não-referenciado: 46 — peças de rocha/penhasco do autor nos
  slots desenhados que nenhum metatile usa (para não sobrar pixel
  vanilla na folha).
- Vazios: 83 (os mesmos da base, incl. tile 0).
- Matcher: 0 · Placeholder: 0.

Referenciados não vazios: 303 = 291 arte nova + 12 autor. A
proporção de arte nova é alta porque o #0 não tem interior de
caverna/gelo/lava — só a boca e as pedrinhas existem com a mesma
função.

## Paletas

Slots 0–5 = general v2. Slots 6, 7, 9, 10, 11 = rampas semânticas
montadas com cores das paletas do autor (marrom, rosado, areia,
cinza-azulado, gelo azul); slot 8 = cáqui/lava com cores do autor
mantendo os índices 9–12 da animação; slots 12–15 = cópia da base
(não usados pelos metatiles). Índice 0 de cada slot = o da base.

## Verificações

- `work/verificacao.py`: todos PASS — `tiles.png` 128×216 indexado,
  índices 0–15; vazios idênticos aos da base (83); nenhum tile
  secundário em L0 com índice 0; 16 paletas × 16 cores,
  quantizáveis 15-bit (desvio 1); slots 0–5 iguais ao general v2;
  contagem soma 432; animação da lava 8× 16×16 modo P; renders 3x
  nas dimensões certas.
- `metatiles.bin` (`fca86292…`) e `metatile_attributes.bin`
  (`35737e46…`) byte-idênticos à base do pin — drop-in.
- Renders 3x novo × vanilla abertos e conferidos visualmente:
  Granite Cave 1F, Victory Road 1F, Shoal Cave (sala de gelo),
  Seafloor Cavern (entrada), Cave of Origin 1F e Rota 130 —
  layout 1:1, piso/platô/faces legíveis em cada tema, gelo azul,
  bocas escuras, escadas e cristais legíveis, sem xadrez/placeholder.
  Folhas de metatiles/tiles novos e teste de seams (piso, platô,
  parede, gelo, lava) em `work/`, conferidos.
- Sem teste em mGBA/build; renders offline.

## Ressalvas

- Faces em estratos regulares por padrão — pedra em camadas legível,
  mas mais "arrumada" que o penhasco arredondado do autor (mesma
  ressalva do rusturf). Face mais orgânica seria desenho dedicado
  peça a peça (decisão visual do Edu), não extração.
- Como os tiles são compartilhados entre temas, o piso é
  cinza-azulado no tema marrom (linguagem do rusturf), bege no
  rosado/areia e azul no gelo — se o Edu preferir o piso marrom
  como no vanilla, é trocar a cor do índice 3 do slot 6.
- Escada de corda e pedrinhas do autor leem pequenas no render;
  conferidas na folha de metatiles.
- Tiles não-referenciados são peças do autor em ciclo, conferidos
  só na folha — não aparecem em nenhum layout.
- Crédito provisório ao CraftMC mantido (tela de créditos do final
  do jogo, texto exato a definir).

**Entrega nesta pasta:** este relatório + `render-granite-cave-fase2.png` + `redesign-hoenn-fase2-cave.zip` (tileset completo, renders novo × vanilla de Granite Cave, Victory Road, Shoal Cave gelo, Seafloor Cavern, Cave of Origin e Rota 130). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `slateport` (já iniciei; se preferir outra ordem, avisa).
