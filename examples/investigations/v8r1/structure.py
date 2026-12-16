"""Compare pinned history and check the 120 compact paths preceding draft.8."""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from v8.structure import replay_prior_maps
from v8r1.author import PIN,VERSION
from v7.structure import main

def replay_history(folder,graph):
    if graph.pin['version']!=VERSION or graph.parent['sha256']!=PIN:
        raise ValueError('Unexpected draft.8 revision or parent')
    return replay_prior_maps(graph)

if __name__=='__main__':
    main(here.parent/'v8/shared/core.definition.json',here/'shared/core.definition.json',
         Path(sys.argv[1]),replay_history)
