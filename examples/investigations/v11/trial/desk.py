"""One local client for a synthetic exercise. No access to future exhibits."""
import json,sys,socket
from pathlib import Path
lane=Path(__file__).parent
with socket.socket(socket.AF_UNIX) as client:
    client.connect(str(lane/'desk.sock'))
    client.sendall((json.dumps(sys.argv[1:])+'\n').encode())
    with client.makefile() as f:print(json.loads(f.readline()))
