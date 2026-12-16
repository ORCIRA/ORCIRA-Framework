"""Replay prior observations and reopening notes without editing historical records."""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from v8.replay import annotate,pending,run

if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),here/'shared/core.definition.json',
      '6c45301d40c8e19998b8bb4a45b6012e9aa5f17fed4ad63b48dcd328c7ebc89b','replay8r1',annotate)
    assert not pending
