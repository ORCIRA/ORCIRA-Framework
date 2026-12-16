// Suggestions have no evidentiary weight. The validator alone controls available routes.
import {content} from './validate.mjs';
import {nextQuestions} from './eligibility.mjs';

const graph=JSON.parse(content);
const config=graph.metadata.investigationRequirements;
const questions=new Map(graph.questions.map(q=>[q.id,q]));
const aliases=[
  'account login signin identity user credential', 'session connection logon',
  'resource cloud tenant', 'device host workstation machine endpoint computer',
  'party sender recipient mailbox destination address', 'transfer transmit dispatch send sent forward',
  'received receipt delivered arrival arrived reach acceptance accepted',
  'attachment attached enclosure part', 'message email mail inbox',
  'file artifact document object', 'field value populated empty blank',
  'read display visible seen view opened open visible render',
  'actual person human individual participant operator', 'execute launch process run ran use',
  'permit permission approved approval authorization authorize allowed authorized grant',
  'revision version copy copies original identical change changed difference',
  'roster population inventory member membership qualifying inclusion list',
  'identity distinct unique duplicate repeated separate count different',
  'pair match common overlap intersection same', 'time interval before after deadline order earlier later',
  'evidence source corroborate independent provenance record', 'threshold minimum limit exceed above greater',
  'quantity amount volume total units', 'payload content bytes', 'operation stage transaction committed request',
  'service impact effect disruption recovery recovered restored baseline',
  'validation verify reliable verified', 'link relationship relation tied trace connect association',
  'missing incomplete unavailable gap coverage dropped unknown unresolved'
];
const stop=new Set(('the its was are this that can there have has any our from them what when did does not could would should who '+
  'all each other such why how which same reported and before between with through for but their were where than only '+
  'under stated named specific specified bound examined question answer check context required record evidence').split(' '));
const stem=w=>w.replace(/ies$/,'y').replace(/(ing|ed|es|s)$/,'');
const words=s=>(s.toLowerCase().match(/[a-z0-9]+/g)??[]).filter(w=>w.length>2&&!stop.has(w)).map(stem);
const synonyms=aliases.map(a=>new Set(words(a)));
function features(text){
  const out=new Map(words(text).map(w=>[w,1]));
  for(const [i,set] of synonyms.entries()){
    if([...set].some(k=>out.has(k)))out.set('class'+i,0.45);
  }
  return out;
}
const vocab=new Map(),df=new Map();
for(const q of graph.questions){
  const terms=features(q.prompt+' '+q.metadata.title);
  vocab.set(q.id,terms);
  for(const word of terms.keys())df.set(word,(df.get(word)??0)+1);
}
export function scorer({alert='',claim='',basis='',reopen=''}={}){
  const context=features([alert,claim,basis,reopen].join(' '));
  return id=>{
    const terms=vocab.get(id);
    if(!terms)throw Error('Unknown question');
    let score=0;
    for(const [term,weight] of terms)if(context.has(term))
      score+=weight*Math.log(1+vocab.size/(1+df.get(term)));
    return score/Math.sqrt(terms.size||1);
  };
}

export function focus(menu,context={},rank=false){
  if(menu.status!=='pass')return menu;
  const score=scorer(context);
  const groups=structuredClone(menu.groups);
  if(rank){
    const best=group=>Math.max(...group.options.flatMap(x=>x.routes.map(r=>score(r.id))));
    const scores=new Map(groups.map(g=>[g,best(g)]));
    groups.sort((a,b)=>scores.get(b)-scores.get(a));
  }
  const cap=config.initialOptionalGroups;
  return {status:'pass',first:groups.slice(0,cap),other:groups.slice(cap),
          total:groups.length,autoSelect:false,mode:rank?'experimental relevance':'original order'};
}

export async function choices(record,plan,assessmentId,context={},rank=false){
  return focus(await nextQuestions(record,plan,assessmentId),context,rank);
}

// No key, preferred route or future evidence enters the caller's historical information set.
export function directOrder(source,answer,context){
  const eligible=graph.transitions.filter(e=>e.sourceQuestionId===source&&e.guardOutcome===answer);
  const score=scorer(context);
  const candidates=eligible.map(e=>({target:e.targetQuestionId,score:score(e.targetQuestionId)}));
  return {before:candidates,after:[...candidates].sort((a,b)=>b.score-a.score)};
}

export function offer(answers){
  return answers.map(id=>({id,prompt:questions.get(id).prompt}));
}
