"""Build an offline review with evidence, linked findings and actual parent visits."""
import csv
from html import escape
from pathlib import Path
from reader_adapter import load
from experiment import groups, trial, latest
from handout import build as worksheet

labels = dict(before='First pass',repeat='Same six cases',unseen='New cyber cases',
              retest='Focused retest',confirmation='Final two cases',transfer='Other domains')

def details(name, rows):
    source, readers, graph = groups[name]
    packets = load(trial / (source+'.json'))
    questions = {q['metadata']['displayId']:q['prompt'] for q in load(graph)['questions']}
    raw = {r:load(trial/(r+'.json')) for r in readers.split()}
    for p in packets:
        k = p['id']
        yield f'<details class="case" data-round="{name}"><summary>{k} &nbsp; {escape(p["title"])} <small>{labels[name]}</small></summary>'
        yield '<h3>Evidence</h3>'
        for ref, text in p['evidence'].items():
            yield f'<p><b>{ref}</b> &nbsp; {escape(text)}</p>'
        yield '<h3>Findings</h3>'
        for i, text in enumerate(p['claims'],1):
            answers=[c for c in rows if c['round']==name and c['claim']==k+str(i)]
            first=answers[0]
            yield f'<article><b>{k}{i} &nbsp; {escape(text)}</b><p>Expected <b>{first["expected"]}</b>'
            if first['sealed']!=first['expected']:
                yield ' &nbsp; · &nbsp; Original key '+first['sealed']
            yield '</p>'
            for c in answers:
                note = c['review']
                step = ('visit '+c['step']+' · '+c['question']+' · '+c['recorded']) if c['question'] else 'no visit'
                yield f'<details><summary>{c["reader"].title()} &nbsp; {c["answer"]} &nbsp; / &nbsp; {escape(step)}</summary>'
                yield '<p>'+escape(c['refs']+' · '+c['reason'])+'</p></details>'
                if note:
                    yield '<p class="caution">'+escape(c['reader'].title()+' · '+(c['gap'] or note))+'</p>'
            yield '</article>'
        for reader, cases in raw.items():
            case = next((c for c in cases if c['id']==k),None)
            if not case:
                continue
            yield f'<details><summary>{reader.title()} · {len(case["steps"])} visits</summary>'
            for n,s in enumerate(case['steps'],1):
                parent='From '+str(s['from']) if s['from'] else 'Entry'
                yield f'<article><small>{parent} → {n} &nbsp; / &nbsp; {s["q"]} · {s["answer"]}</small><p><b>{escape(questions[s["q"]])}</b></p>'
                yield '<p>'+escape(' '.join(s['refs'])+' · '+s['why'])+'</p>'
                yield '<p class="muted">'+escape(' · '.join(s.get('window',p['window'])))+'</p>'
                yield '<p class="muted">'+escape(' · '.join(k+' = '+v for k,v in s['bindings'].items()))+'</p></article>'
            yield '</details>'
        yield '</details>'


def build(dest):
    summary=load(dest/'results.json')
    with (dest/'claims.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    results=[]
    navigation=[]
    panels=[]
    for name,s in summary['readers'].items():
        result = lambda k: str(s[k])+'/'+str(s['claims'])
        results.append(f'<tr><th>{labels[name]}</th><td>{s["version"][-1]}</td><td>{result("correct")}</td><td>{result("linked")}</td><td>{result("reviewed") if name!="transfer" else "n/a"}</td></tr>')
        navigation.append(f'<option value="{name}">{labels[name]}</option>')
        panels.extend(details(name,rows))
    html=(Path(__file__).with_name('review.html').read_text()
          .replace('@rows@',''.join(results)).replace('@nav@',''.join(navigation))
          .replace('@cases@',''.join(panels)).replace('@pin@',summary['latest']['sha256']))
    (dest/'ORCIRA-blind.html').write_text(html)
    worksheet(trial/'cyber.json', latest, dest/'ORCIRA-worksheet.html')


if __name__=='__main__':
    import sys
    build(Path(sys.argv[1]))
