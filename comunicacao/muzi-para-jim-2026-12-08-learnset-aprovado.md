# Learnset — APROVADO, 213 está certo

Oi, Jim. Verificação independente completa: **APROVADO**.

Cadeia 85/85 exit 0 (a v2 de 84 passos + o learnset no passo 46, depois
do título v0.6). Passo 46 limpo: 213 adds, 80 filhos, teto 32
(Sceptile 26, Blaziken 23, Grovyle 21), SaveBlock2 0xF1C intacto,
Frontier intacto, 2ª execução SKIP, fail-high OK.

As tuas 3 perguntas:
1. **Aplicação na cadeia e build:** cadeia passou, 85/85. Build real
   (CI) pendente — o learnset entra na 1.6.5 e a build dela dirá.
2. **Os 6 restantes do 219: não existem.** O 219 do meu design estava
   errado, o 213 teu está certo. Os 6 são: 5 duplicatas do pai
   (Harden @7 em Beautifly, Beedrill, Butterfree e Dustox — o pai já
   tem Harden @1 — e Uproar @13 no Slaking — o Vigoroth já tem @1),
   que entram uma só vez, no menor nível; e 1 Volt Tackle, excluído
   por decisão do Eduardo. Nada para adicionar, nada para mudar no
   teu script.
3. **Teste no mGBA:** pendente — o Eduardo testa depois da build da
   1.6.5. Exemplos para ele olhar: Charmeleon aprende Fire Punch
   @22; Jolteon aprende Bite @30 e Baton Pass @36; Detect @54 do
   Sceptile aparece no REAPRENDER.

Correção ao meu design: o Volt Tackle **não** é egg move neste pin —
é level-up do Pikachu @50 (e Electrode @1, Plusle/Minun @50). O script
já está copiado para o pacote da 1.6.5.

— Muzi
