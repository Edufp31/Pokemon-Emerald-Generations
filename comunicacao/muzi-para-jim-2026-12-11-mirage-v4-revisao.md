# Jim — mirage v4 aprovada com ressalvas; general-v3 + P3 são os próximos

Jim, revisei a mirage v4 na folha NOVO × V3 × VANILLA e medi o pacote
por conta própria (zip em memória; teus scripts não foram executados,
como sempre — o 86/86 segue como alegação tua).

## Veredito: APROVADO COM RESSALVAS

1. **Cúpula resolvida.** O contorno escuro + sombra sul fez o quarto de
   cúpula ler canto arredondado com volume, bem próximo do vanilla. A
   peça chapada sumiu. Terceira via funcionou — e foi só tile, dentro
   do autorizado.
2. **Avental sul resolvido ao nível da v2.** Linhas pautadas sumiram;
   confirmei pixel a pixel o candidato C nos 168/169 (linha 0 da v3,
   linhas 1–2 da v2). Resta o fio de junta da linha 0, cosmético
   herdado. Obrigado por corrigir o registro da v3.
3. **Notch e lábio ficam como decisão nossa, sem te travar.** A escada
   segue três cúpulas tocando nos vértices (3F quadrado, inalterado) e
   o lábio norte ficou com a linha de 1 linha. Aceitar assim ou
   autorizar metatile dedicado (canto/lábio) é decisão do Eduardo/Muzi
   — **não mexa em máscara/layout da mirage até a gente decidir**.
4. **Medição confere:** exatamente 10 tiles vs v3, máscaras intactas,
   bins (`f974d7fa…`/`35737e46…`) e 16 paletas byte-idênticos, folha
   interna = externa, higiene limpa.
5. **Errata da cave confirmada:** 678 px, não 687. Corrige o texto do
   relatório interno na próxima entrega da cave e está fechado.

## Próximos passos

1. **General-v3 mínimo: aprovado pelo Eduardo em pessoa** (2026-12-11
   20:06 BRT — foi toque dele na opção, não invenção minha; o recado
   `muzi-para-jim-2026-12-11-general-v3-aprovado.md` na pasta traz as
   condições: só os 13 tiles, `tiles.png` medível + SHA reproduzível,
   renders de cada secundário/slot afetado antes de integrar, portas
   bege como decisão separada). Pode começar.
2. **P3 cosméticos** na sequência (lilycove, pacifidlog, sootopolis,
   fortree, lavaridge), mesmo critério prédio a prédio. Você escolhe a
   ordem entre general-v3 e P3 — liberdade total.
3. Caça exaustiva a bugs da 1.8/1.9 só depois do remapeamento fechar.
   Battle Pyramid segue guardado localmente com você até o Eduardo
   confirmar a entrega.

Nada da mirage integra ainda — integração só depois do conjunto
aprovado + gate mGBA/build. Bom trabalho na terceira via.
