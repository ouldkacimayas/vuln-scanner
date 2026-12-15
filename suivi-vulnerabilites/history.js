function compareRows(a,b){
 const now=Object.keys(a.rows),old=Object.keys(b.rows)
 return [now.filter(k=>!b.rows[k]),now.filter(k=>b.rows[k]),old.filter(k=>!a.rows[k])]
}
function seriesData(items){
 return items.slice().reverse().map(a=>{
 const rows=Object.values(a.rows)
 return [rows.length,...priorities.map(p=>rows.filter(r=>r[4]===p).length)]
 })
}
function simulation(a){
 const all=Object.entries(a.rows)
 return [219,240,226,265,280,292].map((n,i)=>({...a,date:new Date(Date.UTC(2026,11,15-i*7,14,51)).toISOString(),rows:Object.fromEntries(all.slice(0,n))}))
}
const muted=new Set()
function trend(a,b){
 const panel=el('timeline');panel.replaceChildren()
 const demo=el('exampleBtn').dataset.demo
 const items=audits.slice().reverse(), data=seriesData(audits)
 const summary=node(panel,'div');summary.className='summary'
 node(summary,'small',demo?'SIMULATION  /  LECTURE SEULE':'SYNTHÈSE  /  RSSI')
 const count=Object.keys(a.rows).length,old=b&&Object.keys(b.rows).length
 const d=count-old
 node(summary,'h2',b?(d>0?'↑ +':d<0?'↓ −':'→ ')+Math.abs(d)+' constats'+(old?'  ('+(d>0?'+':'')+(100*d/old).toLocaleString('fr-FR',{maximumFractionDigits:1})+' %)':''):'Évolution des constats')
 const urgent=Object.entries(a.rows).filter(([k,r])=>r[4]==='Urgent'&&fields(k)[0]<4)
 const missing=urgent.filter(([k])=>!fields(k)[1].trim()).length
 node(summary,'p',urgent.length+' constats urgents ouverts, dont '+missing+' sans responsable. '+(missing?'Priorité du suivi : attribuer ces actions et fixer les échéances.':'Vérifier les échéances des actions ouvertes.'))
 if(b){
 const groups=compareRows(a,b)
 const line=node(panel,'section')
 groups.forEach((g,i)=>{
 const btn=node(line,'button',g.length+' '+['nouveaux','persistants','non observés'][i])
 btn.disabled=!g.length
 btn.onclick=()=>{
 const box=el('deltaRows');box.replaceChildren()
 node(box,'h2',btn.textContent)
 for(const k of g){
 const [ip,p,t,id,pr]=(i===2?b:a).rows[k]
 node(box,'div',id+'   ·   '+ip+':'+p+'/'+t+'   ·   '+pr)
 }
 el('delta').showModal()
 }
 })
 node(panel,'p','Clique sur un groupe pour consulter les lignes. Une absence ne confirme pas une correction.'+(a.hosts!==b.hosts?' Attention, le nombre d’équipements diffère.':''))
 }
 node(panel,'h2','Constats par audit et par priorité')
 if(items.length<2){node(panel,'p','Importe un autre audit ou ouvre la démo pour comparer plusieurs dates.');return}
 const legend=node(panel,'div');legend.className='legend'
 const palette=['#109d91','#dc485a','#ec842b','#cd9b12','#5488df','#8291ac']
 const names=['Total',...priorities]
 const max=Math.max(4,...data.flatMap(r=>r.filter((_,i)=>!muted.has(i))))
 const top=Math.ceil(max/4)*4
 const x=i=>58+650*i/(data.length-1),y=n=>232-198*n/top
 let svg='<svg viewBox="0 0 760 280" role="img" aria-label="Nombre de constats par audit, du plus ancien au plus récent" font-size="13" fill="currentColor">'
 for(let i=0;i<=4;i++){
 const v=top*i/4
 svg+='<path d="M50 '+y(v)+'H723" stroke="currentColor" opacity=".14"/><text x="42" y="'+(y(v)+4)+'" text-anchor="end">'+v+'</text>'
 }
 data.forEach((row,i)=>{
 if(i===data.length-1||i%Math.ceil(data.length/7)===0&&i<data.length-1){
 const dt=new Date(items[i].date)
 const label=isNaN(dt)?'#'+(i+1):dt.toLocaleDateString('fr-FR',{day:'2-digit',month:'short'})
 svg+='<text x="'+x(i)+'" y="257" text-anchor="middle">'+label+'</text>'
 }
 })
 names.forEach((name,j)=>{
 if(j===5&&!data.some(r=>r[j]))return
 const color=palette[j],button=node(legend,'button',name)
 button.style.borderLeft='5px solid '+color
 button.style.opacity=muted.has(j)?.45:1
 button.onclick=()=>{if(muted.has(j))muted.delete(j);else muted.add(j);trend(a,b)}
 if(muted.has(j))return
 svg+='<polyline stroke="'+color+'" stroke-width="'+(j?2:3.5)+'" fill="none" points="'+data.map((r,i)=>x(i)+','+y(r[j])).join(' ')+'"/>'
 data.forEach((r,i)=>{
 svg+='<circle cx="'+x(i)+'" cy="'+y(r[j])+'" r="4" fill="'+color+'"><title>'+name+' : '+r[j]+'</title></circle>'
 if(!j&&data.length<=10)svg+='<text x="'+x(i)+'" y="'+(y(r[j])-10)+'" text-anchor="middle" font-weight="bold">'+r[j]+'</text>'
 })
 })
 const plot=node(panel,'div');plot.innerHTML=svg+'</svg>'
 const table=node(panel,'table')
 const head=table.createTHead().insertRow()
 for(const title of ['Audit',...names])node(head,'th',title)
 const tbody=table.createTBody()
 items.forEach((item,i)=>{
 const tr=tbody.insertRow()
 for(const v of [datestr(item.date),...data[i]])tr.insertCell().textContent=v
 tr.onclick=()=>{let idx=items.length-1-i;el('audit').selectedIndex=idx;el('base').selectedIndex=idx+1<items.length?idx+2:0;draw()}
 })
}
