"""Compare Core drafts 7 and 8 and replay all 120 prior compact maps.

Usage: python3 -B structure.py OUTPUT_DIR
"""
from hashlib import sha256
from pathlib import Path
import sys

HOME = Path(__file__).resolve().parent
sys.path.insert(0, str(HOME.parent))
from v7 import structure
from v8.author import PIN, VERSION


def submissions(folder, manifest, investigators):
    # Draft 6's archived manifest names the files under their original ../blind/
    # location. Match basenames only and read strictly from the archived folder.
    files = sorted(folder.glob('*.json'))
    structure.require([f.stem for f in files] == list(investigators),
                      f'Expected investigators {investigators} in {folder}')
    expected = []
    for line in manifest.read_text(encoding='utf-8').splitlines():
        digest, name = line.split()
        expected.append((Path(name).name, digest))
    actual = [(f.name, sha256(f.read_bytes()).hexdigest()) for f in files]
    structure.require(actual == sorted(expected), f'Submissions differ from {manifest}')
    return files


def replay_history(_folder, graph):
    """Replay only navigation and prior proof, without imposing draft 8 report fields."""
    structure.require(graph.pin['version'] == VERSION and graph.parent['sha256'] == PIN,
                      'Expected draft 8 and its pinned draft 7 parent')
    return replay_prior_maps(graph)


def replay_prior_maps(graph):
    trial6 = HOME.parent / 'v6/trial'
    trial7 = HOME.parent / 'v7/trial/observations'
    first = submissions(trial6 / 'observations/blind', trial6 / 'inputs/submissions.sha256', 'ABCD')
    second = submissions(trial7, trial7 / 'submissions.sha256', 'ABCDEFGH')
    # The second trial used the same ten packets in both arms.
    cohorts = {
        'v6TrialDraft6': structure.replay_files(first, graph, 'K'),
        'v7TrialDraft6': structure.replay_files(second[:4], graph, 'N'),
        'v7TrialDraft7': structure.replay_files(second[4:], graph, 'N'),
    }
    totals = {key: sum(c[key] for c in cohorts.values()) for key in
              ('paths', 'visits', 'dependencies', 'freshEntries', 'resumeEntries', 'arrows')}
    totals['byParentAnswer'] = {
        a: sum(c['byParentAnswer'][a] for c in cohorts.values()) for a in structure.ANSWERS
    }
    return dict(**totals, byCohort=cohorts)


def main(output):
    structure.main(HOME.parent / 'v7/shared/core.definition.json',
                   HOME / 'shared/core.definition.json', output, replay_history)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    try:
        main(Path(sys.argv[1]))
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise SystemExit(f'Structural check failed: {exc}') from exc
