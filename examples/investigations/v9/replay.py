"""Rebuild draft.9 histories from the original pinned sources.

Usage: python3 -B replay.py /path/to/reproduce/histories /new/replay
The frozen mapper reconstructs 341 steps, including five terminal proposals.
Project those proposals into the archive before generating claims and pauses.
"""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from v8.replay import annotate, pending, run
from migrate import read, write, table

BASE = HERE.parent / 'v8r1/shared/core.definition.json'
BASE_SHA = '6c45301d40c8e19998b8bb4a45b6012e9aa5f17fed4ad63b48dcd328c7ebc89b'
CANDIDATE = HERE / 'shared/core.definition.json'
PROPOSALS = {'01': 19, '04': 8, '07': 12, '10': 11, '20': 13}
PLAN = 'urn:orcira:core:plan'


def archive_leaf(record, plan, steps, n):
    """Remove only a terminal proposal with no consumers in the retained work."""
    s = steps.pop(n)
    assert s['k'] == 'plan' and not s['children'] and s['answer'] == 'yes'
    assert all(n not in v['deps'] and n != v['parent'] and
               all(n not in f['sources'] for f in v['extra'].values()) for v in steps.values())
    req = plan['visits'].pop(s['v'])
    entries = {e['id']: e for e in record['entries']}
    visit = entries[s['v']]
    assert visit['questionId'] == PLAN and req['questionId'] == PLAN
    parent = entries[visit['origin']['originDecisionId']]
    basis = entries[req['lead']['basis']]
    assert parent['selectedAssessmentId'] == req['lead']['from']
    links = basis['metadata']['links']
    links.remove(dict(target=s['v'], transition=s['edge']['id'], eventId=s['event'],
                      subjects=s['fields'], interval=s['time']))
    if not links:
        parent['selectedInputIds'].remove(basis['id'])
    parent['selections'].remove(dict(transitionId=s['edge']['id'], targetInstanceId=s['v']))
    if not parent['selections']:
        del parent['selections']
        parent.update(disposition='retain', rationale='Keep this finding. Other leads are independent.')

    # Retain the original record hash, observation, identifiers and proposal details.
    # These data are archival only and cannot provide a premise for another answer.
    obs = entries[s['o']]
    removed = {s['v'], s['o'], s['a'], *obs['evidenceRefIds']}
    removed.update(e['id'] for e in entries.values()
                   if e['type'] == 'Decision' and e['targetInstanceId'] == s['v'])
    assert len(removed) == 5
    record['entries'] = [e for e in entries.values() if e['id'] not in removed]
    record['scope']['subjectBoundary'] = sorted({v['fields']['subject'] for v in steps.values()})
    return dict(case=record['metadata']['caseId'], step=n, question=s['k'],
                recordHash=record['metadata']['sourceHash'], answer=s['answer'], text=s['statement'],
                originalVisit=visit['metadata']['originalVisit'], originalObservation=obs['metadata']['priorObservation'],
                parent=s['parent'], route=s['edge']['id'], inputs=s['deps'], scopeSources=s['extra'])


# The old field generator minted a per-visit scope URI even when copying a
# known value. Normalize those local URIs only in a new replay, never at intake.
# Three nonliteral identifiers were checked against the pinned simulation texts.
EQUIVALENTS={
 ('09','sourceId'):('Alder control log','L9 control log','L9 names the Alder control log'),
 ('level-028','fileVersion'):('retained copy on Desk8 in the A28 revision 3 acquisition receipts','A28 revision 3','matching SHA-256 digests for A28 revision 3'),
 ('level-100','resourceId'):('TB4','timetable board TB4','timetable board TB4'),
}
CHILDREN={
 ('09','Q364'):('governs','applies Alder/A9 revision R9 to O9 v2'),
 ('level-038','Q223'):('contains','P38 record contains that item')
}

def resolve(record,plan,steps,routes,resolutions):
    from urllib.parse import unquote
    cid=record['metadata']['caseId']
    entries={x['id']:x for x in record['entries']}
    for n,step in steps.items():
        if not step['parent']:continue
        src=steps[step['parent']]
        edge=routes[step['edge']['id']]
        m=edge['metadata']
        for field in m.get('retainBindings',[]):
            left,right=src['fields'][field],step['fields'][field]
            if left==right:continue
            for source,dest in [(src,step),(step,src)]:
                value=source['fields'][field]
                local='urn:orcira:replay9:'+cid+':scope-'
                if not value.startswith(local) or field not in source['extra']:continue
                target=dest['fields'][field]
                prefix='urn:orcira:synthetic:'+cid+':'
                if not target.startswith(prefix):continue
                before,after=unquote(value[len(local):]),unquote(target[len(prefix):])
                proof='Exact historical field value under two URI namespaces'
                if before!=after:
                    a,b,proof=EQUIVALENTS[cid,field]
                    assert (before,after)==(a,b) and proof in (src['statement']+' '+step['statement']+' '+str(source['extra']))
                source['fields'][field]=target
                entries[source['v']]['parameterBindings'][field]=target
                resolutions.append(dict(case=cid,edge=edge['id'],field=field,old=value,new=target,
                                        proof=proof,sources=source['extra'][field]['sources']))
                break
        if m.get('resourcePath') and src['fields']['resourceId']!=step['fields']['resourceId']:
            relation,proof=CHILDREN[cid,src['k']]
            ob=entries[src['o']]
            assert proof in ob['statement']
            path=dict(relation=relation,parentId=src['fields']['resourceId'],childId=step['fields']['resourceId'],
                      exhibitId=entries[ob['evidenceRefIds'][0]]['metadata']['materialId'])
            link=next(x for x in ob['metadata']['links'] if x['target']==step['v'])
            link['resourcePath']=plan['visits'][step['v']]['lead']['resourcePath']=path
            resolutions.append(dict(case=cid,edge=edge['id'],proof=proof,resourcePath=path))

def main(history, out):
    raw = CANDIDATE.read_bytes()
    graph = json.loads(raw)
    pin = dict(id=graph['id'], version=graph['version'], sha256=sha256(raw).hexdigest(),
               artifact=CANDIDATE.name)
    assert pin['version'] == '4.0.0-draft.9'
    assert graph['metadata']['derivedFrom'] == dict(version='4.0.0-draft.8.1', sha256=BASE_SHA)
    assert not any(q['id'] == PLAN for q in graph['questions'])
    assert all(PLAN not in (e['sourceQuestionId'], e['targetQuestionId']) for e in graph['transitions'])
    if out.exists() and any(out.iterdir()):
        raise ValueError('Use a new or empty replay directory')
    proposals = []
    resolutions = []
    routes = {e['id']:e for e in graph['transitions']}

    def author(record, plan, steps, questions):
        # This callback receives newly authored in-memory data from draft.5 sources.
        # No saved record is loaded as a template. Preserve source wording even if
        # a new prompt differs. Leave missing route support for the strict receiver.
        cid = record['metadata']['caseId']
        if cid in PROPOSALS:
            proposals.append(archive_leaf(record, plan, steps, PROPOSALS[cid]))
        assert all(s['k'] != 'plan' for s in steps.values())
        record['definitionReferences'] = [pin]
        record['producer']['version'] = plan['version'] = pin['version']
        for entry in record['entries']:
            if entry['type'] == 'QuestionInstance':
                entry['definitionRef'] = pin
        resolve(record,plan,steps,routes,resolutions)
        annotate(record, plan, steps, questions)

    # v6.run verifies 47 source hashes, all original answers and evidence mappings.
    # Its frozen CSV audit counts the proposals too, so split those rows explicitly.
    with TemporaryDirectory() as temp:
        stage = Path(temp)
        run(history, stage, BASE, BASE_SHA, 'replay9', author)
        assert not pending and {p['case']: p['step'] for p in proposals} == PROPOSALS
        def rows(name):
            with (stage / name).open(newline='') as stream:
                return list(csv.DictReader(stream))

        visits = [r for r in rows('visits.csv') if r['question'] != 'plan']
        fields = [r for r in rows('fields.csv') if int(r['step']) != PROPOSALS.get(r['case'])]
        archive = rows('archived.csv')
        archive.extend({key: p[key] for key in archive[0]} for p in proposals)
        simulations = rows('simulations.csv')
        assert (len(visits), len(fields), len(archive)) == (336, 64, 61)
        assert sum(int(s['visits']) for s in simulations) == len(visits)
        assert sum(int(s['archived']) for s in simulations) == len(archive)
        assert sum(int(s['addedFields']) for s in simulations) == len(fields)
        out.mkdir(parents=True, exist_ok=True)
        for folder in ('records', 'plans'):
            (out / folder).mkdir()
            for path in (stage / folder).glob('*.json'):
                (out / folder / path.name).write_bytes(path.read_bytes())
        table(out / 'visits.csv', visits)
        table(out / 'fields.csv', fields)
        table(out / 'simulations.csv', simulations)
        table(out / 'archived.csv', archive)
        write(out / 'proposals.json', proposals)
        write(out / 'resolutions.json', resolutions)
        print('Draft.9:', len(simulations), 'records,', len(visits), 'visits,',
              len(archive), 'archived steps including', len(proposals), 'proposals.')


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit(__doc__ + 'Python assertions must be enabled.')
    main(Path(sys.argv[1]), Path(sys.argv[2]))
