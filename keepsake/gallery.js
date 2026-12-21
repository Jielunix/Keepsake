const $ = selector => document.querySelector(selector)
const escapeText = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const icons = {
  settings:'<path d="M4 7h6m4 0h6M4 17h10m4 0h2"/><circle cx="11" cy="7" r="2.5"/><circle cx="16" cy="17" r="2.5"/>',
  find:'<circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/>',
  favorite:'<path d="m12 2 3 6.5 7 .9-5.2 5 .9 7L12 18l-6 3.4 1-7-5-5 7-.9Z"/>',
  play:'<path d="M6 3v18l14-9Z"/>', close:'<path d="m6 6 12 12M6 18 18 6"/>',
  share:'<path d="M12 15V2m-5 5 5-5 5 5M5 10H3v11h18V10h-2"/>',
  back:'<path d="m14 6-6 6 6 6"/>', next:'<path d="m10 6 6 6-6 6"/>'
}
const icon=(name,solid=false,size=20)=>`<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" fill="${solid?'currentColor':'none'}">${icons[name]}</svg>`
const dialog=$('dialog')
const token=location.hash.slice(1)
let state, replays=false, starred=false, timer
const dateLabel=day=>new Date(day+'T12:00:00').toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'})
const periodLabel=p=>p.length===4?p:new Date(p+'-01T12:00:00').toLocaleDateString('en-US',{month:'long',year:'numeric'})
const moments=p=>state.items.filter(m=>m.day.startsWith(p)).reverse()
const total=n=>n+' achievement'+(n===1?'':'s')
const badge=m=>`<span class="patch">${patch(m)}</span>`
function toast(msg){
  clearTimeout(timer)
  const el=$('#toast')
  ;(dialog.open?dialog:document.body).append(el)
  el.textContent=msg
  timer=setTimeout(()=>el.textContent='',4500)
}
async function update(body={}){
  try{
    const res=await fetch('/gallery',{method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':'application/json'},body:JSON.stringify(body)})
    if(!res.ok) throw Error(res.status===400?'Check your changes and try again.':'Reopen the gallery using the link in your terminal.')
    const next=await res.json()
    state=next
    render()
    if(next.notice)toast(next.notice)
    return true
  }catch(e){toast(e.message);return false}
}
function modal(html){
  $('#content').innerHTML=html
  if(!dialog.open)dialog.showModal()
  dialog.scrollTop=0
  $('.close').focus()
}
$('.close').innerHTML=icon('close')
$('.close').onclick=()=>dialog.close()
dialog.addEventListener('close',()=>{$('#content').replaceChildren();document.body.append($('#toast'))})
$('#settings').innerHTML=icon('settings',false,23)
$('#settings').onclick=privacy
$('#collection').onclick=()=>{replays=false;render()}
$('#replays').onclick=()=>{replays=true;render()}
$('#find').innerHTML=icon('find')
$('#find').onclick=()=>{
  const input=$('#search')
  input.hidden=!input.hidden
  input.value=''
  input.focus()
  renderGrid()
}
$('#favorites').onclick=()=>{starred=!starred;renderGrid()}
for(const el of document.querySelectorAll('.controls select, #search'))el.oninput=renderGrid

function render(){
  const latest=state.items[0]?.day.slice(0,4)||state.today.slice(0,4)
  const year=moments(latest)
  const themes=new Set(year.map(m=>m.theme))
  $('#hero').innerHTML=landscape()+`<div class="eyebrow">${year.length?'Year in review':'Welcome to Keepsake'}</div>
    <h2>${year.length?'Your '+latest+' Replay':'A life in little moments'}</h2>
    <p>${year.length?total(year.length)+' across '+themes.size+' theme'+(themes.size===1?'':'s'):state.sources.length?'Discovery is on. New achievements will appear here.':'Choose what your agent can notice.'}</p>
    <button>${year.length?icon('play',true,15)+' Play replay':'Discovery settings'}</button>`
  $('#hero button').onclick=()=>year.length?play(latest):privacy()
  $('#collection').classList.toggle('active',!replays)
  $('#replays').classList.toggle('active',replays)
  $('h1').textContent=replays?'Your replays':'Your collection'
  $('.controls').hidden=replays
  const filter=$('#theme'), selected=filter.value
  const all=[...new Set(state.items.map(m=>m.theme))].sort()
  filter.innerHTML='<option value="">All themes</option>'+all.map(t=>`<option>${escapeText(t)}</option>`).join('')
  if(all.includes(selected))filter.value=selected
  renderGrid()
}
function renderGrid(){
  const grid=$('#grid')
  const query=$('#search').value.trim().toLowerCase()
  $('#favorites').innerHTML=icon('favorite',starred)
  $('#favorites').classList.toggle('active',starred)
  $('#favorites').setAttribute('aria-pressed',starred)
  if(replays){
    const periods=[...new Set(state.items.flatMap(m=>[m.day.slice(0,4),m.day.slice(0,7)]))]
    $('#count').textContent=periods.length
    grid.innerHTML=periods.map(p=>{
      const group=moments(p)
      return `<button class="card open recap" data-period="${p}"><div>${group.slice(0,3).map(badge).join('')}</div>
        <h3>${periodLabel(p)}</h3><div class="muted">${total(group.length)} · ${state.ready.includes(p)?'Ready':'So far'}</div></button>`
    }).join('')
  }else{
    const list=state.items.filter(m=>(!starred||m.favorite)&&(!$('#theme').value||m.theme===$('#theme').value)&&
      [m.title,m.story,m.theme].join(' ').toLowerCase().includes(query))
    if($('#order').selectedIndex)list.reverse()
    $('#count').textContent=list.length
    grid.innerHTML=list.map(m=>`<article class="card">
      <button class="open" data-id="${m.id}">${badge(m)}<h3>${escapeText(m.title)}</h3>
      <span class="meta"><span>${escapeText(m.theme)}</span><i></i><span>${dateLabel(m.day)}</span></span></button>
      <button aria-label="Favorite ${escapeText(m.title)}" aria-pressed="${!!m.favorite}" class="icon pin ${m.favorite?'on':''}" data-pin="${m.id}">${icon('favorite',m.favorite)}</button></article>`).join('')
  }
  if(!grid.children.length){
    grid.innerHTML=state.items.length?'<div class="empty"><h3>No matching achievements</h3><p>Try a different search or filter.</p><button class="btn">Clear filters</button></div>':
      `<div class="empty"><h3>${replays?'Your first replay starts here':'Your first story is still ahead'}</h3><p class="muted">Once an achievement unlocks, you can revisit its story and play the month or year it belongs to.</p></div>`
    if($('.empty button'))$('.empty button').onclick=()=>{starred=false;$('#theme').value='';$('#search').value='';renderGrid()}
  }
}
$('#grid').onclick=e=>{
  const button=e.target.closest('button')
  if(!button)return
  const {id,pin,period}=button.dataset
  if(id)detail(state.items.find(m=>m.id==id))
  if(pin)update({action:'favorite',id:+pin})
  if(period)play(period)
}
function detail(m){
  modal(`<div class="center">${badge(m)}<div class="eyebrow">${escapeText(m.theme)}</div>
    <h2 id="title">${escapeText(m.title)}</h2><div class="muted">${dateLabel(m.day)} · From ${m.source}</div>
    <p>${escapeText(m.story)}</p></div>
    <div class="actions"><button class="btn" id="edit">Edit</button><button class="btn primary" id="share">${icon('share',false,17)} Share card</button></div>`)
  $('#edit').onclick=()=>edit(m)
  $('#share').onclick=()=>share([m])
}
function edit(m){
  modal(`<h2 id="title">Edit achievement</h2><form>
    <label>Title<input name="title" maxlength="60" value="${escapeText(m.title)}" required></label>
    <label>Theme<input name="theme" maxlength="24" value="${escapeText(m.theme)}" required></label>
    <label>Story<textarea name="story" rows="6" maxlength="420" required>${escapeText(m.story)}</textarea></label>
    <div class="row"><button type="button" class="danger" id="delete">Delete</button><button class="btn primary">Save changes</button></div></form>`)
  $('form').onsubmit=async e=>{
    e.preventDefault()
    const fields=Object.fromEntries(new FormData(e.target))
    fields.story=fields.story.replace(/\s+/g,' ').trim()
    if(await update({action:'edit',id:m.id,...fields}))dialog.close()
  }
  $('#delete').onclick=async()=>{
    if(confirm('Permanently delete this achievement from your collection and replays?')&&await update({action:'delete',id:m.id}))dialog.close()
  }
}
function privacy(){
  const labels={conversation:'What you share directly in conversation',project:'Your milestones in projects the agent is working on',memory:'Experiences already recalled by the agent'}
  modal(`<h2 id="title">Privacy & discovery</h2><p>Choose which sources your agents may use. Turn them all off to pause discovery.</p>
    ${Object.entries(labels).map(([s,label])=>`<label class="check"><input type="checkbox" value="${s}" ${state.sources.includes(s)?'checked':''}><span>${s[0].toUpperCase()+s.slice(1)}<small>${label}</small></span></label>`).join('')}
    <p class="muted">Stories stay in a local database. Your agent and its provider can see tool inputs. Changes apply to future submissions.</p>
    <button class="btn primary" id="save">Save preferences</button><hr>
    <div class="row"><span>${state.pending} waiting to unlock</span><button class="danger" id="clear" ${state.pending?'':'disabled'}>Clear pending</button></div>`)
  $('#save').onclick=async()=>{
    const sources=Array.from(document.querySelectorAll('dialog input:checked'),x=>x.value)
    if(await update({action:'sources',sources})){dialog.close();toast('Preferences saved')}
  }
  $('#clear').onclick=async()=>{
    if(confirm('Delete all pending achievements?')&&await update({action:'clear'}))privacy()
  }
}
function play(period,i=0){
  const group=moments(period), m=group[i], n=group.length
  const label=periodLabel(period)
  const themes=new Map()
  for(const item of group)themes.set(item.theme,(themes.get(item.theme)||0)+1)
  const [top,count]=[...themes].sort((a,b)=>b[1]-a[1])[0]
  const summary=count>1
    ? top+' came up '+count+' times, from “'+group.find(x=>x.theme===top).title+'” to “'+group.filter(x=>x.theme===top).pop().title+'”.'
    : [...themes.keys()].join(' · ')
  modal(`<div class="eyebrow">${label} Replay</div>
    <div class="progress">${repeat(n,j=>`<i class="${j<=i?'done':''}"></i>`)}</div>
    <div class="center">${m?badge(m):group.slice(0,3).map(badge).join('')}
    <h2 id="title">${m?escapeText(m.title):total(n)}</h2>
    <div class="muted">${m?dateLabel(m.day):label}</div>
    <p>${m?escapeText(m.story):escapeText(summary)}</p></div>
    <div class="row"><button class="btn" id="prev" aria-label="Previous" ${i?'':'disabled'}>${icon('back')}</button>
    <button id="share">${icon('share',false,17)} Share recap</button>
    <button class="btn primary" id="next">${m?i===n-1?'Finish':'Next':'Replay'}</button></div>`)
  $('#prev').onclick=()=>play(period,i-1)
  $('#next').onclick=()=>play(period,(i+1)%(n+1))
  $('#share').onclick=()=>share(group,label)
}

function share(group,period){
  modal(`<h2 id="title">Share ${period?'recap':'card'}</h2>
    <small>Only the image below will be shared. Check the titles before sharing.</small>
    ${period?`<details><summary>Choose achievements</summary>${group.map((m,i)=>`<label class="check"><input class="include" type="checkbox" value="${i}" checked>${escapeText(m.title)}</label>`).join('')}</details>`:''}
    <label class="check"><input type="checkbox" id="stories"> Include story text</label>
    <div style="max-height:48vh;overflow:auto"><canvas id="preview"></canvas></div><p id="warning"></p>
    <div class="actions"><button class="btn primary" id="download" disabled>Save PNG</button><button class="btn" id="send" hidden>Share…</button></div>`)
  const canvas=$('#preview'), save=$('#download'), send=$('#send')
  let revision=0
  async function draw(){
    const current=++revision
    save.disabled=true
    send.hidden=true
    $('#warning').textContent=''
    canvas.hidden=true
    const list=period?Array.from(document.querySelectorAll('.include:checked'),el=>group[el.value]):group
    if(!list.length){$('#warning').textContent='Choose at least one achievement.';return}
    const show=$('#stories').checked
    const ctx=canvas.getContext('2d')
    function lines(text,font,width){
      ctx.font=font
      const out=[]
      let line=''
      for(const part of text.split(/(\s+)/)){
        if(ctx.measureText(line+part).width>width&&line.trim()){out.push(line.trim());line=''}
        for(const c of part){
          if(ctx.measureText(line+c).width>width){out.push(line);line=''}
          line+=c
        }
      }
      if(line.trim())out.push(line.trim())
      return out
    }
    const head=period?'bold 42px Georgia':'bold 62px Georgia', body='34px sans-serif'
    const rows=list.map(m=>{
      const title=lines(m.title,head,period?700:940)
      const story=show?lines(m.story,body,period?700:940):[]
      const height=(period?52:76)*title.length+story.length*46
      return {m,title,story,size:period?Math.max(288,height+100):height+720}
    })
    const height=rows.reduce((v,r)=>v+r.size,period?290:220)
    if(height>15000){$('#warning').textContent='Select fewer achievements to fit one image.';return}
    try{
      const images=await Promise.all(rows.map(async r=>{
        const img=new Image()
        img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(patch(r.m))
        await img.decode()
        return img
      }))
      if(current!==revision||!canvas.isConnected)return
      canvas.width=1080
      canvas.height=height
      ctx.fillStyle='#f8f5ec'
      ctx.fillRect(0,0,1080,height)
      ctx.strokeStyle='#bfbda8'
      ctx.lineWidth=3
      ctx.strokeRect(24,24,1032,height-48)
      ctx.fillStyle='#263762'
      ctx.textAlign='center'
      ctx.font='bold 38px Georgia'
      ctx.fillText('✦  Keepsake',540,104)
      if(period){ctx.font='64px Georgia';ctx.fillText(period+' Replay',540,193)}
      let y=period?230:144
      rows.forEach(({title,story,size},i)=>{
        const x=period?310:540
        ctx.drawImage(images[i],period?64:250,period?y+size/2-106:y,period?212:580,period?212:580)
        ctx.textAlign=period?'left':'center'
        let line=y+(period?(size-title.length*52-story.length*46)/2+38:670)
        ctx.font=head
        ctx.fillStyle='#1c2850'
        title.forEach(t=>{ctx.fillText(t,x,line);line+=period?52:76})
        ctx.fillStyle='#4a5268'
        ctx.font=body
        story.forEach(t=>{ctx.fillText(t,x,line+8);line+=46})
        y+=size
      })
      canvas.hidden=false
      const blob=await new Promise(resolve=>canvas.toBlob(resolve))
      if(!blob||revision!==current)return
      const file=new File([blob],'keepsake.png',{type:'image/png'})
      save.disabled=false
      save.onclick=()=>{
        const a=document.createElement('a')
        a.href=URL.createObjectURL(file)
        a.download=file.name
        a.click()
        setTimeout(()=>URL.revokeObjectURL(a.href),30000)
      }
      if(navigator.canShare?.({files:[file]})){
        send.hidden=false
        send.onclick=async()=>{
          try{await navigator.share({files:[file]})}
          catch(e){if(e.name!=='AbortError')toast('Sharing unavailable. Save the PNG instead.')}
        }
      }
    }catch(e){console.error(e);toast('Could not create this image. Try fewer achievements.')}
  }
  for(const input of document.querySelectorAll('dialog input'))input.onchange=draw
  draw()
}
update()
setInterval(()=>{if(!dialog.open&&!document.hidden&&state)update()},60000)
window.addEventListener('focus',()=>{if(!dialog.open&&state)update()})
