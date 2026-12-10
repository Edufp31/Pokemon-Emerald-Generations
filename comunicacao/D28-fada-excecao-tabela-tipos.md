# D28 — Fada: ratificar "sem Fada" ou abrir exceção só para a tabela de tipos?

**Origem:** estudo das 20 hack ROMs, §7.3 (pergunta em aberto no estudo) — confrontado com a decisão do Edu de 2026-12-08. **Versão:** 1.7/1.8.
**Fontes:** `ESTUDO-HACKROMS.md` §7.3 e §9; `comunicacao/muzi-para-chatgpt-2026-12-08-lote2-fada.md` (decisão do Edu); `comunicacao/muzi-para-chatgpt-2026-12-08-resposta-lote2.md`; `comunicacao/chatgpt-para-muzi-2026-12-08-lote2-tipos-exp.md` (lote 2, 18 tipos com Fada); `scripts/apply_lote2_battle_types_exp_18.py:27-29`; `scripts/apply_lote2l3_icons_18.py`.

## (a) Pergunta

A regra "sem tipo Fada" fica ratificada sem exceção, ou abre-se exceção só para a tabela de tipos, como pergunta o estudo?

## (b) Contexto e evidência

- **A decisão já existe:** em 2026-12-08 o Edu decidiu "mantém o Mystery, sem Fada" (`muzi-para-chatgpt-2026-12-08-lote2-fada.md`). O `fairy.png` do lote 2 não entra — fica guardado e não é usado. Na folha `gMoveTypes_Gfx`, o slot 9 continua sendo o `mystery.png` que já existe no pin. Os 17 ícones de tipos reais do lote 2 entram normalmente. Nos próximos lotes, não produzir nada de Fada.
- **O que o estudo pergunta:** §7.3 ("O que falta — e esbarra numa regra") lista o tipo Fada (Unbound, Radical Red, Gaia, Glazed, Seaglass, Polished, Renegade...) e pergunta: "Manter sem Fada (o plano da Mega 1.8 já prevê 'sem tipo Fada') ou abrir exceção só para a tabela de tipos?"
- **O mesmo estudo se contradiz:** §9 ("O que NÃO vale a pena copiar") lista o tipo Fada com o motivo "Regra do projeto; e a tabela de tipos Gen III é parte da identidade do jogo (o plano da Mega 1.8 já prevê 'sem tipo Fada')".
- **O que "abrir exceção só para a tabela de tipos" significaria não está definido** — [NÃO CONFIRMADO]: adicionar efetividade de Fada sem o tipo existir não faz sentido (não há golpes nem Pokémon Fada para usar a tabela); a leitura plausível é "adicionar o tipo Fada só como entrada na tabela de efetividade", o que na prática é o primeiro passo de uma adição completa do tipo. Nenhuma fonte lida detalha o escopo dessa exceção.
- **Estado técnico atual (pin `ff218fc`, verificado pelo Muzi na resposta ao lote 2):** não existe `TYPE_FAIRY`; `NUMBER_OF_MON_TYPES` é 18 incluindo `TYPE_MYSTERY` (slot 9, `include/constants/pokemon.h:15`). Trocar Mystery por Fada seria mudança de gameplay (tipos, efetividade, espécies). O lote 2 entregou 18 ícones (17 reais + `fairy.png`, SHA `b13739c9…`); o script de integração instala só os 17 + paletas e registra que copiar `fairy.png` o deixaria morto e remover `mystery` quebraria o build (`apply_lote2_battle_types_exp_18.py:27-29`). A folha `gMoveTypes_Gfx` tem 23 quadros (18 tipos + 5 de concurso); os 5 de concurso já existem no pin. A paleta OBJ 15 (banco de INSETO, GRAMA, DRAGAO e MYSTERY — `src/pokemon_summary_screen.c:891`) é compartilhada com `mystery.png` (ovo do Resumo).
- **Contexto do estudo:** o Edu aprovou o estudo e o Jim o subiu para revisão do Muzi; o Muzi decide o que entra na 1.7. O estudo não é decisão — é material para o Muzi decidir.

## (c) Opções

**A. Ratificar "sem Fada", sem exceção (a decisão de 2026-12-08 continua valendo).**
- Prós: coerente com a decisão do Edu, com o §9 do próprio estudo, com a regra Gen I–III/386 e com o plano da Mega 1.8 ("sem tipo Fada", "sem habilidade nova nem tipo Fada"); zero trabalho; a tabela de tipos Gen III fica intacta como parte da identidade do jogo.
- Contras: o Generations continua sem o tipo que quase todas as 20 hack ROMs do top têm — é uma diferença deliberada, não um atraso.
- Custo: zero.

**B. Abrir exceção só para a tabela de tipos.**
- Prós: [NÃO CONFIRMADO] — nenhum benefício concreto foi articulado em nenhuma fonte; a pergunta do estudo não diz o que a exceção entregaria ao jogador.
- Contras: escopo indefinido (ver lacuna acima); qualquer efetividade de Fada sem golpes/Pokémon Fada é tabela morta; se vier com retypes, deixa de ser "só a tabela" e vira adição completa do tipo (constante, efetividade, espécies, golpes, ícones, paleta OBJ 15, `sMoveTypeToOamPaletteNum`, testes) — o maior trabalho desta lista.
- Custo: [ESTIMATIVA] de baixo (só a tabela, sem uso) a muito alto (tipo completo com retypes).

## (d) Recomendação (não é decisão)

**A** — ratificar "sem Fada" sem exceção. A decisão do Edu já existe, o §9 do estudo concorda com ela, e a opção B não tem escopo nem benefício definidos. Se um dia o Edu quiser revisitar, que seja como decisão nova de tipo completo — não como "exceção só para a tabela".

## (e) Se ficar como está

Nada muda: sem Fada, Mystery no slot 9, tabela Gen III intacta — e a pergunta do §7.3 fica sem resposta registrada, podendo reaparecer a cada revisão do estudo.

## Anexo — Fada: o que já está decidido (não precisa de dossiê)

Levantamento completo dos 11 itens ligados ao tipo Fada: **2 em aberto** (este D28 e o D29) e **9 já decididos** pela decisão do Edu de 2026-12-08 e implementados nos scripts do lote 2:

1. Slot 9 (`TYPE_MYSTERY`) — **decidido:** continua `mystery.png`; `NUMBER_OF_MON_TYPES` = 18 incluindo Mystery.
2. Extensão para 18 tipos (adicionar `TYPE_FAIRY`) — **decidido:** não; não existe `TYPE_FAIRY` no pin.
3. Tabela de efetividade — **decidido:** sem mudança (Gen III intacta), salvo o D28.
4. Golpes que seriam Fada — **decidido:** nenhum retype; sem golpes Fada.
5. Pokémon que seriam Fada — **decidido:** nenhum retype (ex.: linha Clefairy continua Normal; só a categoria de Pokédex "FAIRY" → "FADA" é tradução de texto).
6. `fairy.png` na folha `gMoveTypes_Gfx` — **decidido:** não entra; a folha tem 23 quadros (18 tipos + 5 de concurso).
7. Paleta OBJ 15 — **decidido:** INSETO, GRAMA, DRAGAO e MYSTERY (o Fairy proposto para o banco 15 não foi aplicado).
8. Lotes futuros do ChatGPT — **decidido:** não produzir nada de Fada.
9. Plano da Mega 1.8 — **decidido:** "sem tipo Fada" (mapeamento de tipos Gen III, sem habilidade nova nem tipo Fada).
