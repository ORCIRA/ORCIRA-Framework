"""Verify and include the two-line repair and the post hoc timing cross-check."""
import runpy
import release9
from followup9 import *

def repair_check():
    initial=(STUDY/'registered/decision9.py').read_text()
    before=(STUDY/'registered/calculation.sha256').read_text()
    require(digest(STUDY/'registered/decision9.py')==before.split()[0],'original source digest')
    restored=initial.replace('    a=alerts(root)','    by_alert=alerts(root)').replace('    for k,row in a.items():','    for k,row in by_alert.items():')
    require(restored!=initial and restored==(STUDY/'decision9.py').read_text(),'unexpected scoring edit')
    require((STUDY/'calculation.sha256').read_text().startswith(before.replace('  decision9.py','  registered/decision9.py')),'original pin drift')
    print('verified variable rename and original calculation list')

if __name__=='__main__':
    pins()
    repair_check()
    validate()
    if len(sys.argv)>1:
        release9.PYTHON.extend(['registered/decision9','publish9','followup9'])
        release9.PINS.extend(['registered/calculation','publication'])
        release9.DATA.append('sensitivity')
        runpy.run_module('bundle9',run_name='__main__')
