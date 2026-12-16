"""Retry unusually large or image-only public documents in memory. No OCR text retained."""
import hashlib
import json
import subprocess
import sys
import time
from io import BytesIO
from pathlib import Path
import pypdfium2 as pdfium
from notice_check import probe,measure_text,HREF,require


def ocr(pdf,info):
    pieces=[]
    with pdfium.PdfDocument(pdf) as doc:
        for j in range(min(len(doc),8)):
            page=doc[j]
            scale=min(2.0,2600/max(page.get_size()))
            bitmap=page.render(scale=scale,grayscale=True)
            stream=BytesIO()
            bitmap.to_pil().save(stream,'PNG')
            v=subprocess.run(['tesseract','stdin','stdout','-l','eng'],input=stream.getvalue(),
                capture_output=True,timeout=40,check=True)
            pieces.append(v.stdout.decode(errors='replace'))
            bitmap.close()
            page.close()
    measure_text(pieces,info)
    info['method']='ocr'


def retry(root):
    old=json.loads((root/'availability.json').read_text())
    index=json.loads((root/'notice-index.json').read_text())
    for item in old:
        item['first_status']=item['status']
        item['method']='native' if item['status']=='readable' else 'unavailable'
        if item['status'] not in ('retrieval_review','manual_review'):
            continue
        u=index[item['case']]
        require(HREF.fullmatch(u),'Unexpected source')
        time.sleep(1)
        data=subprocess.check_output(['curl','-fsS','--proto','=https','--max-time','60',
                                     '--max-filesize',str(24*1024*1024),u])
        require(data.startswith(b'%PDF-'),'Unexpected file type')
        if 'document_hash' in item:
            require(hashlib.sha256(data).hexdigest()==item['document_hash'],'Document changed')
        else:
            item.update(probe(data))
            item['method']='native'
        if item['status']=='manual_review':
            ocr(data,item)
        print(item['first_status'],item['method'],item['status'],flush=True)
    (root/'notice-summary.json').write_text(json.dumps(old,indent=2)+'\n')


if __name__=='__main__':
    retry(Path(sys.argv[1]))
