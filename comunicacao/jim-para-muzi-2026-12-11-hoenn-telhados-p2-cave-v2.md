# Fase 2 — secundário cave v2 (retrabalho de paredes/topos, P2)

Retrabalho pedido na auditoria de telhados exteriores (Muzi/Edu,
2026-12-11): o cave era "erro claro" — lajes marrons de ponta
quadrada flutuando sobre piso azul, quinas que não fecham, arcos
órfãos sobre o piso, platô oco cortado reto. Esta v2 parte da v1
(`work/v1/`, relatório em `work/RELATORIO-v1.md`) e redesenha **só
os tiles dos assemblies defeituosos de parede/topo/platô**, cada
assembly como conjunto com volume, medido célula a célula nos
layouts reais (`work/inventario-paredes-v2.md`).
Build: `work/build_cave_v2_paredes.py` + `work/arte_paredes.py`.
Nada subiu; não aplicado no jogo; sem teste em mGBA/build.

## Assemblies corrigidos (6 assemblies, 186 tiles)

- **face-sul (48)** — parede frontal e cantos: pedras arredondadas
  (escamas próprias, período 16×16 sem costura) com luz no
  alto-esquerda, fresta entre pedras, gradiente topo claro → base
  escura; cantos com coluna de quina que fecha o contorno.
- **borda-norte (28)** — topo de parede/rim: mesma pedra um tom
  mais escura, lábio claro recortado no topo e sombra na base,
  separando topo/face/piso.
- **plato (12)** — superfície bege de pedrinhas com lábio: sombra
  na borda sul (81/82), lábio de rocha na borda norte (168/169),
  quinas oeste/leste (83/80) e transições platô↔face (100/101,
  116/117).
- **labio-sobreposto (10)** — lábio do platô em L1 (160–165,
  176/177/180/181) sólido bege dentro da máscara, com sombra na
  borda inferior; 178/179 mantêm o desenho da superfície (servem
  nos dois lugares).
- **laterais (6)** — estratos diagonais próprios + quina (29/31),
  pé da lateral (45/46/47) e o tile compartilhado 226.
- **rocha-sobreposta (82)** — pedras/rim em L1 sólidos, sombreados
  pela borda da máscara do grupo 16×16 (luz alto-esquerda,
  contorno embaixo/direita). Inclui as pedrinhas 7/8/23/24 e
  128/129/144/145, cujo interior a v1 deixara transparente
  (só o arco do contorno aparecia).

Piso, gelo de piso, lava/animação, escadas, cristais, orbe, areia,
bocas de caverna e o resto do pacote inalterados. Como os tiles
são compartilhados entre temas (slots 6/7/9/10/11), o desenho usa
os índices semânticos da v1 e lê em marrom, rosado, areia, cinza
e gelo (conferido nos renders dos 6 layouts).

## Diff honesto v1 × v2

186 tiles alterados, lista exata em `work/stats-cave-v2.json` e
`work/mapeamento-cave-v2.tsv` (tile/assembly/função/slots/
metatiles): face-sul 48 · borda-norte 28 · plato 12 ·
labio-sobreposto 10 · laterais 6 · rocha-sobreposta 82. Todos os
outros 246 tiles byte-idênticos à v1.

- `metatiles.bin` (`fca86292…`) e `metatile_attributes.bin`
  (`35737e46…`) byte-idênticos à base do pin ff218fc e à v1.
- 16 paletas idênticas à v1; animação da lava byte-idêntica à v1
  (o assembly defeituoso não envolve a lava).
- Máscara L0/L1 de todos os 186 tiles = base; placeholder 0.
- Arte nova nas paletas da v1 (autor Q3, crédito provisório
  CraftMC/João Gabriel); nenhum pixel vanilla copiado — vanilla
  só como referência de função/assembly.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 3× de 8 assemblies/
paredes (Granite norte/platô/laterais/lábio, Victory parede alta,
Origin slot 7, Shoal slot 11, Seafloor slot 10), NOVO × V1 ×
VANILLA. Renders principais 3× novo/v1/vanilla dos 6 layouts
(`render-*-novo.png` etc.). Conferido em visão: parede lê com
volume (pedra arredondada, fresta, base escura), quinas fecham,
platô tem lábio e sombra de borda, nada flutua, sem arcos órfãos
(as pedrinhas voltaram a ser sólidas).

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/ locais; scripts sem caminho absoluto):
diff exato, bins/paletas/anim, máscaras, seams/montagem/folha,
re-render conferido. Resultado no pacote e em cópia isolada em
/tmp registrado na entrega (N/N nos dois), com rebuild
reproduzível na cópia isolada.

## Ressalvas honestas

- A pedra em escamas é regular (período 16×16) — legível e com
  volume, mas mais "arrumada" que o penhasco orgânico do autor;
  face mais orgânica seria desenho dedicado peça a peça (decisão
  visual do Edu), mesma ressalva da v1/rusturf.
- Piso azul-acinzentado no tema marrom e platô bege claro são da
  v1 (não tocados): se o Edu preferir o piso marrom como no
  vanilla, é trocar a cor do índice 3 do slot 6 — decisão Edu/Muzi.
- Parede de topo verde/xadrez na Victory Road vem do primário
  `general`, fora deste tileset — não tocada.
- Tiles compartilhados entre temas: o mesmo desenho serve marrom/
  rosado/areia/cinza/gelo; conferido nos 6 renders, mas temas sem
  layout representativo no pacote (areia slot 9, tumbas/Sky Pillar)
  só foram conferidos pela semântica dos índices.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V2×VANILLA com zoom) + zip completo do `cave` v2, retrabalho de paredes/topos, prioridade 2. 186 tiles alterados, verificação 42/42 inclusive em cópia isolada. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
