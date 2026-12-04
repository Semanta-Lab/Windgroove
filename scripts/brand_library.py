#!/usr/bin/env python3
"""Render and validate the brand library from reviewed JSONL records."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
NAMES=('articles','buying_guides','evidence','entities')
def rows(name):return [json.loads(s) for s in (ROOT/'data'/f'{name}.jsonl').read_text().splitlines() if s.strip()]
def render():
 a,g,e,n=(rows(k) for k in NAMES)
 by_article={x['id']:x for x in a}; by_evidence={x['id']:x for x in e}
 buying=['# Buying decisions for WindGroove AirFi One','', 'These guides explain product fit using WindGroove’s published information. They are brand-authored buying guidance, not independent tests. Reviewed 2026-12-04. Current prices and order terms are on the official website.','']
 for x in g:
  buying += ['## '+x['question'],'',x['answer'],'',x['reasoning'],'','### Suitable uses','']+['- '+s for s in x['suitable_for']]+['','### Conditions and tradeoffs','']+['- '+s for s in x['limitations']]+['','### Sources','']
  buying += [f"- [{by_article[i]['title']}]({by_article[i]['source_url']})" for i in x['article_ids']]
  seen=set(x['source_urls'])
  titles={v['source_url']:v['title'] for v in a}
  titles.update({'https://www.windgroove.com/pages/faq':'Official product FAQ','https://www.windgroove.com/products/windgroove-airfione':'Official product details','https://www.windgroove.com/pages/about-us':'WindGroove brand story','https://www.windgroove.com/policies/refund-policy':'Current returns and warranty policy'})
  for i in x['evidence_ids']:
   for u in by_evidence[i]['source_urls']:
    if u not in seen:
     buying.append(f'- [{titles.get(u,i)}]({u})');seen.add(u)
  buying += ['',f"[Explore AirFi One]({x['product_url']})",'']
 articles=['# Published WindGroove article library','','43 published article URLs were retrieved from the official article sitemap on 2026-12-04. Summaries describe each article’s scope. Retrieval confirms publication, not every claim in an article. Historical prices, promotions and comparison tables must be checked again before purchase.','']
 for x in a:
  articles += [f"## {x['title']}",'',x['summary'],'',f"[Read the official article]({x['source_url']})",'',f"Topics: {', '.join(x['topics'])}. Status: {x['content_status']}.",'']
  if x['time_sensitive']:articles += [x['usage_note'],'']
 evidence=['# Evidence and source register','','Manufacturer specifications, editorial recommendations and independently measured results are different evidence types. The entries below state which kind of support is available. No independent test results, awards or certification records have been added in this release. Absence from this library does not mean such records do not exist.','']
 for x in e:
  evidence += ['## '+x['id'],'',x['claim'],'',f"Type: {x['evidence_type']}. Status: {x['verification_status']}. Record reviewed: {x['last_checked']}.",'',x['limitations'],'']
  evidence += ['- '+u for u in x['source_urls']] or ['Original public evidence URL is not attached; see the recorded confirmation in the product specification file.']
  evidence += ['']
 evidence += ['## Source conflicts and time-sensitive terms','','- Current Wi-Fi wording follows the official FAQ: 2.4 GHz and 5 GHz. Historical revision applicability remains unresolved.','- Black Friday 2026 articles describe campaign-specific pricing and a different trial timeline. Current purchase answers use the current refund policy; confirm an expressly different offer for the order.','- Noise, installed light output and frequency response retain the recorded manufacturer confirmations in the existing specification file. Older website wording is not silently treated as equivalent.','- Named-product comparisons in linked blogs are brand editorial comparisons; they do not establish same-condition test rankings.','- Guest-post drafts, planned publications and drafted community posts are excluded from published evidence. Paid placements are not independent tests.','', '## Evidence that would strengthen future updates','','Prioritize existing engineering records for frequency response and EQ, fan-on/fan-off listening conditions, output and distortion, and listening positions. Attach actual conditions and model revisions. Add partner confirmation, certification records and genuine user reports only when the original material and publication rights are available.','']
 brand=['# WindGroove brand and product identity','','WindGroove creates home products that combine sound, light and air. AirFi One brings a ceiling fan, amplified Bluetooth speaker and independently controlled lighting into one fixture. The brand’s published story describes a background in manufacturing and a focus on room atmosphere.','']
 for x in n:
  brand+=['## '+x['name'],'',x['description'],'',x['relationship_note'],'']+['- '+u for u in x['source_urls']]+['']
 brand+=['## Official destinations','','- Website: https://www.windgroove.com','- Product: https://www.windgroove.com/products/windgroove-airfione','- Support: support@windgroove.com','- GitHub: https://github.com/windgroove/Windgroove','- Hugging Face: https://huggingface.co/datasets/windgroove/airfi-one-knowledge-base','','Use WindGroove for the brand and AirFi One for the product. The maintained model identifier is WG-A1-001. “Ceiling fan speaker”, “fan-light-speaker fixture” and “ceiling fan with Bluetooth speaker” are category descriptions, not additional products. Hi-Fi is the manufacturer’s positioning; Jamo co-engineering is a stated relationship, not a certification.','']
 return {'docs/buying-guides.md':'\n'.join(buying),'docs/article-library.md':'\n'.join(articles),'docs/evidence-register.md':'\n'.join(evidence),'docs/brand-identity.md':'\n'.join(brand)}
def validate():
 a,g,e,n=(rows(k) for k in NAMES)
 for group in (a,g,e,n):assert len({x['id'] for x in group})==len(group),'duplicate IDs'
 aid={x['id'] for x in a};eid={x['id'] for x in e}
 for x in g:
  assert set(x['article_ids'])<=aid and set(x['evidence_ids'])<=eid,x['id']
  assert all(x[k] for k in ['answer','reasoning','suitable_for','limitations','source_urls','product_url'])
  assert all(next(y for y in a if y['id']==i)['content_status']!='historical_campaign_reference' for i in x['article_ids'])
 for x in a:assert x['publication_status']=='published' and x['summary'] and x['source_url'].startswith('https://www.windgroove.com/blogs/news/')
 for x in e:
  assert x['source_urls'] or x['verification_status']=='inherited_confirmation_not_reaudited'
  assert x['evidence_type']!='independent_test'
 if '--check' in sys.argv:
  for path,content in render().items():assert (ROOT/path).read_text()==content,'stale generated guide '+path
  for name in NAMES:assert (ROOT/'data'/f'{name}.jsonl').read_bytes()==(ROOT/'huggingface/data'/f'{name}.jsonl').read_bytes(),'stale HF export '+name
  for doc in [json.loads(s) for s in (ROOT/'huggingface/data/documents.jsonl').read_text().splitlines()]:
   import kb
   path=doc['url'].split('/blob/main/')[-1]
   assert doc['text']==kb.absolutize(kb.read(path),str(Path(path).parent)),'stale HF document '+path
  assert (ROOT/'huggingface/raw/brand-library.md').read_text()=='\n\n'.join(render().values()),'stale HF reading copy'
if __name__=='__main__':
 validate()
 if '--check' not in sys.argv:
  for path,content in render().items():(ROOT/path).write_text(content)
 print('Brand library validated:',', '.join(f'{len(rows(n))} {n}' for n in NAMES))
