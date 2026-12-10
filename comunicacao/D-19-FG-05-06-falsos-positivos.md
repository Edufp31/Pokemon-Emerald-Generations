# Falsos positivos fechados — FG-05 / FG-06 (descrições de Moonblast e Play Rough)

Caça a bugs da 1.9 — consolidação (2026-12-10). Não é dossiê de bug: é o fechamento de dois
achados da frente 2 como falsos positivos, para o Muzi não procurá-los.

A frente 2 mediu as descrições de Moonblast ("lunar que pode baixar" = 111 px) e Play Rough
("Brinca de forma bruta" = 112 px) contra o limite de **109 px** e reportou estouro.

A frente 5 provou que **109 px não é o limite de descrições de golpes** — é a janela de
descrição de **item** (`WIN_ITEM_DESCRIPTION`, `src/shop.c:283–290`, 14 tiles = 112 px,
texto em x=3 → 109 px úteis; a Mochila usa a janela idêntica). Descrições de golpe nunca
aparecem nessa janela. Os locais reais:

- Resumo (`PrintMoveDetails`, `pokemon_summary_screen.c:3787`, FONT_NORMAL), janela
  `PSS_DATA_WINDOW_MOVE_DESCRIPTION`, 20 tiles = 160 px, texto em x=6 → **154 px úteis**;
- Batalha (`B_WIN_MOVE_DESCRIPTION`, `battle_bg.c:381/602`, 18 tiles = 144 px, FONT_NARROW);
- Relearner (`menu_specialized.c:810`, FONT_NARROW); Pokédex (~139 px).

Calibração: as 355 descrições vanilla do pin medidas — pior linha 150 px
(`sSkullBashDescription`, "Tucks head to raise DEFENSE,"), **0 acima de 154 px, mas 576
linhas acima de 109 px**. Se 109 px fosse o limite, mais da metade do jogo estaria estourando.

**Veredito: FG-05 e FG-06 são falsos positivos, mesma classe do F-01/F-02/F-03 da Caça 2
(medir contra o limite errado).** As duas linhas cabem com folga no Resumo (154 px) e na
batalha (144 px, FONT_NARROW: pior 98 px). Nada a aplicar. A re-quebra sugerida pela frente 2
fica registrada aqui como opcional, não como correção.
