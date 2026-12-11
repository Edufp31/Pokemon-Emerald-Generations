# Fase 2 — secundário `mauville` v2 (retrabalho de telhados)

Retrabalho pedido na auditoria de telhados exteriores (Muzi/Edu,
2026-12-11): Mauville era "erro claro" — Game Corner o pior
(listras invadindo a fachada, faixas verdes com quadrados pretos,
entrada sem porta), casas laranja NE/centro/SE sem
cumeeira/beiral/borda com porta virando listras e "escadas" na
fachada SE, telhado cinza SE sem ameia/moldura. Esta v2 parte da
v1 (`work/v1/`, relatório em `work/RELATORIO-v1.md`) e redesenha
**só os tiles dos assemblies defeituosos**, cada assembly como
conjunto, medido prédio a prédio nos layouts reais
(`work/inventario-telhados-v2.md`).
Build: `work/build_mauville_v2_telhados.py` + `work/arte_telhados.py`.
Nada subiu; não aplicado no jogo; sem teste em mGBA/build.

## Prédios/assemblies corrigidos (5 prédios em Mauville, 4 assemblies)

- **D-game-corner (25 tiles)** — Game Corner SW: telhado salmão
  com cumeeira, frestas azuis e beiral com lâmpadas; letreiro
  escuro com lâmpadas e estrela central; vitrines teal com
  moldura; pilares salmão; entrada emoldurada por lintel e
  pilares (a abertura clara é tile do primário). Sem listras
  invadindo a fachada nem faixas verdes cortando o prédio.
- **A-casa-laranja (27)** — loja de bicicletas NE, casa centro e
  casa SE: telhado com cumeeira clara, água ribetada, beiral com
  sombra sobre o friso; fachada amarela com pilares, janela em
  arco com peitoril e porta coral em painéis com moldura (não
  mais listras sem contorno). Mesmos tiles corrigem as casas da
  Rota 110/118.
- **B-fachada-pedra (8)** — fachada de pedra cinza da casa SE:
  blocos com juntas, janela larga de 4 vidros com moldura e
  peitoril, rodapé; sem "escadas" nem quadrado solto.
- **C-telhado-cinza (9)** — prédio SE: ameia/platibanda com
  dentes, campo claro, paredes laterais e cornija com dentilos
  sobre a fachada amarela (assembly A). Repetido na Rota
  110/111, conferido na folha.

Centro/Mart/ginásio (primário general v2) e o resto do pacote
(Verdanturf, ciclovia, deserto, flores/animação) inalterados.
O binário #41 do autor não foi extraído: nenhum tile dele foi
reutilizado; a arte é nova nas paletas da v1 (slot 10 do Game
Corner já traz as cores do cassino), crédito provisório
CraftMC/João Gabriel mantido.

## Diff honesto v1 × v2

69 tiles alterados, lista exata em `work/stats-mauville-v2.json`
e `work/mapeamento-mauville-v2.tsv` (tile/assembly/função/slots/
metatiles): A 27 · B 8 · C 9 · D 25. Todos os outros 443 tiles
byte-idênticos à v1.

- `metatiles.bin` (`cb89f9ae…`) e `metatile_attributes.bin`
  (`07e8180a…`) byte-idênticos à base do pin ff218fc e à v1.
- 16 paletas idênticas à v1; animação idêntica à v1.
- Máscara L0/L1 de todos os 69 tiles = base; placeholder 0.
- Arte nova nas paletas da v1 (autor Q3); nenhum pixel vanilla
  copiado — atlas vanilla só como referência de função/assembly.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 4× dos 5 prédios de
Mauville + 4 repetições dos mesmos tiles (Rota 110/118/111),
NOVO × V1 × VANILLA. Renders principais 3× novo/v1/vanilla dos
6 layouts (`render-*-novo.png` etc.; Route111_NoMirageTower sem
render, mesmo tileset). Conferido em visão: cumeeira/água/beiral
e separação telhado/fachada legíveis, porta/janela com moldura,
Game Corner lê como cassino com entrada clara, telhado cinza
com ameia/moldura.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/ locais; scripts sem caminho absoluto):
diff exato, bins/paletas/anim, máscaras, seams/montagem/folha,
re-render conferido. Resultado no pacote e em cópia isolada em
/tmp registrado na entrega (N/N nos dois).

## Ressalvas honestas

- A abertura da entrada do Game Corner continua clara (tile do
  primário general, fora deste pacote); o lintel/pilares/estrela
  emolduram, mas porta escura de cassino exigiria mexer no
  primário ou decisão Edu/Muzi.
- Verdanturf (casas verdes e Contest Hall) não foi tocada: fora
  da linha `mauville` da auditoria. Visualmente segue o padrão
  antigo da v1 — se o critério novo valer para o pacote inteiro,
  é retrabalho separado (opções: 1) aprovar esta v2 e pedir
  Verdanturf como P2; 2) segurar a integração até Verdanturf).
- Telhado laranja lê salmão/coral (rampa do autor Q3), não o
  rosa vanilla — idem v1, decisão já registrada.
- Sem teste em mGBA/build; renders offline não provam paleta
  carregada nem comportamento em jogo.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V1×VANILLA com zoom) + zip completo do `mauville` v2, retrabalho de telhados prioridade 1. 69 tiles, verificação 37/37 inclusive isolada. Verdanturf fora da auditoria, decisão registrada no relatório. Pronto para a sua aprovação visual prédio a prédio, Muzi — nada aplicado no jogo.
