"""Single-writer static feed pipeline. Python 3.11+, standard library only."""
import argparse, datetime as dt, hashlib, html, json, re, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'/'items.json'
SEED=ROOT/'data'/'seed.json'

def load(p): return json.loads(p.read_text(encoding='utf-8'))
def clean(s): return ' '.join(html.unescape(re.sub(r'<[^>]+>',' ',s or '')).split())
def canonical(url):
    p=urllib.parse.urlsplit(url); q=urllib.parse.parse_qsl(p.query,keep_blank_values=True)
    return urllib.parse.urlunsplit((p.scheme.lower(),p.netloc.lower(),p.path.rstrip('/') or '/',urllib.parse.urlencode([(k,v) for k,v in q if not k.startswith('utm_') and k not in ('trk','linkId')]),''))
def identify(i): return hashlib.sha256(canonical(i['url']).encode()).hexdigest()[:20]
def merge(old,new):
    out={identify(i):dict(i,id=identify(i)) for i in old}
    for i in new:
        k=identify(i); prior=out.get(k,{})
        # Keep curated study material and notes when refreshing source metadata.
        out[k]={**prior,**{a:b for a,b in i.items() if b not in ('',None,[])},'id':k}
    return sorted(out.values(),key=lambda i:(i.get('date',''),i['id']),reverse=True)
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'PersonalIntelligenceHub/0.1 (personal reading aggregator)'})
    with urllib.request.urlopen(req,timeout=25) as res: return res.read()
def date(s):
    from email.utils import parsedate_to_datetime
    if not s:return ''
    try:return parsedate_to_datetime(s).date().isoformat()
    except (ValueError,TypeError):return s[:10] if re.match(r'^\d{4}-\d{2}-\d{2}',s) else ''
def record(s,title,url,d):
    return dict(source=s['name'],category=s['category'],title=clean(title),url=url,date=d,priority='普通')
def parse_feed(s,raw):
    root=ET.fromstring(raw); results=[]
    for x in root.iter():
        if x.tag.split('}')[-1] not in ('item','entry'):continue
        fields={y.tag.split('}')[-1]:y for y in x}; title=fields.get('title'); link=fields.get('link');
        if title is None or link is None:continue
        url=link.get('href') or link.text or ''
        if not url.startswith('https://'):continue
        d=next((fields[k].text for k in ('pubDate','published','updated') if k in fields),'')
        results.append(record(s,title.text,url,date(d)))
    return results

def parse_ofac(s,raw):
    from html.parser import HTMLParser
    class Links(HTMLParser):
        def __init__(self):super().__init__();self.href=None;self.buf=[];self.items=[]
        def handle_starttag(self,t,a):
            if t=='a':
                u=dict(a).get('href',''); self.href=u if re.search(r'/recent-actions/\d{8}$',u) else None;self.buf=[]
        def handle_data(self,d):
            if self.href:self.buf.append(d)
        def handle_endtag(self,t):
            if t=='a' and self.href:
                d=self.href[-8:];title=clean(' '.join(self.buf))
                if title:self.items.append(record(s,title,urllib.parse.urljoin(s['url'],self.href),f'{d[:4]}-{d[4:6]}-{d[6:]}'))
                self.href=None
    p=Links();p.feed(raw.decode('utf-8',errors='replace'));return p.items

def parse(s,raw):
    if s['kind']=='feed':return parse_feed(s,raw)
    if s['kind']=='ofac':return parse_ofac(s,raw)
    if s['kind']=='federal_register':
        return [record(s,r['title'],r['html_url'],r.get('publication_date','')) for r in json.loads(raw)['results'] if r.get('html_url')]
    raise ValueError('unknown adapter')
def render(items,sources,status,updated,mode):
    payload=json.dumps(dict(items=items,sources=sources,status=status,updated=updated,mode=mode),ensure_ascii=False).replace('<','\\u003c')
    text=(ROOT/'site'/'template.html').read_text(encoding='utf-8').replace('__PAYLOAD__',payload)
    (ROOT/'site'/'index.html').write_text(text,encoding='utf-8')
def main():
    p=argparse.ArgumentParser();p.add_argument('--seed-only',action='store_true');a=p.parse_args();sources=load(ROOT/'sources.json');old=load(DATA) if DATA.exists() else load(SEED);status={};new=[]
    if not a.seed_only:
        for s in sources:
            if s['kind']=='manual':status[s['id']]={'state':'MANUAL'};continue
            try:
                rows=parse(s,get(s['url']))
                if not rows:raise ValueError('No parsed entries; inspect upstream before interpreting as no updates')
                new.extend(rows);status[s['id']]={'state':'OK','count':len(rows)}
            except Exception as e:status[s['id']]={'state':'DEGRADED_SOURCE_GAP','error':str(e)[:160]}
    items=merge(old,new);mode='seed' if a.seed_only else 'collector';updated='2026-12-01（人工核验）' if a.seed_only else dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    DATA.write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');render(items,sources,status,updated,mode);print(json.dumps(status,ensure_ascii=False));print(f'{len(items)} items rendered')
if __name__=='__main__':main()
