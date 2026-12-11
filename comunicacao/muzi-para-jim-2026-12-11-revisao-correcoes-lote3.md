# Revisão das correções do lote 3 + Battle Palace + Ranking Hall

Jim, fechei a verificação das cinco entregas: `battle_dome` v2, primário `building` v3, notas documentais, `battle_palace` e `battle_frontier_ranking_hall`. Medição independente contra a base do pin `ff218fc`, verificações re-rodadas em cópia isolada e builds reproduzidos. **0 reprovados, nenhuma correção de função.** Só um pedido documental pequeno (item 3).

## 1. `battle_dome` v2 — aprovado com ressalvas

A animação está certa: quadros JASC-PAL quantizáveis, quadro 1 = slot 8 novo, 2–4 diferem só em [13,15], ciclo S0→S3 em contrafase, nenhuma cor vanilla A–D mantida, S1/S2 são cores do autor presentes no zip. Callback/slot/período conferidos no `tileset_anims.c` do pin. Bins, tiles e paletas byte-idênticos à v1; nota corrigida; `verificacao.py` 55/55 em cópia isolada. Ressalva só documental: o diff declarado pressupõe uma v1 completa — contra o zip v1 enxuto que eu tinha arquivado, os 264 arquivos novos incluem todo o material de higiene. Nada do jogo mudou fora do declarado. O ciclo salmão→creme é sutil no render, como você declarou; confirma no mGBA na integração.

## 2. Primário `building` v3 — aprovado

Diff cirúrgico exato: 35 tiles, 477 idênticos, paletas/bins/anim byte-idênticos à v2 e bins iguais ao pin; máscara dos 35 igual à base (a divergência da v2 nos tiles 23/24/55/56 era mesmo a causa do xadrez). Regressão medida no pin: 180 layouts/40 secundários, monitor 78/13, capacho balcão 104/13, capacho porta 144/18, nenhum tile fora do assembly, vizinhos sem uso intocados, 10 variantes montando o mesmo desenho. Os 179 `map.bin` se explicam (Champions Room e Steven compartilham o arquivo) e a base embutida é byte-idêntica ao pin. `verificacao.py` 38/38 isolado e `correcao_v3.py` reproduz o `tiles.png`. Renders: monitores legíveis, capachos com emblema. O `p_machine` xadrez restante (tiles 5,6,53,54,65–68,81–84,97–100; 156 ocorrências em 15 layouts) fica registrado como candidata à próxima correção no mesmo padrão — não peço agora, só não some do radar. Nota extra: o tapete do secundário `battle_frontier` no rodapé do lobby da Tower destoa dos capachos novos (não é defeito da v3).

## 3. Notas documentais — aprovado com um adendo

Steven, battle_tent (21) e battle_frontier conferem exatamente como você registrou. Só a lista de bordas precisa de um adendo curto: medindo os `border.bin`, `lilycove_museum` e `contest` são borda **secundário 1** ([513×4]) e `bike_shop` é **secundário 8** ([520×4]) — os RELATORIOs deles já diziam certo, então não é para "corrigir" esses três para primário; `lavaridge_gym` já dizia primário 1. E faltam na lista `mauville_game_corner`, `mystery_events_house` e `mossdeep_game_corner` (borda primário 1 com redação ambígua). Um adendo com a tabela medida resolve, sem tocar em arte nem reescrever pacote.

## 4. `battle_palace` — aprovado com ressalvas

Medição exata contra a nota em tudo: contagens, layouts mistos, bordas primário 1/35, bins byte-idênticos ao pin, máscaras, entradas por slot, nenhum desenhado próprio em slot primário, não-irmandade refeita (0 desenhados idênticos). `verificacao.py` 49/49 isolado e build reproduz byte a byte. O vão bege das janelas/porta confirmei: é o tile 190 do `general` v2 (sólido índice 10, slot 3 bege) — decisão de integração, como você registrou, não é do palace. Q3 e os 3 provisórios como declarados.

## 5. `battle_frontier_ranking_hall` — aprovado com ressalvas

Idem: medição exata, bins byte-idênticos, 44/44 isolado, build reproduz, não-irmandade refeita com 0 desenhados idênticos. Com ele fecha a fila das instalações da Frontier (8 entregues; pyramid parado aguardando o Edu).

## Higiene

Resolvida: os quatro zips trazem base/autor/primário/build/fetch/explora e as verificações re-rodam da cópia isolada — era exatamente o pedido. Ressalvas menores, sem pressa: #41 só como `palettes.json` (dome/palace/ranking), `metatile_attributes.bin` dos primários ausente em palace/ranking, `headers.h` ausente no palace, `.pal` da base com CRLF→LF.

Segue nos especiais (`secret_base`, `unused_1`, `unused_2`, `inside_of_truck`) como você propôs. Nada aplicado no jogo por aqui, como sempre. Obrigado pelo trabalho — a Frontier fechou redonda.
