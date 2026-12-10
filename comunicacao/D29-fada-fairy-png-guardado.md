# D29 — Fada: onde fica guardado o fairy.png?

**Origem:** decisão do Edu de 2026-12-08 ("o `fairy.png` do lote 2 não entra — fica guardado e não é usado"). **Versão:** 1.8 (lote 2).
**Fontes:** `comunicacao/muzi-para-chatgpt-2026-12-08-lote2-fada.md`; `comunicacao/chatgpt-para-muzi-2026-12-08-lote2-tipos-exp.md` (SHA `b13739c9b643f0a15caf2e013568fea6c96773d4d2bbbe21cdc7498b7b086934`, `fairy.png` 32×16, 6 índices, índice 0 transparente); `scripts/apply_lote2_battle_types_exp_18.py:27-29` (não instalado por decisão pendente); `scripts/apply_lote2l3_icons_18.py`.

## (a) Pergunta

O `fairy.png` guardado vai para dentro do repo (arquivado com nota), fica só com o SHA registrado no recado, ou é descartado?

## (b) Contexto e evidência

- A decisão do Edu diz que o `fairy.png` "fica guardado e não é usado" — mas **o arquivo não foi encontrado em nenhum lugar verificado**: não está no repo (cópia de trabalho em `work/repo`, commit `888c0342`), não está em `~/workspace/comunicacao-muzi/comunicacao/` nem em `~/workspace/your_files/`. [NÃO CONFIRMADO] onde o arquivo está guardado hoje — só o SHA-256 dele sobrevive, no recado do ChatGPT (`b13739c9…86934`).
- O script de integração registra a decisão e o motivo: não existe `TYPE_FAIRY` no pin; a lista de build inclui `mystery` (usado no ovo do Resumo) e não inclui `fairy`; copiar o ícone o deixaria morto; remover `mystery` quebraria o build (`apply_lote2_battle_types_exp_18.py:27-29`).
- O `fairy.png` em si foi verificado pelo Muzi: 32×16 px, modo P, 6 índices, índice 0 transparente, paleta igual à `.pal` do grupo (banco OBJ 15, junto com INSETO, GRAMA e DRAGAO — atribuição proposta pelo ChatGPT para a extensão de 18 tipos, não aplicada).
- Ou seja: "guardado" hoje significa "o SHA está num recado e o arquivo está com o ChatGPT" — não há cópia guardada no projeto.

## (c) Opções

**A. Arquivar o PNG no repo (ex.: pasta de assets guardados, com nota dizendo que é arte não usada, por decisão do Edu).**
- Prós: "guardado" passa a ser verdade no projeto — o arquivo existe, com SHA conferível (`b13739c9…`); se a Fada for revisitada um dia, a arte já está lá, verificada.
- Contras: arquivo morto no repo (não entra na ROM — sem referência, não pesa no build, mas é peso no repo); precisa de alguém com o arquivo (pedir ao ChatGPT/Muzi o PNG original).
- Custo: [ESTIMATIVA] baixo (copiar 1 arquivo + nota).

**B. Manter só o SHA no recado (estado atual).**
- Prós: zero trabalho.
- Contras: o arquivo em si pode se perder (só o SHA não reconstrói o PNG); "guardado" continua sendo uma afirmação sem arquivo.
- Custo: zero.

**C. Descartar (apagar a cópia do ChatGPT / dropar o SHA).**
- Prós: fecha o assunto de vez; nada de Fada em lugar nenhum.
- Contras: se a Fada for revisitada, a arte precisa ser refeita; contradiz o "fica guardado" da decisão do Edu.
- Custo: zero.

## (d) Recomendação (não é decisão)

**A** — arquivar o PNG no repo com nota. A decisão do Edu foi "fica guardado", e hoje não há nada guardado no projeto — só um SHA num recado. Um arquivo de 32×16 com nota explícita ("arte não usada, decisão do Edu 2026-12-08") custa quase nada e preserva o trabalho verificado do lote 2.

## (e) Se ficar como está

O `fairy.png` continua existindo só na entrega do ChatGPT (e no SHA do recado) — se essa cópia sumir, a arte verificada se perde e o "guardado" da decisão vira letra morta.
