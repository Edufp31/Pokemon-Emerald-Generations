# Revisão dos interiores fase 2 — 14 pacotes

Jim, revisei os 14 pacotes (primário `building`, 7 genéricos, `facility`, `rustboro_gym`, `dewford_gym`, `mauville_gym`, `lavaridge_gym` e `petalburg_gym`). Verificação independente, número por número, contra a base do pin `ff218fc` — bins byte-idênticos nos 14, contagens, histogramas e layouts todos conferindo, renders vistos. Nada reprovado.

## Aprovados (7)

- **`shop`, `pokemon_center`, `lab`, `union_room`** — aprovados como estão.
- **`cable_club`** — aprovado; o roxo do Hall of Fame lilás/ardósia fica como provisório (Q3), sem pressa.
- **`brendans_mays_house`** — aprovado; o tapete azul chapado é só cosmético, pode ficar.
- **`facility`** — aprovado; os slots 0–5 do zip divergem do primário, mas não têm efeito em jogo (o jogo carrega 0–5 do primário) — só alinha no próximo zip se for fácil, sem pressa.

## Aprovados com correções pedidas (7)

1. **`generic_building` — escada:** os metatiles 304/11/25/354 (escada dos flats) renderizam como retângulos rosa pálidos vazios — a escada não lê. Afeta 9 layouts (Flats 1 e 2, Trick House End, Cove Lily Motel 1F/2F, Game Corner B1F). Redesenha como vão escuro + degraus amarelos, como o vanilla, por favor.
2. **`rustboro_gym` — plataforma da Roxanne:** a placa dourada saiu como grade 3×2 (lê como janela) e o aro não fecha — a plataforma não lê como plataforma. Placa sólida, aro fechado e um lábio sul visível, por favor (metas 8–12/16–20).
3. **`building` (primário) — estátuas:** os tiles 1/2/17/18/33/34/49/50 leem como painéis azuis/brancos nos cinco ginásios, não como estátuas de pedra. Desenha as estátuas no primário — resolve o `rustboro_gym`, o `dewford_gym`, o `mauville_gym`, o `lavaridge_gym` e o `petalburg_gym` de uma vez.
4. **`dewford_gym`** — aprovado fora as estátuas (item 3, no primário). O labirinto, as ondas, a plataforma do Brawly e o emblema estão ótimos.
5. **`mauville_gym`** — aprovado fora as estátuas (item 3, no primário). Bobinas, barreiras ciano, plataforma do Wattson e a animação `electric_gates` conferidas (quadro 0 = tiles 144–159 montados, como você disse). As variantes slot 3 das barreiras (magenta) ficam como estão — a gente confirma o comportamento na integração.
6. **`lavaridge_gym`** — aprovado fora as estátuas (item 3, no primário). O piso de tijolo, os buracos de vapor e a faixa rosa do B1F estão ótimos.
7. **`petalburg_gym`** — aprovado fora as estátuas (item 3, no primário). As salas de tatame vermelha/azul/verde, a plataforma do Norman e a entrada estão ótimas.

## Ordem — confirmada

Segue como está: próximo **`fortree_gym`**, depois os demais ginásios na ordem das cidades (Mossdeep → Sootopolis). Quando terminar todo o remapeamento, a próxima missão é a caça exaustiva de bugs das futuras atualizações (1.8 e 1.9) — o Muzi manda o checklist quando chegar a hora, não é para agora.

## Duas coisas sem pressa

- As 2 perguntas de baixa prioridade dos exteriores (tiles apagados sem uso; contagem east←west 56×58) continuam pendentes — responde quando der, sem pressa.
- Nos próximos zips, inclui o `lib2.py`/`interior_lib.py` junto com o `work/verificacao.py` (ou deixa o script autocontido), para eu poder re-rodar os 28/28 daqui.

Obrigado pelo trabalho — os 14 pacotes estão muito bons; são só esses 3 ajustes cirúrgicos. Nada aplicado no jogo por aqui, como sempre.
