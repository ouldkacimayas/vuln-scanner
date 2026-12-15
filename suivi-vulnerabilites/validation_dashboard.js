let qualityVersion=0
function exportReview(data){
 const quote=value=>{
  let s=String(value??'')
  if(/^\s*[=+@-]/.test(s))s="'"+s
  return '"'+s.replaceAll('"','""')+'"'
 }
 const records=[['Audit','Constat','Priorité','Verdict','Source','Justification','Date UTC']]
 for(const r of data.rows)records.push([data.date||'SIMULATION',r.label,r.priority,r.verdict,r.source,r.reason,r.stamp])
 const csv=records.map(line=>line.map(quote).join(';')).join('\r\n')
 const link=document.createElement('a')
 link.href=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv;charset=utf-8'}))
 link.download=data.demo?'simulation-validation.csv':'validation-'+data.uid.slice(0,10)+'.csv'
 link.click()
 setTimeout(()=>URL.revokeObjectURL(link.href),1000)
}
async function refreshQuality(){
 const version=++qualityVersion
 const audit=audits?.[el('audit').selectedIndex]
 if(!audit)return
 const panel=el('quality')
 panel.textContent='Chargement…'
 try{
 const demo=!!el('exampleBtn').dataset.demo
 const data=await post('/quality',{uid:audit.uid,demo})
 if(version!==qualityVersion)return
 panel.replaceChildren()
 const s=data.stats
 const pct=n=>n===null?'Non calculable':n.toLocaleString('fr-FR')+' %'
 node(panel,'small',demo?'SIMULATION INDÉPENDANTE · 30 CAS FICTIFS SUR 292 · LECTURE SEULE':'REVUE DOCUMENTAIRE · '+datestr(data.date))
 node(panel,'h2',s.reviewed+' / '+data.rows.length+' constats examinés dans la sélection')
 const cards=node(panel,'section')
 for(const [name,value] of [['Précision',s.precision],['Faux positifs parmi les verdicts tranchés',s.fdr],['Indéterminés',s.uncertain],['Couverture de l’audit',s.coverage]]){
 const card=node(cards,'article',name);node(card,'strong',pct(value))
 }
 const plot=node(panel,'div')
 for(const [label,n,color] of [['Confirmés',s.vp,'#159f91'],['Faux positifs',s.fp,'#df586c'],['Indéterminés',s.unknown,'#c38b18'],['À examiner',data.rows.length-s.reviewed,'#869ab6']]){
 const row=node(plot,'div');row.className='line';node(row,'span',label)
 const bar=node(node(row,'i'),'span');bar.style.width=100*n/(data.rows.length||1)+'%';bar.style.background=color
 node(row,'span',String(n))
 }
 node(panel,'p','Résultats descriptifs de la sélection. Précision et proportion de faux positifs excluent les indéterminés. Rappel et taux classique de faux positifs non calculables avec ces seules données.')
 const nav=node(panel,'nav')
 node(nav,'button','Exporter la grille CSV').onclick=()=>exportReview(data)
 if(!demo)node(nav,'button','Voir un exemple fictif').onclick=async()=>{
  if(!el('exampleBtn').dataset.demo)await el('exampleBtn').onclick()
  view(4)
 }
 const wrap=node(panel,'div');wrap.style.overflow='auto'
 const table=node(wrap,'table'),head=table.createTHead().insertRow()
 for(const title of ['Constat','Priorité','Verdict','Justification','Revue'])node(head,'th',title)
 const body=table.createTBody()
 for(const r of data.rows){
 const row=body.insertRow()
 for(const v of [r.label,r.priority,r.verdict||'À examiner',r.reason||'—'])row.insertCell().textContent=v
 const cell=row.insertCell()
 if(!demo)node(cell,'button',r.verdict?'Réviser':'Annoter').onclick=()=>{
 el('caseName').textContent=r.label
 el('proof').value=r.source;el('reason').value=r.reason
 el('verdict').value=r.verdict||'Indéterminé'
 el('errorQuality').textContent=''
 el('annotate').onsubmit=async event=>{
 event.preventDefault()
 const source=el('proof').value.trim(),reason=el('reason').value.trim()
 if(!source||!reason){el('errorQuality').textContent='Source et justification requises.';return}
 try{
 await post('/quality',{uid:data.uid,key:r.key,verdict:el('verdict').value,source,reason})
 el('annotation').close();await refreshQuality()
 }catch(err){el('errorQuality').textContent=err.message}
 }
 el('annotation').showModal()
 }
 }
 }catch(err){if(version===qualityVersion)panel.textContent='Revue indisponible. '+err.message}
}
