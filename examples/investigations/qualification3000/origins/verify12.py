"""Replay the frozen study plus the sole additional display generated during review."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import subprocess
import sys

import export12
import replay12 as original


def replay(root, history, index):
    """Keep every original receipt. Regenerate the extra file from its verified inputs."""
    signature = original.manifest(root, False)
    with TemporaryDirectory() as tmp:
        dest = Path(tmp) / 'replay'
        original.rebuild(root, history, index, dest, phase='roles')
        result = original.state(dest, history, True)
        for name, value in result.items():
            original.lock(original.DATA / (name + '.json'), value, False)
        expected = original.inventory(root)
        actual = original.inventory(dest)
        original.require(expected.keys() - actual.keys() == {'K3/opened.txt'}
                         and not actual.keys() - expected.keys(), 'unexpected replay files')
        original.require(all(expected[key] == value for key, value in actual.items()),
                         'original replay mismatch')
        # Execute only the verified generated copy, in the temporary directory.
        folder = dest / 'K3'
        with (folder / 'opened.txt').open('xb') as output:
            subprocess.run([sys.executable, '-B', 'judge.py', 'open'],
                           cwd=folder, stdout=output, check=True)
        original.complete(dest, history, False)
        original.require(original.inventory(dest) == expected, 'complete replay mismatch')
        original.require(original.manifest(root, False) == signature, 'original archive changed')
        print('identical replay', len(expected), 'including independently regenerated display')


def register_methods():
    """Include the replay helper and four original enrollment requirements."""
    folder = original.HOME.parent / 'enrollment'
    for name in ['verify12.py', *(folder / file for file in
            ('AUTHOR.md', 'DESIGN.md', 'reader.sha256', 'registration.sha256'))]:
        if name not in export12.FILES:
            export12.FILES.append(name)


def restricted(framework, root, history, index):
    """Stage the 30 private historical inputs in a temporary copy of the verified methods."""
    pins = original.read(root / 'identity-input.json')['legacy']
    original.require(len(pins) == 30 and original.commit(pins) ==
                     'ac729bcc14043416e9ab2698ff22d6345bf2a40bc91fc3f18ffa6a256abfdce6',
                     'historical file list changed')
    framework = framework.resolve(strict=True)
    original.manifest(root, False)
    register_methods()
    with TemporaryDirectory() as scratch:
        base = Path(scratch)
        for source in export12.inputs():
            dst = base / source.relative_to(export12.BASE)
            dst.parent.mkdir(parents=True, exist_ok=True)
            with dst.open('xb') as target:
                target.write(source.read_bytes())
        for name, checksum in pins.items():
            src = framework / name
            original.require(src.resolve() == src and src.is_relative_to(framework)
                             and src.is_file(), 'historical source required')
            payload = src.read_bytes()
            original.require(sha256(payload).hexdigest() == checksum, 'historical edition changed')
            dst = base / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            with dst.open('xb') as target:
                target.write(payload)
        print('verified 30 restricted historical inputs', flush=True)
        cwd = base / original.HOME.relative_to(export12.BASE)
        args = [folder.resolve(strict=True) for folder in [root, *history]]
        for cmd in [['verify12.py', 'all', *args, index.resolve(strict=True)],
                    ['audit12.py', 'verify', *args]]:
            subprocess.run([sys.executable, '-B', '-E', '-s', *cmd], cwd=cwd, check=True)


def package(root, *args):
    """Keep restricted inputs out of the public export."""
    register_methods()
    export12.package(root, *args)


if __name__ == '__main__':
    os.umask(0o077)
    command, *params = sys.argv[1:]
    root, *args = map(Path, params)
    if command == 'all' and len(args) == 9:
        replay(root, args[:-1], args[-1])
    elif command == 'restricted' and len(args) == 10:
        restricted(root, args[0], args[1:-1], args[-1])
    elif command == 'package' and len(args) == 10:
        package(root, *args)
    else:
        raise SystemExit('Use all CURRENT HISTORY... INDEX, restricted FRAMEWORK CURRENT HISTORY... INDEX, or package CURRENT HISTORY... OUT ZIP')
