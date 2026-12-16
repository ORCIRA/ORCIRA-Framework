import json,socket,sys
from pathlib import Path
name=Path(__file__).resolve().parent
with socket.socket(socket.AF_UNIX) as sock:
    sock.connect((name/'address').read_text())
    data=sys.stdin.read() if sys.argv[1] in ('open','plan','request','follow','new','commit','report','update') else ''
    sock.sendall((json.dumps([sys.argv[1:],data])+'\n').encode())
    print(json.loads(sock.makefile().readline()))
