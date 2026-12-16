"""Rebuild checkpoint 03 from the saved private assignment folders without executing their code."""
import shutil,sys,os
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
import adjudication,comparison,intake,lineage,phrases,relationships,selection,aggregation
from intake import digest,commit,need,read,store

def blocks(sealed):
    cases=intake.audit_input(sealed)
    measures,issues=comparison.compare_all(sealed)
    result=[]
    for a in intake.AUTHORS:
        span=Counter()
        for k,p in cases.items():
            if p['code'].startswith(a):
                span.update(measures[k])
        result.append(dict(sorted(span.items())))
    return result

def reproduce(saved,out):
    work=saved/'assignments'
    with TemporaryDirectory() as temp:
        root=Path(temp)
        copy=root/'staging'
        (copy/'reader').mkdir(parents=True)
        (copy/'author').symlink_to(work/'author',target_is_directory=True)
        archive=root/'private'
        for sub in ['authored','verification','crosscheck']:
            (archive/sub).mkdir(parents=True)
        intake.run_copy(copy,archive)
        lineage.prepare(copy,archive)
        data,cues=phrases.audit(archive)
        store(archive/'phrase-sensitivity.json',data)
        for lane in ['I1','I2']:
            need((work/lane/'phrase-pairs.txt').read_text()==cues,'different second-pass prompt')
        store(archive/'pre-evidence.sha256.json',read(saved/'pre-evidence.sha256.json'))
        intake.seal_readers(work,archive)
        lineage.seal(work,archive)
        comparison.publish(archive,out)
        adjudication.prepare(copy,archive)
        adjudication.capture(work,archive)
        relationships.prepare(copy,archive)
        relationships.seal(work,archive)
        selection.freeze(archive,out)
        for f in sorted(archive.rglob('*')):
            if f.is_file():
                original=saved/f.relative_to(archive)
                if f.name=='stage-100.json':
                    need(digest(original)=='0e16998c754f76d8adb0d4fdebe0c9d87e791a722bff54b91d1145fb70483c91','initial reserved register changed')
                    need(read(f)==read(original),'canonicalization changed stage content')
                    original=saved/'stage-100.canonical.json'
                need(digest(f)==digest(original),'restricted replay mismatch at '+str(f.relative_to(archive)))
        store(out/'blocks.json',blocks(archive))
        store(out/'sensitivity.json',aggregation.evaluate(out))
    print('Full restricted reconstruction matched all preserved artifacts.')

if __name__=='__main__':
    os.umask(0o077)
    sealed,out=map(Path,sys.argv[1:])
    out.mkdir()
    reproduce(sealed,out)
