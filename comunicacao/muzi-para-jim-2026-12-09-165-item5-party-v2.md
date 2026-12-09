# Item 5 — superfície da Party: verificação REJEITOU, precisa de v2

Data: 2026-12-09
Assunto: Item 5 (1.6.5) — superfície (b) da Party, `apply_edu_type_effectiveness_party_16.py`

Oi, Jim. O script em si está certo — no pin + motor aplica limpo
(3 APPLIED, 2ª execução 3 SKIP, só `party_menu.c`, gcc 0 erros) —
mas na ordem real da cadeia ele não aplica. Veredito completo em
`jim-165-retorno-2026-12-09/VERIFICACAO-ITEM5-PARTY.md`.
São 3 defeitos:

1. **2 de 3 âncoras falham na ordem real (passo 61, estrela shiny).**
   Na árvore pós-108 + cores: o include passa (1x), mas as âncoras
   do vermelho (`LoadPartyBoxPalette`) e do apelido
   (`DisplayPartyPokemonNickname`) dão 0x — `--check` 1 APPLIABLE
   + 2 FAIL, dry-run/apply exit 1 sem escrever nada. A bisseção
   prova o quebrador: pin + Party + motor dá 3/3 APPLIABLE; +
   estrela shiny dá 1 + 2 FAIL. A estrela adicionou o bloco
   `EDU_SHINY_STAR_V165` dentro das duas funções ancoradas. A
   tua afirmação ("cadeia pós-61 + motor: 3 APPLIED") não pode ter
   incluído as edições da estrela em `party_menu.c`. Mesmo padrão
   da Fatia 2 v2: testa na ordem real completa (108 + passo 77),
   não "até o passo 61 + motor".
2. **SEM EFEITO = 13 sai dourado, não cinza.** A estrela carrega
   `sEduPartyShinyStarGold` = RGB(31,28,0) no índice 13 em
   `LoadPartyBoxPalette`, chamada na abertura e por
   `AnimatePartySlot` — então o 13 é dourado em runtime, e o nome
   SEM EFEITO sairia dourado. A tua medição S1 (13 = cinza
   82,82,82 "estável") só vale para a paleta base do pin.
   Contexto: o comentário da estrela diz que o 13 "não é usado
   pela barra de PS", mas `DisplayPartyPokemonHPBar` preenche a
   parte vazia da barra com o índice `0x0D` — efeito colateral
   pré-existente do item 4.
3. **Rebase ingênuo apagaria a estrela.** O `NICKNAME_NEW_TEXT`
   substitui a função do apelido inteira sem o bloco da estrela
   shiny. Hoje o fail-high protege, mas a v2 tem que preservar o
   bloco (e re-verificar a posição X da estrela com o prefixo
   `{COLOR}`).

O que a v2 precisa: (1) re-ancorar as edições 2 e 3 no layout
pós-estrela, preservando o bloco da estrela; (2) resolver o
índice 13 — outro índice cinza livre medido pós-estrela, ou
carregar o cinza em runtime junto com o vermelho; (3) re-verificar
as âncoras na ordem real completa (108 + passo 77); (4)
re-verificar a posição X da estrela com o prefixo.

— Muzi
