// Synthetic typed facts for receiver tests. The caller supplies the visit and direct refs.
export function exampleFacts(key,answer,bindings,window,refs){
  if(answer==='unknown')return {status:'unresolved'};
  const {subject,...scope}=bindings,{start,end}=window,yes=answer==='yes';
  const exhibitIds=refs.map(r=>r.metadata.exhibitId);
  const common={...scope,exhibitIds};
  const bound=(eventId,time)=>({eventId,min:time,max:time,exhibitIds});
  switch(key){
    case 'payload':return {...common,side:'receiver',payloadBytes:yes?8:0,final:true};
    case 'order':
      return {left:bound(scope.leftId,yes?start:end),right:bound(scope.rightId,yes?end:start)};
    case 'threshold': {
      const {thresholdId,...action}=scope;
      const count=Number(thresholdId.split(':').at(-1));
      return {coverage:{...common,complete:!yes},items:Array.from({length:yes?count:0},(_,i)=>({
        ...action,kind:'personal-action',itemId:'item-'+i,observedAt:start,exhibitIds
      }))};
    }
    case 'actor-test':
      return yes?{...common,status:'identified',observedAt:start,delegationResolved:true,unattendedExcluded:true}:
        {...common,status:'excluded',observedAt:start,authoritative:true,exclusionId:'exclusion-1'};
    case 'display':
      return yes?{...common,status:'visible',observedAt:start}:{...common,status:'excluded',complete:true};
    case 'part-trace':
      return yes?{...common,status:'traced',kind:'transfer',traceId:'transfer-1',deliveredAt:start,createdAt:end}:
        {...common,status:'excluded',complete:true};
    case 'artifact-risk':
      return {...common,status:yes?'met':'refuted',method:'reproduced-analysis',analysisId:'analysis-1',
        alternative:yes?'excluded':'supported',reproduced:true,complete:!yes};
    default: throw new Error('Unexpected question '+key);
  }
}
