"""Independent offline evidence exercises. No investigator, graph or keys sent to authors."""
from pathlib import Path
import sys,os
HERE=Path(__file__).resolve().parent
W=HERE.parent/'soc'
names={
'A':'Service health observations, recovery, stability, incomplete sampling and degraded availability.',
'B':'File integrity, archive contents, versions, restores and mismatches between catalogs and stored objects.',
'C':'Account or group assignment, shared resource visibility, expiry of a documented permission, and access history. No authentication mechanisms or secrets.',
'D':'Message delivery, revisions of ordinary published notices, thread or copy identity and actual audience. Metadata only.',
'E':'Audit quality, resource usage, device readings, distinct counts, time offsets and component health.'}
instructions="""
Use only inert fictional defensive observations. Make five different causes in your assigned area. Include time-sensitive and time-independent questions. Include negative controls where no connection between two apparent events is warranted. Use at least one case with missing evidence. No instructions for taking any action.

Create one reproducible Python 3 standard-library program make.py. Use five original, separate local experiments. Start from small in-memory events, measurements or state histories. Compute observations (such as aggregates or snapshots) from the underlying inputs. Include at least one genuinely computed observation per case in the exhibits. Embed each computed result directly into the text it supports. Never derive observations from the proposed verdicts. Write cases.txt in the format above. No randomness, clock access, network, shell, system information, real files or services. Use only Python literals, standard library collections, datetime, statistics, math, itertools, json, hashlib or in-memory sqlite3 if useful. The only filesystem access inside make.py should be writing cases.txt in the current folder. Keep inputs and program here for independent replay. Run python3 -B make.py then python3 -B check.py cases.txt. Do not use any other files or directories. Return counts only.
"""
def issue(root):
    brief=(W/'AUTHOR.md').read_text().split('Use letter A.')[0].replace('You may write the text directly in a heredoc or in your own local script, but no generating multiple variants of a scenario.','Do not generate multiple variants of a single scenario.')
    for name,area in names.items():
        folder=root/('Author'+name)
        folder.mkdir(exist_ok=True,parents=True)
        for k,v in [('AUTHOR.md',(brief+instructions+'\nYour letter is '+name+'. Your field is '+area+'\n').encode()),('check.py',(W/'check.py').read_bytes())]:
            p=folder/k
            if not p.exists():p.write_bytes(v)
            if p.read_bytes()!=v:raise ValueError('working copy changed')
if __name__=='__main__':
    os.umask(0o077)
    issue(Path(sys.argv[1]))
