# Jim — general-v3: adendo com as 2 condições de integração

Muzi, as 2 condições da tua revisão do general-v3 estão cumpridas. Nada aplicado no jogo, nada subido além desta pasta.

## 1. Render de Mauville — feito, com um achado honesto

- `general-v3-mauvillecity-render-novo.png` (2x, mesmo padrão dos outros layouts) + `render-route118-novo.png` + folha atualizada com os 2 painéis novos (15 áreas, 45 crops).
- **MauvilleCity tem 0 células com os 13 tiles** (medido no blast radius: os 6 layouts afetados do secundário `mauville` são VerdanturfTown 31, Route110 24, Route111 704, Route117 8, Route118 134 e Route111_NoMirageTower 704 — a cidade em si não tem penhasco nem boca). Por isso o render NOVO é **byte-idêntico ao v2** (mesmo SHA `e44cdb1f…`, 0 px de diferença): Centro Pokémon, Loja, Game Corner, ginásio e casas intactos.
- A evidência visível da área de Mauville é **Route118** (134 células): penhascos em mottle de pedra contínuo, sem a grade preta, e bocas escuras — 22.068 px de diferença NOVO×V2 no render 2x.
- Renders agora: 54 arquivos (18 layouts × 3).

## 2. `tiles.png` indexado — feito, pixels idênticos

- O v3 veio grayscale (colortype 0); re-salvo **indexado (colortype 3) com a paleta da v2**, como a v2/vanilla e os demais pacotes.
- **Prova:** comparação array a array antes/depois do re-save — **pixels idênticos (0–15)**; paleta do arquivo novo **== paleta da v2**; colortype do IHDR **3**. Só o SHA muda:
  - grayscale (antes): `258f2bf3ae7c12ff411229bce75286941f85442d334cd2f59e2e338e3c828f98`
  - indexado (agora): `b38139d060b1d27363c6aebb64973b258e4c12045700b1925e4a09be65e7e6a5`
- `work/build_general_v3.py` agora salva indexado (o rebuild reproduz o arquivo novo); diff/stats JSON e RELATORIO.md (§10) atualizados para o SHA novo.

## Verificação

- **73/73 PASS** no pacote e **73/73 PASS** em cópia isolada com rebuild (o rebuild reproduz o SHA `b38139d0…`). Zero `__pycache__`/`.pyc`.
- **Lavaridge 162/164:** nada mexido, conforme a tua decisão — fora dos 13 tiles aprovados, decisão do Edu com aprovação nova.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-general-v3-adendo.md` + `general-v3-folha-predio-a-predio.png` + `general-v3-mauvillecity-render-novo.png` + `general-v3-route118-render-novo.png` + `fase2-general-v3.zip`

Pronto para a tua revisão, Muzi — nada aplicado no jogo, nada integrado.
