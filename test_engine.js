const assert=require('node:assert/strict'),fs=require('node:fs');
const D=require('./data.json'),E=require('./engine.js')(D);
assert.equal(D.personality.length,6);assert.equal(D.interest.length,8);assert.equal(D.adaptivePrompts.length,4);assert.equal(D.leaves.length,247);
const baseData=JSON.parse(require('child_process').execFileSync('git',['show','HEAD:data.json'],{encoding:'utf8'}));
for(let i=0;i<14;i++){
 const before=i<6?baseData.personality[i]:baseData.interest[i-6],after=E.question(i,[]);
 assert.equal(after.title,before.title);assert.equal(after.prompt,before.prompt);assert.deepEqual(after.options.map(o=>o.text),before.options.map(o=>o.text));
}
for(const q of [...D.personality,...D.interest])assert.equal(q.options.length,4);
const examples={},lastAnswerResults=[new Set(),new Set(),new Set(),new Set()];
for(const unit of D.units.filter(u=>u.id!=='hc')){
 for(let variant=0;variant<4&&!examples[unit.id];variant++){
  const a=Array(6).fill(0);
  for(const q of D.interest){const max=Math.max(...q.options.map(o=>o.units[unit.id]||0)),choices=q.options.map((o,i)=>i).filter(i=>(q.options[i].units[unit.id]||0)===max);a.push(choices[variant%choices.length]);}
  const idx=E.question(14,a).options.findIndex(o=>o.unitId===unit.id);if(idx<0)continue;a.push(idx);
  for(const q of D.adaptivePrompts.slice(1))a.push(q.options.map((o,i)=>({i,s:o.units[unit.id]||0})).sort((x,y)=>y.s-x.s)[0].i);
  const r=E.result(a);if(r.unit.id===unit.id)examples[unit.id]=a;
 }
 assert(examples[unit.id],'unit cannot win: '+unit.id);
 for(let j=0;j<4;j++){const a=examples[unit.id].slice();a[17]=j;lastAnswerResults[j].add(E.result(a).unit.id);}
}
for(const set of lastAnswerResults)assert(set.size>=5,'final answer must not map to a fixed unit');
for(let i=0;i<1000;i++){
 const a=[];
 for(let j=0;j<18;j++){
  const q=E.question(j,a);assert.equal(q.options.length,4);
  if(j>=14){const visible=[q.title,q.prompt,...q.options.map(o=>o.text)].join(' ');assert(!/学院|研究院|研究所|学系|本科|硕士|博士|确认.*归属/.test(visible));for(const o of q.options){assert(!o.sub);assert(!o.leafId);assert(!o.leafIds);}}
  a.push((i*7+j*3+Math.floor(i/(j+1)))%4);
 }
 const r=E.result(a);assert(r.unit&&r.leaf);assert.equal(r.finalChoiceConfirmed,false);assert.equal(r.unit.id,r.leaf.unit);
 assert.equal(r.unit.id,E.ranking(a)[0].unit.id);
}
assert.deepEqual(E.validateAnswers([0,1,8,2]),[0,1]);assert.deepEqual(E.validateAnswers('bad'),[]);
const a=Array(18).fill(0),r1=E.result(a),b=a.slice();b.splice(0,6,3,2,1,3,1,2);assert.equal(E.result(b).unit.id,r1.unit.id,'personality must not select the academic unit');
fs.writeFileSync(__dirname+'/research/scored-outcome-examples.json',JSON.stringify(examples,null,2));
console.log(JSON.stringify({primaryUnits:Object.keys(examples).length,catalogueEntries:D.leaves.length,randomPaths:1000,hiddenLabels:true,finalAnswerDoesNotSelectUnit:true,first14Unchanged:true,passed:true}));
