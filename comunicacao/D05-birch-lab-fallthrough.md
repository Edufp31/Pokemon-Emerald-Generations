# D05 — Birch Lab: onde corrigir o fall-through das trocas do Brendan?

**Origem:** caça da 1.7, pergunta 5 (achados C-02, C-03). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §C-02, §C-03; `scripts/apply_fix_birchlab_trades_starter166.py:238-256, 363-364`; alvo `data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc` (vanilla :686-692 e :751-755).
**Nota:** a Tarefa 1 prepara os consertos verificados de C-02/C-03 (outra entrega, local, sem subir). Este dossiê decide **onde** corrigir.

## (a) Pergunta

O fall-through se corrige com `goto` explícito no fim dos dois blocos do Brendan/Mudkip, ou mudando o ponto de inserção dos rótulos novos?

## (b) Contexto e evidência

- O script insere os 12 rótulos novos de cada troca **imediatamente após** o bloco `BrendanStarterMudkip`. No vanilla isso era seguro porque o bloco caía direto em `ChoseTradeMon` — a docstring do próprio script registra isso ("comportamento idêntico ao goto"). Depois da inserção, o fall-through cai no **primeiro rótulo novo**.
- Troca 1: após a troca legítima (Mudkip por Treecko), executa `MayStarterBulbasaur1` — segunda troca fantasma pedindo Bulbasaur e oferecendo Torchic. Recusar (ou errar o mon) → `DeclineTrade`/`NotRequestedMon` → `end` **sem setar** `FLAG_RIVAL_TRADE_1_COMPLETED` (só `ChoseTradeMon` a seta). Na próxima fala, o jogo oferece a troca 1 de novo pedindo outro Mudkip — que o jogador não tem mais como obter (entregou o único; só cruzando com Ditto). **Troca 1 travada para sempre; troca 2 e os presentes Kanto (`RivalGiveKantoMons`) ficam inalcançáveis.** Se aceitar a fantasma com um Bulbasaur, ganha um Torchic extra e a troca 2 depois oferece Torchic de novo (duplicata).
- Troca 2: mesmo mecanismo (`MayStarterBulbasaur2`, oferece MUDKIP, pede BULBASAUR); recusar trava `FLAG_RIVAL_TRADE_2_COMPLETED` e os presentes Kanto.
- Afeta só jogadora mulher (rival Brendan) que escolheu **Mudkip (índice 8)** — 1 das 18 combinações sexo × inicial por troca. Os outros 11 rótulos antigos todos terminam com `goto ChoseTradeMon(2)`; só os dois do Brendan/Mudkip não têm o `goto`.

## (c) Opções

**A. `goto` explícito no fim dos dois blocos (`goto ChoseTradeMon` / `goto ChoseTradeMon2`).**
- Prós: deixa o fall-through impossível mesmo se a ordem dos rótulos mudar de novo; é o que os outros 11 blocos já fazem; correção mínima e local.
- Contras: nenhum relevante.
- Custo: [ESTIMATIVA] baixo (2 linhas + verificação).

**B. Mudar o ponto de inserção dos rótulos novos para depois de `ChoseTradeMon(2)`.**
- Prós: também resolve; não toca nos blocos vanilla.
- Contras: o fall-through continua existindo como armadilha — uma futura reordenação dos rótulos recria o bug; mexe no ponto de inserção do script (mais invasivo que 2 `goto`s).
- Custo: [ESTIMATIVA] baixo-médio.

**C. Fazer A + B (goto e novo ponto de inserção).**
- Prós: defesa dupla.
- Contras: trabalho duplicado para o mesmo bug; B não acrescenta nada se A existir.
- Custo: [ESTIMATIVA] baixo-médio, sem ganho sobre A.

## (d) Recomendação (não é decisão)

**A** — o `goto` explícito nos dois blocos, corrigindo C-02 e C-03 juntos no mesmo patch (é a sugestão do próprio relatório). É o padrão que os outros 11 blocos já seguem.

## (e) Se ficar como está

Jogadora mulher com Mudkip trava a troca 1 para sempre (e, por consequência, a troca 2 e os presentes Kanto) ao recusar a troca fantasma — o único caminho normal do jogador, que não tem Bulbasaur nessa altura.
