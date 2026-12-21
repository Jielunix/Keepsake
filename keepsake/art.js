// Each patch combines an agent-picked illustration with colors, stars and stitching from the story.
const colors = {
  summit:['#1c4570','#547eb4','#a2d5ee','#ffd674'],
  record:['#542b55','#c65754','#ffae80','#ffde89'],
  sprout:['#1c5343','#38845b','#b4dba3','#ffde7f'],
  boat:['#224370','#516bb5','#a8c7ff','#ffad74'],
  cup:['#823e26','#c26a38','#ffd090','#fff2c4'],
  rocket:['#343465','#725aa3','#c6b1ed','#ffbb71'],
  camera:['#235568','#39888c','#9adad3','#ffae63'],
  book:['#763455','#b44f65','#f5b8ad','#ffdf89'],
  moon:['#272856','#494b96','#acaef6','#ffde8c'],
  heart:['#862f47','#ce5868','#ffbfbd','#ffdb70'],
  code:['#144c56','#168681','#8ad2bf','#ffcd6e'],
  compass:['#604122','#aa6934','#e8c486','#fcdf85']
}
function repeat(n,fn){return Array.from({length:n},(_,i)=>fn(i)).join('')}
function star(x,y,r,color){
  return `<path transform="translate(${x} ${y}) scale(${r/10})" fill="${color}" d="M0 -11Q1 -1 9 0Q1 1 0 11Q-1 1 -9 0Q-1 -1 0 -11"/>`
}
function trees(x,y,h,c){
  return `<path transform="translate(${x} ${y}) scale(${h/100})" fill="${c}" d="M-4 0v-16l-22 4 16-24-12 3 15-23-10 4 12-23-6 3L0-100l11 28-6-3 12 23-10-4 15 23-12-3 16 24-22-4V0z"/>`
}
let patchId=0
function patch(item){
  let seed=7
  for(const c of item.story+item.title) seed=(Math.imul(seed,31)+c.codePointAt(0))>>>0
  // Vary the thread palette without tinting the cream border or the highlights.
  const tint=hex=>'#'+hex.slice(1).match(/../g).map((channel,i)=>{
    const value=parseInt(channel,16)+((seed>>(i*6))&31)-15
    return Math.max(0,Math.min(255,value)).toString(16).padStart(2,'0')
  }).join('')
  const [ink,mid,light,gold]=colors[item.motif].map(tint), white='#fff5d6', red='#fa6646'
  const id='p'+(++patchId)
  const illustrations={
    summit:`<circle cx="124" cy="64" r="25" fill="${gold}"/><path fill="${mid}" d="M0 117L59 65l54 60 34-49 60 35v90H0Z"/>
      <path fill="${white}" d="M20 142 96 40l80 102Z"/><path fill="${ink}" d="M19 142l57-75-9 25 18-14 12 9-2-12 10 1-9-36 83 102z"/>
      <path fill="${mid}" d="M42 149l52-58-10 29 24-31 37 57Z"/>
      <path fill="${ink}" d="M0 100Q109 170 200 102V210H0"/><path fill="${gold}" d="M110 124q-52 13 0 22t-67 31h62q48-21 6-32t-1-21"/>
      ${[27,42,53,154,166,177].map((x,i)=>trees(x,151,43+(i*13)%31,ink)).join('')}`,
    record:`<path fill="${gold}" d="M5 107L140 21l37 39L41 161Z"/>
      <circle cx="95" cy="105" r="58" fill="${ink}"/>
      ${repeat(6,i=>`<circle cx="95" cy="105" r="${30+4.5*i}" fill="none" stroke="#fff" opacity=".21" stroke-width="1.4"/>`)}
      <path fill="${white}" opacity=".55" d="M42 101Q44 83 55 70l40 35-52 5Z M148 109q-2 18-13 31l-40-35 52-5Z"/>
      <circle cx="95" cy="105" r="24" fill="${red}"/><circle cx="95" cy="105" r="16" fill="${gold}"/><circle cx="95" cy="105" r="5" fill="${ink}"/>
      <path d="M128 91V47l32-9v39" stroke="${ink}" stroke-width="13" fill="none"/><path d="M128 91V47l32-9v39" stroke="${white}" stroke-width="7" fill="none"/>
      <g fill="${white}" stroke="${ink}" stroke-width="4"><ellipse cx="121" cy="91" rx="12" ry="10"/><ellipse cx="153" cy="78" rx="12" ry="10"/></g>`,
    sprout:`<circle cx="100" cy="97" r="52" fill="${gold}"/><path d="M10 144Q66 104 160 148L100 202Z" fill="${mid}"/>
      <path d="M99 145Q89 85 132 65" fill="none" stroke="${ink}" stroke-width="7"/>
      <path fill="${ink}" d="M100 117Q43 119 43 68q53-2 57 49 M105 93q-8-49 50-49-1 53-50 49 M99 135q10-37 52-28-12 35-52 28"/>
      <path d="M100 119 57 80M104 94l37-38M99 135l38-22" stroke="${light}" stroke-width="3"/>
      <path d="M14 163Q133 97 190 156L101 197Z" fill="${ink}"/><path d="M70 152q28-12 56-9m-32 11 18-3" stroke="${light}" stroke-width="3" fill="none"/>`,
    boat:`<circle cx="133" cy="80" r="29" fill="${gold}"/><path d="M0 114q86-19 191 0v90H0" fill="${mid}"/>
      <path d="M101 42v85" stroke="${ink}" stroke-width="5"/><path fill="${white}" d="M94 50 43 114q30-8 51-4 M108 61q28 18 43 52l-43-4Z"/>
      <path fill="${red}" d="M106 38v16l25-9Z"/><path fill="${ink}" d="M41 118h117l-24 25H61Z"/>
      ${repeat(4,i=>`<path d="M10 ${131+i*12}q15-9 30 0t30 0t30 0t30 0t30 0t30 0" fill="none" stroke="${[white,ink,light,ink][i]}" stroke-width="5"/>`)}`,
    cup:`<circle cx="100" cy="104" r="55" fill="${gold}"/><ellipse cx="98" cy="148" rx="54" ry="9" fill="${ink}"/><path stroke="${ink}" fill="none" stroke-width="10" d="M130 94q43-13 26 16-8 13-28 12"/>
      <path d="M48 84h92q0 62-46 62T48 84Z" fill="${white}" stroke="${ink}" stroke-width="5"/><ellipse cx="94" cy="86" rx="46" ry="9" fill="${ink}"/>
      <path stroke="${white}" d="M82 69q-17-11 0-28m18 27q-16-17 2-32m16 34q-13-8 0-22" stroke-width="6" fill="none"/>
      <path fill="${red}" d="M94 130q-31-23-11-26 6-1 11 6 6-7 11-6 20 3-11 26"/>`,
    rocket:`<circle cx="64" cy="65" r="17" fill="${gold}"/><g transform="rotate(35 100 100)" stroke="${ink}" stroke-width="5">
      <path fill="${red}" d="M83 83q-40 18-21 65l38-27 38 27q19-47-21-65Z"/>
      <path fill="${gold}" d="M83 121l17 54 17-54Z"/><path fill="${white}" d="M77 126q-10-58 23-90 33 32 23 90Z"/>
      <path fill="${red}" d="M83 61l17-25 17 25Z"/><circle cx="100" cy="88" r="13" fill="${mid}"/></g>`,
    camera:`<circle cx="126" cy="66" r="28" fill="${gold}"/><g stroke="${ink}" stroke-width="6">
      <path fill="${white}" d="M39 78h34l10-16h34l10 16h34v65H39Z"/><path d="M40 94h120v33H40Z" fill="${mid}"/>
      <circle cx="100" cy="109" r="32" fill="${white}"/><circle cx="100" cy="109" r="21" fill="${ink}"/></g>
      <circle cx="94" cy="103" r="7" fill="${light}"/><circle cx="144" cy="86" r="4" fill="${red}"/>`,
    book:`<circle cx="100" cy="74" r="32" fill="${gold}"/><path fill="${ink}" d="M31 81h138v76q-28-11-69 1-38-12-69-1Z"/>
      <path stroke="${ink}" stroke-width="4" fill="${white}" d="M100 82q-22-20-56-16v73q30-5 56 13 21-18 56-13V66q-34-4-56 16v70Z"/>
      ${repeat(4,i=>`<path d="M55 ${84+12*i}q14 0 33 9m24 0q18-10 33-9" fill="none" stroke="${mid}" stroke-width="3"/>`)}
      <path fill="${red}" d="M122 70l14-4v50l-7-8-7 8Z"/>`,
    moon:`<rect width="200" height="200" fill="${mid}"/><path fill="${gold}" d="M119 42a49 49 0 1 0 34 66Q88 113 119 42"/>
      ${repeat(10,i=>trees(i*20,183,44+Math.cos(i)*19,ink))}${star(136,73,16,white)}`,
    heart:`<path stroke="${ink}" stroke-width="6" fill="${red}" d="M100 155Q15 97 52 61q22-19 48 9 26-28 48-9 37 36-48 94Z"/><path d="M64 87q1-14 14-13" fill="none" stroke="${white}" stroke-width="8"/>`,
    code:`<rect x="40" y="56" width="120" height="90" rx="12" fill="${ink}"/><path stroke="${light}" stroke-width="7" fill="none" d="M78 90 58 106l20 15m44 0 20-15-20-16M106 84l-14 44"/>${repeat(3,i=>`<circle cx="${54+i*13}" cy="69" r="4" fill="${gold}"/>`)}`,
    compass:`<circle cx="100" cy="100" r="56" fill="${white}" stroke="${ink}" stroke-width="7"/>${repeat(16,i=>`<path d="M100 52v10" stroke="${ink}" stroke-width="3" transform="rotate(${22.5*i} 100 100)"/>`)}
      <path fill="${red}" d="M141 59 85 85l30 30Z"/><path fill="${ink}" d="M59 141l26-56 30 30Z"/><circle cx="100" cy="100" r="8" fill="${gold}"/>`
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200" aria-hidden="true" stroke-linejoin="round" stroke-linecap="round">
    <defs><clipPath id="${id}"><circle cx="100" cy="100" r="78"/></clipPath>
    <pattern id="t${id}" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><path stroke="#301a25" stroke-opacity=".12" d="M1 0v3"/></pattern></defs>
    <circle cx="100" cy="100" r="97" fill="${ink}"/>
    <circle cx="100" cy="100" r="91" fill="none" stroke="${light}" stroke-width="2" stroke-dasharray="${3+seed%4} 5"/>
    <circle cx="100" cy="100" r="81" fill="${light}" stroke="${white}" stroke-width="4"/>
    <g clip-path="url(#${id})">${illustrations[item.motif]}
    ${repeat(6,i=>{let a=(i*.58+3.2)+(seed>>(i*3)&7)*.038;return star(100+66*Math.cos(a),100+66*Math.sin(a),4+((seed>>(i*3))&3),white)})}</g>
    <circle cx="100" cy="100" r="96" fill="url(#t${id})"/></svg>`
}

function landscape(){
  const pines=(start,count,y,size,color)=>repeat(count,i=>{
    const x=start+i*13
    return trees(x,y+14*Math.sin(x/54),size*(.64+.35*Math.cos(i*4)),color)
  })
  return `<svg viewBox="0 0 1120 236" preserveAspectRatio="xMidYMid slice" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="sky" x2="0" y2="1"><stop stop-color="#243679"/><stop offset=".45" stop-color="#8277bc"/><stop offset=".75" stop-color="#f9a180"/><stop offset="1" stop-color="#ffda8b"/></linearGradient>
      <linearGradient id="shade"><stop stop-color="#17285b"/><stop offset=".29" stop-color="#1e3266"/><stop offset=".65" stop-color="#283973" stop-opacity="0"/></linearGradient>
      <linearGradient id="water" x2="0" y2="1"><stop stop-color="#ffc591"/><stop offset="1" stop-color="#736fbc"/></linearGradient>
    </defs>
    <path fill="url(#sky)" d="M0 0h1120v236H0z"/>
    <circle cx="811" cy="140" r="51" fill="#ffda99"/><circle cx="811" cy="140" r="62" fill="#ffdb97" opacity=".13"/>
    <path fill="#fcb194" d="m420 127 140-8 44-6 75 2-72 5zm265-22 87-5 41 3zm202-21 70-8 92 4zm-61 46 58-7 49 3z"/>
    <path fill="#8b719f" d="m300 140 123-32 91 19 116-58 74 53 32-7 46 24 74-17 12 5 103-55 71 43 83-52v150H300"/>
    <path fill="#f6b195" d="m628 70 76 52-35-11-12-16-5 4zm344 2-36 20 22-4-2 9 14-5 23 5-14-11 17 5z"/>
    <path fill="#57568d" d="m320 101 116-44 177 78 87-12 53 28 95-2 88-20 66-40 49 20 69-53v157H320Z"/>
    <path fill="url(#water)" d="M530 153h590v90H530z"/>
    ${repeat(32,i=>`<path d="M${802+Math.sin(i*9)*i*2} ${155+i*2.5}h${10+i*Math.cos(i)}" stroke="#ffda9c" stroke-width="2"/>`)}
    <path fill="#34487f" d="M0 108q510 0 711 47l48 10H471v71H0zm1120-65L985 148l-98 15h233z"/>
    ${pines(420,22,163,51,'#34487f')}${pines(978,14,152,77,'#34487f')}
    <path fill="#203664" d="M0 89Q349 71 598 163l139 30H0zm1120-20-140 95-69 9-64 6h273z"/>
    ${pines(442,16,180,82,'#203664')}${pines(960,14,180,85,'#203664')}
    <path fill="#122447" d="M0 127q498-28 652 66l124 43H0zm1120-9q-31 63-131 71l-121 47h252z"/>
    ${pines(389,17,210,125,'#122447')}${pines(981,14,216,129,'#122447')}
    ${trees(1091,222,204,'#122447')}${trees(1058,218,145,'#122447')}
    <path fill="#ffb058" d="m919 221 44-51 35 47Z"/><path fill="#e9784b" d="m963 170 44 8 29 39h-38Z"/><path fill="#fff0a1" d="m963 170-5 48-36 2Z"/><path fill="#86405a" d="m963 170 3 48 17-1Z"/>
    <path fill="#101f43" d="M808 236q192-38 315-22v22Z"/>
    <path fill="url(#shade)" d="M0 0h1120v236H0z"/>
    ${repeat(58,i=>`<circle cx="${350+(i*97)%760}" cy="${(i*641)%102}" r="${.5+i%4*.26}" opacity=".75" fill="#fff7de"/>`)}
    ${[[396,77,6],[552,45,7],[711,84,4],[990,50,7],[901,25,4],[457,21,3]].map(a=>star(...a,'#ffeab0')).join('')}
    <path fill="#ffe5a3" d="M759 57Q804 35 896 6L759 59Z"/>${star(759,58,10,'#ffeab0')}
  </svg>`
}
