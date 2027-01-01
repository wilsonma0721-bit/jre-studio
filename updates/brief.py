"""Generate the small home feed and stable backup links, independently of the browser."""
from sync import *
from archive import kind
def quality(r):
 s=r['t']
 if r['id'].startswith('L') and '《' not in s:return -5
 if re.search('泳灘等級|水質|任命|委任|致辭|開幕|致詞|會見傳媒|紅旗|拘捕|檢獲|酒駕|意外|懸掛|失蹤|嘉許|警告|暫停營業|投票結果|核准紀錄|會議議程|委員會文件|新聞公報|天氣|判刑|演辭|談話|新年賀詞|休館',s) or r.get('tags')==['其他']:return -5
 if r['k']==4 and r['id'].startswith('Q'):return 6
 if r['k']==0:
  return 7 if re.search('諮詢|政策|法案|制度|立法會.{1,4}題|改革|推出|試驗|目標|試行|措施|建議|優化|開展|計劃|公布|提供|調整|擴展|推行|報告|策略|數據|開支|服務|土地|工程|充電站|資助',s) else 0
 return 4
def build():
 st=read(OUT/'sources.json',{});docs=read(OUT/'manifest.json',{})
 files=read(BASE/'archive/files.json',{})
 notes=read(BASE/'updates/confirmed.json',{})
 refs={}
 for url,r in docs.items():
  if url in files:refs[url]=[files[url]['file'],files[url]['pages'],files[url]['raw']]
  elif r['k'] in ('official','legco'):refs[url]=['private',r['k']+'/'+r['key']+'.md',url in notes]
  elif r['k']=='reading':refs[url]=['note',r.get('summary','')]
 write(OUT/'paths.json',refs)
 rows=[r for i in range(5) for r in read(OUT/('source'+str(i)+'.json'),[])]
 rows.sort(key=lambda r:(r['d'],quality(r),r['id']),reverse=True)
 pick=[];seen=set()
 for r in rows:
  if quality(r)<4 or r['tags'][0] in seen or len(r['d'])<10:continue
  pick.append(r);seen.add(r['tags'][0])
  if len(pick)>=10:break
 count={}
 for obj in files.values():
  k=obj['file'].split('/')[0];count[k]=count.get(k,0)+1
 pending=read(BASE/'archive/retry.json',[])
 write(OUT/'brief.json',dict(retries=len(pending),sources=st,chosen=pick,backups=count,private=len(notes),generated=now))
 print('Brief:',len(rows),'items,',len(pick),'ideas.',count)
if __name__=='__main__':
 build()
 status=read(OUT/'sources.json',{})
 retry=read(BASE/'archive/retry.json',[])
 issues=[n for n in NAMES if status[n].get('errors')]
 if issues:print('::warning::保留上次可用的索引，待重試來源為'+'、'.join(issues))
 if retry:print('::warning::待重試的備份共 '+str(len(retry))+' 份，詳情見 archive/retry.json')
 if os.getenv('GITHUB_STEP_SUMMARY'):
  with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as out:
   print('## 資料來源核對結果\n\n|來源|索引數量|上次完整核對（香港）|狀態|\n|---|---:|---|---|',file=out)
   for n in NAMES:
    v=status[n]
    print('|',n,'|',v['count'],'|',v.get('success','')[:16].replace('T',' '),'|','待重試' if n in issues else '正常','|',file=out)
   print('\n待重試的文件共',len(retry),'份。個別來源失敗會保留舊資料，下一輪重新核對。',file=out)
