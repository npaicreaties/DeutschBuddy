"""Publish verified German news for the current Dutch daytime edition."""
import os,json,re,html,urllib.request,xml.etree.ElementTree as ET
from datetime import datetime,time
from zoneinfo import ZoneInfo
from email.utils import parsedate_to_datetime
from pathlib import Path
TZ=ZoneInfo('Europe/Amsterdam')
FEEDS={'tagesschau Inland':'https://www.tagesschau.de/inland/index~rss2.xml','tagesschau Ausland':'https://www.tagesschau.de/ausland/index~rss2.xml','tagesschau Wirtschaft':'https://www.tagesschau.de/wirtschaft/index~rss2.xml','Deutschlandfunk':'https://www.deutschlandfunk.de/die-nachrichten.353.de.rss','ZDFheute':'https://www.zdfheute.de/rss/zdf/nachrichten'}
RELEVANT=re.compile(r'deutschland|deutsch|bundesregierung|bundestag|berlin|merz|europa|eu |nato|usa|ukraine|russland|china|frankreich|niederlande|wirtschaft|zoll|export|industrie|energie|bahn|grenze|brüssel|volkswagen',re.I)
def clean(s):return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',s or ''))).strip()
def get(url):
 req=urllib.request.Request(url,headers={'User-Agent':'DeutschBuddyNewsReader/1.0'})
 with urllib.request.urlopen(req,timeout=20) as f:return f.read(2000000)
def edition(now):
 if 7<=now.hour<12:return 'ochtend',0
 if 12<=now.hour<18:return 'middag',7
 if 18<=now.hour<24:return 'avond',12
 return None,None
def gather(now,start_hour,previous):
 out=[];seen={x['url'] for x in previous}
 for source,url in FEEDS.items():
  try:
   root=ET.fromstring(get(url))
   for item in root.findall('.//item'):
    title=clean(item.findtext('title'));desc=clean(item.findtext('description'))[:650];link=(item.findtext('link') or '').strip()
    try:dt=parsedate_to_datetime(item.findtext('pubDate')).astimezone(TZ)
    except (ValueError,TypeError):continue
    if not title or not link.startswith('https://') or link in seen or dt.date()!=now.date() or dt.hour<start_hour or dt>now:continue
    if not RELEVANT.search(title+' '+desc):continue
    seen.add(link)
    score=(6 if RELEVANT.search(title) else 0)+(2 if source=='tagesschau Inland' else 0)
    out.append(dict(title=title,description=desc,source=source,url=link,published=dt.isoformat(),score=score))
  except Exception as e:print('Feed failed',source,str(e))
 return sorted(out,key=lambda a:(a['score'],a['published']),reverse=True)[:5]
def rewrite(items):
 key=os.environ.get('OPENAI_API_KEY')
 if not key:raise RuntimeError('Configure OPENAI_API_KEY as a GitHub Actions repository secret')
 prompt={'model':os.getenv('OPENAI_MODEL','gpt-4.1-mini'),'temperature':0.1,'response_format':{'type':'json_object'},'messages':[{'role':'system','content':'Write faithful very simple A1 German news from ONLY the supplied source title and excerpt. No invented facts. Return JSON {"articles":[{"id":0,"title":"...","de":"...","nl":"...","words":[{"de":"...","nl":"..."}],"question":"...","answers":["...","..."],"correct":0}]}. Exactly one per supplied id, in same order. German de 3 short simple sentences; nl Dutch translation; 3 German/Dutch vocabulary pairs; simple comprehension question with two German answers and zero-based correct index.'},{'role':'user','content':json.dumps([{'id':i,'title':a['title'],'description':a['description']} for i,a in enumerate(items)],ensure_ascii=False)}]}
 req=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(prompt).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'},method='POST')
 with urllib.request.urlopen(req,timeout=90) as r:result=json.load(r)
 generated=json.loads(result['choices'][0]['message']['content'])['articles']
 if len(generated)!=len(items):raise ValueError('AI returned incorrect article count')
 out=[]
 for i,(a,g) in enumerate(zip(items,generated)):
  if g.get('id')!=i or any(not isinstance(g.get(k),str) or not g[k] for k in ('title','de','nl','question')) or len(g.get('words',[]))!=3 or len(g.get('answers',[]))!=2 or g.get('correct') not in (0,1):raise ValueError('Invalid generated article')
  out.append({**a,**g})
 return out
def main():
 now=datetime.now(TZ);slot,hour=edition(now)
 if os.getenv('GITHUB_ACTIONS') and (now.hour not in (7,12,18) or now.minute>40):print('Not publication time');return
 if not slot:print('Night: no edition');return
 path=Path(__file__).parent/'data'/'daily-news.json'
 try:data=json.loads(path.read_text())
 except (OSError,ValueError):data={}
 if data.get('date')!=now.date().isoformat():data={'date':now.date().isoformat(),'timezone':'Europe/Amsterdam','editions':{}}
 editions=data.setdefault('editions',{})
 if slot in editions and len(editions[slot].get('articles',[]))==5:print('Edition already complete');return
 used=[a for name,edition_data in editions.items() if name!=slot for a in edition_data.get('articles',[])]
 items=gather(now,hour,used)
 if not items:print('No eligible fresh articles yet; keeping existing editions');return
 articles=rewrite(items)
 editions[slot]={'updated_at':now.isoformat(),'articles':articles,'note':'Only articles published in this daypart. Fewer than five means insufficient eligible source stories.'}
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
 print('Saved',slot,len(articles),'new articles')
if __name__=='__main__':main()
