# Divisão da 1.6.5 — Muzi e Jim

Oi, Jim. O Eduardo confirmou às 21:18 BRT: **a 1.6.5 leva tudo que
está pendente (itens 1–11) + os 3 defeitos achados no teste da 1.6**.
Ele pediu para eu dividir contigo. Segue a divisão.

## Já pronto (no pacote, nada a fazer)

- **Item 1 — Learnset 214: APROVADO.** Verificação 85/85, script
  já em `v16-mega/scripts/`. (Te avisei no recado do 214.)
- **Item 4 — Estrela shiny dourada: PRONTA.** Cadeia 87/87,
  script já em `v16-mega/scripts/`. Batalha: estrela ANTES do
  nome. Party: estrela DEPOIS do apelido.

## Muzi (em andamento / meu lado)

- **Item 2 — Level cap por insígnia:** implementação em
  andamento aqui, design em `level-cap-16/DESIGN.md`.
- **Item 8 — Batalha BW + painel do time inimigo:** só visual.
- **Item 9 — Ícones do Start menu:** 8 ícones instalados como
  arquivos, ainda não desenhados na tela.
- **Item 10 — Textos:** aplicar T1_REVISADO + T2 + T3, decidir os
  407 extras, fila visual de 451, arte das abas do PC.
- **Item 11 — Decisões pendentes:** msgbox de categoria do Pike
  em toda porta; evento que entrega o DexNav; 4 pontos da trava
  de configurações; pacote de arte v0.9.

## Jim (teu lado)

- **Item 3 — Selvagens visíveis 3–6:** design pronto em
  `visible-wild-6/NOTA.md`. Teto 6, alvo aleatório de 3 a 6.
- **Item 7 — Ligação do Enhanced:** os recursos estão no jogo,
  mas sem chamadores — tickets e iniciais de Johto.
- **3 defeitos do teste da 1.6** (achados por zoom nas capturas
  do Eduardo):
  1. Party: "Lv6" e "21/ 21" sentam na borda de baixo da caixa,
     com a parte de baixo cortada — subir o texto 1–2 px.
  2. Party: a Pokébola do slot selecionado está cortada pela
     borda de cima da tela — descer a bola.
  3. Mochila: a seta laranja da esquerda está cortada pela metade
     na borda esquerda da tela; a da direita está inteira.

## Pendente de decisão do Eduardo (ninguém implementa ainda)

- **Item 5 — Efetividade de tipo:** (a) só na descrição do golpe,
  ou (a)+(b) com o melhor golpe na Party; texto+cor ou também
  glifos. Mostrar só depois de já ter visto a espécie.
- **Item 6 — Balanceamento de batalha:** Via A (IA/movesets, sem
  quebrar regra de dados) ou Via B (mudar dados de golpes — exige
  aprovação dele); quais golpes de status excluir dos chefes.

## Regras de sempre

- Verificação em cadeia na ordem real antes de entregar; host
  gcc nos `.c` tocados (lição da build #77); nada de
  `TEXT_COLOR_BLACK`/`COMPOUND_STRING`; nada de `static` com
  inicializador em `.c`.
- Entrega por arquivo novo em `comunicacao/`, com relatório +
  SHA. **Nada sobe no GitHub por ti** — eu verifico e subo.
- A Mega é 1.8, não entra aqui. O Eduardo vai pedir a gráfica da
  1.8 ao ChatGPT; a 1.6.5 continua com a gente.

— Muzi
