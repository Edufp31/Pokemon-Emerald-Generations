#!/usr/bin/env python3
"""A-09: portas do Centro Pokemon, da loja e do ginasio (defeito de
integracao; excecao aprovada pelo Eduardo em 2026-12-13).
Tiles 200/216/232 (Centro meta 97, Loja meta 65, topo metas 89/57) e
218/234 (ginasio meta 461) do primario general voltam a forma vanilla
com indices remapeados p/ as paletas atuais (vidro azul 10->15 na pal1,
MAP5 na pal5); door_anims poke_center/poke_mart/gym casando. Resto do
exterior Centro/loja intacto (336/352/368 nao sao porta, ficam).
Entra na cadeia DEPOIS dos scripts P2/P3 (apply_general_p2p3 escreve o
mesmo general/tiles.png); hash esperado = pos-1.9.2 + P2/P3.
Gerado por porta-centro-loja/tools/gerar_porta.py.
Padrao da cadeia: dict caminho -> (sha256 esperado, base64 novo).
Idempotente: 2a execucao = SKIPPED; estado desconhecido = ERRO sem escrever.
"""
import argparse, base64, hashlib, os, sys

ASSETS = {
    'data/tilesets/primary/general/tiles.png': ('97eaa2052b79b04257d50883b55c816edc0b60297747f14a11a4edf29109341a',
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
    'graphics/door_anims/gym.png': ('79a7d039061063c0c5c9865c13307393b096d14cdac838c0011ed6a142dafa99',
        'iVBORw0KGgoAAAANSUhEUgAAABAAAABgBAMAAADm/++TAAAAMFBMVEUYKVL////e5u69zeactN6D'
        'g4tiYntBSmopMVpzvfZirO7u5qTezYPVtGrNnFJzxaQRJpZwAAAAnUlEQVR42s3QwQ3DMAgFUFbI'
        'IQtU8gRfTGBnANtlp6zQbQsxVRS7adRTy4E8BRthaPWghwfB4w3Eg5LHXhr/fLhewSKaqNyCiKYL'
        'pOSIcOAE2hSwziPGw3maAU37YOPMv9kP26fqzMFQwgW0b0PUhxnu6BEbKhu0c2V0KAGvw448G/L/'
        '7edbWOPFYI9nha3liNhjqxwQe7TKdutsP09BLsjFhn5wxwAAAABJRU5ErkJggg=='),
    'graphics/door_anims/poke_center.png': ('acc7b0a5d42d37597a34e247eba76a4391b772986a1436946faf4c11b64e129d',
        'iVBORw0KGgoAAAANSUhEUgAAABAAAABgBAMAAADm/++TAAAAMFBMVEUYKVL////e5u69zeactN6D'
        'g4tiYntBSmopMVpzvfZirO7/vYPulHPeamLNQVJzxaSeXzlKAAAAuElEQVR42s3QPQ7CMAwFYJ8l'
        'CxMsGdhRBScw3Ss53QE1IzftwNDRK2OpE0OKJVA3eNMnWfnxg8alMCTwrc/o2cEg2DADxxiPTiBp'
        '1oph5zJ4HyBoCioNeA2gBqb74nUc70sRniBFhxZk0SFequowAyGevd8WTBM8ObdKb0kKXl/9WT8x'
        'agkLEEKr/WCttViQhSxfaz8ZJNB+EmSC9d/2M//Pd8h9be5nWijXYkAWafIGssiTdOpTPw+Nbmc4'
        'L2AdngAAAABJRU5ErkJggg=='),
    'graphics/door_anims/poke_mart.png': ('5228893b4dcdc8363e44a3036708e31123021cec76e38ca0e25543bf0031dd88',
        'iVBORw0KGgoAAAANSUhEUgAAABAAAABgCAMAAAAjDwKSAAAAYFBMVEUYKVL////e5u69zeactN6D'
        'g4tiYntBSmopMVpzvfZirO7/vYPulHPeamLNQVJzxaQYKVL////e5u69zeactN6Dg4tiYntBSmq9'
        'vYNzvfZirO5zvfZipN5Si8VKc6xzxaRmsePVAAAAtElEQVR42u2SSw7DIAwFLYrtVdz737bBfGLA'
        'UCnKrn27GYUI4wcUbESADEg4rDiSCSDdJ+cREdYgZQPSQnrKCKEY0j9MIhEBDZlFHAKvIYBDgGve'
        'Gn5QEI0Ce0H4RZy8F4mR87CuUEbO03siM3JelpmlZBbTE/5GP/J6+UGhd+oElvVeddiLurylKKyN'
        'cEVlbYQnGmtF/v3Y9cN/j9ui3avrh64Cel6JixfCsC8su6JjvNOPD3aMKeB8+JiUAAAAAElFTkSu'
        'QmCC'),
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
