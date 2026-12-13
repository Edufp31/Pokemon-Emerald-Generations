#!/usr/bin/env python3
"""Tiles do primario general, forma vanilla remapeada p/ paletas atuais:
A-08 porta/janela/parede de casa, A-18 porta Dept. Store (emblema),
A-19 flor (tiles 508-511 + frames), A-21 telhado/fachada dos ginasios,
A-24 arvore avulsa. Fora: A-09 Centro/Loja e porta do ginasio
(tiles 216/232/218/234/336/352/368 intactos), A-14 penhasco.

Gerado por tools/gerar_p2p3.py + tools/emitir_scripts.py (fix-p2p3).
Padrao da cadeia: dict caminho -> (sha256 esperado pos-1.9.2, base64 novo).
Idempotente: 2a execucao = SKIPPED; estado desconhecido = ERRO sem escrever.
"""
import argparse, base64, hashlib, os, sys

ASSETS = {
    'data/tilesets/primary/general/anim/flower/0.png': ('4c1a7900f70c13dfdfc6a117300bb04b7fca4218fad560d919c37be3935be44f',
        'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQBAMAAADt3eJSAAAAMFBMVEUYKVK0/4ODxWI5izE5UgDe'
        'lHNqWlqkYlpBOTH/xZTeamLNQVKk1cVzxaRBtIMYpGrAHIEZAAAAeklEQVQImT3NsQ2GIBCG4W8W'
        'YAKhobCCxsIwnDTESYwzWGEpYYK/o/kLc57ReM09ubzJobyDZx03sp2ei50XFjYzzEvUPbJQQ3RC'
        'MrRxqVMoNuq0poA/Fx988icqp80zsnFB6a7HLkwLToxoMhA1OaJ6KpW4KXR/p98FDzpMT6LDzQsA'
        'AAAASUVORK5CYII='),
    'data/tilesets/primary/general/anim/flower/1.png': ('2945ddd21786a483776968ddd0325bbd81eb41d50367427e3f5197a9755f8a2f',
        'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQBAMAAADt3eJSAAAAMFBMVEUYKVK0/4ODxWI5izE5UgDe'
        'lHNqWlqkYlpBOTH/xZTeamLNQVKk1cVzxaRBtIMYpGrAHIEZAAAAeUlEQVQImS3NMQ7CMAwF0H+W'
        'pCfAWRi6EC8dqtwNdbE4CeIMTF0JOQGbV+Q6AS9++vqWUf+D33oNkMwj2eXhwjOxI8/Yw8TCITqI'
        '+HyNaCR5ud03NG8MvB28bAVVhTXxF/XCZaJTP09aclihsZhpXNHYarPesf7dPgfB/Uuiwq5N7AAA'
        'AABJRU5ErkJggg=='),
    'data/tilesets/primary/general/anim/flower/2.png': ('cf2904ac4bdc30aa0f34ca1077dc3830ff174ca5a234b6e7bdf6f99b632c480f',
        'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQBAMAAADt3eJSAAAAMFBMVEUYKVK0/4ODxWI5izE5UgDe'
        'lHNqWlqkYlpBOTH/xZTeamLNQVKk1cVzxaRBtIMYpGrAHIEZAAAAfElEQVQImS3NsQ2EMAwF0D9L'
        'wgRnNxSp4oYiynDQREyCmIEKyouY4Lq0kS/hzs1/+vqSkf+HX7w7KLmnOdPehYMbAjmcRpKwsQ3E'
        '40wDKPlx3eaItpjWbXkg0xIrShIpwhUX+zjQy+EyXKI3AcVG1WIDbtF8q1Rk7d/18wVKNEnbHKOW'
        'qwAAAABJRU5ErkJggg=='),
    'data/tilesets/primary/general/tiles.png': ('c79b54e362315d2e0ddf2fd9537732c970ec3f6146931ff16ca66d9a28e03472',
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
