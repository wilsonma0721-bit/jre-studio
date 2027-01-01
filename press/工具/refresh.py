"""Incremental publisher for the complete bilingual HK press archive."""
from crawler import *
from collections import Counter
from pathlib import Path
import json,sys

root=Path(__file__).resolve().parents[1]
today=dt.datetime.now(HK).date()
def filejson(path,obj):
 atomic(root/path,json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')
def digest(r):
 return [r.get(f,'') for f in ('id','date','zh_title','en_title','zh_url','en_url','type','topics','zh_time','en_time')]
def publish():
 records=load_rows(root)
 assert len(records)>=12057,'Archive missing'
 prev=read_status()
 stored={dt.date.fromisoformat(r['date']) for r in records.values()}
 low=min(stored)
 # Reopen the latest dates to catch late releases. Do not infer dates from P numbers.
 retry={dt.date.fromisoformat(s) for s in prev.get('missing',[])}
 days={low+dt.timedelta(i) for i in range((today-low).days+1)}
 queue=sorted((days-stored)|{today,today-dt.timedelta(1)}|retry)
 if len(queue)>12:queue=queue[:10]+queue[-2:]
 bad=[];ok=[];oldn=len(records)
 with tempfile.TemporaryDirectory() as td, ThreadPoolExecutor(4) as pool:
  dl=Downloader(Path(td),.37)
  for d in queue:
   ds=str(d)
   try:
    indices={l:dl.get_index(d,l) for l in ['zh','en']}
    prevrows=[v for v in records.values() if v['date']==ds]
    # Use the language-specific publication dates when comparing the two directories.
    same=all({v[l+'_url'] for v in records.values() if v[l+'_date']==ds}==set(indices[l]) for l in indices)
    if not same or not prevrows or os.environ.get('RECHECK')=='1':
     data=read_day(d,dl,{},pool)
     if not data:raise ValueError('未有可歸檔的公報')
     save_day(root,records,d,data)
     print(ds,'refreshed',len(data),flush=True)
    else:print(ds,'unchanged',flush=True)
    ok.append(ds)
   except Exception as exc:
    print('::warning::',ds,str(exc)[:240],flush=True);bad.append(ds)
 if not ok:raise RuntimeError('未有成功核對的日期，保留上次已發布版本')
 for lang in ('zh','en'):
  refs=[v[lang+'_url'] for v in records.values() if v[lang+'_url']]
  if len(refs)!=len(set(refs)):raise RuntimeError('Duplicate '+lang+' release. Retaining last deployment.')
 for r in records.values():
  f=root/r['path']
  if not f.is_file():raise ValueError('Missing article '+r['id'])
 rows=write_index(root,records)
 assert len(rows)>=oldn
 latest=rows[0]['date']
 missing=sorted((set(bad)|set(prev.get('missing',[]))|{str(x) for x in days if x not in stored})-set(ok))
 status=dict(checked=dt.datetime.now(HK).isoformat(timespec='minutes'),latest=latest,count=len(rows),years=dict(sorted(Counter(v['date'][:4] for v in rows).items())),missing=missing)
 filejson('status.json',status)
 # Keep a small publication feed so the JRE app need not duplicate the large archive.
 recent=[digest(r) for r in rows if r['date']>=str(today-dt.timedelta(93))]
 filejson('recent.json',dict(status=status,items=recent,source='香港特區政府新聞公報 · https://www.info.gov.hk/gia/general/ctoday.htm · 原資料的知識產權屬香港特區政府及有關機構。'))
 print('Summary',len(rows),len(rows)-oldn,'new',len(recent),'recent',status)
 if os.environ.get('GITHUB_OUTPUT'):
  with open(os.environ['GITHUB_OUTPUT'],'a') as out:print('partial='+str(bool(missing)).lower(),file=out)
def read_status():
 p=root/'status.json'
 return json.loads(p.read_text()) if p.exists() else {}
if __name__=='__main__':publish()
