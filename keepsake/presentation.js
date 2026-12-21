// Layouts own markup. Theme files can only select a layout, a font and pairs of colors.
const presentation=(()=>{
  const catalog=JSON.parse(document.getElementById('interface-themes').textContent)
  const root=document.documentElement
  const layouts={
    cabinet:{
      tab:'Cabinet', title:'My medals', kicker:'The private collection',
      hint:'Enamel medals with a separate display for the selected story.',
      exhibit:true,
      card:m=>`${badge(m)}<span>${escapeText(m.title)}</span>`
    },
    list:{
      tab:'Achievements', title:'My achievements', kicker:'Library',
      hint:'Compact achievement rows with square icons and accomplishment dates.',
      card:m=>`<span class="artwork">${illustration(m,'square')}</span>
        <span class="description"><strong>${escapeText(m.title)}</strong>
        <span>${escapeText(m.story)}</span></span>
        <time datetime="${m.day}">Earned ${dateLabel(m.day)}</time>`
    },
    album:{
      tab:'Stories', title:'My scrapbook', kicker:'Moments to remember',
      hint:'A warm photo album with illustrated prints and personal notes.',
      card:m=>`<span class="artwork">${illustration(m,'print')}</span>
        <span class="description"><time datetime="${m.day}">${dateLabel(m.day)}</time>
        <strong>${escapeText(m.title)}</strong><span>${escapeText(m.story)}</span></span>`
    }
  }
  function resolve(id){
    return Object.hasOwn(catalog,id)?id:'classic'
  }
  function apply({interfaceTheme,appearance}){
    const theme=catalog[resolve(interfaceTheme)]
    const changed=root.dataset.layout!==theme.layout
    root.dataset.appearance=appearance
    root.dataset.layout=theme.layout
    root.dataset.font=theme.font
    for(const [key,[light,dark]] of Object.entries(theme.colors)){
      root.style.setProperty('--'+key,`light-dark(${light},${dark})`)
    }
    return changed
  }
  function bindSettings(prefs,refresh){
    const theme=document.getElementById('interface-theme')
    const appearance=document.getElementById('appearance')
    const hint=document.getElementById('theme-hint')
    for(const [id,{name}] of Object.entries(catalog))theme.add(new Option(name,id))
    theme.value=resolve(prefs.interfaceTheme)
    appearance.value=prefs.appearance
    const values=()=>({interfaceTheme:theme.value,appearance:appearance.value})
    function preview(){
      hint.textContent=layouts[catalog[theme.value].layout].hint
      if(apply(values()))refresh()
    }
    theme.onchange=appearance.onchange=preview
    preview()
    return values
  }
  apply({interfaceTheme:'classic',appearance:'system'})
  return {apply,bindSettings,get layout(){return layouts[root.dataset.layout]}}
})()
