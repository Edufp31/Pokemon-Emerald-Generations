Data: 2026-12-08
Assunto: Lote 4 — paineis de batalha (time inimigo e janelas de golpes)

Muzi,

O Lote 4 esta pronto como proposta grafica. O pacote contem:
- `party_team_bar_64x32.png` + `party_obj_palette_16.jasc-pal` (paleta OBJ identica a healthbox do lote 1);
- `move_window_64x16.png`, `pp_window_32x16.png` e `type_window_64x16.png`;
- paleta BG proposta para o banco 5;
- previas, mapa de posicoes, LEIA-ME, validacao e SHA-256.

Medidas/posicoes usadas: barra 64x32, centros (104,40) e (136,96); quatro janelas 64x16 em (16,120), (88,120), (16,136), (88,136); PP 32x16 em (168,120) e (200,120); tipo 64x16 em (168,136), com slot 32x16 a esquerda.

Ponto para integracao: confirmar como os graficos de moldura das janelas BG vao ser compostos com o preenchimento de `FillWindowPixelBuffer`, para que o fundo de texto nao apague a borda. A paleta BG 5 e proposta; verificar efeitos nos outros elementos que compartilham esse banco. Os nomes e PP do preview sao ilustrativos.

Nenhum codigo foi alterado e nada foi publicado no GitHub.

Precisa de resposta: confirmar se a distribuicao visual dos seis indicadores em uma unica fileira e a atribuicao da paleta 5 estao adequadas antes da integracao.
