function indicators(audit, audits, changes, now=new Date()){
 const day=86400000, today=now.toLocaleDateString('sv-SE')
 const first=new Map()
 for(const a of audits){
  const at=Date.parse(a.date)
  if(!Number.isFinite(at)||at>now.getTime())continue
  for(const key of Object.keys(a.rows))first.set(key,Math.min(first.get(key)??Infinity,at))
 }
 const ages=[],times=[]
 let open=0,late=0,unassigned=0,undated=0,fp=0,missing=0,accepted=0,closed=0,met=0,eligible=0,reopened=0
 for(const key of Object.keys(audit.rows)){
  const events=changes[key]||[]
  const [state,owner,due]=events.at(-1)?.[1]||[0,'','']
  const start=first.get(key)
  let seen=false
  for(const [,f] of events){
   if(f[0]===4){
    seen=true
   }else{
    if(seen&&f[0]<4){reopened++;break}
   }
  }
  // Retenir la première validation de la séquence de clôture courante.
  if(state===4){
   closed++
   let i=events.length-1
   while(i>0&&events[i-1][1][0]===4)i--
   const [stamp,f]=events[i]
   const at=new Date(stamp.replace(' ','T')+'Z')
   if(start!==undefined&&at.getTime()>=start&&at<=now)times.push((at-start)/day)
   if(f[2]&&Number.isFinite(at.getTime())&&at<=now){
    eligible++
    if(at.toLocaleDateString('sv-SE')<=f[2])met++
   }
  }else if(state===6){
   fp++
   const f=events.at(-1)[1]
   if(!f[7]?.trim()||!f[8]?.trim())missing++
  }else if(state===5)accepted++
  else{
   open++
   if(!owner.trim())unassigned++
   if(!due)undated++
   else if(due<today)late++
   if(start!==undefined)ages.push((now-start)/day)
  }
 }
 const mean=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:null
 return {open,closed,accepted,late,unassigned,undated,fp,missing,reopened,met,eligible,
  sla:eligible?100*met/eligible:null,mttr:mean(times),timed:times.length,
  age:mean(ages),dated:ages.length,oldest:ages.length?Math.max(...ages):null}
}
function displayPerformance(audit){
 const panel=el('performance');panel.replaceChildren()
 if(el('exampleBtn').dataset.demo){
  node(panel,'p','La simulation ne contient aucune décision réelle. Quitte la démo pour mesurer les délais.')
  return
 }
 const k=indicators(audit,audits,changes)
 const fmt=(n,unit=' j')=>n===null?'N/D':n.toLocaleString('fr-FR',{maximumFractionDigits:2})+unit
 node(panel,'h2','Délais et engagements')
 const cards=node(panel,'section')
 for(const [title,value,detail] of [
  ['MTTR',fmt(k.mttr),k.timed+' / '+k.closed+' validations datées'],
  ['Échéances respectées',fmt(k.sla,' %'),k.met+' sur '+k.eligible+' clôtures avec échéance'],
  ['Âge moyen',fmt(k.age),k.dated+' constats ouverts datés'],
  ['Plus ancien ouvert',fmt(k.oldest),'Depuis la première observation']]){
  const card=node(cards,'article');node(card,'span',detail);node(card,'strong',value);node(card,'b',title)
 }
 node(panel,'h2','Décisions et actions à suivre')
 for(const [title,n] of [['Ouverts',k.open],['En retard',k.late],['Ouverts sans responsable',k.unassigned],['Ouverts sans échéance',k.undated],['Corrections validées',k.closed],['Rouverts au moins une fois',k.reopened],['Risques acceptés',k.accepted],['Faux positifs déclarés',k.fp],['Faux positifs à documenter',k.missing]]){
  const row=node(panel,'div');row.className='line';node(row,'span',title)
  const bar=node(node(row,'i'),'span');bar.style.width=100*n/(Object.keys(audit.rows).length||1)+'%';bar.style.background='#159f91'
  node(row,'b',String(n))
 }
 node(panel,'p','Statuts actuels des constats de l’audit sélectionné. Les sous-groupes peuvent se recouper. N/D indique une mesure non calculable. Les échéances sont celles du plan d’action, sans SLA contractuel présumé.')
 node(panel,'p','Les faux positifs déclarés ici sont des décisions de suivi. Les verdicts indépendants de Validation et qualité restent propres à chaque audit.')
}
if(typeof module!=='undefined')module.exports=indicators
