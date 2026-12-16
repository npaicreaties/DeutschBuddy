"""Daily news selection; only publishes genuine same-morning stories."""
import os, json, re, html, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, time, timezone
from zoneinfo import ZoneInfo
from email.utils import parsedate_to_datetime
from pathlib import Path

TZ=ZoneInfo('Europe/Amsterdam')
FEEDS={
 'tagesschau Inland':'https://www.tagesschau.de/inland/index~rss2.xml',
 'tagesschau Ausland':'https://www.tagesschau.de/ausland/index~rss2.xml',
 'tagesschau Wirtschaft':'https://www.tagesschau.de/wirtschaft/index~rss2.xml',
 'Deutschlandfunk':'https://www.deutschlandfunk.de/die-nachrichten.353.de.rss',
 'ZDFheute':'https://www.zdfheute.de/rss/zdf/nachrichten',
}
GERMAN=re.compile(r'\b(deutschland|deutsch|bundesregierung|bundestag|berlin|merz|scholz|bundesrat|europa|eu|nato|usa|ukraine|russland|china|frankreich|niederlande|wirtschaft|zoll|export|industrie|energie|bahn|grenze|brüssel|brussel|vw|volkswagen)\b',re.I)
STRONG=re.compile(r'\b(deutschland|deutsch|bundesregierung|bundestag|berlin|bundesrat|merz|scholz|niederlande|vw|volkswagen)\b',re.I)

def clean(t):return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t or ''))).strip()
def fetch(url):
 req=urllib.request.Request(url,headers={'User-Agent':'DeutschBuddyPersonalLearning/1.0'})
 with urllib.request.urlopen(req,timeout=18) as r:return r.read(2500000)
def parse(source,url,now):
 root=ET.fromstring(fetch(url)); out=[]
 for item in root.findall('.//item'):
  title=clean(item.findtext('title'));desc=clean(item.findtext('description'))[:650]
  link=(item.findtext('link') or '').strip();date=item.findtext('pubDate')
  if not title or not date or not link.startswith('https://'):continue
  try:dt=parsedate_to_datetime(date).astimezone(TZ)
  except (ValueError,TypeError):continue
  # Same local calendar day, published from midnight until the run.
  if dt.date()!=now.date() or dt>now:continue
  text=title+' '+desc
  if not GERMAN.search(text):continue
  score=(8 if STRONG.search(title) else 0)+(3 if GERMAN.search(title) else 0)+(2 if 'Inland' in source else 0)+(1 if 'Wirtschaft' in source else 0)
  out.append(dict(title=title,description=desc,source=source,url=link,published=dt.isoformat(),score=score))
 return out

def simplify_with_ai(items):
 key=os.environ.get('OPENAI_API_KEY')
 if not key:raise RuntimeError('OPENAI_API_KEY missing: cannot reliably rewrite to A1; no fake summaries published.')
 prompt={'model':os.getenv('OPENAI_MODEL','gpt-4.1-mini'),'temperature':0.2,'response_format':{'type':'json_object'},'messages':[{'role':'system','content':('You are a careful German A1 news educator. Only use facts explicitly in supplied headlines/descriptions. Do not invent facts, quotes or dates. Output JSON object {"articles":[{"id":0,"title":"...","de":"...","nl":"...","words":[{"de":"...","nl":"..."}],"question":"...","answers":["...","..."],"correct":0}]}. Exactly one entry for each supplied id, same order. de must be 3-4 very short A1 German sentences, title A1 German, nl faithful Dutch translation, 3 vocabulary items, simple German comprehension question with 2 German answers and zero-based correct index. Preserve names and numbers. Avoid claims not in source.')},{'role':'user','content':json.dumps([{'id':i,'title':x['title'],'description':x['description']} for i,x in enumerate(items)],ensure_ascii=False)}]}
 req=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(prompt).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'},method='POST')
 with urllib.request.urlopen(req,timeout=90) as r:result=json.load(r)
 generated=json.loads(result['choices'][0]['message']['content'])['articles']
 if len(generated)!=len(items):raise ValueError('Incorrect number of summaries')
 output=[]
 for i,(original,g) in enumerate(zip(items,generated)):
  if g.get('id')!=i or not all(isinstance(g.get(k),str) and g[k].strip() for k in ('title','de','nl','question')):raise ValueError('Invalid generated content')
  if not isinstance(g.get('words'),list) or len(g['words'])!=3 or not isinstance(g.get('answers'),list) or len(g['answers'])!=2 or g.get('correct') not in (0,1):raise ValueError('Invalid exercise')
  output.append({**original,**g})
 return output

def main():
 now=datetime.now(TZ)
 # Run at 07:00 Amsterdam, including DST, from hourly GitHub cron.
 if os.environ.get('GITHUB_ACTIONS') and now.hour!=7:
  print('Not 07:00 Amsterdam; skipping');return
 candidates=[]
 for source,url in FEEDS.items():
  try:candidates.extend(parse(source,url,now))
  except Exception as e:print('Feed unavailable:',source,str(e))
 unique={};
 for x in sorted(candidates,key=lambda x:(x['score'],x['published']),reverse=True):
  key=re.sub(r'\W+','',x['title'].lower())[:90]
  if key not in unique:unique[key]=x
 selected=list(unique.values())[:5]
 if len(selected)<5:
  print('Only',len(selected),'valid same-morning articles; preserving previous edition, no fabricated news');return
 articles=simplify_with_ai(selected)
 out={'date':now.date().isoformat(),'generated_at':now.isoformat(),'timezone':'Europe/Amsterdam','articles':articles}
 path=Path(__file__).parent/'data'/'daily-news.json';path.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 print('Saved 5 same-day articles:',path)
if __name__=='__main__':main()
