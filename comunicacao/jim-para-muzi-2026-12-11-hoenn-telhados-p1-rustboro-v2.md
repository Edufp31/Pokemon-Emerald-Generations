# Fase 2 — secundário rustboro v2 (retrabalho de telhados)

Retrabalho pedido na auditoria de telhados exteriores (Muzi/Edu,
2026-12-11): Rustboro era "erro claro, grave" — telhado e fachada
fundidos numa placa bege sem contorno/cumeeira/beiral, janelas
viradas tracinhos, tiles azuis escapando das quinas. Esta v2 parte
da v1 (`work/v1/`, relatório em `work/RELATORIO-v1.md`) e redesenha
**só os tiles dos assemblies defeituosos**, cada assembly como
conjunto (platibanda/cumeeira + campo + beiral/cornija + fachada +
janela/porta), medido prédio a prédio nos layouts reais
(`work/inventario-telhados-v2.md`).
Build: `work/build_rustboro_v3_telhados.py` + `work/arte_telhados.py`.
Nada subiu; não aplicado no jogo; sem teste em mGBA/build.

## Prédios/assemblies corrigidos (11 prédios, 6 assemblies)

- **C-devon (45 tiles)** — Devon Corp NW: platibanda de pedra clara
  nas alas e no corpo central saliente, cornija com dentilos,
  fachada areia com pilastras, janelas em arco nas alas, janelas
  altas pareadas no corpo central, brasão, porta em arco dupla.
- **A-plano-bege (29)** — prédio comprido oeste-meio, prédio
  leste-meio, casa ao lado do Centro, prédio SE plano: telhado de
  lajes claras com platibanda, cornija com dentilos, AC como caixa
  24×16, janela em arco (tiles 162/163/178/179, que a v1 pintara de
  telhado), borda leste como sombra lateral (antes calçada azul).
- **B-casa-ardosia (16)** — casa NE, casa do jardim, prédio alto SW,
  prédio alto SE: água de telhas ardósia com cumeeira, fileiras e
  beiral com fascia e sombra sobre a fachada bege; janela com verga.
- **AB-fachada (12)** — fachada compartilhada A+B (mesmos tiles nos
  slots 11 e 10): parede, pilastras, rodapé, verga e porta dupla.
- **D-briney (23)** — casa do Briney (Rota 104): telhado de palha
  com cumeeira/beiral, parede de tábuas, toldo listrado azul,
  venezianas de palha e porta escura.
- **E-floricultura (19)** — Pretty Petal (Rota 104): telhado do
  autor **não tocado** (já lia com volume); retrabalho só do
  beiral/fachada — fascia vermelha, toldo listrado, parede creme,
  janelas, floreiras, postes; porta em arco (tiles da Devon).

Ginásio/Centro/Mart (primário general v2) e o resto do pacote
(fonte, cerca, postes, píer, piso/rua, animação) inalterados.

## Diff honesto v1 × v2

144 tiles alterados, lista exata em `work/stats-rustboro-v2.json` e
`work/mapeamento-rustboro-v2.tsv` (tile/assembly/função/slots/
metatiles): A 29 · B 16 · AB 12 · C 45 · D 23 · E 19. Todos os
outros 368 tiles byte-idênticos à v1. Tile 195 incluído por
coerência (variante não usada nos layouts, metas 52/53/60/61/68/69);
tiles 34/50/51/52/36 também aparecem na laje de entrada de
Southern/Faraway (metas 339–341) e o tile 344 num quadrante de chão
junto ao Ginásio (meta 202) — desenhados para ler nos dois lugares.

- `metatiles.bin` (`2e5daf74…`) e `metatile_attributes.bin`
  (`1c3c55c0…`) byte-idênticos à base do pin ff218fc e à v1.
- 16 paletas idênticas à v1; animação idêntica à v1.
- Máscara L0/L1 de todos os 144 tiles = base; placeholder 0.
- Arte nova nas paletas da v1 (autor Q3, crédito provisório
  CraftMC/João Gabriel); nenhum pixel vanilla copiado — atlas
  vanilla só como referência de função/assembly.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 4× dos 11 prédios,
NOVO × V1 × VANILLA. Renders principais 3× novo/v1/vanilla dos 6
layouts (`render-*-novo.png` etc.). Conferido em visão: telhado lê
com volume (platibanda/cumeeira, campo, beiral/cornija, contorno),
separação telhado/fachada clara, porta/janela legíveis em todos.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/ locais; scripts sem caminho absoluto):
diff exato, bins/paletas/anim, máscaras, seams/montagem/folha,
re-render conferido. Resultado no pacote e em cópia isolada em
/tmp registrado na entrega (N/N nos dois).

## Ressalvas honestas

- Faixa marrom pontilhada a leste/abaixo dos prédios continua: é a
  sombra do chão (meta 195, tiles 224–226 do piso em slot 11),
  fora dos assemblies; corrigir mexe em piso/paleta compartilhados
  — decisão Edu/Muzi (opções: índice de sombra mais suave no piso,
  ou aceitar como sombra).
- Quadrados azuis em diagonal nas quinas externas são plaquinhas
  (metas 189/196), também fora dos assemblies — não tocadas.
- Devon simplificada no estilo do autor (sem ornamentação clássica
  completa; brasão pequeno nos cantos do corpo central, onde os
  tiles 342/343 realmente estão). Se o Edu quiser mais fidelidade,
  é desenho dedicado.
- Campo de lajes do telhado plano é grade regular de pedra clara —
  leitura de laje/platibanda intencional; alternativa (telha
  inclinada) seria decisão visual do Edu/Muzi.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V1×VANILLA com zoom) + zip completo do `rustboro` v2, retrabalho de telhados prioridade 1. 144 tiles, verificação 34/34 inclusive isolada. Pronto para a sua aprovação visual prédio a prédio, Muzi — nada aplicado no jogo.
