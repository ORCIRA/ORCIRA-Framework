"""Build an offline ORCIRA reader worksheet with the Python standard library."""
import argparse
import hashlib
import json
from pathlib import Path


def build(packets_path, graph_path, output):
    raw_packets, raw_graph = packets_path.read_bytes(), graph_path.read_bytes()
    packets, graph = json.loads(raw_packets), json.loads(raw_graph)
    # Include only material intended for the reader.
    cases = [{k: p[k] for k in ('id', 'title', 'window', 'evidence', 'claims')}
             for p in packets]
    if not cases or len({p['id'] for p in cases}) != len(cases):
        raise ValueError('Provide at least one case and unique case IDs.')
    declared = set(graph['entryQuestionIds'])
    questions = {}
    for q in graph['questions']:
        meta = q.get('metadata', {})
        questions[q['id']] = {
            'id': q['id'], 'label': meta.get('displayId', q['id']),
            'title': meta.get('title', q['prompt']), 'prompt': q['prompt'],
            'text': q.get('proposition', q['prompt']),
            'scope': q['applicabilityCriteria'], 'criteria': q['assessmentCriteria'],
            'evidence': q['evidenceRequirements'],
            'bindings': [k for k, p in q['parameters'].items() if p.get('required')],
            'fresh': q['id'] in declared and not meta.get('resumePrerequisites')
        }
    transitions = [{'id': t['id'], 'source': t['sourceQuestionId'],
                    'outcome': t['guardOutcome'], 'target': t['targetQuestionId']}
                   for t in graph['transitions']]
    if not any(q['fresh'] for q in questions.values()):
        raise ValueError('No fresh entries in the definition.')
    data = dict(cases=cases, questions=questions, transitions=transitions,
                definition=dict(id=graph['id'], version=graph['version'],
                                status=graph['publicationStatus'],
                                graphSha256=hashlib.sha256(raw_graph).hexdigest(),
                                packetsSha256=hashlib.sha256(raw_packets).hexdigest()))
    payload = json.dumps(data, separators=(',', ':')).replace('<', r'\u003c')
    output.write_text(PAGE.replace('@@DATA@@', payload), encoding='utf-8')


PAGE = r"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">
<title>ORCIRA | Reader worksheet</title>
<style>
*{box-sizing:border-box}
body{margin:0;font:1rem/1.5 system-ui,sans-serif;background:#f0f4f6;color:#192f40}
header{background:#123047;color:white}
header div,main{max-width:91rem;margin:auto;padding:1rem clamp(1rem,3vw,3rem)}
header div,.row{display:flex;align-items:center;flex-wrap:wrap;gap:.75rem;justify-content:space-between}
strong{letter-spacing:.15em;color:#81e8d4}
h1,h2,h3,p{margin:0 0 .7rem}
h1{font-size:1.65rem}h2{font-size:1.25rem}h3{font-size:1.05rem}
.grid,.bindings{display:grid;gap:1rem;grid-template-columns:minmax(0,4fr) minmax(0,5fr)}
.bindings{grid-template-columns:repeat(auto-fit,minmax(min(100%,14rem),1fr))}
section,details{padding:1.2rem;background:white;border:1px solid #cad6df;border-radius:.6rem;margin-bottom:1rem;overflow-wrap:anywhere}
section{border-top:4px solid #087367}
summary{font-weight:650;cursor:pointer;color:#095c56}
details[open] summary{margin-bottom:.85rem}
label,legend,dt{display:block;font-weight:600;font-size:.93rem}
input,select,textarea,button{font:inherit;padding:.55rem .65rem;border:1px solid #728998;border-radius:.35rem;background:white;color:inherit}
input,select,textarea{width:100%;min-width:0;margin:.25rem 0 .7rem;font-weight:400}
textarea{resize:vertical;display:block}
button{background:#07665c;color:white;font-weight:600;cursor:pointer;border-color:transparent}
button:hover{background:#084a44}
button.secondary{background:white;color:#17545b;border-color:#738f9b}
button:disabled{cursor:default;background:#dee5e8;color:#435865}
:focus-visible{outline:3px solid #b55707;outline-offset:3px}
fieldset{margin:.25rem 0 .7rem;border:1px solid #cad6df;border-radius:.35rem;display:flex;gap:.5rem;flex-wrap:wrap;min-width:0}
fieldset label{display:flex;gap:.35rem;align-items:center;padding:.25rem}
input[type=checkbox]{width:1.2rem;height:1.2rem;margin:0;accent-color:#07665c}
dl{margin:0}dt{color:#095c56}dd{margin:0 0 .7rem}
small,.hint{font-size:.91rem;color:#425869}
.warning{color:#8b3e08;font-weight:600}
.row label{flex:1;min-width:min(100%,18rem)}
#visits:empty:before{content:"No questions recorded for this case.";display:block;margin-bottom:1rem}
@media(min-width:61rem){aside{position:sticky;top:.75rem;max-height:calc(100vh - 1.5rem);overflow:auto;align-self:start;padding:4px}}
@media(max-width:60.99rem){.grid{grid-template-columns:minmax(0,1fr)}}
.grid>*{min-width:0}
</style>
<header><div><strong>ORCIRA</strong><span id="version"></span></div></header>
<main>
<h1>Reader worksheet</h1>
<p>Use only the supplied evidence. Record each question you examine, then assess each claim. If a question or detail is missing, explain the gap in your own words.</p>
<p class="hint">Offline exercise for human review. No scoring or automatic saving. Switching cases keeps your work in this tab. Export each case before reloading or closing.</p>
<div class="row">
<label>Case<select id="packet"></select></label>
<button id="export">Export this case as JSON</button>
</div>
<div class="grid">
<aside aria-label="Case file">
<section><h2>Evidence</h2><p id="window" class="hint"></p><dl id="evidence"></dl></section>
<h2>Claims</h2><div id="claims"></div>
</aside>
<div>
<section>
<h2>Choose a question</h2>
<p class="hint">Use one fresh entry per case. Continue from any earlier answer, including parallel leads. Record discovery and validation answer questions about evidence. To report an event, choose a question that tests the event itself. Finish with a handoff where possible.</p>
<label>Start from<select id="from"></select></label>
<label>Search eligible questions by ID or wording<input type="search" id="search"></label>
<label>Eligible questions<select id="choice"></select></label>
<p class="hint" id="count" role="status"></p>
<p id="preview"></p>
<button id="add" disabled>Add visit</button>
</section>
<div class="row"><h2>Question visits</h2><button id="undo" class="secondary">Remove last visit</button></div>
<p id="notice" class="warning" role="status"></p>
<div id="visits"></div>
<section id="notes"></section>
</div></div></main>
<script>
'use strict';
const {cases,questions,transitions,definition}=@@DATA@@;
const $=id=>document.getElementById(id);
function el(tag,text){
  const item=document.createElement(tag);
  if(text!==undefined) item.textContent=text;
  return item;
}
const states=cases.map(c=>({
  caseId:c.id, visits:[], claims:c.claims.map((claim,i)=>({
    number:i+1,claim,verdict:'',refs:[],visits:'',reason:''})), gaps:'', notes:''
}));
let state,packet,options;
const question=v=>questions[v.questionId];
const visitName=v=>'Visit '+v.number+' · '+question(v).label+' · '+(v.outcome||'unanswered');
function field(parent,label,obj,key,choices=null,multiline=false){
  const wrap=el('label',label), node=el(choices?'select':multiline?'textarea':'input');
  if(choices){
    node.add(new Option('Choose…',''));
    for(const value of choices) node.add(new Option(value,value));
  }
  if(multiline) node.rows=3;
  node.value=obj[key];
  node.addEventListener(choices?'change':'input',()=>{obj[key]=node.value;});
  wrap.append(node); parent.append(wrap);
  return node;
}
function references(parent,obj){
  const group=el('fieldset');
  group.append(el('legend','Evidence references'));
  for(const ref of Object.keys(packet.evidence)){
    const wrap=el('label'), box=el('input');
    box.type='checkbox'; box.checked=obj.refs.includes(ref);
    box.onchange=()=>{obj.refs=box.checked?[...obj.refs,ref]:obj.refs.filter(x=>x!==ref);};
    wrap.append(box,ref); group.append(wrap);
  }
  parent.append(group);
}
function renderCase(){
  const i=$('packet').selectedIndex;
  state=states[i]; packet=cases[i];
  $('window').textContent=packet.window.join(' to ');
  $('evidence').replaceChildren();
  for(const [ref,text] of Object.entries(packet.evidence))
    $('evidence').append(el('dt',ref),el('dd',text));
  $('claims').replaceChildren();
  for(const c of state.claims){
    const panel=el('details');
    panel.append(el('summary',c.number+'. '+c.claim));
    field(panel,'Your assessment',c,'verdict',['supported','contradicted','unresolved']);
    references(panel,c);
    field(panel,'Relevant visit numbers',c,'visits');
    field(panel,'Why, including any limits',c,'reason',null,true);
    $('claims').append(panel);
  }
  $('notes').replaceChildren(el('h2','Case notes'));
  field($('notes'),'Missing questions, evidence or other gaps',state,'gaps',null,true);
  field($('notes'),'Other observations',state,'notes',null,true);
  $('visits').replaceChildren();
  for(const v of state.visits) renderVisit(v,false);
  refresh('');
}
function refresh(previous=$('from').value){
  $('undo').disabled=!state.visits.length;
  $('from').replaceChildren(new Option(state.visits.length?'Answer a visit to continue':'Fresh entry',''));
  for(const v of state.visits){
    if(v.outcome) $('from').add(new Option(visitName(v),v.number));
  }
  $('from').value=previous;
  if($('from').selectedIndex<1) $('from').selectedIndex=$('from').options.length-1;
  $('from').options[0].disabled=!!state.visits.length;
  $('search').value='';
  filter();
  $('notice').textContent=warnings().join(' ');
}
function filter(){
  const source=state.visits[Number($('from').value)-1];
  const words=$('search').value.toLowerCase().trim().split(/\s+/);
  const eligible=source
    ? transitions.filter(t=>t.source===source.questionId && t.outcome===source.outcome)
       .map(t=>({q:questions[t.target],edge:t.id}))
    : state.visits.length?[]:Object.values(questions).filter(q=>q.fresh).map(q=>({q,edge:null}));
  options=eligible.filter(({q})=>{
    const s=[q.label,q.title,q.id,q.prompt,q.text,...q.bindings].join(' ').toLowerCase();
    return words.every(w=>s.includes(w));
  });
  $('choice').replaceChildren(new Option('Choose…',''));
  options.forEach(({q},i)=>$('choice').add(new Option(q.label+' · '+q.title,i)));
  $('count').textContent=options.length+' of '+eligible.length+' eligible questions shown.';
  preview();
}
function preview(){
  const selected=options[$('choice').value];
  $('add').disabled=!selected;
  $('preview').textContent=selected?selected.q.prompt:'';
}
function renderVisit(v,open){
  const q=question(v), panel=el('details'), summary=el('summary',visitName(v)+' · '+q.title);
  panel.open=open;
  panel.append(summary,el('small',v.fromVisit?'From visit '+v.fromVisit+' ('+v.fromOutcome+')':'Fresh entry'),
    el('h3',q.text),el('p',q.scope));
  const criteria=el('dl');
  for(const [key,text] of Object.entries(q.criteria))
    criteria.append(el('dt',key),el('dd',text));
  panel.append(criteria,el('h3','Evidence needed'));
  for(const text of q.evidence) panel.append(el('p',text));
  panel.append(el('h3','Required bindings'),el('p','Name the exact subject, time or other value for each field. Explain unresolved details below.'));
  const grid=el('div'); grid.className='bindings';
  for(const key of q.bindings) field(grid,key,v.bindings,key);
  panel.append(grid);
  references(panel,v);
  const answer=field(panel,'Answer',v,'outcome',Object.keys(q.criteria));
  answer.addEventListener('change',()=>{
    summary.textContent=visitName(v)+' · '+q.title;
    refresh();
  });
  field(panel,'Why this question and answer fit the evidence',v,'reason',null,true);
  field(panel,'Gaps or conflicting evidence',v,'gaps',null,true);
  $('visits').prepend(panel);
  if(open) summary.focus();
}
function warnings(){
  return state.visits.filter(v=>v.fromVisit &&
    state.visits[v.fromVisit-1].outcome!==v.fromOutcome)
    .map(v=>'Review visit '+v.number+'. The answer it followed has changed.');
}
$('add').onclick=()=>{
  const {q,edge}=options[$('choice').value];
  const fromVisit=Number($('from').value)||null;
  const v={number:state.visits.length+1,questionId:q.id,viaTransitionId:edge,
    fromVisit,fromOutcome:fromVisit?state.visits[fromVisit-1].outcome:null,
    outcome:'',refs:[],bindings:Object.fromEntries(q.bindings.map(k=>[k,''])),reason:'',gaps:''};
  state.visits.push(v);
  renderVisit(v,true); refresh('');
};
$('undo').onclick=()=>{
  if(!confirm('Remove the last visit and its answers? Check any claim references afterward.')) return;
  state.visits.pop(); $('visits').firstElementChild.remove(); refresh('');
};
$('export').onclick=()=>{
  const response={definition,...state,reviewNotes:warnings()};
  const link=el('a');
  link.href=URL.createObjectURL(new Blob([JSON.stringify(response,null,2)],{type:'application/json'}));
  link.download='orcira-'+state.caseId+'.json';
  document.body.append(link); link.click(); link.remove();
  setTimeout(()=>URL.revokeObjectURL(link.href),30000);
};
$('version').textContent=definition.status+' · '+definition.version;
cases.forEach((p,i)=>$('packet').add(new Option(p.id+' · '+p.title,i)));
$('packet').onchange=renderCase;
$('from').onchange=()=>{$('search').value='';filter();};
$('search').oninput=filter;
$('choice').onchange=preview;
renderCase();
</script>
</html>"""


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('packets', 'graph', 'destination'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    build(args.packets, args.graph, args.destination)
