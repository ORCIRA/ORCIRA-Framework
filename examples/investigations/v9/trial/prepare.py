import json,sys,shutil
from pathlib import Path
d=Path(__file__).resolve().parent
out=Path(sys.argv[1])
for i,packet in enumerate(json.loads((d/'packets.json').read_text()),1):
    for slot in [0,1]:
        target=out/('R'+str(i+4*slot))
        target.mkdir(parents=True,exist_ok=True)
        version='v9' if (slot+i)%2 else 'v8r1'
        shutil.copyfile(d.parent.parent/version/'shared/core.definition.json',target/'graph.json')
        shutil.copyfile(d/'task.txt',target/'task.txt')
        (target/'packet.json').write_text(json.dumps(packet,ensure_ascii=False,indent=2))
