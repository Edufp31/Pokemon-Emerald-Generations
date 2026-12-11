# Fase 2 — secundário `battle_frontier_outside_east` v2 (retrabalho de telhados)

Retrabalho pedido na auditoria de telhados exteriores (Muzi/Edu,
2026-12-11): Pyramid achatada, Palace/Arena em placas sem
cumeeira/beiral, grade azul de janelas no telhado vermelho dos PC
norte/oeste. Esta v2 parte da v1 (`work/v1/`, relatório em
`work/RELATORIO-v1.md`) e redesenha **só os tiles dos assemblies
defeituosos**, cada assembly como conjunto, medido prédio a prédio
no layout real (`work/inventario-telhados-v2.md`).
Build: `work/build_battle_frontier_east_v2_telhados.py` +
`work/arte_telhados.py`. Nada subiu; não aplicado no jogo; sem teste
em mGBA/build. O pacote interior `battle_pyramid` não foi tocado (a
Pyramid aqui é só o prédio exterior) nem o west (outro produtor).

Correção de nome: o prédio sul de telhados dourados é o **Battle
Palace** (a v1 o chamava "Factory"); o do centro é a **Battle Arena**.

## Prédios/assemblies corrigidos (5 prédios, 136 tiles)

- **Battle Pyramid (40)** — degraus como conjunto piso claro +
  lábio + espelho escuro com sombra/contorno, expandindo ciclo a
  ciclo; faces laterais em painéis verticais com silhueta/borda;
  topo com plataforma; frente com plataforma, colunata (viga
  atravessando colunas/vãos escuros), plinto e base; portal central
  com lintel, porta escura moldurada, soleira e escada com
  bochechas. As barras não param mais no meio da face.
- **Battle Arena + portão sul (39)** — telhado escuro de ripas com
  cumeeira, campo, beiral com fascia e contorno; águas laterais
  inclinadas; fachada com pilares, shoji em grade, porta dupla de
  madeira com tachas e base; parede de tábuas, deck com grade,
  balaústres e fascia; postes com capitel (sem fragmentos
  flutuando). O portão sul reusa os mesmos tiles e fecha junto.
- **Battle Palace (34)** — três pavilhões com cumeeira dourada,
  águas marrons com filetes dourados, espigões e beirais com
  sombra; paredes vermelhas com colunas creme/douradas e janela em
  arco; portal com arco dourado, porta escura e soleira.
- **Emblema PC norte/oeste (9)** — medalhão-nuvem branco/azul com
  contorno sobre as bandas do telhado vermelho (lateral espelhada +
  centro simétrico, como os metatiles pedem); acabou a grade azul
  de janelas no telhado.
- **Fachada PC norte (14)** — marquise, parede creme com pilastras,
  janelas azuis emolduradas e porta com lintel/pilares (a v1 era
  parede branca lavada com retângulo bege).

Battle Tower, praça da Torre, casas, canteiros, praça, tijolo e
bandeira/mastro inalterados; animação `anim/flag/` preservada
(quadro 0 = tiles 218–223, conferido).

## Diff honesto v1 × v2

136 tiles alterados, lista exata em `work/stats-v2.json` e
`work/mapeamento-v2.tsv` (tile/assembly/função/slots/metatiles):
Pyramid 40 (degraus 8 · faces 3 · topo 3 · frente 16 · portal 10),
Arena 39 (telhado 7 · asas 6 · fachada 13 · deck 13), Palace 34
(telhado 17 · paredes 10 · portal 7), emblema 9, fachada PC norte
14. Todos os outros 376 tiles byte-idênticos à v1.

- `metatiles.bin` (`36916f31c485…`) e `metatile_attributes.bin`
  (`bf0f7ad79541…`) byte-idênticos à base do pin `ff218fc` e à v1.
- 16 paletas idênticas à v1; animação idêntica à v1.
- Máscara L0/L1 de todos os 136 tiles = base; placeholder 0.
- Arte nova nas paletas da v1 (autor Q3, crédito provisório
  CraftMC/João Gabriel); nenhum pixel vanilla copiado — atlas só
  como referência de função/assembly.

## Reuso east←west (remedido)

Base idêntica + não-vazio + referenciado nos dois + mesmo conjunto
de slots = **58 tiles**, arte final da v1 idêntica à do west nos 58;
o tile 411 usa slot 0 nos dois (a ressalva de slot diferente da v1
não se confirma). A contagem 56 não se reproduz por esse critério.
Nesta v2 os 9 tiles do emblema divergem do west (correção local) —
arte compartilhada idêntica cai para 49 até o west corrigir o
emblema dele.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 4× dos 5 prédios,
NOVO × V1 × VANILLA. Renders principais 3× novo/v1/vanilla do
layout único (`render-battle-frontier-outside-east-*.png`).
Conferido em visão (folha, recortes e mapa inteiro): Pyramid com
degraus/face/entrada legíveis; Arena/Palace com
cumeeira/campo/beiral/contorno e entrada; sem janela no telhado
nem fragmentos flutuantes.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/ locais; scripts sem caminho absoluto):
diff exato, bins/paletas/anim, máscaras, seams/montagem/folha,
re-render conferido. **33/33 PASS** no pacote e em cópia isolada
em /tmp.

## Ressalvas honestas

- O vão da porta do PC norte (tile 481 vazio sobre o primário
  `general` v2) lê bege claro, não escuro como no vanilla — é
  primário, fora deste tileset; corrigir mexe no `general`.
- Pyramid simplificada no estilo do autor: faces laterais em
  painéis verticais regulares e piso dos degraus liso; sem o
  sombreamento fino dos degraus do vanilla.
- Arena: asas laterais em tábuas horizontais regulares; deck/grade
  simplificados. Palace: filetes dourados regulares nas águas.
- Emblema do PC é medalhão-nuvem original, menor e mais simples
  que o do vanilla; diverge do west até o retrabalho de lá.
- Sem teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V1×VANILLA com zoom) + zip completo do `battle-frontier-outside-east` v2, retrabalho de telhados prioridade 1. 136 tiles, verificação 33/33 inclusive isolada. Reuso east←west remedido: 58 pelo critério declarado. Pronto para a sua aprovação visual prédio a prédio, Muzi — nada aplicado no jogo.
