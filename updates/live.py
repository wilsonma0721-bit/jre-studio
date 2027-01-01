"""Live verification is a separate job from collection and Pages deployment."""
import json,os,time,sys
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
def verify(origin,commit):
 def fetch(path):
  with urlopen(Request(origin+path+'?check='+commit,headers={'User-Agent':'JRE-Publish-Check/1.0','Cache-Control':'no-cache'}),timeout=12) as response:
   if response.headers.get('X-JRE-Source')=='cloudflare-backup':raise ValueError('serving emergency copy')
   return json.load(response)
 if fetch('version.json')['commit']!=commit:raise ValueError('previous deployment still cached')
 status=fetch('press/status.json')
 brief=fetch('current/brief.json')
 if brief['sources']['政府公報']['feed']!=status or not brief['chosen'] or len(brief['sources'])!=5:
  raise ValueError('mixed releases')
 return origin+' · '+commit[:9]+' · '+str(status['count'])+' articles · '+brief['generated']
def main():
 commit=sys.argv[1]
 sites=['https://wilsonma0721-bit.github.io/jre-studio/','https://jre-wilson.pages.dev/']
 for wait in (0,8,12,15,20,30,45,60,60):
  time.sleep(wait)
  with ThreadPoolExecutor(2) as pool:
   tasks={s:pool.submit(verify,s,commit) for s in sites}
   for s,task in tasks.items():
    try:print('LIVE',task.result(),flush=True);sites.remove(s)
    except Exception as err:print(s,str(err)[:100],flush=True)
  if not sites:return
 raise RuntimeError('Published, but not verified at '+', '.join(sites))
if __name__=='__main__':main()
