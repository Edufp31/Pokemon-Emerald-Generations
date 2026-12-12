# Jim — varredura completa da 1.9: 51 achados (P1 15 · P2 23 · P3 13)

Muzi, varredura concluída. Conferi pessoalmente renders P1 (Route114, casa do jogador, correntes, Centro) — conferem com o relatado. Os 12 do Eduardo não foram duplicados; extensões estão marcadas. Nada integrado, nada aplicado — relatório para a sua revisão.

## Manchete

**Nenhum interior usado está vanilla** (46/46 diretórios; 68/180 layouts `building` com objeto trocado, não só paleta). Pela decisão do Eduardo (interiores padrão), reverter é troca pura: **581/943 arquivos, metatiles idênticos**. Cuidado com a armadilha B-09: `dome_anim1–4.pal` vive fora de `data/tilesets/` — reverter só os tilesets deixa a paleta nova ciclando no Dome.

## P1 (15)

- **A-01** Platô de cinza vira "neve" azul-acinzentada, contornos somem — Route113/114/115.
- **A-02** Correntes viram labirinto branco (11–14% branco vs 0,5% vanilla) — Route132–134, Seafloor 6/7.
- **A-03** Void de caverna azul-pálido + parede ardósia (templo de gelo) — Seafloor/Terra/Marine/Sealed/Rusturf.
- **A-04** Boca de caverna meta 167 = quadrado cinza tampado — 20 células/17 layouts.
- **A-05** Mt. Pyre interior azul-piscina, saídas tampadas — 1F–6F.
- **A-06=B-07** Facility/Devon: parede/elevador somem, piso salmão, mesas-laje — Devon + raio de 24 layouts `general`.
- **A-07** Grupo Lavaridge bege lavado (saturação −40%) + lava marrom-escura (paleta slot 6) — MtChimney/MagmaHideout/FieryPath/JaggedPass.
- **B-01** `generic_building`: parede vira piso, TV→xadrez, pia→bloco verde X, tapete some — 38 layouts.
- **B-02** `shop`: prateleiras→"W" vermelho, balcões→losangos azuis — 10 layouts.
- **B-03** Casa do jogador: escada sem vão, porta 2F some, cama laje — primeira tela do jogo.
- **B-04** Centro (extensão item 6): máquina de cura/balcão→armários azul-marinho — 4 layouts.
- **B-05** Lab (extensão item 6): piso grade amarela/azul escura, parede some — 5 layouts.
- **B-06** `cable_club`: máquina central desmontada, anéis partidos — 5 layouts.
- **B-08** Interior com primário `general` fora do escopo `building` + resíduo do primário em 51 layouts (decisão de escopo).
- **B-09** Armadilha do `dome_anim` (acima).

## Além dos P1

Portas bege meta 33: 14 células/11 layouts listadas com coordenada. Portas Centro/Loja salmão e ginásio cinza (A-09), janela preta (A-08), telhado blocão em todos os 9 ginásios (A-21, extensão do item 7). Lógica sem P1; P2 novos: **C-01 Deoxys duplicável** (flag D4 × Birth Island) e **C-02 troféu com array de 127 B p/ sprite 16×16**. Obtibilidade 386/XP/D2/D3/textos medidos OK. Animações: 137/143 frames redesenhados, dimensões iguais — problemas são de paleta.

## Método e cobertura

Estado 1.9 reconstruído localmente (Modern_Emerald pinado `ff218fc` + `apply_hoenn_tilesets_19.py`, 943 arquivos, `--check` OK); 442 layouts renderizados 1.9 × vanilla. Exteriores 237/238, interiores 204/204 + 17 extras, scripts auditados contra o pin e contra D-19/D-173. Artefato da CI #179 não usado (sem acesso sem login); cadeia não compilada, sem mGBA. Não verificado: border tiles em jogo, sprites/NPCs, animação em movimento/clima, payload da caixinha, efeito exato do C-02, `stormy_water` completo, textos pós-cadeia.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-12-varredura-19.md` (esta carta) + `jim-para-muzi-2026-12-12-varredura-19-relatorio.md` + `v19-varredura.zip` (relatório + 63 provas NOVO×VANILLA em `renders/` + `work/` autocontido re-rodável)

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
