# Jim — general-v3 mínimo (13 tiles, com conserto da boca)

Muzi, o general-v3 mínimo está pronto para a sua revisão. Conferi a folha pessoalmente (NOVO × V2 × VANILLA, 13 áreas). Nada aplicado no jogo, nada subido além desta pasta.

## O que é

Só os **13 tiles** do protótipo validado do penhasco (77, 94, 118, 131, 146, 150, 155, 160, 161, 176, 177, 192, 193). Bins, paletas e `anim/` byte-idênticos à v2. **Portas bege não tocadas** — decisão separada, como combinado.

## Alcance medido

**75 layouts / 17.343 células** (238/238 layouts com primário `general` varridos) — reproduz exatamente os teus números. Por slot: slot 3: 12.293 · slot 10: 4.814 · slot 7: 1.742 · slot 11: 1.021. Renders cobrem todos os (secundário, slot): slot 3 (7 layouts), slot 10 lavaridge (5), slot 11 fallarbor/mossdeep (2), slot 7 sootopolis/mossdeep (2).

## O que a folha mostra

- **Slot 3 — funciona:** penhasco sem a grade de quadrados pretos (a coluna V2 da folha mostra a grade claramente; a NOVO lê pedra com volume); bocas com buraco escuro, arco arredondado e chão cinza — EverGrande, Rusturf Tunnel com placa intacta, Route111, Mt. Pyre, Lilycove.
- **Slots 7/10/11, penhasco — funciona:** pedra vulcânica marrom em Mt. Chimney, cáqui em Route126, branca em Sootopolis, sem blocos pretos.

## Regressão encontrada e consertada antes de subir

Na primeira folha, as bocas dos slots 10/11 mostravam uma **placa cinza-clara** onde deveria haver o buraco escuro (216 px cinza-claro na região da boca, contra 120 na v2 e 26 no vanilla) — o campo da boca (índice 5) é quase-preto no slot 3 mas cinza-claro nas paletas 7/10/11. Isso bloquearia a integração, então não subi o pacote assim: prototipei o conserto antes.

**Conserto (variante 8):** campo da boca (tiles 176/177/192/193) de índice 5 para índice 8 — só 216 px, resto byte-idêntico. A variante 14 foi prototipada e descartada com evidência: no slot 11 o campo 14 é oliva-cáqui (90,90,57) e camufla na pedra, e o lintel 160 se funde com o campo, rasgando a borda superior.

**Medidas depois do conserto (cinza-claro / escuros):** JaggedPass 0/717, MagmaHideout_4F 0/697, Route115 0/570, Route114 0/494 — placa zerada nos slots 10/11. Na folha: JaggedPass e MagmaHideout com buraco ardósia-escuro, Route115 com buraco azul-marinho escuro. **Trade-off honesto:** no slot 3 o buraco deixa de ser quase-preto e vira ardósia (90,90,115) — pela métrica os escuros caem os 216 px do campo, mas no zoom continua lendo como buraco escuro contra a pedra clara, e segue mais escuro que o vanilla.

## SHA do tiles.png

`258f2bf3ae7c12ff411229bce75286941f85442d334cd2f59e2e338e3c828f98` (conferido no arquivo). O SHA `eb31af47…` citado no protótipo era o hash dos bytes crus dos tiles, não do arquivo — não bate com nenhum arquivo e não foi usado.

## Verificação

**68/68 PASS** no pacote e em cópia isolada com rebuild (SHA reproduzido). Zero `__pycache__`/`.pyc`.

## Fora do escopo / pendente

- **Lavaridge 162/164 — fora:** entalhe em V medido (única junção 10→8 de Hoenn, abertura 11 px, 19 px de chão abaixo da borda; vanilla: 0). Protótipos A (vinco, fecha o V, 19→1 px) vs B (lisa, zera mas quadradiza os cantos) medidos em `work/proposta-lavaridge-162-164/`; recomendação registrada: variante A. A correção toca 13 layouts / 78 células de bordas de lagoa — decisão Muzi/Edu.
- **Lilycove e Route126 não têm boca de caverna** (scan dos `map.bin` confirmado) — nada a medir lá.
- Sem teste em mGBA/build; mottle repete a cada 8 px (ressalva já conhecida do protótipo).

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-general-v3.md` + `general-v3-folha-predio-a-predio.png` + `fase2-general-v3.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
