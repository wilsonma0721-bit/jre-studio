/* Keep the original question, answer, timer and inputs live in every layout. */
(()=>{
'use strict'
const css=document.createElement('style')
css.textContent=`
.w-switch,.w-jump{display:none}
@media screen {
 .w-ready .answer{font-size:17px;line-height:1.8;caret-color:var(--teal)}
 .w-ready .answer:focus{outline:2px solid var(--teal);outline-offset:1px}
 .w-ready .answer[lang=en]{font-family:var(--serif);font-size:18px}
 .w-switch button,.w-jump button{border-radius:8px;display:inline-flex;align-items:center;justify-content:center;gap:5px;font-size:14px;font-weight:600;line-height:1.4;min-height:36px}
 .w-switch button:focus-visible,.w-jump button:focus-visible{outline-offset:1px}
 .w-ready .table{overflow:auto;scrollbar-width:thin}
 .w-ready .table th,.w-ready .table td{overflow-wrap:normal;word-break:normal}
 .w-ready .table th{position:sticky;top:0;z-index:1}
 .w-ready .table td:not(:first-child){font-variant-numeric:tabular-nums}
}
@media screen and (min-width:891px){
 .w-jump{display:flex;gap:2px;padding:3px 6px;align-items:center;margin:0 -7px 16px;position:sticky;top:calc(var(--appbar,73px) + 8px);border:1px solid var(--edge);border-radius:10px;background:#fff;box-shadow:0 3px 8px #1647460a;z-index:1}
 .w-jump:before{content:"";position:absolute;top:-10px;left:-12px;right:-12px;height:9px;background:white}
 .w-jump button{flex:1;font-size:13px;white-space:nowrap;color:var(--teal);min-height:32px}
 .w-jump button:hover,.w-jump button[aria-current=true]{background:var(--tint)}
}
@media screen and (max-width:890px){
 .w-ready{--w-head:var(--appbar,86px);--w-space:calc(var(--w-height,100dvh) - var(--w-head) - var(--dock,0px) - 74px);gap:10px}
 .w-ready.paired:not(:has(.answer:focus)){--w-space:calc(var(--w-height,100dvh) - var(--w-head) - var(--dock,0px) - 124px)}
 .w-ready:has(.answer:focus){--w-space:calc(var(--w-height,100dvh) - var(--w-head) - 74px)}
 .w-ready .sheet .c-skip{display:none}
 .w-switch{position:sticky;top:var(--w-head);z-index:2;background:var(--bg);display:flex;align-items:center;justify-content:space-between;gap:8px;padding:6px 0}
 .w-switch>div{display:flex;flex:1;align-items:center;padding:3px;gap:2px;border-radius:12px;background:#e4ebe6}
 .w-switch button{flex:1;white-space:nowrap;padding:0 5px;color:var(--teal);min-height:38px}
 .w-switch>button{flex:none;gap:4px;font-size:13px;padding:0 10px;border:1px solid var(--edge);background:white;min-height:42px;border-radius:11px}
 .w-switch svg{stroke:currentColor;stroke-width:1.7;fill:none;stroke-linecap:round;stroke-linejoin:round;width:17px;height:17px}
 .w-switch button[aria-pressed=true]{color:#fff;background:var(--teal);box-shadow:0 2px 4px #1b43451a}
 .w-ready .writer{position:static;overflow:visible;min-height:0;height:auto}
 .w-ready .writer .answer{min-height:140px;height:clamp(160px,calc(var(--w-space) - 172px),500px);scroll-margin-block:70px}
 .w-ready .writer .counter{font-size:20px}
 .w-ready .writer button{min-height:36px}
 .w-ready .writer .flex{gap:8px}
 .w-ready.paired .sheet{height:clamp(96px,calc(var(--w-space) * .43),380px);overflow:auto;overscroll-behavior-y:contain;padding:13px 14px;box-shadow:inset 0 -6px 9px -8px #16474650;border-color:#b6cdc4;scrollbar-width:thin}
 .w-ready.paired .sheet .table{margin:4px 0 10px}
 .w-ready.paired .sheet h2{font-size:20px}
 .w-ready.paired .writer{display:flex;flex-direction:column;gap:8px;padding:12px}
 .w-ready.paired .writer .row:has(#countWords,#caseCount){order:-2;gap:4px}
 .w-ready.paired .writer .answer{order:-1;min-height:90px;height:clamp(90px,calc(var(--w-space) * .57 - 64px),390px);margin:0 0 5px;resize:none}
 .w-ready.paired .writer h3{margin:0;font-size:15px}
 .w-ready.paired .writer .gap{display:none}
 .w-ready.paired .writer small{font-size:13px}
 .w-ready.paired .writer>div.flex{border-top:1px solid var(--edge);padding-top:12px}
 .w-ready.paired .writer>div.flex button{font-size:14px}
}
@media screen and (max-width:370px){
 .w-switch{gap:5px}
 .w-switch button{font-size:13px;gap:3px;padding:0 4px}
 .w-switch>button{padding:0 6px}
 .w-switch svg{width:15px;height:15px}
 .w-ready .writer .flex{gap:5px}
 .w-ready .writer>div.flex button{padding:7px 8px;font-size:13px}
}
@media print{.w-ready .writer,.w-switch,.w-jump,.w-ready .c-skip{display:none!important}}
`
document.head.append(css)
const icon=d=>`<svg aria-hidden="true" viewBox="0 0 24 24"><path d="${d}"/></svg>`
const book=icon('M12 6 3 4v15l9 2 9-2V4l-9 2v15')
const pen=icon('M4 16 16.5 3.5a2 2 0 0 1 3 0l1 1a2 2 0 0 1 0 3L8 20l-5 1zM14 6l4 4M4 16l4 4')
const split=icon('M4 3h16a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zM3 12h18M7 7.5h6M7 16.5h9')
const swap=icon('M3 8h18l-5-5M21 16H3l5 5')
const small=matchMedia('(max-width:890px)')
const positions=new Map()
let release,carrySplit=false
window.mountWriterTools=()=>{
 const field=document.querySelector('#main .work .writer textarea.answer')
 const work=field?.closest('.work')
 if(work?.classList.contains('w-ready'))return
 release?.()
 release=null
 if(!work)return
 const sheet=work.querySelector('.sheet'), writer=field.closest('.writer')
 const isCase=field.id==='caseAnswer'
 const lang=isCase?window.caseLanguage:mode, other=lang==='en'?'zh':'en'
 const ident=isCase?'C'+window.caseNumber+lang:key()
 const prior=positions.get(ident)
 const events=new AbortController()
 const {signal}=events
 work.classList.add('w-ready')
 field.lang=lang
 if(prior){
  field.setSelectionRange(prior.start,prior.end)
  field.scrollTop=prior.top
 }
 const bar=document.createElement('div')
 bar.className='w-switch'
 bar.innerHTML=`<div role="group" aria-label="閱讀及作答"><button type="button">${book}讀題</button><button type="button">${pen}作答</button><button type="button" title="上下對照題目和答卷">${split}對照</button></div><button type="button" aria-label="切換至${other==='zh'?'中文論述':'英文個案'}">${swap}${other==='zh'?'中文':'英文'}</button>`
 work.prepend(bar)
 const [read,write,compare,change]=bar.querySelectorAll('button')
 const table=sheet.querySelector('.table')
 const paired=()=>work.classList.contains('paired')
 const header=document.querySelector('body > header')
 const top=()=>Math.max(0,header?.getBoundingClientRect().bottom||0)
 const offset=()=>top()+bar.offsetHeight+8
 let readAt=0,pairedAt=prior?.sheetTop??null,activeMode,frame=0
 let answerTop=prior?.top??field.scrollTop,atEnd=prior?.atEnd||false,tapped
 // Keep the current paragraph in sight when the editor shrinks for the keyboard.
 function remember(){
  answerTop=field.scrollTop
  atEnd=field.selectionStart===field.value.length && field.scrollHeight-field.clientHeight-answerTop<36
 }
 field.addEventListener('scroll',remember,{signal,passive:true})
 field.addEventListener('input',remember,{signal})
 field.addEventListener('pointerdown',e=>{
  tapped={y:e.clientY-field.getBoundingClientRect().top+field.scrollTop,at:performance.now()}
 },{signal,passive:true})
 const resize=new ResizeObserver(()=>{
  if(atEnd&&field.selectionStart===field.value.length)field.scrollTop=field.scrollHeight
  else if(small.matches&&document.activeElement===field&&tapped&&performance.now()-tapped.at<850){
   if(tapped.y>field.scrollTop+field.clientHeight-15)field.scrollTop=tapped.y-field.clientHeight/2
  }
 })
 resize.observe(field)
 sheet.addEventListener('scroll',()=>{if(paired())pairedAt=sheet.scrollTop},{signal,passive:true})
 function highlight(which){
  if(activeMode===which)return
  activeMode=which
  for(const b of [read,write,compare])b.setAttribute('aria-pressed',String(which===b))
 }
 // Keep the same DOM and selection while moving between reading and drafting.
 function goTo(el,y=0){
  const delta=el.getBoundingClientRect().top-offset()+y
  if(Math.abs(delta)>1)scrollBy({top:delta,behavior:'instant'})
 }
 function track(){
  if(!small.matches||paired())return
  const sheetTop=sheet.getBoundingClientRect().top
  const inAnswer=writer.getBoundingClientRect().top<Math.max(offset()+90,innerHeight*.64)
  if(!inAnswer&&sheetTop<=offset()+2)readAt=Math.max(0,offset()-sheetTop)
  highlight(inAnswer?write:read)
 }
 function unsplit(){
  if(!paired())return
  pairedAt=sheet.scrollTop
  work.classList.remove('paired')
  sheet.removeAttribute('tabindex')
  sheet.removeAttribute('aria-label')
  sheet.scrollTop=0
 }
 function showQuestion(){
  if(paired())readAt=sheet.scrollTop
  else if(activeMode===read)readAt=0
  unsplit()
  goTo(sheet,readAt)
  track()
 }
 function showAnswer(){
  unsplit()
  highlight(write)
  field.focus({preventScroll:true})
  goTo(writer)
 }
 function showSplit(){
  if(paired()){showAnswer();return}
  const originalY=sheet.getBoundingClientRect().top
  work.classList.add('paired')
  field.scrollTop=answerTop
  sheet.setAttribute('tabindex','0')
  sheet.setAttribute('aria-label','題目與資料，可在此區內捲動')
  if(activeMode===read && originalY<offset()-15)sheet.scrollTop=readAt
  else if(pairedAt!==null)sheet.scrollTop=pairedAt
  else if(table)sheet.scrollTop=table.getBoundingClientRect().top-sheet.getBoundingClientRect().top-8
  highlight(compare)
  goTo(sheet)
 }
 read.onclick=showQuestion
 write.onclick=showAnswer
 compare.onclick=showSplit
 change.onclick=()=>{
  carrySplit=paired()
  if(isCase)openPaper(window.caseNumber,other,'task')
  else go('write',w,other,mock)
 }
 // Files stay within reach of the desktop answer pane even on long papers.
 const headings=[...sheet.querySelectorAll('h3')].filter(h=>/^File [ABC]/.test(h.textContent))
 let jump
 if(headings.length===3){
  jump=document.createElement('div')
  jump.className='w-jump'
  jump.setAttribute('role','group')
  jump.setAttribute('aria-label','題目及資料定位')
  const targets=[sheet.querySelector('h2'),...headings]
  targets.forEach((target,i)=>{
   const b=document.createElement('button')
   b.type='button'
   b.textContent=['題目','File A','File B','File C'][i]
   b.onclick=()=>{
    const pos=target.getBoundingClientRect().top-top()-jump.offsetHeight-20
    scrollBy({top:pos,behavior:'instant'})
   }
   jump.append(b)
  })
  sheet.prepend(jump)
 }
 function position(){
  frame=0
  if(small.matches){track();return}
  if(!jump)return
  const bottom=scrollY+innerHeight>=document.documentElement.scrollHeight-1
  const n=bottom?headings.length:headings.filter(h=>h.getBoundingClientRect().top<top()+jump.offsetHeight+28).length
  if(jump.children[n].hasAttribute('aria-current'))return
  jump.querySelector('[aria-current]')?.removeAttribute('aria-current')
  jump.children[n].setAttribute('aria-current','true')
 }
 function viewport(){
  if(!small.matches){unsplit();return}
  const height=window.visualViewport?.height||innerHeight
  work.style.setProperty('--w-height',Math.round(height)+'px')
  if(document.activeElement===field&&height<innerHeight*.88&&window.visualViewport?.scale===1){
   if(paired())goTo(sheet)
   else goTo(field,isCase?-34:0)
  }
  track()
 }
 release=()=>{
  positions.set(ident,{start:field.selectionStart,end:field.selectionEnd,top:answerTop,sheetTop:pairedAt,atEnd})
  resize.disconnect()
  events.abort()
  cancelAnimationFrame(frame)
 }
 window.addEventListener('scroll',()=>{if(!frame)frame=requestAnimationFrame(position)},{passive:true,signal})
 window.addEventListener('resize',viewport,{passive:true,signal})
 window.visualViewport?.addEventListener('resize',viewport,{passive:true,signal})
 viewport()
 position()
 if(carrySplit&&small.matches)requestAnimationFrame(()=>{if(work.isConnected)showSplit()})
 carrySplit=false
}
window.mountWriterTools()
})()
