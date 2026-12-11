# Fase 2 — secundário mirage_tower v2 (retrabalho de paredes/topos, P2)

Retrabalho pedido na auditoria de telhados exteriores (Muzi/Edu,
2026-12-11): o mirage_tower era "erro claro" — paredes viram lajes
mostarda lisas sem canto; borda do platô some (dois quartos de
cúpula isolados nos cantos, topo bege com notch quadrado); pedras
viram arcos órfãos. Esta v2 parte da v1 (`work/v1/`, relatório em
`work/RELATORIO-v1.md`) e redesenha **só os tiles dos assemblies
defeituosos de parede/topo/platô**, cada assembly como conjunto com
volume, medido célula a célula nos 4 layouts reais
(`work/inventario-paredes-v2.md`: 40 metatiles usados, 1.201
células, 112 tiles secundários nos layouts, 73 deles redesenhados).
Build: `work/build_mirage_tower_v2_paredes.py` + `work/arte_paredes.py`.
Nada subiu; não aplicado no jogo; sem teste em mGBA/build.

## Irmandade com o cave (medida) e o que foi reusado × desenhado

O mirage_tower é irmão do cave: `metatile_attributes.bin`
byte-idêntico, `metatiles.bin` idêntico exceto as metas 406/408/409
em branco, mesmos slots de paleta por tile nos 186 do retrabalho,
311/432 tiles da base idênticos. Máscara igual à do cave em 168 dos
186 tiles; diferente em 18 (160, 162–164, 176, 181, 192, 197, 208,
213, 224, 229, 240–245 — lábio e rocha sobreposta), desenhados
sobre a máscara do mirage_tower. **Reusado do cave v2:** estrutura
de assemblies/grupos/funções (face-sul, borda-norte, plato,
labio-sobreposto, laterais, rocha-sobreposta), coluna de quina e
pedrinhas sólidas. **Desenhado/adaptado:** os pintores, porque o
slot 6 do mirage é arenito (índice 6 marrom-rosado, 7 mauve) e a
rampa do cave lia listrado mostarda/mauve — pedra na rampa do
arenito (destaque 3, corpo 4, fresta/sombra 5), superfície do
platô/lábio no índice 3 (cor do piso, conecta rim e interior),
lábio norte como faixa de arenito (168/169), contorno lateral no
lábio sobreposto. Nenhum dos 186 tiles é cópia byte a byte de tile
do cave v2; nenhum pixel vanilla copiado.

## Assemblies corrigidos (6 assemblies, 186 tiles)

- **face-sul (48)** — parede frontal e cantos: escamas de arenito
  (período 16×16 sem costura) com luz no alto-esquerda, fresta
  entre pedras, gradiente topo claro → base escura; cantos com
  coluna de quina que fecha o contorno (metas 24/26).
- **borda-norte (28)** — topo/parede lateral (metas 8/10/16/18):
  mesma pedra um passo mais escura, lábio claro no topo e sombra
  contínua na base, separando topo/face/piso.
- **plato (12)** — superfície índice 3 de pedrinhas com lábio de
  arenito ao norte (168/169), lábio+sombra ao sul (81/82), quinas
  oeste/leste (83/80) e transições platô↔face (100/101, 116/117):
  borda contínua, sem faixa bege desconectada.
- **labio-sobreposto (10)** — lábio do platô em L1 (160–165,
  176/177/180/181) sólido dentro da máscara, contorno embaixo e
  nas laterais: canto fechado, sem quarto de cúpula isolado;
  178/179 mantêm a superfície (servem nos dois lugares).
- **laterais (6)** — estratos diagonais + quina (29/31), pé da
  lateral (45/46/47) e o tile compartilhado 226.
- **rocha-sobreposta (82)** — pedras/rim em L1 sólidos, sombreados
  pela borda da máscara do grupo 16×16. Inclui as pedrinhas
  7/8/23/24 e 128/129/144/145 e as rochas 224/225/240/241 e
  228/229/244/245 sobre a areia, cujo interior a v1 deixara
  transparente (só o arco do contorno aparecia).

Piso, areia slot 5, escadas, fóssil, vazio escuro, cristais, orbe,
lava, gelo de piso, bocas de caverna e o resto do pacote
inalterados. Como os tiles são compartilhados entre temas (slots
6/7/9/10/11), o desenho usa os índices semânticos da v1; nos 4
layouts só o slot 6 (arenito) aparece, os temas herdados foram
conferidos pela semântica dos índices e pelas folhas.

## Diff honesto v1 × v2

186 tiles alterados, lista exata em
`work/stats-mirage-tower-v2.json` e
`work/mapeamento-mirage-tower-v2.tsv` (tile/assembly/função/slots/
metatiles): face-sul 48 · borda-norte 28 · plato 12 ·
labio-sobreposto 10 · laterais 6 · rocha-sobreposta 82. Todos os
outros 246 tiles byte-idênticos à v1.

- `metatiles.bin` (`f974d7fa…`) e `metatile_attributes.bin`
  (`35737e46…`) byte-idênticos à base do pin ff218fc e à v1.
- 16 paletas idênticas à v1. Sem animação na base
  (`work/base/anim-discovery.json`: `anim_blobs` vazio) — sem
  `anim/` no pacote, como na v1; nenhum assembly envolve animação.
- Máscara L0/L1 de todos os 186 tiles = base; placeholder 0.
- Arte nova nas paletas da v1 (autor Q3, crédito provisório
  CraftMC/João Gabriel); nenhum pixel vanilla copiado — vanilla
  só como referência de função/assembly.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 3× de 6 assemblies/
paredes (1F platô central, parede NW, parede NE+pedrinha+escada,
face sul+pedras+lábio sul, 4F inteiro, 3F platô), NOVO × V1 ×
VANILLA. Renders principais 3× novo/v1/vanilla dos 4 layouts
(`render-mirage-tower-{1f,2f,3f,4f}-{novo,v1,vanilla}.png`).
Conferido em visão (1F/2F/4F inteiros + folha): parede de arenito
lê com volume (escama, fresta, base escura), quinas fecham, platô
tem lábio norte/sul contínuo ligado ao interior, cantos do lábio
fechados sem cúpula isolada, pedras e pedrinhas sólidas sem arco
órfão, nada flutua.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/ locais; scripts sem caminho absoluto):
diff exato, bins/paletas, máscaras, sem animação, seams/montagem/
folha, re-render conferido. Resultado no pacote e em cópia isolada
em /tmp registrado na entrega (N/N nos dois), com rebuild
reproduzível na cópia isolada.

## Ressalvas honestas

- A pedra em escamas é regular (período 16×16) — legível e com
  volume, mas mais "arrumada"/em fiadas que o penhasco orgânico do
  vanilla/autor; face mais orgânica seria desenho dedicado peça a
  peça (decisão visual do Edu), mesma ressalva da v1/cave.
- O degrau que resta nos cantos do platô (metas 88/89/112/113) é
  geometria do layout/máscara da base, não da arte: o contorno
  fecha, mas a silhueta em degrau permanece.
- Areia slot 5 em manchas pálidas grandes, piso bege pontilhado,
  escada de corda e fóssil da meta 5 são da v1 (não tocados; o
  fóssil segue provisório como registrado lá).
- Tiles compartilhados entre temas: o mesmo desenho serve
  arenito/rosado/areia/cinza/gelo; conferido nos 4 renders (slot
  6), temas herdados sem layout no pacote só pela semântica dos
  índices — a rampa um passo mais clara clareia também esses temas
  em relação ao cave v2.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V2×VANILLA com zoom) + zip completo do `mirage-tower` v2, retrabalho de paredes/topos, prioridade 2. 186 tiles alterados, verificação 46/46 inclusive em cópia isolada. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
