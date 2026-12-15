const portals=[
 [/^apache httpd\b/i,'Apache HTTP Server','https://httpd.apache.org/security/','Vérifier la branche et les modules concernés.'],
 [/^postgresql\b/i,'PostgreSQL','https://www.postgresql.org/support/security/','Vérifier la version majeure et les consignes de migration.'],
 [/^mysql\b/i,'Oracle MySQL','https://www.oracle.com/security-alerts/','Vérifier l’édition et la branche MySQL couvertes.'],
 [/^microsoft\b/i,'Microsoft','https://msrc.microsoft.com/update-guide/','Vérifier le numéro de build et les mises à jour cumulatives installées.'],
 [/^openssh\b/i,'OpenSSH','https://www.openssh.org/security.html','Vérifier les rétroportages de la distribution et la distinction client / serveur.'],
 [/^samba\b/i,'Samba','https://www.samba.org/samba/security/','Vérifier la branche du paquet et le rôle du service.']
]
function advice(product,rec){
 const portal=portals.find(([pattern])=>pattern.test(product))
 const imported=typeof rec==='string'?rec.trim():''
 const check=portal?.[3]||'Identifier le fournisseur et vérifier son avis pour la version installée.'
 const action=imported||check+' Si le constat est confirmé, tester le correctif approuvé, prévoir un retour arrière, puis vérifier la version et le fonctionnement après déploiement.'
 return {action, imported:!!imported, vendor:portal?.[1], url:portal?.[2]}
}
function showAdvice(row,saved){
 const detail=advice(row[8],row[7])
 const box=el('advice');box.replaceChildren()
 node(box,'small',detail.imported?'CONSEIL IMPORTÉ · À VÉRIFIER':'PLAN PROPOSÉ · À CONFIRMER')
 node(box,'p',detail.action)
 if(detail.url){
  const link=node(box,'a','Consulter le portail '+detail.vendor)
  link.href=detail.url;link.target='_blank';link.rel='noopener noreferrer'
 }else node(box,'span','Aucun portail identifié automatiquement.')
 node(box,'p','Confirmer le bulletin applicable avant toute décision.')
 const copy=node(box,'button','Ajouter au plan d’action')
 copy.type='button'
 copy.onclick=()=>{
  const note=el('note')
  if(!note.value.includes(detail.action))note.value=[note.value,detail.action].filter(Boolean).join('\n')
  note.focus()
 }
 for(const [i,id] of ['bulletin','temporary','evidence'].entries())el(id).value=saved[i+4]||''
}
if(typeof module!=='undefined')module.exports=advice
