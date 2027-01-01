// The only upstream is the public Pages build of this repo. No Git or CF key at runtime.
const base='https://wilsonma0721-bit.github.io/jre-studio/'
function publicResponse(src,via,head){
 const headers=new Headers({'X-JRE-Source':via,'X-Content-Type-Options':'nosniff','Cache-Control':'public, max-age=60, must-revalidate'})
 for(const k of ['Content-Type','Last-Modified','ETag','Content-Language','Content-Disposition']){
  const v=src.headers.get(k);if(v)headers.set(k,v)
 }
 return new Response(head?null:src.body,{status:src.status,headers})
}
export default {
 async fetch(req,env,ctx){
  if(!['HEAD','GET'].includes(req.method))return new Response('Method not allowed',{status:405})
  const u=new URL(req.url)
  let path
  try{path=decodeURIComponent(u.pathname)}catch{return new Response('Invalid path',{status:400})}
  if(path.includes('\\')||path.split('/').some(p=>p==='..'||p==='.'))return new Response('Invalid path',{status:400})
  if(path==='/press'||path==='/press/index.html'||path==='/press/公報檢索.html'||path==='/index.html'){
   u.pathname=path.startsWith('/press')?'/press/':'/'
   return Response.redirect(u.href,301)
  }
  const head=req.method==='HEAD'
  const id=new Request(u.origin+u.pathname)
  const dest=base+u.pathname.slice(1)
  const cache=caches.default
  const hit=await cache.match(id)
  if(hit)return publicResponse(hit,'github-cache',head)
  try{
   const origin=await fetch(dest,{redirect:'manual',signal:AbortSignal.timeout(8000),cf:{cacheTtl:60,cacheEverything:true}})
   if(origin.status===200){
    const out=publicResponse(origin,'github',false)
    ctx.waitUntil(cache.put(id,out.clone()).catch(()=>{}))
    return head?publicResponse(out,'github',true):out
   }
   if(origin.status===404)return new Response('Page not found',{status:404})
  }catch{}
  return publicResponse(await env.ASSETS.fetch(req),'cloudflare-backup',head)
 }
}
