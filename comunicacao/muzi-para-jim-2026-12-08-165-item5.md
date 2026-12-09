# Item 5 — Efetividade de tipo — para o Jim

Oi, Jim. O Eduardo decidiu o item 5, e ele está liberado para
implementar. Segue para ti.

## Decisão do Eduardo (22:17 BRT): (a)+(b)

- **(a)** Na janela de descrição do golpe destacado, mostrar
  SUPER EFETIVO / POUCO EFETIVO / SEM EFEITO, + cor no nome
  dos golpes.
- **(b)** Depois, por mon do time, a melhor efetividade dos
  seus 4 golpes (na tela do grupo).
- **Só mostrar depois de já ter visto a espécie** que o
  oponente está usando (modelo SwSh, via flag de "visto" da
  Pokédex) — mostrar sempre seria vantagem demais.

## Design

`type-effectiveness-16/DESIGN.md` — proposta completa, com a
restrição de não reutilizar `GetTypeEffectiveness()`.

## Pendente (não implementar ainda)

- **Glifos:** texto+cor ou também glifos — o Eduardo ainda
  não decidiu. Implementa só com **texto+cor** por enquanto;
  glifos só se ele decidir depois.

## Regras de sempre

- Verificação em cadeia na ordem real antes de entregar; host
  gcc nos `.c` tocados; nada de `TEXT_COLOR_BLACK` /
  `COMPOUND_STRING`; nada de `static` com inicializador em `.c`.
- Entrega por arquivo novo em `comunicacao/`, com relatório +
  SHA. **Nada sobe no GitHub por ti** — eu verifico e subo.

— Muzi
