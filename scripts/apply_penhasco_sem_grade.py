#!/usr/bin/env python3
"""A-14: penhasco sem grade (aprovado pelo Eduardo em 2026-12-16,
vendo a folha antes/depois de fix-p2p3/penhasco).
Tiles do sistema de penhasco do primario general (metatiles 104-174,
paleta 3, fora bocas de caverna 176/177/192/193) voltam a forma
vanilla da pedra, remapeados p/ a paleta quente atual (5->4 cinza,
8->5 contorno escuro, 9-14 identidade: marrom quente mantido, sem
voltar ao rosa original). 72 de 74 tiles mudam (165/181 ja iguais).
Nenhuma paleta, metatile, mapa ou comportamento muda; save compativel.
Entra na cadeia DEPOIS de apply_porta_centro_loja_a09.py (ultimo a
escrever o mesmo general/tiles.png, na 2.0; 2.0.1/2.0.2/2.1.0 nao
tocam o arquivo); hash esperado = estado pos-2.1.0.
Gerado por grafica-18/penhasco-aprovado/tools/gerar_script.py.
Padrao da cadeia: dict caminho -> (sha256 esperado, base64 novo).
Idempotente: 2a execucao = SKIPPED; estado desconhecido = ERRO sem escrever.
--check / --dry-run nao escrevem.
"""
import argparse, base64, hashlib, os, sys

ASSETS = {
    'data/tilesets/primary/general/tiles.png': ('776844f7fe30d34a2eee44cfdfde2cca26f40778ae74dc010290728f1ab4e47e',
        'iVBORw0KGgoAAAANSUhEUgAAAIAAAAEACAMAAABMJ46VAAADAFBMVEUQMCi9/4uD1WI5lDE5WhBz'
        'YmJBOTFBOTGL3r3/xXPug2rFMUGk5sVzzaRBtIsYpGoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        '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'),
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    todo, done, unknown = [], [], []
    for path, (old_sha, b64) in sorted(ASSETS.items()):
        full = os.path.join(args.repo, path)
        new = base64.b64decode(b64)
        cur = open(full, 'rb').read() if os.path.exists(full) else None
        if cur == new:
            done.append(path)
        elif cur is not None and hashlib.sha256(cur).hexdigest() == old_sha:
            todo.append((path, new))
        else:
            unknown.append(path)
    for path in unknown:
        print('ERRO estado desconhecido:', path)
    if unknown:
        print(f'{len(unknown)} arquivo(s) em estado desconhecido; nada escrito.')
        return 1
    if args.check:
        print(f'check: {len(done)} ja aplicados, {len(todo)} pendentes')
        return 0 if not todo else 2
    if not todo:
        print(f'SKIPPED: {len(done)} arquivo(s) ja no estado novo')
        return 0
    for path, new in todo:
        print(('dry-run ' if args.dry_run else '') + 'aplicando', path)
        if not args.dry_run:
            full = os.path.join(args.repo, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, 'wb') as fh:
                fh.write(new)
    print(f'OK: {len(todo)} aplicado(s), {len(done)} ja estavam')
    return 0

if __name__ == '__main__':
    sys.exit(main())
