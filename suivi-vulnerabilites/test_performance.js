const assert=require('node:assert/strict')
const indicators=require('./performance.js')
const audit={date:'2026-03-01T12:00:00Z',rows:{a:[],b:[],c:[],d:[],e:[]}}
const now=new Date('2026-03-11T12:00:00Z')
const event=(day,status,due='')=>['2026-03-'+day+' 12:00:00',[status,'',due,'']]
const changes={
 a:[event('02',4),event('03',1),event('05',4,'2026-03-07'),event('08',4)],
 b:[event('04',4,'2026-03-02')],
 c:[event('03',6)],
 d:[event('04',1,'2026-03-07')],
 e:[event('05',5)]
}
const k=indicators(audit,[audit],changes,now)
assert.equal(k.mttr,3.5)
assert.equal(k.sla,50)
assert.equal(k.reopened,1)
assert.equal(k.fp,1)
assert.equal(k.missing,1)
assert.equal(k.age,10)
assert.equal(k.late,1)
assert.equal(k.accepted,1)
const empty=indicators(audit,[audit],{},now)
assert.equal(empty.mttr,null)
assert.equal(empty.sla,null)
assert.equal(empty.undated,5)
assert.equal(indicators(audit,[],{},now).age,null)
