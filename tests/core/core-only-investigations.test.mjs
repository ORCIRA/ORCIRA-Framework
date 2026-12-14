import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {validateBundle} from '../../core/v0.1.0-draft.1/index.mjs';
import {checkComposition} from '../../examples/investigations/v2/composition.mjs';

const read = async name => JSON.parse(await readFile(new URL('../../examples/investigations/v2/'+name, import.meta.url)));
for (const sample of (await read('catalog.json')).scenarios) {
  test(sample.id+' is complete without optional layers', async () => {
    const bundle=await read(sample.bundle);
    assert.equal((await validateBundle(bundle)).status,'pass');
    checkComposition(bundle);
    const original=JSON.stringify(bundle);
    assert.doesNotMatch(original,/MAIL-04|APP-09|IR-07|CLOUD-12|Q9001|Q9002|vendor|company/i);
    const notes=await read(sample.overlays);
    assert.deepEqual(notes.layers.map(l=>l.id),['vendor','company']);
    for (const layers of [[],[notes.layers[0]],[notes.layers[1]],notes.layers]) {
      checkComposition(bundle,{...notes,layers});
      assert.equal(JSON.stringify(bundle),original);
    }
    for(const patch of [{outcome:'yes'},{transitions:[]},{questionId:'unresolved'}]){
      const invalid=structuredClone(notes);
      Object.assign(invalid.layers[0].annotations[0],patch);
      assert.throws(()=>checkComposition(bundle,invalid));
    }
    notes.definition.sha256='0'.repeat(64);
    assert.throws(()=>checkComposition(bundle,notes));
  });
}
