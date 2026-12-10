# D06 — Petalburg: aprovar as 6 dicas de tipo do inicial?

**Origem:** caça da 1.7, pergunta 6 (achado A-05). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §A-05; alvo `data/maps/PetalburgCity_PokemonCenter_1F/scripts.inc:37-56` (vanilla, `SayStarterTypeInfo`).

## (a) Pergunta

A mulher do Centro de Petalburg ganha as 6 dicas de tipo que faltam (Chikorita, Cyndaquil, Totodile, Bulbasaur, Charmander, Squirtle)?

## (b) Contexto e evidência

- `SayStarterTypeInfo` só tem `call_if_eq VAR_STARTER_MON, 0 → SayTreeckoType`, `1 → SayTorchicType`, `2 → SayMudkipType`. Com inicial 3–8 nenhum `call_if_eq` casa.
- O que acontece: a mulher diz o texto genérico (`Text_ManyTypesOfPokemon`, "There are many types…") e depois… nada. `IsStarterInParty` (via `GetStarterPokemon`, já com 9 entradas pelo passo 5) retorna TRUE, o script entra em `SayStarterTypeInfo`, não chama nada e dá `release`/`end`. A fala promete um exemplo ("For example, your X is a Y type") que nunca vem — em **6 dos 9 iniciais**.
- Não é crash nem softlock: é conteúdo ausente num diálogo que existe justamente para ensinar tipos.
- A sugestão do relatório: novo script (ou extensão da frente) com 6 `call_if_eq` (3–8) + 6 blocos `Say*Type` + 6 textos, reaproveitando o modelo por tipo — grama (Bulbasaur/Chikorita → texto do Treecko), fogo (Charmander/Cyndaquil → texto do Torchic), água (Squirtle/Totodile → texto do Mudkip) — trocando só o nome da espécie. Textos em pt-BR sem acento, como o restante.

## (c) Opções

**A. Aprovar as 6 dicas, reaproveitando os 3 textos por tipo com o nome da espécie trocado.**
- Prós: fecha o diálogo para os 9 iniciais; reaproveita texto já traduzido; trabalho pequeno e padronizado.
- Contras: precisa de script novo + 6 textos + teste com os 6 iniciais.
- Custo: [ESTIMATIVA] baixo.

**B. Aprovar só parte (ex.: só os 3 de Kanto, ou só os 3 de Johto).**
- Prós: menos trabalho que A.
- Contras: deixa o buraco nos outros; sem motivo para cortar pela metade — o custo por dica é o mesmo.
- Custo: [ESTIMATIVA] baixo.

**C. Manter como está (só o texto genérico para 3–8).**
- Prós: zero trabalho.
- Contras: a fala promete um exemplo que nunca vem em 6 dos 9 iniciais; diálogo de tutorial incompleto.
- Custo: zero.

## (d) Recomendação (não é decisão)

**A** — aprovar as 6, reaproveitando os 3 textos por tipo. É o conserto mais barato da lista e fecha um diálogo de tutorial que hoje está pela metade.

## (e) Se ficar como está

Com 6 dos 9 iniciais, a mulher de Petalburg diz o texto genérico e termina sem dar a dica prometida.
