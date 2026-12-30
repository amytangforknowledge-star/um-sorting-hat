const fs=require('node:fs'),D=require('./data.json'),E=require('./engine.js')(D),caps={},examples={};
for(let mask=0;mask<65536;mask++){
 let n=mask,a=Array(6).fill(0);for(let j=0;j<8;j++){a.push(n%4);n=Math.floor(n/4);}
 for(const r of E.ranking(a).slice(0,4)){caps[r.unit.id]=(caps[r.unit.id]||0)+1;examples[r.unit.id]??=a;}
}
const missing=D.units.filter(u=>u.id!=='hc'&&!caps[u.id]).map(u=>u.id);
if(missing.length)throw Error('Unreachable units: '+missing.join(','));
fs.writeFileSync(__dirname+'/research/reachable-examples.json',JSON.stringify(examples,null,2));
fs.writeFileSync(__dirname+'/research/candidate-audit.json',JSON.stringify({combinations:65536,coverage:caps,missing},null,2));
console.log('All 19 primary units occur in candidate lists across 65,536 answer combinations.');
