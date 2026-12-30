const assert=require('node:assert/strict'),fs=require('node:fs');
const D=require('./data.json'),E=require('./engine.js')(D);
assert.equal(D.personality.length,6);assert.equal(D.interest.length,8);
for(const q of [...D.personality,...D.interest])assert.equal(q.options.length,4);
const examples=JSON.parse(fs.readFileSync(__dirname+'/research/reachable-examples.json','utf8'));
const reached=new Set();
for(const unit of D.units.filter(u=>u.id!=='hc')){
 const base=examples[unit.id];assert(base,'unit missing from candidates: '+unit.id);
 const q15=E.question(14,base),unitIndex=q15.options.findIndex(o=>o.unitId===unit.id);assert(unitIndex>=0);
 for(let group=0;group<4;group++){
  const a=[...base,unitIndex,group],q17=E.question(16,a);assert.equal(q17.options.length,4);
  for(let routeIndex=0;routeIndex<4;routeIndex++){
   for(let leafIndex=0;leafIndex<4;leafIndex++){
    const b=[...a,routeIndex,leafIndex],q18=E.question(17,b),r=E.result(b);assert.equal(r.leaf.id,q18.options[leafIndex].leafId);reached.add(r.leaf.id);
   }
  }
 }
}
for(const l of D.leaves)assert(reached.has(l.id),'unreachable leaf '+l.id);
for(let i=0;i<1000;i++){
 const a=[];for(let j=0;j<18;j++){const q=E.question(j,a);assert.equal(q.options.length,4);a.push((i*7+j*3+Math.floor(i/(j+1)))%4);}assert(E.result(a).unit);
}
assert.deepEqual(E.validateAnswers([0,1,8,2]),[0,1]);assert.deepEqual(E.validateAnswers('bad'),[]);
const a=Array(18).fill(0),r1=E.result(a),b=a.slice();b.splice(0,6,3,2,1,3,1,2);assert.equal(E.result(b).unit.id,r1.unit.id,'personality must not select the academic unit');
console.log(JSON.stringify({units:D.units.length,primaryUnits:19,reachableLeafRoutes:reached.size,randomPaths:1000,passed:true}));
