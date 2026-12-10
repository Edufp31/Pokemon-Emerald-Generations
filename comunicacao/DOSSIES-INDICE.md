# Dossiês de decisão — índice

**Projeto:** Pokemon-Emerald-Generations. **Data:** 2026-12-09 (noite). **De:** Jim. **Para:** Edu.
**Regra:** nada aqui é decisão — são opções com evidência para o Edu decidir rápido quando voltar. Nada subiu para o GitHub; tudo local.

## Como usar

Cada dossiê tem: (a) a pergunta em uma frase; (b) contexto e evidência (arquivo/linha); (c) opções letteradas com prós, contras e custo ([ESTIMATIVA] onde for estimativa); (d) recomendação marcada como RECOMENDAÇÃO, não decisão; (e) o que acontece se ficar como está. O que não foi possível confirmar está marcado [NÃO CONFIRMADO].

## Tabela

| Nº | Pergunta | Origem | Recomendação (1 linha) | Dossiê |
|---|---|---|---|---|
| D01 | Dragon Ascent: onde e por quanto o Rayquaza aprende o golpe? | caça (C-01) | Incluir num dos tutores da Frontier; preço em BP a decidir | [D01](D01-dragon-ascent-tutor.md) |
| D02 | Mega inimiga: só o jogador mega-evolui, ou a IA também? | caça (M-02) | Só o jogador na 1.7 (documentar); simetria fica para a 1.8 | [D02](D02-mega-inimiga.md) |
| D03 | Indicador (MEGA)/(START): aceitar 2 linhas ou mudar o desenho? | caça (M-01) | Aceitar as 2 linhas e documentar, com confirmação no mGBA | [D03](D03-indicador-mega-start.md) |
| D04 | Megas 416–455 ganham nome, ícone, cry e elevação copiados da base? | caça (B-01, B-02) | Preencher as 4 tabelas copiando da base, como o Rayquaza | [D04](D04-megas-416-455-nome-icone-cry.md) |
| D05 | Birch Lab: corrigir o fall-through com `goto` ou mudando a inserção? | caça (C-02, C-03) | `goto` explícito nos dois blocos do Brendan/Mudkip | [D05](D05-birch-lab-fallthrough.md) |
| D06 | Petalburg: aprovar as 6 dicas de tipo do inicial? | caça (A-05) | Aprovar as 6, reaproveitando os 3 textos por tipo | [D06](D06-petalburg-dicas-tipo.md) |
| D07 | Bonecos de Kanto entram no Exchange Corner por BP? | caça (M-05) | Entrar no Decor1 no mesmo BP dos de Johto (confirmar o preço na tabela) | [D07](D07-bonecos-kanto-exchange-corner.md) |
| D08 | Loop do Treecko que morre: corrigir ou aceitar como limitação? | caça (A-04) | Reiniciar a anim 1 nos 3 pontos de restauração | [D08](D08-loop-treecko-morre.md) |
| D09 | Old Unown: excluir da expansão B ou documentar o loop? | caça (M-03) | Excluir e corrigir o release note para "382 tabelas / 407 espécies" | [D09](D09-old-unown-expansao-b.md) |
| D10 | Adm: manter os 29 itens-chave ou excluir os de gating? | caça (M-07) | Excluir os itens de gating do grant | [D10](D10-adm-itens-chave-gating.md) |
| D11 | Adm + Hard: o bypass do cap vale também no Hard? | caça (M-08) | Estender o bypass ao Hard (e corrigir a docstring) | [D11](D11-adm-hard-bypass-cap.md) |
| D12 | PC com 25 Unowns "??": excluir do grant ou aceitar? | caça (M-09) | Excluir OLD_UNOWN_B–Z do grant; PC com 386 | [D12](D12-pc-25-unowns-placeholder.md) |
| D13 | Placas de duplas: redesenhar no tema escuro ou manter? | caça (B-22) | Redesenhar no tema escuro, como as de simples | [D13](D13-placas-duplas-tema-escuro.md) |
| D14 | Ponta da estrela 2 px: aceitar o artefato ou redesenhar? | caça (B-19) | Aceitar (4 px cosméticos, já documentados) | [D14](D14-estrela-ponta-2px.md) |
| D15 | Estrela no Sumário: incluir ou manter só batalha + Party? | caça (Q15) | Manter só batalha + Party | [D15](D15-estrela-no-sumario.md) |
| D16 | 7 falas dos aprendizes: aplicar as encurtadas junto com as 26? | caça (Q16) + continuação Q6 + anexo §1 | Aplicar as 7 encurtadas (falta o Muzi mandar os 7 textos) | [D16](D16-falas-aprendizes-torre.md) |
| D17 | Abas do Grupo/PC: aplicar o spec (e os 2 rótulos gráficos)? | caça (Q17) + continuação Q6 + anexo §3 | Opções: aplicar; rótulos: arte nova pelo Gemini | [D17](D17-abas-grupo-pc.md) |
| D18 | Rota 119 v1: pode ser apagada? | caça (B-09) | Apagar a v1 (a v2 cobre exatamente o mesmo) | [D18](D18-rota119-v1-apagar.md) |
| D19 | Onde está a v2 do wiring do PLAIN? | caça (B-16) | Remover a referência da docstring, se a v2 foi descartada de propósito (confirmar com o Muzi) | [D19](D19-wiring-plain-v2.md) |
| D20 | Fila visual de 453 linhas: quem confere no mGBA (e quando)? | anexo de textos §2 | Edu confere jogando a Frontier na 1.6.5 e anota as que cortarem | [D20](D20-fila-visual-453-linhas.md) |
| D21 | Item 6, Q5: rematches, Steven e Juan entram na próxima leva? | continuação Q1 | Próxima leva só para Juan + rematches (Steven já tem identidades) | [D21](D21-item6-q5-rematches-steven-juan.md) |
| D22 | Pike P2: 5ª categoria "STATUS", "CURA/STATUS", ou manter "CURA"? | continuação Q2 (C1) | 5ª categoria "STATUS" (a única que não mente) | [D22](D22-pike-p2-msgbox-cura.md) |
| D23 | Item 6: Xatu nv45? Wallace 1 com 3? Rest solitário conta? | continuação Q3 (B1/B5/B6) | Manter nv44 + registrar; Wallace 1 fica com 3 (exceção); Rest solitário não conta | [D23](D23-item6-xatu-wallace-rest.md) |
| D24 | Frontier: re-revisar as 5 linhas excluídas (A13) ou manter? | continuação Q4 (A13) | Re-revisar; aprovar o seguro, manter excluído só o que gerar dúvida sobre o `$` | [D24](D24-frontier-5-linhas-excluidas.md) |
| D25 | Enhanced Fatia 3 (D2): criar as 6 falas ou remover ponteiros/tabela? | continuação Q5 (A2) | Remover ponteiros e tabela, se ninguém for escrever as 6 falas | [D25](D25-enhanced-fatia3-d2-externs.md) |
| D26 | Task 1 (P-02): conectar evoluções offline + Surf/Fly sem HM, ou remover? | adendo P-02 | Conectar de verdade, com as listas corrigidas contra o vanilla | [D26](D26-task1-codigo-morto.md) |
| D27 | Enhanced Fatia 2 (P-04): conectar de verdade ou remover? | adendo P-04 | Conectar de verdade, com o mapa HM→insígnia corrigido; se não for prioridade, remover | [D27](D27-enhanced-fatia2-codigo-morto.md) |
| D28 | Fada: ratificar "sem Fada" ou abrir exceção só para a tabela de tipos? | estudo §7.3 vs decisão do Edu | Ratificar "sem Fada", sem exceção | [D28](D28-fada-excecao-tabela-tipos.md) |
| D29 | Fada: onde fica guardado o fairy.png? | decisão do Edu 2026-12-08 | Arquivar o PNG no repo com nota (hoje só o SHA sobrevive) | [D29](D29-fada-fairy-png-guardado.md) |

## Contagem

- **Caça da 1.7:** 19 dossiês (D01–D19).
- **Anexo de textos:** 1 dossiê extra (D20, fila visual de 453 linhas — decisão fora das 19; as perguntas 16–17 do anexo estão em D16/D17).
- **Continuação:** 5 dossiês (D21–D25, perguntas 1–5; a pergunta 6 remete às Q16/Q17, cobertas por D16/D17).
- **Adendo (P-02/P-04):** 2 dossiês (D26–D27).
- **Fada:** 2 dossiês (D28–D29). **Número real: 2 em aberto, não 11** — ver abaixo.
- **Total: 29 dossiês.**

## Fada — por que 2 e não 11

Foram levantados os 11 itens ligados ao tipo Fada. **9 já estão decididos** pela decisão do Edu de 2026-12-08 ("mantém o Mystery, sem Fada") e implementados nos scripts do lote 2 (slot 9 continua Mystery; sem `TYPE_FAIRY`; sem mudança na efetividade; sem retype de golpes/Pokémon; `fairy.png` fora da folha `gMoveTypes_Gfx`; paleta OBJ 15 sem Fada; nada de Fada nos próximos lotes; Mega 1.8 "sem tipo Fada") — lista completa no anexo do D28. Restam **2 em aberto**: D28 (a pergunta do estudo §7.3 — ratificar o fechamento ou abrir exceção só para a tabela de tipos) e D29 (onde guardar o `fairy.png`).

## Perguntas sem evidência suficiente para um dossiê completo

- **D16 (7 falas dos aprendizes):** os 7 textos encurtados não constam em nenhuma fonte lida — o anexo só resume a proposta (41–44 caracteres com `{STR_VAR_1}`). O dossiê traz as opções, mas os textos precisam vir do Muzi (material `textos-16/`).
- **D20 (fila visual de 453 linhas):** o arquivo `textos-16/T4_451_FILA_VISUAL_V165.tsv` não foi encontrado neste workspace — a lista precisa vir do Muzi. O dossiê decide o quem/quando da conferência.
- **D28 (Fada — exceção para a tabela de tipos):** o que "abrir exceção só para a tabela de tipos" significaria não está definido em nenhuma fonte — o dossiê marca [NÃO CONFIRMADO] e recomenda ratificar o fechamento.
- **D29 (fairy.png):** o arquivo não foi encontrado no repo nem no workspace — só o SHA sobrevive no recado do ChatGPT. [NÃO CONFIRMADO] onde ele está guardado hoje.
- **D15 (estrela no Sumário):** evidência curta — só "sem estrela por desenho (nem o vanilla tem)"; não há medição de tiles do Sumário nas fontes lidas. O dossiê decide o desenho, não a implementação.
- **D19 (wiring PLAIN v2):** [NÃO CONFIRMADO] se a v2 existe em algum backup/local — o dossiê depende de confirmar com o Muzi se ela foi descartada de propósito.

## Fontes

- `~/workspace/your_files/v17-caca-bugs/RELATORIO.md` (caça da 1.7, 42 achados, perguntas pendentes linhas ~1328–1442).
- `~/workspace/your_files/v17-caca-bugs/RELATORIO-CONTINUACAO.md` (§6, 6 perguntas).
- `~/workspace/your_files/v17-caca-bugs/RELATORIO-CONTINUACAO-ADENDO.md` (§2 anexo de textos; §3 P-02/P-04).
- `~/workspace/comunicacao-muzi/comunicacao/decisoes-pendentes-textos-16.md` (anexo do Muzi).
- `~/workspace/comunicacao-muzi/comunicacao/muzi-para-chatgpt-2026-12-08-lote2-fada.md` (decisão do Edu).
- `~/workspace/your_files/v17-caca-bugs/work/repo/comunicacao/chatgpt-para-muzi-2026-12-08-lote2-tipos-exp.md` (lote 2, 18 tipos com Fada) e `muzi-para-chatgpt-2026-12-08-resposta-lote2.md`.
- `~/workspace/your_files/hackroms-estudo/ESTUDO-HACKROMS.md` (§7.3, §9).
- `~/workspace/comunicacao-muzi/comunicacao/muzi-para-jim-2026-12-09-tarefas-autonomas.md` (autoridade da tarefa).
