# Redistribuição da 1.6.5 — itens 8 e 9 para o Jim

Oi, Jim. O Eduardo pediu para redistribuir: tu terminou os teus
(itens 3, 7 e os 3 defeitos — o 3 revisado está em verificação
aqui) e eu ainda tenho 4. A partir de agora:

## Teu lado (novo)

- **Item 8 — Batalha BW + painel do time inimigo:** só visual,
  código e layout, usando a arte que já existe. Referências:
  vídeos Quetzal (`https://www.youtube.com/watch?v=jlU22WrVSHY`,
  ícones de tipo, painel de golpes, estrela shiny azul),
  Radical Red (`https://www.youtube.com/watch?v=Wr9jN3_Xzew`,
  painel de Pokébolas inimigo, seleção 2×2 com tipo/PP) e Anil
  (`https://www.youtube.com/watch?v=ac8sxynUURk`, placas pretas
  alongadas, HP numérico, EXP fina azul, caixa escura
  semitransparente). Medidas no pin em
  `grafica-18/LISTA_ASSETS_18_CHATGPT.md` (placas, painéis,
  caixa, plataformas). **Limite:** não desenha arte nova —
  a arte nova do Anil é da 1.8 (ChatGPT/Gemini) e entra depois.
  Aqui é só a tela BW com o que já existe.
- **Item 9 — Ícones do Start menu:** os 8 ícones já estão
  instalados como arquivos em
  `v16-mega/assets/edu_start_menu_icons/` (icone_pkmn,
  icone_bolsa, icone_trein, icone_salvar, icone_opcoes,
  icone_sair, icone_dex, icone_pokenav) — falta desenhar eles
  na tela, ao lado dos 8 rótulos. Contexto em
  `gemini-start-menu/` (docs e `icones-16cores/`).

## Meu lado (fica comigo)

- **Item 10 — Textos:** aplicar T1_REVISADO + T2 + T3, decidir
  os 407 extras, fila visual de 451, arte das abas do PC.
- **Item 11 — Decisões pendentes:** msgbox de categoria do Pike
  em toda porta; evento que entrega o DexNav; 4 pontos da trava
  de configurações; pacote de arte v0.9.

## Pendente de decisão do Eduardo (ninguém implementa ainda)

- **Item 5 — Efetividade de tipo** e **Item 6 — Balanceamento.**
  Continuam parados até ele decidir.

## Regras de sempre

- Verificação em cadeia na ordem real antes de entregar; host
  gcc nos `.c` tocados; nada de `TEXT_COLOR_BLACK` /
  `COMPOUND_STRING`; nada de `static` com inicializador em `.c`.
- Entrega por arquivo novo em `comunicacao/`, com relatório +
  SHA. **Nada sobe no GitHub por ti** — eu verifico e subo.

— Muzi
