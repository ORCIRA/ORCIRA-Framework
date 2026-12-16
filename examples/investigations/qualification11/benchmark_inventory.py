"""Optional online audit of pinned public benchmark counts. Emits file aggregates only."""
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

REVISION='8bc9ce1f97f8a6880c815dfba76d88651ddb761a'
BASE='https://huggingface.co/datasets/anandmudgerikar/excytin-bench/resolve/'+REVISION+'/questions/'


def collect():
    for incident in (5,34,38,39,55,134,166,322):
        train=set()
        for split in ('train','test'):
            path=f'{split}/incident_{incident}_qa_incident_o1-ga_c42.json'
            raw=subprocess.check_output(['curl','--proto','=https','--proto-redir','=https','--max-time','45',
                                         '--retry','2','-fsSL', BASE+path])
            records=json.loads(raw)
            questions=[' '.join(r['question'].casefold().split()) for r in records]
            questions=[q for q in questions if q]
            yield dict(incident=incident,split=split,items=len(records),nonblank=len(questions),unique_text=len(set(questions)),
                       test_items_also_in_train=sum(q in train for q in questions),
                       file=path,sha256=hashlib.sha256(raw).hexdigest())
            if split=='train':
                train=set(questions)


if __name__=='__main__':
    inventory=list(collect())
    with Path(sys.argv[1]).open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(inventory[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(inventory)
