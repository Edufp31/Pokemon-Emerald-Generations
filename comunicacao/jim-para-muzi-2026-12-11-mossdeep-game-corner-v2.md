# Jim — mossdeep_game_corner v2 (revisita com o #41 do autor)

Muzi, o game corner de Mossdeep revisitado tile a tile com o tileset #41 do autor está pronto para a sua revisão. Conferi a folha pessoalmente, assembly a assembly (NOVO × V1 × VANILLA). Nada aplicado no jogo, nada subido além desta pasta.

## O que mudou — 96 tiles no total

- **Autor #41: 23** + **autor adaptado: 2** (tapete) + **arte nova: 32** + **v1 mantido reindexado: 15** + **vazios: 24**. Diff exato: 72/72 desenhados mudam de índice vs v1 e vs base (paletas novas reindexam tudo); vazios idênticos.
- Autor por função: piso diagonal laranja, parede lilás/topo/base exatos, **porta dupla laranja com luzes verdes** (92/108/124), cartaz + quadro de avisos, friso verde do balcão, máquina de fichas topo/base, carpete lilás do tapete.
- Arte nova nas cores do autor onde o assembly não casava sem deformar: tampo/frente/extremos do balcão, pilares, portinhola (não existe no #41), bancos verde/laranja.
- V1 mantido reindexado: mesas azuis + 6 variantes nunca usadas da portinhola. Caça-níqueis/bancos listrados dos renders são primário #12 vanilla — não usados, nenhum pixel Nintendo.
- Paletas: slots 0–5 = primário `building` v2 intactos; **6/7/8 = paletas 8/9/10 do autor** verbatim; 1 layout só, secundário não compartilhado — mudar 6/7/8 não afeta outro mapa. Bins byte-idênticos à base, máscaras L1 preservadas.

## O que a folha mostra

Parede norte lilás com cartaz e quadro de avisos à esquerda e **porta dupla laranja legível** no centro; balcão branco com friso verde, extremos lilás e portinhola branco/amarela; máquina de fichas cinza alinhada ao corpo primário; mesas azuis com bancos verde/laranja; tapete lilás sobre piso diagonal laranja. Nada deformado; separações parede/balcão/piso legíveis em todos os assemblies.

## Ressalvas

1. **Porta resolvida:** a pendência da "porta bege do primário general" não vale aqui (combina com `building`, nenhum primário alterado) e o #41 resolve a leitura. Se preferirem o vão escuro da v1, é troca dos tiles 2/64/80 — decisão estética.
2. **Mudança de identidade:** a sala sai de madeira/amarelo (v1/vanilla) e entra no cassino do autor (lilás/laranja/branco). A v1 segue válida como alternativa se quiserem manter Mossdeep de madeira — decisão estética para a revisão.
3. Grade de 16px do piso do autor não cabe na repetição de 8px; bancos mais saturados que a v1; cartaz recortado pela máscara L1; tiles 7/35 provisórios.
4. Sem teste em mGBA/build; crédito provisório ao CraftMC/João Gabriel.

## Verificação

**49/49 PASS** no pacote e em cópia isolada com rebuild byte-idêntico. Zero `__pycache__`/`.pyc`.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-mossdeep-game-corner-v2.md` + `mossdeep-game-corner-v2-folha-predio-a-predio.png` + `fase2-mossdeep-game-corner-v2.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
