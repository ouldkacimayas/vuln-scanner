const assert=require('node:assert/strict')
const priorities=['Urgent','Élevée','Moyenne','Faible','Inconnue']
const rows=Object.fromEntries(Array.from({length:292},(_,i)=>[i,[0,0,0,0,'Urgent']]))
const code=require('node:fs').readFileSync('history.js','utf8')
eval(code+`
const items=simulation({rows})
assert.deepEqual(seriesData(items).map(r=>r[0]),[292,280,265,226,240,219])
assert.deepEqual(compareRows(items[0],items[5]).map(r=>r.length),[0,219,73])
assert.deepEqual(compareRows(items[1],items[2]).map(r=>r.length),[14,226,0])
`)
