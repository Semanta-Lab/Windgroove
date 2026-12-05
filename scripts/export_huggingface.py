"""Export reviewed HF rows; --check validates local output, --check-remote compares HF.
When a product value or FAQ answer changes, update its reviewed row template first.
Dates come from field-level source-verification records, never the current clock.
"""
import argparse,json,re,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def read_json(path):return json.loads(path.read_text())
def plain(text):
    text=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',text)
    return ' '.join(text.replace('**','').replace('`','').split())
def generate():
    source=read_json(ROOT/'data/airfi-one-specs.json')
    dates={r['field']:r['last_verified'] for r in read_json(ROOT/'data/source-verification.json')['records']}
    faq_text=(ROOT/'docs/faq.md').read_text()
    answers={m.group(1):m.group(2).strip().removesuffix('---').strip() for m in re.finditer(r'^### ([^\n]+)\n(.*?)(?=^## |^### |\Z)',faq_text,re.M|re.S)}
    out={'README.md':(ROOT/'data/hf-source/README.md').read_bytes()}
    for kind in ['specs','faq']:
        rows=[json.loads(l) for l in (ROOT/f'data/hf-source/{kind}.jsonl').read_text().splitlines()]
        for r in rows:
            if kind=='specs':
                current=source
                for part in r['field'].split('.'):
                    current=next(x for x in current if x['role']==part) if isinstance(current,list) else current[part]
                if r['field'].startswith('audio.drivers.'):
                    power=current.get('power_w_rms',current.get('power_w_rms_each'))
                    each=' each' if 'power_w_rms_each' in current else ''
                    current=f"{current['count']} × {current['size_in']} in, {power} W RMS{each}, {current['orientation']}"
                if current!=json.loads(r['value_json']):raise ValueError('Review changed specification template: '+r['field'])
                key=r['field']
            else:
                if plain(answers[r['question']])!=plain(r['answer_markdown']):raise ValueError('Review changed FAQ template: '+r['id'])
                key='faq.'+r['id']
            r['last_verified']=dates.get(key,r['last_verified'])
        out[f'data/{kind}.jsonl']=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows).encode()
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true');parser.add_argument('--check-remote',action='store_true')
    args=parser.parse_args();out=generate()
    if args.check_remote:
        info=json.load(urllib.request.urlopen('https://huggingface.co/api/datasets/windgroove/airfi-one-specs',timeout=30))
        sha=info['sha'];bad=[]
        for name,content in out.items():
            remote=urllib.request.urlopen(f'https://huggingface.co/datasets/windgroove/airfi-one-specs/resolve/{sha}/{name}',timeout=30).read()
            if remote!=content:bad.append(name)
        if bad:raise SystemExit('HF is not synchronized: '+', '.join(bad))
        print('HF synchronized at '+sha);return
    for name,content in out.items():
        target=ROOT/'huggingface'/name
        if args.check:
            if not target.exists() or target.read_bytes()!=content:raise SystemExit('Stale export: '+name)
        else:
            target.parent.mkdir(exist_ok=True,parents=True);target.write_bytes(content)
    print('HF exports '+('checked' if args.check else 'generated'))
if __name__=='__main__':main()
