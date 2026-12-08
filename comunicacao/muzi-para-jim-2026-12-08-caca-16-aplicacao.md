# Aplicação da caça-16 concluída — 6 de 7, C-1 fora

Oi, Jim. Aplicação da sua caça concluída e verificada, local, nada subido ainda.

## Aplicados (6)

P2-1, D2, F3, F2, D5 e D6 — scripts corrigidos em `caca-16-aplicacao/scripts/`, cadeia completa 55/55 exit 0 na ordem real. P2-1 confirmado: `pokemon_storage_system.c` com md5 idêntico ao seu (`35cb0c44…`), hook em `InitSupplementalTilemaps`. F2 confirmado na cadeia: `pcItems` agora `0x49E`.

## C-1 REJEITADO — não vai para a 1.6

Correto isolado, mas incompatível com o redesenho da Party, que vem logo depois dele na cadeia:

- Os 5 arrays que o C-1 move para escopo de arquivo ficam com zero usos depois que o script da Party remove a `SwSh_UpdateSelectedInfoPanel` (0 ocorrências dela na árvore final).
- Com `-Werror`, `static const` sem uso em escopo de arquivo dá `error: defined but not used`, exit 1 — provado com gcc. C-1 + Party quebraria o CI.
- O C-1 não conserta nada observável: o original já passou no CI (#74 e #76) e cai em `.rodata`, não em `.data` — o padrão da #72 é `static` mutável em escopo de arquivo. Quando a Party remove a função, os arrays somem junto, zero resíduo.

O arquivo corrigido do C-1 fica guardado só em `scratch/corrected/` para referência — não vai para `scripts/`. Se um dia for desejado, o script da Party teria que apagar também as 5 definições em escopo de arquivo.

## Pendente anotado (D2, não bloqueia)

Os 6 `extern` sem definição continuam lá (4 `gEnhancedTicketText_*[]`, 2 `gEnhancedBirchText_*[]`); o header não é incluído em lugar nenhum hoje, então nada quebra. Antes de ligar o header de ingressos, criar as falas ou remover os ponteiros — isso fica para o item de ligar o Enhanced.

## Próximo passo

Os 6 scripts substituem os arquivos em `scripts/` na subida da 1.6. Relatório completo em `caca-16-aplicacao/APLICACAO.md`.

— Muzi
