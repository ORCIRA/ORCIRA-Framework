// Optional response profile for the reference cases. Call after Core validation.
// No wall clock, I/O, expressions, dispatch, authorization or Core writes.
const events = {
  entered: [],
  assessed: ['outcome'],
  revised: ['from', 'outcome'],
  unknownFor: ['minutes'],
};
const kinds = ['call','notify','draft','convene','severity','request','review'];
const outcomes = ['yes','no','unknown'];
const text = x => typeof x === 'string' && x.trim().length > 0;
const key = x => text(x) && /^[a-z][a-z0-9-]*$/.test(x);
const object = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const list = x => Array.isArray(x) && x.length > 0;
function check(ok, reason) {
  if (!ok) throw new Error('Response profile: '+reason);
}
function shape(value, required, optional=[]) {
  check(object(value) && required.every(k=>Object.hasOwn(value,k)) &&
    Object.keys(value).every(k=>required.includes(k)||optional.includes(k)), 'unsupported or missing fields');
}
function unique(set, id) {
  check(key(id) && !set.has(id), 'invalid or duplicate identifier');
  set.add(id);
}
// The authoring step also verifies exact graph, criteria and reviewed question
// bytes. At replay the case definition is already pinned by Core validation.
export function directQuestion(definition, source) {
  shape(source,['nodeId','graphVersion','graphSha256','criteriaSha256','questionSha256']);
  const {graph,criteria}=definition.metadata.sources;
  check(source.graphVersion===graph.version && source.graphSha256===graph.sha256 &&
    source.criteriaSha256===criteria.sha256 && /^[a-f0-9]{64}$/.test(source.questionSha256),'different public source');
  const candidates=definition.questions.filter(q=>{
    const origin=q.metadata?.source;
    return origin?.relationship==='direct' && origin.references.length===1 &&
      origin.references[0].nodeId===source.nodeId && !Object.hasOwn(origin.references[0],'profileId');
  });
  check(candidates.length===1,'expected one direct public question');
  return candidates[0];
}
export function checkLayers(record, definition, pack) {
  shape(pack, ['format','version','definition','layers']);
  check(pack.format==='orcira-response-layers' && pack.version==='1.0.0', 'unsupported format');
  const pin = record.definitionReferences[0];
  const fields = ['id','version','sha256','artifact'];
  shape(pack.definition, fields);
  check(record.definitionReferences.length===1 && definition.id===pin.id && definition.version===pin.version &&
    fields.every(k=>text(pin[k]) && pack.definition[k]===pin[k]), 'wrong Core definition');
  const ids = new Set(definition.questions.map(q=>q.id));
  const seen = new Set();
  check(Array.isArray(pack.layers), 'missing layers');
  for (const layer of pack.layers) {
    unique(seen, layer.id);
    const vendor = layer.id==='vendor';
    check((vendor || layer.id==='company') && text(layer.owner) && text(layer.version) && key(layer.name), 'unknown layer');
    shape(layer,['id','owner','version','name',...(vendor?['annotations','methods']:['rules'])]);
    if (vendor) {
      const anchors = new Set();
      check(Array.isArray(layer.annotations) && object(layer.methods), 'invalid mappings');
      for (const note of layer.annotations) {
        shape(note,['questionId','text']);
        check(ids.has(note.questionId) && !anchors.has(note.questionId) && text(note.text), 'invalid annotation');
        anchors.add(note.questionId);
      }
      check(Object.entries(layer.methods).every(([k,v])=>kinds.includes(k)&&text(v)), 'invalid method');
      continue;
    }
    const rules = new Set();
    check(list(layer.rules), 'missing rules');
    for (const rule of layer.rules) {
      shape(rule,['id','when','actions'],['requires','context','source']);
      unique(rules, rule.id);
      const {when, actions} = rule;
      check(ids.has(when.questionId) && Object.hasOwn(events,when.event), 'invalid trigger');
      if (Object.hasOwn(rule,'source')) check(!rule.requires && directQuestion(definition,rule.source).id===when.questionId,'wrong public anchor');
      shape(when,['event','questionId',...events[when.event]]);
      for (const field of ['outcome','from']) if (Object.hasOwn(when, field))
        check(outcomes.includes(when[field]), 'invalid outcome');
      if (when.event==='unknownFor')
        check(Number.isSafeInteger(when.minutes) && when.minutes>0 && when.minutes<=525600, 'invalid delay');
      if (Object.hasOwn(rule,'requires')) {
        check(when.event!=='entered' && list(rule.requires),'requires an assessment');
        const prior = new Set([when.questionId]);
        for (const condition of rule.requires) {
          shape(condition,['questionId','outcome']);
          check(ids.has(condition.questionId) && !prior.has(condition.questionId) && outcomes.includes(condition.outcome), 'invalid prerequisite');
          prior.add(condition.questionId);
        }
      }
      if (Object.hasOwn(rule,'context')) {
        shape(rule.context,['key','value']);
        check(key(rule.context.key) && text(rule.context.value), 'invalid context');
      }
      const tasks = new Set();
      check(list(actions),'missing actions');
      for (const action of actions) {
        shape(action,['id','kind','task','owner','mode'],['approvalBy']);
        unique(tasks, action.id);
        check(kinds.includes(action.kind) && text(action.task) && text(action.owner) &&
          ['manual','assisted','automatic'].includes(action.mode) &&
          (!Object.hasOwn(action,'approvalBy') || text(action.approvalBy)), 'invalid action');
      }
    }
  }
}

// Only a single, explicitly cited, still-current finding in the same subject
// and bounded window qualifies. Never join on a display number or case alone.
function sameScope(a,b) {
  return text(a.subjectBindings.subject) && a.subjectBindings.subject===b.subjectBindings.subject &&
    a.timeContext.status==='bounded' && b.timeContext.status==='bounded' &&
    a.timeContext.start===b.timeContext.start && a.timeContext.end===b.timeContext.end;
}
function instant(value) {
  const n = Date.parse(value);
  check(text(value) && Number.isFinite(n) && new Date(n).toISOString()===value, 'expected UTC timestamp with milliseconds');
  return n;
}
export function replayResponses(record, definition, pack, {
  through=record.entries.length, asOf, facts=[]
}={}) {
  checkLayers(record, definition, pack);
  check(Number.isInteger(through) && through>=0 && through<=record.entries.length, 'invalid cutoff');
  const entries = record.entries.slice(0,through);
  const until = asOf ?? entries.at(-1)?.recordedAt;
  const end = until===undefined ? -Infinity : instant(until);
  const business = pack.layers.find(l=>l.id==='company');
  const vendor = pack.layers.find(l=>l.id==='vendor');
  const identity = l => l && ({name:l.name,owner:l.owner,version:l.version});
  const result = {
    format:'orcira-response-preview', version:'1.0.0', simulation:true,
    investigationId:record.investigationId, snapshotId:record.snapshotId,
    definition:{...pack.definition}, through, asOf:until,
    business:identity(business), vendor:identity(vendor), matches:[], pending:[], skipped:[],
  };
  if (!business) return result;
  const instances = new Map(), active = new Map(), pending = [];
  const matches = result.matches;
  let last = -Infinity;
  function propose(rule, instance, event, time, previous) {
    const skip = reason => { result.skipped.push({ruleId:rule.id,instanceId:instance.id,inputId:event.id,reason}); };
    const inputs = [event.id];
    if (previous) inputs.push(previous.id);
    for (const condition of rule.requires || []) {
      const candidates = (event.inputs||[]).map(input=>active.get(input.entryId)).filter(a=>{
        if (!a) return false;
        const target = instances.get(a.targetInstanceId);
        return target.questionId===condition.questionId && sameScope(instance,target);
      });
      if (candidates.length!==1 || candidates[0].outcome!==condition.outcome) return skip('prerequisite');
      inputs.push(candidates[0].id);
    }
    let context;
    if (rule.context) {
      const bound = facts.filter(f=>f.instanceId===instance.id && f.key===rule.context.key);
      if (bound.length!==1 || bound[0].value!==rule.context.value || !text(bound[0].source)) return skip('context');
      const {key,value,source} = bound[0];
      context = {key,value,source};
    }
    const matchedAt = new Date(time).toISOString();
    matches.push({
      ruleId:rule.id, source:rule.source, when:{...rule.when}, matchedAt, instanceId:instance.id,
      subject:instance.subjectBindings.subject, inputIds:inputs, context,
      actorId:event.attribution.actorId, status:'proposed',
      actions:rule.actions.map(action=>({
        ...action, method:vendor?.methods[action.kind],
        // Replaying a prefix, adding the Vendor layer or switching views
        // must not mint a new request for the same business event.
        key:JSON.stringify([record.investigationId,pack.definition.sha256,business.owner,business.name,
          business.version,rule.id,instance.id,event.id,action.id]),
      })),
    });
  }
  function fireTimers(time) {
    while (pending.length && pending[0].due<=time) {
      const {rule,instance,event,due} = pending.shift();
      if (active.has(event.id)) propose(rule,instance,event,due);
    }
  }
  for (const event of entries) {
    const t = instant(event.recordedAt);
    check(t>=last && t<=end, 'invalid event order or replay clock');
    last = t;
    // A correction at the deadline takes precedence over its timer.
    fireTimers(t-1);
    if (event.type==='QuestionInstance') instances.set(event.id,event);
    else if (event.type!=='Assessment') continue;
    const instance = instances.get(event.targetInstanceId ?? event.id);
    check(instance && instance.definitionRef.sha256===pack.definition.sha256,'unresolved occurrence');
    let previous;
    if (event.type==='Assessment') {
      if (event.supersedes) {
        previous = active.get(event.supersedes.entryId);
        check(previous?.targetInstanceId===instance.id, 'invalid revision');
        active.delete(previous.id);
        for (const match of matches) if (match.inputIds.includes(previous.id) && !match.reviewEventId) {
          match.status='review';
          match.reviewEventId=event.id;
        }
      }
      if (event.applicability.status!=='applicable') continue;
      check(![...active.values()].some(a=>a.targetInstanceId===instance.id),'competing assessments');
      active.set(event.id,event);
    }
    for (const rule of business.rules) {
      const {when} = rule;
      if (when.questionId!==instance.questionId) continue;
      if (when.event==='entered' && event===instance) propose(rule,instance,event,t);
      if (event===instance) continue;
      if (when.event==='assessed' && event.outcome===when.outcome) propose(rule,instance,event,t);
      if (when.event==='revised' && previous?.outcome===when.from && event.outcome===when.outcome)
        propose(rule,instance,event,t,previous);
      if (when.event==='unknownFor' && event.outcome==='unknown') {
        pending.push({rule,instance,event,due:t+when.minutes*60000});
        pending.sort((a,b)=>a.due-b.due);
      }
    }
  }
  fireTimers(end);
  result.pending = pending.filter(p=>active.has(p.event.id)).map(({instance,event,rule,due})=>({
    instanceId:instance.id, inputId:event.id, ruleId:rule.id, dueAt:new Date(due).toISOString(),
  }));
  return result;
}
