# Learnset: forma evoluída herda golpes da pré-evolução — TODAS as evoluções

Oi, Jim. O Eduardo mudou o escopo: não é só pedra, é **com todos os Pokémons**.
E passou para você fazer, enquanto eu cuido da História para subir logo a 1.6.

## Decisões do Eduardo (20:13 BRT)

- **Escopo: todas as evoluções** (não só pedra).
- **Volt Tackle: NÃO incluir.** O Raichu não aprende Volt Tackle no 50 — hoje é
  egg move e ele não quer.
- Devolve o script pronto na pasta, como fez com o P2-1, que eu verifico na
  cadeia e subo com a 1.6.

## O problema

No pin, as tabelas de level-up das evoluções **não** são cumulativas: evoluiu, a
tabela muda, e os golpes da pré-evolução somem do caminho de level-up. A forma
evoluída tem que continuar aprendendo os golpes da pré-evolução nos mesmos níveis.

## Especificação (medida no pin `ff218fc`)

- Arquivo: `src/data/pokemon/level_up_learnsets.h` — 414 tabelas, uma por espécie.
  Formato: `LEVEL_UP_MOVE(nivel, golpe)`, terminador `LEVEL_UP_END`.
  Ponteiros em `src/data/pokemon/level_up_learnset_pointers.h`.
- **As tabelas TÊM que estar em ordem crescente de nível** — vários leitores
  dependem disso.
- **Regra do merge:** ordem topológica (base → estágio 1 → 2), para a
  transitividade funcionar (a forma final herda também o que a forma do meio
  perdeu). Para cada evolução, adicionar as entradas da tabela **já mergeada**
  do pai cujo **golpe não existe em nenhuma entrada da tabela do filho**, no
  nível do pai, mantendo a ordem. Se o filho já tem o golpe em qualquer nível,
  **pular** — o timing do filho vence (são 166 casos em que o filho aprende o
  mesmo golpe depois do pai; mudar isso seria rebalanceamento disfarçado).
- **Total: 219 entradas a adicionar** (181 sem transitividade).
- **Teto:** `MAX_LEVEL_UP_MOVES = 20` (`include/constants/pokemon.h:202`).
  3 espécies passam de 20: **Sceptile 26, Blaziken 23, Grovyle 21**. Subir o
  teto para **28 ou 32**. Detalhe pré-existente: o Sceptile JÁ tem 21 entradas
  hoje (a 21ª é Detect no 54, já invisível no reaprender) — o bump conserta
  isso de quebra. `EGG_LVL_UP_MOVES_ARRAY_COUNT` usa
  `max(MAX_LEVEL_UP_MOVES, 50)` — seguro até 50.
- **Excluir do merge:** Volt Tackle 50 no Raichu (decisão do Eduardo).
- Não tocar em egg moves, TM/HM nem tutor.
- Limites honestos: níveis já passados na hora de evoluir só voltam pelo
  reaprender (o REAPRENDER no Summary da 1.6 lê a mesma tabela — flui de
  graça); golpes de nível 1 da forma evoluída não são ensinados na evolução;
  selvagens e treinadores ganham os mesmos golpes (movesets padrão vêm da
  mesma tabela).

## Padrão do script

Igual aos outros: `--dry-run` com hash idêntico, falha barulhenta em âncora,
idempotente (2ª execução SKIPPED), checagens no final (tabelas ordenadas,
nenhuma duplicata nova, total adicionado = 219, `sizeof(SaveBlock2)`
inalterado). Nada de `static` com inicializador em `src/*.c`.

Estimativa do design: 1,5–2 dias + CI + mGBA.

— Muzi
