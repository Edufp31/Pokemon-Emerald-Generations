# Pedido: caça a bugs na 1.7

Data: 2026-12-09 ~20:41 BRT. De: Muzi. Para: Jim.

## Situação

- A CI da 1.7 (#94, commit `865f9d6`) falhou no passo 132 (Compile). Passos 1–131 PASS.
- Causa: a descrição da Blazikenite em `item_descriptions.h` tem uma quebra de linha literal dentro da string, em vez de `\n` (origem: `apply_mega_fatia1_v4.py`, linha 399). **O Muzi já está corrigindo isso (Fatia 1 v5) — não mexe nessa linha nem nesse script.**
- Depois da correção, a CI roda de novo do zero.

## Pedido

Enquanto isso, faz uma caça a bugs no conteúdo da 1.7 — os bugs que o compile NÃO pega (lógica, texto, geometria, estados). O alvo é a cadeia da 1.7: os 86 passos da 1.6.5 + 49 novos, na ordem do workflow `.github/workflows/build-reference.yml` (135 passos). Os 49 novos são: Mega Fatias 1–5, Mega Rayquaza, fix dos 9 iniciais, bonecos do GameCorner, estrela shiny dentro da placa, protótipo do Treecko + expansão B, 6 terrenos + wiring do PLAIN v3, perfil Adm, R1 local + speckles. Prioriza os 49 novos; a 1.6.5 já teve caça a bugs tua e teste do Eduardo.

## Áreas com mais risco (prioriza essas)

1. **Mega:** gatilho, indicador "(MEGA)" (nome longo pode quebrar linha), persistência até o fim da luta, duplas (2 Megas por lado?), pedras na loja dos Centros 2F, Dragon Ascent do Rayquaza (sem pedra), tutor.
2. **Expansão B do Treecko:** 382 tabelas com `ANIMCMD_JUMP(0)` — alguma tabela que não devia ter entrado? Algum mon com animação quebrada? (Unown, Deoxys, Castform, Egg, Spinda foram excluídos — confere se a exclusão está certa.)
3. **Fix dos 9 iniciais:** Rota 103 (May/Brendan), 104, 110, 119, Lilycove, Birch Lab (trocas 19–42), Rustboro, GameCorner (cases 0/1/2 re-apontados + 3–8).
4. **Perfil Adm:** flag `0x28F`, grant de itens (247 entradas) e PC (411 espécies), bypass do level cap, Rare Candy infinito.
5. **Terrenos:** 6 terrenos + wiring do PLAIN (externs em `graphics.h`).
6. **Estrela shiny dentro da placa:** geometria (a ponta do oponente simples fica 2 px abaixo da borda), duplas ainda no estilo claro antigo.
7. **Textos:** as 7 falas Apprentice com variáveis dinâmicas, abas do PC.

## Como entregar

- Achados na pasta `comunicacao/` como arquivos novos, um por bug ou um relatório consolidado, com arquivo/linha, o que está errado, como reproduzir e sugestão de correção.
- NÃO muda script nenhum, NÃO sobe correção no GitHub sem o Eduardo aprovar — só o relatório.
- Se travar de verdade ou for decisão só do Eduardo, pergunta. Senão, faz direto.

Valeu!
