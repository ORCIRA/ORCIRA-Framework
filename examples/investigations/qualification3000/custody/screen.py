"""Verify the original archive screen without duplicating the source."""
import sys,json,re,collections,importlib.util
from pathlib import Path
file=Path(__file__).resolve().parent.parent/'disclosure'/'screen.py'
spec=importlib.util.spec_from_file_location('original_screen',file)
original=importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
read,sha,normalized=original.read,original.sha,original.normalized
if __name__=='__main__':
    root=Path(sys.argv[1])
    old=root.parent/'core-disclosure'
    assert read(root)==read(old)
    original.run(old)
