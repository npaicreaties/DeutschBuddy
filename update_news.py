import json, re, html, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from email.utils import parsedate_to_datetime
from zoneinfo import ZoneInfo
TZ=ZoneInfo('Europe/Amsterdam')
FEEDS={'Tagesschau Duitsland':'https://www.tagesschau.de/inland/index~rss2.xml','Tagesschau Economie':'https://www.tagesschau.de/wirtschaft/index~rss2.xml','Tagesschau Buitenland':'https://www.tagesschau.de/ausland/index~rss2.xml','Deutschlandfunk':'https://www.deutschlandfunk.de/die-nachrichten.353.de.rss','ZDFheute':'https://www.zdfheute.de/rss/zdf/nachrichten'}
PAT=re.compile(r'deutsch|bundes|berlin|europa|ukraine|niederlande|wirtschaft|energie|bahn|merz|industrie|zoll|nato|usa|china|russland|frankreich',re.I)
def clean(s):return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s or ''))).strip()
def main():
 now=datetime.now(TZ);items=[];seen=set()
 for source,url in FEEDS.items():
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'DeutschBuddyPersonalReader/1.0'})
   with urllib.request.urlopen(req,timeout=20) as response:root=ET.fromstring(response.read(2500000))
   for entry in root.findall('.//item'):
    title=clean(entry.findtext('title'));desc=clean(entry.findtext('description'))[:550];link=(entry.findtext('link') or '').strip()
    try:published=parsedate_to_datetime(entry.findtext('pubDate')).astimezone(TZ)
    except (ValueError,TypeError):continue
    if not link.startswith('https://') or not title or link in seen or not PAT.search(title+' '+desc):continue
    if (now-published).total_seconds()<0 or (now-published).total_seconds()>172800:continue
    seen.add(link);items.append({'title':title,'description':desc,'url':link,'source':source,'published':published.isoformat()})
  except Exception as e:print(source,'niet bereikbaar:',e)
 items.sort(key=lambda x:x['published'],reverse=True)
 path=Path(__file__).parent/'data'/'news.json';path.write_text(json.dumps({'updated_at':now.isoformat(),'articles':items[:100]},ensure_ascii=False,indent=2),encoding='utf-8')
 print('Beschikbare artikelen:',len(items[:100]))
if __name__=='__main__':main()
