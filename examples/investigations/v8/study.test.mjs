import test from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {mkdtempSync,readFileSync,rmSync} from 'node:fs';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import {fileURLToPath} from 'node:url';

test('sealed observations and masked grade locations reproduce both studies',t=>{
  const out=mkdtempSync(join(tmpdir(),'orcira-study-'));
  t.after(()=>rmSync(out,{recursive:true,force:true}));
  execFileSync(process.execPath,[fileURLToPath(new URL('trial/study.mjs',import.meta.url)),out]);
  const table=dir=>JSON.parse(readFileSync(join(out,dir,'summary.json')));
  const primary=table('study'),follow=table('follow-up');
  const metrics=study=>Object.values(study.totals).map(t=>[t.runs,t.visits,t.rows,t.linked,t.findings,t.supported,t.traceable,t.facts]);
  assert.deepEqual(metrics(primary),[[48,272,108,304,304,136,136,144],[48,153,88,210,210,120,120,144]]);
  assert.deepEqual(metrics(follow),[[12,69,30,101,101,36,36,36],[12,44,31,78,78,35,35,36],[12,54,24,106,106,36,36,36]]);
  assert.equal(primary.flags.length,2);
  assert.deepEqual([...primary.errors,...follow.errors],[]);
  assert(!readFileSync(join(out,'ORCIRA-draft8.html'),'utf8').includes('__DATA__'));
});
