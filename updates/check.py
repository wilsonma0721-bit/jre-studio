"""Validate both repositories before committing, without making any network requests."""
import json,hashlib,base64,gzip,sys,re
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def check(test,message):
 if not test:raise ValueError(message)
def digest(p,expected):
 check(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==expected,'Missing or changed file '+str(p))
def main():
 private=(ROOT/'PRIVATE').exists()
 ledger=read("archive/files.json")
 pending=read("archive/retry.json")
 check(len(ledger)>=(154 if private else 404),'Unexpected archive shrinkage')
 for url,d in ledger.items():
  f=ROOT/'archive'/d['file']
  check(f.resolve().is_relative_to((ROOT/'archive').resolve()),'Invalid backup path')
  check((d['file'].split('/')[0] in ['legco','official'])==private,'Check archive visibility')
  digest(f,d['md'])
  if d['raw']:digest(f.with_suffix('.pdf'),d['digest'])
 print('Verified archived documents:',len(ledger),'retries:',len(pending))
 if pending:print('::warning::Some source documents need another attempt. See archive/retry.json')
 if private:return
 check(not (ROOT/'archive/legco').exists() and not (ROOT/'archive/official').exists(),'Private material in public tree')
 press=ROOT/'press'; status=read('press/status.json')
 months=defaultdict(set);seen=set()
 with (press/'公報索引.jsonl').open(encoding='utf8') as f:
  for line in f:
   row=json.loads(line)
   check(row['id'] not in seen and row['path'].startswith('公報/'),'Invalid press index')
   digest(press/row['path'],row['sha256'])
   months[row['date'][:7]].add(row['id']);seen.add(row['id'])
 check(len(seen)==status['count'] and len(seen)>=12068,'Press count mismatch')
 for month,keys in months.items():
  cache=(press/'工具/閱讀快取'/(month+'.js')).read_text(encoding='utf-8')
  payload=cache.split('"')[3]
  articles=json.loads(gzip.decompress(base64.b64decode(payload,validate=True)))
  check(keys==set(articles),'Missing month cache '+month)
  check(all(len(pair)==2 and any(pair) for pair in articles.values()),'Empty article')
 brief=read('current/brief.json')
 check(brief['sources']==read('current/sources.json'),'Stale source status')
 check(brief['sources']['政府公報']['feed']==status,'Stale press status')
 ids=set()
 for i,n in enumerate(['政府公報','施政報告','財政預算案','審計署','立法會']):
  data=read('current/source%d.json'%i)
  check(len(data)==brief['sources'][n]['count'] and data,'Source count mismatch for '+n)
  for row in data:
   check(row['id'] not in ids and row['k']==i and row['u'].startswith('https://'),'Invalid source row')
   ids.add(row['id'])
   if i==0:check(row['id'] in seen,'Missing press id')
 check(all(i['id'] in ids for i in brief['chosen']),'Unlinked exercise')
 paths=read('current/paths.json')
 problems={url for url,_ in pending}
 for url,meta in read('current/manifest.json').items():
  if meta['k'] in ('audit','policy','budget'):
   check((url in ledger and paths[url][0]==ledger[url]['file']) or url in problems,'Untracked missing document')
  if meta['k'] in ('official','legco'):
   check(paths[url][0]=='private','Private source incorrectly linked')
 print('Verified articles:',len(seen),'monthly bundles:',len(months),'study links:',len(ids))
if __name__=='__main__':main()
