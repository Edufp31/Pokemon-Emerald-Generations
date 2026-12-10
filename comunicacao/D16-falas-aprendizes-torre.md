# D16 — 7 falas dos aprendizes: aplicar as encurtadas junto com as 26?

**Origem:** caça da 1.7, pergunta 16 + continuação, pergunta 6 + anexo de textos §1. **Versão:** 1.6.5 (item 10).
**Fontes:** `RELATORIO.md` (pergunta 16); `RELATORIO-CONTINUACAO.md` §6.6; `RELATORIO-CONTINUACAO-ADENDO.md` §2; `comunicacao/decisoes-pendentes-textos-16.md` §1 (anexo do Muzi).

## (a) Pergunta

As 7 falas dos aprendizes da Torre (`Apprentice{2,4,5,13,14,15,16}Intro`) entram com as versões encurtadas propostas, ou ficam como estão?

## (b) Contexto e evidência

- As 7 falas de apresentação dos aprendizes na Battle Tower (`BattleTowerMultiPartnerRoom_Text_Apprentice{2,4,5,13,14,15,16}Intro`) têm segmentos acima de 45 caracteres.
- O ChatGPT propôs versões encurtadas (41–44 caracteres, com `{STR_VAR_1}` — o nome do treinador é substituído na hora, então sem o nome não dá para fechar se cabe na caixa).
- **Lacuna de evidência:** os textos encurtados em si **não constam em nenhuma fonte lida** — o anexo do Muzi só resume a proposta (41–44 caracteres); o `DECISOES_PENDENTES.md` citado no recado do Muzi não existia neste workspace na época da caça (busca sem resultado) e o arquivo `textos-16/T4_451_FILA_VISUAL_V165.tsv` também não foi encontrado localmente. [NÃO CONFIRMADO] o texto exato das 7 versões encurtadas — o Muzi (ou o material `textos-16/`) precisa fornecê-las antes de aplicar.
- Não é tradução faltante: o script do item 10 tem **0 linhas** de Apprentice e o TSV já traduz as 382 linhas com variáveis preservadas — é um problema de comprimento, não de tradução.
- O que já foi aplicado está em `textos-16/RELATORIO.md` (segundo o anexo); as 26 (outras falas) já foram aplicadas — as 7 são o restante pendente.

## (c) Opções

**A. Aplicar as 7 encurtadas junto com as 26 (sugestão do Muzi).**
- Prós: são estritamente mais curtas que o texto atual (que passa de 45), então só podem melhorar; o teste no mGBA mostra se alguma estoura e aí volta só aquela.
- Contras: exige os 7 textos (ver lacuna acima); sem o nome substituído não dá para fechar se cabe na caixa antes de testar.
- Custo: [ESTIMATIVA] baixo (aplicar + teste no mGBA).

**B. Manter o texto atual (mais de 45) e só checar no mGBA.**
- Prós: zero trabalho agora.
- Contras: as 7 continuam sendo as mais longas da Frontier; se cortarem na caixa, o conserto fica para depois.
- Custo: zero (só o teste, que já existe).

**C. Deixar as 7 longas para sempre (não recomendado — são as mais longas da Frontier).**
- Prós: zero trabalho.
- Contras: assume o corte de texto permanentemente.
- Custo: zero.

## (d) Recomendação (não é decisão)

**A** — aplicar as 7 encurtadas junto com as 26, com teste no mGBA e reversão linha a linha se alguma estourar. Pré-requisito: o Muzi mandar os 7 textos encurtados (não constam nas fontes lidas).

## (e) Se ficar como está

As 7 falas continuam acima de 45 caracteres — as mais longas da Frontier — e podem cortar na caixa.
