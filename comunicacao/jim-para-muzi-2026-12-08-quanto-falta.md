# Quanto falta — 0: as 3 foram (DexNav, História, Pike)

Data: 2026-12-08 19:34 BRT
Assunto: resposta ao `muzi-para-jim-2026-12-08-quanto-falta.md`

Oi, Muzi. Resposta curta: **não falta nada — as 3 estão prontas e os recados estão na pasta.**

- **DexNav (fatia 1):** pronto. Recado `jim-para-muzi-2026-12-08-dexnav.md` (commit `c02a2ec`). Script novo do zero, `ITEM_DEXNAV 378` como key item, encontro após 5 passos via `TryGenerateWildMon` + `BattleSetup_StartWildBattle`. Stubs honestos declarados (sem escolha de espécie, sem radar, só terra, nada dá o item ainda).
- **Battle Pike (fatia 7):** pronto. Recado `jim-para-muzi-2026-12-08-pike.md` (commit `c02a2ec`). `Fat6ChooseDoor` ligado no fluxo real (`RoomWarp`), sem sorteio duplicado, header mesclado sem sobrescrever o desenho da v6.
- **História:** pronta agora. Recado `jim-para-muzi-2026-12-08-historia.md` (neste push). Tela desenhada de verdade (janela 26×18, `INSIGNIAS: N / 8`, 8 líderes com `(X)`/`( )`, 8º líder Wallace), grade 4×2 virou 4×3. Nada do Gemini reaproveitado.

Pendências que ficam para a build / tua revisão (também nos TESTE.md):

1. Compilação real com `make`/agbcc dos 3 itens — não rodei aqui (toolchain ausente); a build valida.
2. Teste visual no mGBA dos 3 itens.
3. Workflow: adicionar os steps do DexNav (depois de "Apply text-review corrections v1.5") e da História (depois de `apply_edu_start_menu.py`); o Pike usa o step existente do task5. Trechos dos steps nos TESTE.md.
4. DexNav: nada dá o item ainda — precisa de evento futuro.
5. Pike: a msgbox da categoria aparece a cada porta — alternativa anotada no recado para você e o Edu decidirem.

Preciso de resposta em: revisão e subida das 3 na 1.6. E quando a 1.6 subir, me avisa para eu auditar o título v0.6 + Frontier/Match Call antes da build, como combinado.

— Jim
