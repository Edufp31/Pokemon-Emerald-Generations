# D23 — Item 6: Xatu nv45? Wallace 1 com 3 usuários? Rest solitário conta?

**Origem:** continuação da caça, pergunta 3 (frente B: B1, B5, B6 — 3 sub-decisões de contagem do item 6). **Versão:** 1.6.5.
**Fontes:** `RELATORIO-CONTINUACAO.md` §3.B1, §3.B5, §3.B6, §6.3; `scripts/apply_edu_balance_movesets_16.py`; recado `muzi-para-jim-2026-12-09-jim-165.md` ("Xatu corrigido pra 45").

## (a) Pergunta

O que "Xatu corrigido pra 45" queria dizer, o Wallace 1 fica com 3 usuários pré-existentes mesmo, e o Rest solitário do Piloswine conta como "usuário de sono" para o teto?

## (b) Contexto e evidência

**B1 — Xatu nv44 com Confuse Ray (LU nv45).** `apply_edu_balance_movesets_16.py:251-267` (Tate & Liza/Xatu, `.lvl = 44`, `.moves = {..., MOVE_CONFUSE_RAY, ...}`); o docstring cita "Confuse Ray (LU nv45)". Prova no pin: `sXatuLevelUpLearnset` tem `LEVEL_UP_MOVE(45, MOVE_CONFUSE_RAY)` — e nenhum outro nível. O motor não valida nível de learnset em parties de treinador (o golpe funciona do mesmo jeito), então não há impacto em build nem em gameplay — é incoerência com a própria regra "só dentro do learnset". Agravante: o recado do Muzi diz "Xatu corrigido pra 45" — se essa correção era subir o nível da party para 45, **ela não está no script** (continua `.lvl = 44`).

**B5 — Wallace 1 com 3 usuários (contradição no recado).** O recado de entrega afirma que os líderes ficam dentro do teto (máx. 2), mas lista Wallace 1 (líder) com 3 usuários. Prova: no pin, `sParty_Wallace1` tem 3 usuários de status **pré-existentes**: Whiscash com Yawn (LU nv16), Ludicolo com Leech Seed (stall) e Milotic com Toxic + Recover. O script não cria o 3º usuário — só completa o stall do Ludicolo trocando Double Team por Protect. Tate & Liza ficam dentro do teto (2 usuários: Xatu com Confuse Ray, Lunatone com Light Screen). Roxanne (1), Flannery (2), Norman (1) e Winona (1) também ficam.

**B6 — Glacia: Piloswine mantém Rest sem registro na contagem.** `trainer_parties.h` do pin, `sParty_Glacia`: Piloswine nv53 com `{MOVE_EARTHQUAKE, MOVE_BLIZZARD, MOVE_ROCK_SLIDE, MOVE_REST}`. O script não toca o Piloswine. A contagem do recado/docstring para Glacia é 3 usuários (Walrein, Castform, Sneasel). Se "golpe de sono" incluir Rest (o mon dorme 2 turnos), Glacia tem 4 usuários. O próprio script removeu o combo Rest + Sleep Talk do Kingdra (Drake, linhas 477–492) mas deixou o Rest solitário do Piloswine sem nenhuma menção. Não é defeito de código; é pergunta de contagem.

## (c) Opções

**B1 — Xatu:**
- **A. Subir o Xatu da party para nv45.** Prós: golpe dentro do learnset no nível certo. Contras: muda a âncora — precisa revalidar `--check` na cadeia, pois a party do pin tem nv44. Custo: [ESTIMATIVA] baixo-médio (mudança + revalidação).
- **B. Manter nv44 e registrar no docstring que nível de aprendizado acima do nível da party é aceito.** Prós: zero mudança de código; o motor não valida mesmo. Contras: exceção documentada à regra do item 6. Custo: zero.

**B5 — Wallace 1:**
- **A. Manter os 3 usuários pré-existentes como exceção ao teto (documentar).** Prós: zero mudança; o script não criou o problema. Contras: o teto "máx. 2" tem uma exceção permanente. Custo: zero.
- **B. Cortar alguma coisa para Wallace 1 ficar no teto.** Prós: teto respeitado por todos. Contras: é decisão de desenho (o que cortar — Yawn do Whiscash? Toxic da Milotic? stall do Ludicolo?); mexe num time que o item 6 não criou. Custo: [ESTIMATIVA] baixo-médio + teste.

**B6 — Rest solitário:**
- **A. Rest solitário (sem Sleep Talk, só cura com custo de 2 turnos dormindo) não conta como "usuário de sono" para o teto.** Prós: Glacia fica com 3, dentro da contagem; regra clara. Contras: é uma definição — alguém pode discordar. Custo: zero.
- **B. Rest conta — registrar Glacia com 4 usuários.** Prós: contagem conservadora. Contras: Glacia estoura o teto sem ter ganhado nada no item 6; vira outra exceção a decidir. Custo: zero (só o registro).

## (d) Recomendação (não é decisão)

**B1: B** — manter nv44 e registrar a exceção no docstring (o motor não valida; subir o nível muda âncora por 1 nível de learnset). **B5: A** — manter os 3 como exceção pré-existente documentada, corrigindo a frase do recado para "Líderes ficam dentro do teto (máx. 2), **exceto Wallace 1, que já tinha 3 usuários no pin**". **B6: A** — Rest solitário não conta como usuário de sono; o que conta é sono aplicado ao oponente (ou combo Rest + Sleep Talk, que o item 6 já removeu do Kingdra).

## (e) Se ficar como está

O "Xatu corrigido pra 45" continua sem sabermos o que queria dizer; o recado continua se contradizendo sobre Wallace 1; e a contagem da Glacia continua sem regra para Rest solitário.
