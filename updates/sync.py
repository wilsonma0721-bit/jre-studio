"""Incremental Hong Kong public-source collector. Only Python's standard library."""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urljoin,urlsplit,urlencode
from email.utils import parsedate_to_datetime
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib,html,io,json,os,re,sys,time,zipfile
import xml.etree.ElementTree as ET
import ssl,subprocess

BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'current'
HK=dt.timezone(dt.timedelta(hours=8))
today=dt.datetime.now(HK).date()
now=dt.datetime.now(HK).isoformat(timespec='minutes')
ONE=dt.timedelta(days=1)
NEWS='https://www.info.gov.hk/gia/'
LEG='https://www.legco.gov.hk/'
AUD='https://www.aud.gov.hk/chi/pubpr_arpt/'
PA='https://www.policyaddress.gov.hk/'
BUD='https://www.budget.gov.hk/'
META='https://app.legco.gov.hk/OpenData/HansardDB/'
NAMES=['政府公報','施政報告','財政預算案','審計署','立法會']
TOPICS={
 '房屋供應':'房屋|房委會|公屋|樓宇|房協|置業|租金|房地產|過渡屋|簡樸房|劏房|房價|樓價|屋邨|住屋|housing',
 '照顧者支援':'照顧者|護老|長者|安老|殘疾|社福|扶貧|照護|護理院|社會福利|院舍|暫託|carer',
 '環境減廢':'廚餘|回收|廢物|減廢|循環經濟|環保|減碳|排放|廢膠|垃圾|污染|氣候|能源|碳中和|recycling',
 '交通能源':'充電|電動車|交通|巴士|鐵路|小巴|港鐵|的士|網約車|運輸|停車場|道路安全|泊車|transport',
 '青年就業':'青年|就業|人才|人力|勞工|勞動力|最低工資|實習|職訓|僱員|招聘|僱傭|employment',
 '旅遊盛事':'旅遊|旅客|遊客|訪港|文化體育|盛事|零售|餐飲|郵輪|會展|文旅|tourism',
 '中小企融資':'中小企|中小企業|融資|信貸|貸款|創業|創科企業|sme[s ]',
 '數碼共融':'數碼共融|數碼化|數字化|數碼轉型|數字轉型|人工智能|智慧城市|數字政府|數據安全|個人資料|私隱|人工智慧|智能手機|數碼政府|數字政策|創科|電子政務',
 '醫療健康':'醫療|醫院|基層健康|衞生|衛生|看病|病人|醫生|疫苗|醫管局|醫藥|牙科|專科|癌症|healthcare',
 '教育家庭':'教育|入學|學校|小學|大學|學額|學生|中學|幼稚園|託兒|家庭|生育|幼兒|兒童',
 '公共財政':'財政|預算案|開支|稅務|稅收|免稅|稅制|費用|撥款|發債|政府帳目|審計|公共資源|預算|budget',
 '經濟發展':'經濟|消費|貿易|金融|保險|證券|銀行|創新科技|虛擬資產|大灣區|投資|上市|進出口|航運|物流|產業|出口',
 '土地基建':'土地|基建|北部都會區|北都|發展區|填海|新發展|城市規劃|工程項目|收地|重建',
 '治理及安全':'監管|公共行政|申訴|執法|詐騙|反詐|消防|防火|防災|公共安全|防騙|公務員|監察|廉政|法治|司法|問責|行政管理'}
def topics(s):
 return [t for t,p in TOPICS.items() if re.search(p,s,re.I)][:4] or ['其他']
def clean(s):
 return ' '.join(html.unescape(re.sub(r'<[^>]+>',' ',s)).translate(dict.fromkeys(map(ord,'\u200b\ufeff\u200c\u200d'))).split())
def valid(url):
 u=urlsplit(url);return u.scheme=='https' and u.hostname in {'www.legco.gov.hk','app.legco.gov.hk','www.info.gov.hk','www.budget.gov.hk','www.policyaddress.gov.hk','www.aud.gov.hk','app.data.gov.hk','wilsonma0721-bit.github.io','raw.githubusercontent.com'} and not u.username
def fetch(url,tries=2,timeout=12):
 if not valid(url):raise ValueError('invalid source')
 for i in range(tries):
  try:
   with urlopen(Request(url,headers={'User-Agent':'JREStudyRoom/2.0 (educational public archive)'}),timeout=timeout) as f:
    if not valid(f.url):raise ValueError('unexpected redirect')
    data=f.read(32000001)
    if not data or len(data)>32000000:raise ValueError('invalid response size')
    return data
  except Exception as e:
   if i==tries-1 or getattr(e,'code',0) in (403,404):raise
   time.sleep(2**(i+1))
def page(url):
 raw=fetch(url)
 try:return raw.decode('utf-8-sig')
 except UnicodeError:return raw.decode('big5hkscs')
def read(p,default):
 return json.loads(p.read_text('utf8')) if p.exists() else default
def write(p,val):
 data=json.dumps(val,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n'
 if p.exists() and p.read_text('utf8')==data:return
 p.parent.mkdir(parents=True,exist_ok=True)
 tmp=p.with_suffix('.tmp')
 tmp.write_text(data,encoding='utf8')
 tmp.replace(p)
def uid(s):return hashlib.sha256(s.encode()).hexdigest()[:18]
def record(k,d,t,url,note='',context='',code=None):
 if not valid(url) or not t.strip():raise ValueError('bad record')
 return dict(id=code or uid(str(k)+' '+url+' '+t),k=k,d=d,t=t.strip()[:250],u=url,n=note[:260],tags=topics(t+' '+context))
def stamp(x):return parsedate_to_datetime(x).astimezone(HK).isoformat(timespec='seconds')

def press(meta):
 url='./press/'
 data=read(BASE/'press/recent.json',{})
 st=data['status'];rows=[]
 for id_,d,zh,en,u,v,kind,ts,*_ in data['items']:
  if not re.fullmatch(r'P\d+',id_):continue
  r=record(0,d,zh or en,u or v,kind,zh or en,id_)
  r.update(et=en,e=v,reader=url+'?id='+id_)
  rows.append(r)
 if not rows or len(rows)!=len(data['items']) or st['count']<len(rows):raise ValueError('incomplete press feed')
 meta['feed']=st
 stale=bool(os.getenv('PRESS_FAILED')) or (dt.datetime.now(HK)-dt.datetime.fromisoformat(st['checked'])).total_seconds()>32*3600
 return rows,(['waiting for press archive'] if stale or st.get('missing') else []),str(st['count'])+' 份已歸檔 · 公報庫核對 '+st['checked'][:16].replace('T',' ')

def anchors(s):
 return [(html.unescape(u),clean(v)) for u,v in re.findall(r'''<a\b[^>]*?href=["']([^"']+)["'][^>]*>(.*?)</a\s*>''',s,re.S|re.I)]
def home(k,year):
 return PA+str(year)+'/tc/policy.html' if k==1 else BUD+str(year)+'/chi/speech.html'
def annual(k):
 prefix=PA if k==1 else BUD
 reg=r'chapter[\d_]+\.html?' if k==1 else r'budget[\d_]+\.html?'
 def run(meta):
  s=page(prefix);rows=[]
  listed=[int(a) for a in re.findall(r'(?<!\d)(20\d\d)/(?:tc|chi)/',s) if 2026<=int(a)<=today.year]
  years={max(listed or [2026]),today.year}
  if today.month<4 and today.year>2026:years.add(today.year-1)
  seen=[];warnings=[]
  c=re.search(r'consultation(\d\d)/',s,re.I)
  if c:
   dest=prefix+'consultation'+c[1]+('/tc/index.html' if k==1 else '/chi/index.html')
   try:
    v=page(dest)
    if '諮詢' in v or '預算案' in v or '施政報告' in v:
     title='20'+c[1]+(' 年施政報告' if k==1 else '–'+str(int(c[1])+1)+' 年財政預算案')+' · 諮詢階段'
     rows.append(record(k,'20'+c[1],title,dest,'公眾諮詢 · 並非正式公布的措施'))
   except Exception:warnings.append('consultation')
  for year in sorted(years):
   index=home(k,year)
   try:s=page(index)
   except Exception as e:
    if getattr(e,'code',0)==404 and year==today.year and year not in listed:continue
    if year==today.year and year not in listed and year>2026 and ('404' in str(e)):continue
    raise
   docs={}
   for href,name in anchors(s):
    u=urljoin(index,href)
    if re.search('/'+reg+'$',u,re.I) and u.startswith(prefix+str(year)+'/') and name:docs.setdefault(u,name)
   if len(docs)<2:
    if year==today.year and year not in listed and year>2026 and ('consultation' in s or '404' in s or '未能' in s):continue
    raise ValueError('unexpected annual contents '+str(year))
   seen.append(str(year))
   if k==1:
    for href,name in anchors(s):
     u=urljoin(index,href)
     if re.search(r'policy-(?:annex|full)_tc\.pdf',u):
      rows.append(record(k,str(year),str(year)+' 施政報告 · '+('指定項目指標' if 'annex' in u else '全文'),u,'官方 PDF'))
    try:
     aux=urljoin(index,'supplement.html')
     for href,name in anchors(page(aux)):
      u=urljoin(aux,href)
      if re.search(r'supplement-[\w-]+_tc\.pdf$',u) and name:
       rows.append(record(k,str(year),str(year)+' 附篇 · '+name,u,'附篇 · 官方 PDF'))
    except Exception:warnings.append('supplement '+str(year))
   for u,title in docs.items():
    rows.append(record(k,str(year),str(year)+' · '+title,u,('施政報告分章' if k==1 else '財政預算案演辭')))
  if not seen:raise ValueError('no annual contents')
  return rows,warnings,'正式文件更新至 '+max(seen)+' 年'+(' · 另有諮詢' if c else '')
 return run
def audit(meta):
 listing=page(AUD+'rpt.htm')
 ids=sorted(set(map(int,re.findall(r'rpt_(\d+)\.htm',listing))),reverse=True)
 if not ids or ids[0]<87:raise ValueError('audit contents')
 rows=[]
 for n in ids:
  if n<max(86,meta.get('number',87)-1):continue
  u=AUD+'rpt_'+str(n)+'.htm';s=page(u)
  m=re.search('subtitle[^>]*>(.*?)</h6>',s,re.S)
  when=clean(m[1]) if m else ''
  m=re.search(r'([二零一三四五六七八九〇]{4})年(.*?)月',when)
  if not m:raise ValueError('unknown audit date')
  y=m[1].translate(str.maketrans('〇零一二三四五六七八九','00123456789'))
  month=['一','二','三','四','五','六','七','八','九','十','十一','十二'].index(m[2])+1
  start=len(rows)
  for tr in re.findall('<tr.*?>(.*?)</tr>',s,re.S|re.I):
   cells=[clean(x) for x in re.findall('<td.*?>(.*?)</td>',tr,re.I|re.S)]
   for path,_ in anchors(tr):
    if not re.search(r'c\d+ch\d+\.pdf$',path) or len(cells)<2:continue
    r=record(3,y+f'-{month:02}',cells[1],urljoin(u,path),'審計署第 '+str(n)+' 號 · 第 '+cells[0]+' 章')
    for p,_ in anchors(tr):
     if 'sum.pdf' in p:r['summary']=urljoin(u,p)
    rows.append(r)
  if len(rows)==start:raise ValueError('empty audit chapters')
 meta['number']=ids[0]
 return rows,[],'第 '+str(ids[0])+' 號報告書'
FEEDS=['ccounmtg','cfc','cbriefs','cpanels','cresearch_publications','cbc','cpac','chc','cpolicy_pulse','cbills']
def read_questions(url):
 # The API can omit its intermediate certificate. The macOS system TLS client
 # can obtain missing intermediates on certificate rotation. Always verify HTTPS.
 if urlsplit(url).hostname!='app.legco.gov.hk' or not valid(url):raise ValueError('invalid question endpoint')
 if sys.platform=='darwin':
  try:
   b=subprocess.run(['/usr/bin/curl','-q','--fail','--silent','--show-error',
      '--proto','=https','--max-time','12','--max-filesize','32000000',
      '-A','JREStudyRoom/2.0 (educational public archive)',url],
      capture_output=True,check=True,timeout=14).stdout
   if b and len(b)<32000001 and b.lstrip().startswith(b'{'):return b
  except (OSError,subprocess.SubprocessError) as exc:print('Trying verified Python TLS for questions:',type(exc).__name__)
 # Issuer of *.legco.gov.hk from https://www1.ecert.gov.hk/root/ecert_ssl_ca_3-17.crt
 # Require a complete chain to a root already trusted by the operating system.
 ctx=ssl.create_default_context()
 ctx.verify_flags &= ~getattr(ssl,'VERIFY_X509_PARTIAL_CHAIN',0)
 ctx.load_verify_locations(cafile=str(BASE/'updates/hongkong-post-intermediate.pem'))
 req=Request(url,headers={'User-Agent':'JREStudyRoom/2.0 (educational public archive)'})
 with urlopen(req,timeout=10,context=ctx) as resp:
  if not valid(resp.url):raise ValueError('unexpected API redirect')
  b=resp.read(32000001)
  if not b or len(b)>32000000:raise ValueError('question data size')
  return b

def legco(meta):
 # OData and RSS sometimes fail simultaneously. Limit a full round to about a minute.
 started=time.monotonic()
 def request(url):
  if time.monotonic()-started>=50:raise TimeoutError('source time budget')
  return fetch(url,tries=1,timeout=9)

 rows=[];warnings=[]
 # A rolling query also captures records that were released several weeks later.
 start=min(today-dt.timedelta(days=120),dt.date.fromisoformat(meta.get('cursor',str(today)))-dt.timedelta(40))
 try:
  for skip in range(0,6000,500):
   url=META+'Questions?'+urlencode({'$filter':"MeetingDate ge datetime'"+str(start)+"T00:00:00' and HansardType eq 'Chinese'",'$top':500,'$skip':skip,'$orderby':'MeetingDate desc,RundownID desc'})
   if time.monotonic()-started>=45:raise TimeoutError('question feed time budget')
   data=json.loads(read_questions(url))['value']
   for r in data:
    t=clean(r['Subject']);u=r['HansardFileURL']
    if not valid(u) or not t:continue
    kind={'Written':'書面質詢','Oral':'口頭質詢'}.get(r.get('QuestionType'),'質詢')
    rows.append(record(4,r['MeetingDate'][:10],t,u,kind+' · '+r['Speaker']+' · 會議過程正式紀錄',code='Q'+str(r['RundownID'])))
   if len(data)<500:break
  if rows:meta['cursor']=str(today)
  elif today.month not in (8,9):warnings.append('Questions empty')
 except Exception as e:warnings.append('Questions: '+str(e)[:90])
 def read_feed(feed):
  try:
   s=ET.fromstring(request(LEG+'tc/rss/'+feed+'.xml'))
   if s.find('channel') is None:raise ValueError('invalid RSS')
   found=[]
   for item in s.findall('channel/item'):
    u=item.findtext('link','').replace('http://','https://')
    if not valid(u) or urlsplit(u).hostname!='www.legco.gov.hk':continue
    t=clean(item.findtext('title',''))
    desc=clean(item.findtext('description',''))[:350]
    spec=re.search(r'《[^》]{3,65}》',desc)
    if spec and spec[0] not in t:t+=' · '+spec[0]
    dtstr=stamp(item.findtext('pubDate'))[:10]
    found.append(record(4,dtstr,t,u,'文件上架 · '+u.split('/')[-1][:62],desc,code='L'+uid(u)))
   return found,None
  except Exception as e:return [],feed+' '+str(e)[:70]
 with ThreadPoolExecutor(3) as pool:
  for found,err in pool.map(read_feed,FEEDS):
   rows.extend(found)
   if err:warnings.append(err)
 print('LegCo:',len(rows),'records;',len(warnings),'warnings;',round(time.monotonic()-started,1),'s',flush=True)
 for msg in warnings:print('LegCo issue:',msg,flush=True)
 if not rows:raise ValueError('no LegCo data. '+' / '.join(warnings[:2]))
 return rows,warnings,'立法會開放數據及十組文件 RSS'

def probe_legco(path):
 meta=read(OUT/'sources.json',{}).get(NAMES[4],{})
 try:
  rows,issues,msg=legco(meta)
  write(Path(path),dict(rows=rows,errors=issues,note=msg,cursor=meta.get('cursor'),day=str(today)))
 except Exception as exc:
  print('::warning::First LegCo check unavailable. Will retry on the main runner.',exc,flush=True)
  write(Path(path),{})
def synced_legco(meta):
 # The read-only probe never writes directly to the site. Retry if its result is incomplete.
 backup=read(Path(os.getenv('LEGCO_PROBE',str(BASE/'.probe/legco.json'))),{})
 rows=backup.get('rows',[])
 if not rows or backup.get('day')!=str(today) or not all(
  r.get('k')==4 and valid(r['u']) and urlsplit(r['u']).hostname=='www.legco.gov.hk' and
  re.fullmatch(r'(Q[0-9]+|L[0-9a-f]{18})',r['id']) and r['t'] and r['tags'] for r in rows):
  return legco(meta)
 if backup.get('cursor'):meta['cursor']=backup['cursor']
 if not backup['errors']:
  print('Using verified LegCo probe',len(rows))
  return rows,[],backup['note']
 try:
  extra,issues,note=legco(meta)
  # If one machine recovered the exact feeds missed by the other, use both.
  bad={e.split(':')[0].split()[0] for e in backup['errors']}
  return rows+extra,[e for e in issues if e.split(':')[0].split()[0] in bad],note
 except Exception:return rows,backup['errors'],backup['note']

def run():
 previous=read(OUT/'sources.json',{})
 allitems={}
 status={}
 for k,fn in enumerate([press,annual(1),annual(2),audit,synced_legco]):
  name=NAMES[k];meta=previous.get(name,{})
  items=read(OUT/('source'+str(k)+'.json'),[])
  index={r['id']:r for r in items}
  try:
   batch,issues,msg=fn(meta)
   if not batch:raise ValueError('empty')
   if k==0:index={}
   for r in batch:
    if r['id'] in index:r['first']=index[r['id']].get('first',str(today))
    else:r['first']=str(today)
    index[r['id']]=r
   if not issues:meta['success']=now
   meta.update(note=msg,errors=issues[:4])
   write(OUT/('source'+str(k)+'.json'),sorted(index.values(),key=lambda x:x['id']))
  except Exception as e:
   meta.update(errors=[str(e)[:90]])
  meta.update(attempt=now,count=len(index))
  status[name]=meta;allitems.update(index)
  print(name,meta,flush=True)
 if not allitems:raise RuntimeError('all sources unavailable')
 write(OUT/'sources.json',status)
 print('Completed',len(allitems))
 return status,allitems
if __name__=='__main__':
 if len(sys.argv)==3 and sys.argv[1]=='--legco':probe_legco(sys.argv[2])
 else:run()

