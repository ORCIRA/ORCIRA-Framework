"""Bounded availability and readability probes of public agency attachments.
Do not save PDFs, extracted text, recipient identities or live URLs in the report.
"""
import hashlib
import io
import json
import logging
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
import warnings
from guide_frame import require

logging.getLogger('pypdf').setLevel(logging.ERROR)
MAX_SIZE=12*1024*1024
HREF=re.compile(r'https://agportal-s3bucket[.]s3[.]amazonaws[.]com/databreach/Breach[A-Z]\d+[.]pdf',re.I)


def deadline(*_):
    raise TimeoutError()


def measure_text(pieces,result):
    clean=' '.join(' '.join(pieces).casefold().split())
    result['text_pages']=sum(len(re.findall('[a-zA-Z]',s))>=200 for s in pieces)
    result['letters']=len(re.findall('[a-z]',clean))
    result['status']='readable' if result['letters']>=500 and result['text_pages'] else 'manual_review'
    # Cues for evidence screening only. Text may describe general advice.
    result['date_cue']=bool(re.search(r'\b(?:[a-z]{3,9}\.?\s+\d{1,2},?\s+20\d\d|\d{1,2}/\d{1,2}/(?:20)?\d\d)\b',clean))
    result['investigation_cue']=bool(re.search(r'\b(?:investigat(?:ion|ed|ing)|forensic|reviewed|determined)\b',clean))
    result['uncertainty_cue']=bool(re.search(r'\b(?:unable to|may have|cannot confirm|no evidence|could not)\b',clean))


def probe(pdf):
    from pypdf import PdfReader
    result=dict(document_hash=hashlib.sha256(pdf).hexdigest())
    signal.signal(signal.SIGALRM,deadline)
    signal.alarm(15)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            reader=PdfReader(io.BytesIO(pdf),strict=False)
            result['pages']=len(reader.pages)
            pieces=[reader.pages[i].extract_text() or '' for i in range(min(len(reader.pages),8))]
        measure_text(pieces,result)
    except Exception as exc:
        result.update(status='parse_review',failure=type(exc).__name__)
    finally:
        signal.alarm(0)
    return result


def process(root):
    index=json.loads((root/'notice-index.json').read_text())
    require(list(index)==json.loads((root/'intake.json').read_text())['queue'],'Unexpected queue')
    cache=root/'availability'
    cache.mkdir(exist_ok=True)
    for i,(key,url) in enumerate(index.items(),1):
        f=cache/(key+'.json')
        if f.exists():
            continue
        result={'status':'unmatched'}
        if url:
            require(HREF.fullmatch(url),'Unexpected public link')
            time.sleep(0.8)
            response=subprocess.run(['curl','-fsS','--proto','=https','--max-time','25','--max-filesize',str(MAX_SIZE),url],
                                    capture_output=True)
            if response.returncode or not response.stdout.startswith(b'%PDF-'):
                result={'status':'retrieval_review','return_code':response.returncode}
            else:
                result=probe(response.stdout)
        f.write_text(json.dumps(dict(case=key,**result))+'\n')
        if i%10==0:
            print(i,flush=True)
    data=[json.loads((cache/(key+'.json')).read_text()) for key in index]
    (root/'availability.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    process(Path(sys.argv[1]))
