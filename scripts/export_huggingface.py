#!/usr/bin/env python3
"""Regenerate the existing Hugging Face export from source; fail on unmapped spec changes.
The checked-in export preserves display labels and historical verification dates.
Run after kb.py build. Publish the huggingface/ directory as the dataset root.
"""
import json, re, shutil
from pathlib import Path
import kb
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'huggingface'
DATE='2026-12-04'
FAQ_URL='https://www.windgroove.com/pages/faq'
REFUND_URL='https://www.windgroove.com/policies/refund-policy'
def read_rows(name):
 return [json.loads(line) for line in (OUT/'data'/f'{name}.jsonl').read_text().splitlines() if line.strip()]
def write_rows(name,rows):
 (OUT/'data'/f'{name}.jsonl').write_text(''.join(json.dumps(row,ensure_ascii=False)+'\n' for row in rows))
def provenance(row,url=None):
 row.setdefault('evidence_url',None)
 row.setdefault('evidence_type','manufacturer_supplied')
 row.setdefault('verification_status','inherited_not_rechecked_in_this_update')
 row.setdefault('product_revision',None)
 if url:
  row.update(evidence_url=url,verification_status='checked_against_official_website',last_verified=DATE)
faq=read_rows('faq');answers=dict(kb.faq_pairs())
for row in faq:
 answer=answers.pop(row['question'])
 row['answer_markdown']=answer
 row['answer']=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',answer)
 row['links']=re.findall(r'\]\((https?://[^)]+)\)',answer)
 url=FAQ_URL if row['id']=='does-airfi-one-work-with-5-ghz-wi-fi' else REFUND_URL if row['id']=='who-pays-return-shipping' else None
 provenance(row,url)
assert not answers, 'New FAQ entries need topic and provenance metadata: '+str(list(answers))
write_rows('faq',faq)
specs=kb.load_specs();rows=read_rows('specs')
for row in rows:
 provenance(row)
 if row['field']=='control.wifi.bands_ghz':
  row.update(value='2.4, 5',value_json='[2.4, 5]',statement='AirFi One supports both 2.4 GHz and 5 GHz Wi-Fi. Wi-Fi is for setup and controls, not music streaming.')
  provenance(row,FAQ_URL)
 # Existing display statements must be explicitly updated whenever source values change.
 try:
  current=specs
  for key in row['field'].split('.'):
   current=current[int(key)] if isinstance(current,list) else current[key]
 except (KeyError,ValueError,IndexError):
  continue # derived catalog fields retain their existing representation
 assert json.loads(row['value_json'])==current, 'Update export value and statement: '+row['field']
write_rows('specs',rows)
docs=read_rows('documents')
for name in ['brand-identity','buying-guides','article-library','evidence-register']:
 if not any(d['id']==name for d in docs):
  docs.append(dict(id=name,title=kb.read('docs/'+name+'.md').splitlines()[0].lstrip('# '),url=kb.BLOB_URL+'/docs/'+name+'.md',text='',words=0,last_verified=None,last_updated=DATE,verification_status='mixed_record_level_evidence',evidence_type='manufacturer_sources_and_editorial_synthesis'))
for row in docs:
 path=row['url'].split('/blob/main/')[-1]
 text=kb.absolutize(kb.read(path),str(Path(path).parent))
 if row['text']!=text: row['last_updated']=DATE
 row['text']=text;row['words']=len(text.split())
 provenance(row)
 row['verification_note']='Document contains mixed verification dates; see record-level evidence and source-verification.json. last_updated is not a full fact audit.'
write_rows('documents',docs)
write_rows('documents',docs)
import brand_library
for name in brand_library.NAMES:
 shutil.copyfile(ROOT/'data'/f'{name}.jsonl',OUT/'data'/f'{name}.jsonl')
(OUT/'raw').mkdir(exist_ok=True)
(OUT/'raw'/'brand-library.md').write_text('\n\n'.join(brand_library.render().values()))
for src in ['data/airfi-one-specs.json','data/airfi-one-specs.schema.json','llms-full.txt','data/source-verification.json']:
 shutil.copyfile(ROOT/src,OUT/'raw'/Path(src).name)
print('Exported',len(faq),'FAQ,',len(rows),'specs,',len(docs),'documents')
