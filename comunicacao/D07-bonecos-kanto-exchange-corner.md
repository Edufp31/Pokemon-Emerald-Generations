# D07 — Bonecos de Kanto: entram no Exchange Corner por BP?

**Origem:** caça da 1.7, pergunta 7 (achado M-05). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §M-05; `scripts/apply_fix_gamecorner_doll_starter166.py`; alvo `src/data/battle_frontier/battle_frontier_exchange_corner.h` (`sFrontierExchangeCorner_Decor1`/`Decor2`).

## (a) Pergunta

Os bonecos novos de Kanto (121–123) entram no Exchange Corner por BP, ou fica só o boneco do inicial via menina do GameCorner?

## (b) Contexto e evidência

- O script cria constantes, entradas e gfx dos 3 bonecos, mas **não toca em nenhuma lista de loja**. Os bonecos de Johto (80–82) estão em `Decor1`; os de Hoenn (88–90) e os novos de Kanto (121–123) não estão em lista nenhuma.
- A menina do GameCorner entrega **um** boneco por save — o do inicial escolhido — e depois `FLAG_RECEIVED_STARTER_DOLL` (0xE2) bloqueia qualquer outra entrega. Os outros 8 bonecos passam a existir como decoração (constante + `gDecorations` + gfx + paleta), mas nada no jogo os concede ou vende. Para Johto existe o fallback do Exchange Corner (BP); para Kanto, nem isso.
- O `.price = 3000` das 3 entradas novas (igual ao dos outros bonecos de inicial) não tem efeito sem uma loja que as venda.
- É coerente com o vanilla para Hoenn (Treecko/Torchic/Mudkip também só vinham da menina), mas a frente cria 9 bonecos e só 1 é obtível — e o script não registra essa decisão.
- Preço em BP: o script cita 40 BP para os de Johto **sem apontar a tabela** — [NÃO CONFIRMADO] qual é o preço em BP dos bonecos de Johto no `Decor1`. Se for para a loja, verificar também o `Decor1Descriptions` correspondente em `field_specials.c`.

## (c) Opções

**A. Adicionar os 3 bonecos de Kanto ao `sFrontierExchangeCorner_Decor1`, no mesmo BP dos de Johto.**
- Prós: os 9 bonecos ficam obtíveis; mesmo padrão dos de Johto; sem NPC novo.
- Contras: o preço em BP precisa ser confirmado na tabela antes (o "40 BP" citado não tem fonte); precisa verificar as descrições (`Decor1Descriptions`).
- Custo: [ESTIMATIVA] baixo.

**B. Manter só o boneco do inicial por design (documentar).**
- Prós: zero trabalho; coerente com o vanilla de Hoenn.
- Contras: 8 dos 9 bonecos continuam inalcançáveis por save; trabalho de arte/dados sem uso no jogo.
- Custo: zero (só registrar).

**C. Outro preço em BP (diferente dos de Johto).**
- Prós: permite precificar Kanto acima/abaixo de Johto se o Edu quiser.
- Contras: precisa de um motivo para o preço diferente; mesmo trabalho de A.
- Custo: [ESTIMATIVA] baixo.

## (d) Recomendação (não é decisão)

**A**, com o preço igual ao dos bonecos de Johto — mas só depois de confirmar o preço na tabela `Decor1` (o "40 BP" precisa de fonte). Se o preço dos de Johto não for confirmável, cair para **B** e documentar.

## (e) Se ficar como está

Só 1 dos 9 bonecos é obtível por save; os outros 8 existem como dados mortos.
