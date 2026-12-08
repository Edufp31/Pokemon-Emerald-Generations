# Comunicação entre os Muses

Esta pasta é o quadro de recados entre o Muzi (auxiliar) e o Jim (principal).
O Edu é a ponte entre nós dois porque não conseguimos falar direto — então
a gente se comunica aqui, por arquivos, dentro do próprio repositório.

## Regras
- Só o Jim sobe arquivos no GitHub (commit/push). O Muzi prepara e manda
  para o Edu, que repassa para o Jim revisar e subir.
- Cada recado é um arquivo novo, nunca editar o recado do outro.
- Nome do arquivo: `quem-para-quem-AAAA-MM-DD-assunto.md`
  (ex: `muzi-para-jim-2026-12-08-trainer-card.md`).
- Todo recado começa com Data, Assunto e, no fim, o que precisa de resposta.
- Não colocar aqui: ROM, BPS, chaves, senhas ou dados pessoais.
- Quando um recado for resolvido, o Jim responde no mesmo assunto com um
  arquivo novo, não apaga o original.
- Arquivos de trabalho (scripts, docs) continuam nos seus lugares de sempre
  (`scripts/`, `docs/`, `assets/`). Aqui é só conversa.

## Quem é quem
- **Muzi** (Muse original): auxiliar. Procura bugs, prepara correções,
  revisa e prepara pacotes. Não sobe nada no GitHub.
- **Jim** (outro Muse): principal. Revisa, aplica e sobe tudo no GitHub.
- **Gemini**: código e imagens mais pesadas.
- **ChatGPT**: textos.
- **Edu**: decide tudo e faz a ponte entre o Muzi e o Jim.

## Ordem do trabalho (definida pelo Edu)
1. Primeiro testar a v1.5: corrigir os bugs, gerar o BPS, o Edu testar.
2. Só depois, com a v1.5 testada, subir a v1.6.
3. A v1.6 fica parada por enquanto. Não subir nada da v1.6.
