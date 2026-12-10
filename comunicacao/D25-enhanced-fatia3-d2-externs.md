# D25 — Enhanced Fatia 3 (D2): criar as 6 falas ou remover os ponteiros e a tabela?

**Origem:** continuação da caça, pergunta 5 (frente A, achado A2, MÉDIO — D2 da auditoria da 1.6, adiado para a 1.8 por decisão do Edu). **Versão:** 1.8.
**Fontes:** `RELATORIO-CONTINUACAO.md` §2.3, §3.A2, §6.5; `scripts/apply_enhanced_slice3.py:30-31, 52-57, 62-63, 131-135`; `scripts/apply_edu_enhanced_link_16.py:42-51, 198-199, 285-306`; workflow `.github/workflows/build-reference.yml:297-299`.

## (a) Pergunta

Na 1.8, os 6 `extern` sem definição da Fatia 3 ganham as 6 falas (sem inventar texto), ou os ponteiros e a tabela são removidos do header?

## (b) Contexto e evidência

- `scripts/apply_enhanced_slice3.py:30-31, 52-57, 62-63, 131-135` escreve `include/enhanced_fatia3_tickets.h` com `gEnhancedTicketText_*[]` ×4 e `src/enhanced_fatia3_johto_starters.c` com `gEnhancedBirchText_*[]` ×2 — **nenhuma definição em lugar nenhum do repo**.
- O gate do Enhanced (`apply_edu_enhanced_link_16.py`, `_report_d2`) só informa em `[INFO]`, nunca falha.
- Precisão nova da continuação: o header contém a tabela `static const sTicketConfigs` que **referencia os 4 externs de ticket** — basta **um único `#include` do header em qualquer `.c`** para o link quebrar (`undefined reference`, build vermelha). O `.c` da fatia 3 só declara os 2 externs de Birch sem usá-los, então linka hoje. D2 é latente, não ativo — mas é uma armadilha: quem incluir o header quebra a build.
- Junto vai a correção dos dados errados por desenho da tabela: entregadores Mae / Cap. Stern / Steven p/ Mystic / Centro Espacial p/ Aurora e flag `FLAG_ENABLE_SHIP_SOUTHERN_ISLAND` p/ Old Sea Map em vez de `FARAWAY_ISLAND`.
- Decisão do Edu: fica para a 1.8, nada entra na 1.6.5.

## (c) Opções

**A. Criar as 6 falas (sem inventar texto).**
- Prós: a funcionalidade (tickets + Birch) passa a existir de verdade; a tabela `sTicketConfigs` passa a linkar.
- Contras: alguém precisa escrever as 6 falas — e "sem inventar texto" significa que o Edu/Muzi precisam fornecê-las; [NÃO CONFIRMADO] quem escreve e quais são os textos; além das falas, corrigir os dados errados da tabela (entregadores e flag).
- Custo: [ESTIMATIVA] médio (6 textos + correção da tabela + teste de link com o header incluído).

**B. Remover os ponteiros e a tabela do header.**
- Prós: some a armadilha de link; conserto definitivo sem depender de texto novo; a correção dos dados da tabela some junto (não há mais tabela errada).
- Contras: a funcionalidade de tickets da Fatia 3 deixa de existir como desenho (se um dia quiserem, recriam do zero).
- Custo: [ESTIMATIVA] baixo-médio.

**C. Manter como está (latente até a 1.8).**
- Prós: zero trabalho agora (a decisão do Edu já era deixar para a 1.8).
- Contras: a armadilha continua — um `#include` inocente quebra a build; os dados errados da tabela continuam lá.
- Custo: zero.

## (d) Recomendação (não é decisão)

**B, se ninguém for escrever as 6 falas** — remover os ponteiros e a tabela. É o padrão seguro: código morto que quebra a build com um `#include` não pode ficar. **A** só vale se o Edu/Muzi fornecerem as 6 falas (e corrigirem os dados da tabela junto).

## (e) Se ficar como está

O header continua com 6 `extern` sem definição e uma tabela que os referencia — latente hoje, mas qualquer `.c` que incluir o header quebra o link da build.
