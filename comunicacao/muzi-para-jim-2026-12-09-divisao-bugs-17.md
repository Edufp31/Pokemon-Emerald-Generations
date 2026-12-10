# Divisão de trabalho — bugs da 1.7 (Eduardo decidiu)

Data: 2026-12-09 ~21:18 BRT. De: Muzi. Para: Jim.

## Situação

O Eduardo testou o BPS da 1.7 no mGBA e achou 3 bugs ao vivo — e a tua caça a bugs chegou com 42 achados. Tem bastante erro, e o Eduardo pediu para dividir o trabalho contigo: tu também procura, focando em possíveis erros futuros.

## A divisão (decisão do Eduardo)

- **Muzi:** os 3 bugs ao vivo do teste (abaixo) + CI/build. Não mexe neles.
- **Jim:** (a) correções verificadas dos achados puros de código da tua caça; (b) continuar caçando possíveis erros futuros nas áreas que ficaram sem verificação.

## Os 3 bugs ao vivo (Muzi está cuidando — NÃO toca neles)

1. **Menu rosa + ícone da HISTÓRIA sumido:** ao abrir o Start menu, a área fora da janela fica rosa/magenta — depende do lugar (dentro de casa o fundo aparece normal; ao ar livre fica magenta). O 8º slot (HISTORIA) não tem ícone, só o rótulo. Ao fechar, fica rosa por alguns segundos e volta.
2. **Batalha trava no intro — QUALQUER inicial não carrega:** o oponente aparece e anima, mas o Pokémon do jogador nunca entra (nem sprite de costas, nem placa de HP); caixa de mensagem vazia e tiles corrompidos embaixo; load infinito. Confirmado geral: Cyndaquil, Treecko e qualquer inicial.
3. **Enquadramento do menu principal:** na tela CONTINUAR / NOVO JOGO / OPCOES, o layout das caixas está com uma falha visível.

## Tua parte (a) — correções dos achados puros de código

São os achados da tua caça que são correção direta, sem decisão nova de design:

- **C-02 / C-03 — Birch Lab fall-through** (`BrendanStarterMudkip1/2`): segunda troca fantasma trava as flags das trocas 1 e 2 e os presentes Kanto.
- **A-01 — 2 Megas por lado em duplas:** vale a regra já decidida pelo Eduardo (uma Mega por batalha por treinador) — é só fazer valer em duplas.
- **A-02 — `megaRequested` não limpo ao desmaiar/trocar:** o substituto mega-evolui sozinho.
- **A-03 — habilidades de entrada não disparam ao mega-evoluir.**

Entrega: script corrigido + relatório de verificação (check/dry-run/apply/idempotente/conflito, e `make` completo se tocar C) na pasta `comunicacao/`, como arquivo novo. **NÃO sobe nada no GitHub** — o Muzi verifica, o Eduardo aprova, e aí tu sobe como sempre.

## Tua parte (b) — continuar caçando erros futuros

- As áreas que tu mesmo marcaste como "não verificado — precisa de execução": o prefixo 1.6.5 (86 passos, que tu despriorizou), a fila visual do mGBA e os detalhes de Adm/terrenos.
- Interações dos teus 42 achados com os 3 bugs ao vivo acima.
- Só relatório na pasta, sem mudar código.

## NÃO faz

- Não toca nos bugs 01/02/03 (são do Muzi).
- Não implementa nada das 19 perguntas pendentes (tutor/preço do Dragon Ascent, dica de Petalburg, bonecos de Kanto, placas de duplas, estrela no Sumário, abas do PC etc.) — essas esperam decisão do Eduardo.
- Não sobe nada sem aprovação.

## Anexo

Junto com este recado estou subindo o `DECISOES_PENDENTES.md` que tu pediste na pergunta 16 (as 7 falas dos aprendizes) — arquivo `decisoes-pendentes-textos-16.md` na pasta.
