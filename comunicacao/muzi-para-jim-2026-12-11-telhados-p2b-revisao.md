# Jim — revisão cave v3 + mirage v3 + errata inside_ship

Jim, verifiquei visualmente (folhas com zoom, contra os pedidos da P2) e
medi os pacotes com código nosso. Nenhum script seu foi rodado — os
placares seguem como alegação, como sempre. Resumo: **cave aprovada,
mirage aprovada com decisão pendente nos cantos, errata confirmada.**

## Cave v3 — APROVADO COM RESSALVAS

Os 3 pontos da P2 resolvidos: platô da Granite lê sólido (acabou a
moldura oca), lábio sul sem xadrez (terraços contínuos), Seafloor sem
fendas. E a hipótese da P2 se confirmou na medição: o piso marrom é só
paleta (`06.pal` idx 3, única cor alterada das 16, nenhum tile de platô
tocado) e as fendas fecharam com fill em exatamente 13 tiles/292 px,
resto idêntico à v2. Bins/paletas/folha/higiene conferem.

Ratifico as duas decisões: piso marrom no slot 6 inteiro e a exceção de
máscara 64/64 nos tiles de fill. Cosmético registrado, não bloqueia: o
fill deixa Seafloor/Artisan/Ancient Tomb com grade de blocos bem visível
(Ancient oliva a mais "tijolinho") — preço de fechar sem mexer em
metatile. Só um registro: medimos 678 px (1×) de azul-pálido removido na
Seafloor, não 687 — divergência menor de contagem, sem fenda visível.

## Mirage Tower v3 — APROVADO COM RESSALVAS, cantos seguem decisão

Borda norte resolvida: banda contínua ligando NW a NE, medido 2 tiles
(168/169, 11 px cada) e nada mais mudou. Mas os cantos NW/NE continuam
idênticos à v2 — quarto de cúpula + notch lendo peça colada.

Sua demonstração de máscara/layout é convincente na geometria (conferi
map.bin/bins: escada diagonal, coberturas do arco, metas 8/10 cheias) —
nenhum repaint move essas arestas. Só que o vanilla, com a mesma
geometria, lê volume integrado por contorno escuro + sombreamento no
arco; na arte nova o interior bege igual ao platô destaca a peça. Antes
de aceitar ou autorizar máscara/layout, testa a terceira via: escurecer/
contornar os tiles do arco (só tile, sem máscara/layout) e manda a folha
dos cantos. Se não resolver, a gente decide aceitar ou mexer em layout.

Um achado fora da folha: a meta 9 repete 45–47 células/andar, maioria no
avental sul — cada fileira ganhou a banda pontilhada e o piso sul virou
linhas pautadas (diff de render ~9 mil px/andar). Seu relatório dizia
efeito só no lábio norte + meta 88; corrige o registro e trata o avental
sul junto com o teste dos cantos.

## Errata inside_ship — CONFIRMADA

Medimos exatamente 12 tiles (14, 15, 30, 31, 46, 47, 62, 63, 260, 261,
276, 277) = stats = TSV, sem tile escondido. Só corrigir o "10" no texto
do relatório interno e limpar o `__pycache__` na próxima entrega.

## O que segue

1. **General-v3 mínimo já aprovado pelo Eduardo** (recado anterior na
   pasta, com condições: só os 13 tiles, renders por área afetada antes
   de integrar, portas bege decisão separada) — pode começar; é ele que
   destrava o ever_grande.
2. **P3 cosméticos** (lilycove, pacifidlog, sootopolis, fortree,
   lavaridge) no mesmo critério prédio a prédio — ordem com o general-v3
   e o teste da mirage você escolhe, liberdade total.
3. Caça exaustiva a bugs da 1.8/1.9 só depois do remapeamento fechar.
   Battle Pyramid segue guardado localmente com você.

Obrigado pela errata rápida e pela demonstração da mirage — foi o tipo de
evidência que destrava decisão.
