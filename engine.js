(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory;else root.UMEngine=factory(root.UM_DATA);})(typeof globalThis!=='undefined'?globalThis:this,function(D){
'use strict';
const units=D.units.filter(u=>u.id!=='hc'), unitById=Object.fromEntries(units.map(u=>[u.id,u])), leafById=Object.fromEntries(D.leaves.map(l=>[l.id,l]));
const leavesOf=id=>D.leaves.filter(l=>l.unit===id);
function ranking(answers){
 const raw={},caps={};for(const u of units){raw[u.id]=0;caps[u.id]=0;}
 D.interest.forEach((q,j)=>{const o=q.options[answers[j+6]];for(const u of units){caps[u.id]+=Math.max(...q.options.map(x=>(x.units||{})[u.id]||0));raw[u.id]+=(o?.units||{})[u.id]||0;}});
 return units.map(u=>({unit:u,raw:raw[u.id],cap:caps[u.id],score:caps[u.id]?raw[u.id]/caps[u.id]:0})).sort((a,b)=>b.score-a.score||b.raw-a.raw||a.unit.id.localeCompare(b.unit.id));
}
function leafOption(l){return{text:l.task,leafId:l.id,unitId:l.unit,sub:l.name};}
function diverseLeaves(leading,rank,count=4){
 const out=leading.slice();
 for(const r of rank){if(out.length>=count)break;if(!out.some(l=>l.unit===r.unit.id)){const l=leavesOf(r.unit.id)[0];if(l)out.push(l);}}
 for(const l of D.leaves){if(out.length>=count)break;if(!out.some(x=>x.id===l.id))out.push(l);}
 return out.slice(0,count);
}
function question(index,answers){
 if(index<6)return D.personality[index];if(index<14)return D.interest[index-6];
 const rank=ranking(answers),template=D.adaptivePrompts[index-14];let options=[];
 if(index===14){options=rank.slice(0,4).map(r=>({text:r.unit.task,unitId:r.unit.id,sub:r.unit.name}));}
 if(index===15){
  const previous=question(14,answers).options[answers[14]];if(!previous)return null;
  const pool=leavesOf(previous.unitId);let groups=Object.values(pool.reduce((acc,l)=>{(acc[l.category||'学系、中心与研究方向']??=[]).push(l);return acc;},{}));
  if(groups.some(g=>g.length>16)||groups.length>4){groups=[[],[],[],[]];pool.forEach((l,j)=>groups[Math.min(3,Math.floor(j/Math.ceil(pool.length/4)))].push(l));}
  const choices=groups.filter(g=>g.length).map(g=>({text:g[0].category+'：'+g.slice(0,2).map(l=>l.short).join('、')+(g.length>2?'等':''),leafIds:g.map(l=>l.id),unitId:previous.unitId,sub:g.length+'条可继续探索的线索'}));
  for(const r of rank){if(choices.length>=4)break;if(r.unit.id!==previous.unitId){const l=leavesOf(r.unit.id)[0];choices.push({text:l.short,leafIds:[l.id],unitId:l.unit,sub:r.unit.name});}}
  options=choices.slice(0,4);
 }
 if(index===16){
  const group=question(15,answers)?.options[answers[15]];if(!group)return null;
  const initial=group.leafIds.map(id=>leafById[id]),groups=[[],[],[],[]];initial.forEach((l,j)=>groups[Math.min(3,Math.floor(j/Math.ceil(initial.length/4)))].push(l));
  options=groups.filter(g=>g.length).map(g=>({text:g.map(l=>l.short).join(' · '),leafIds:g.map(l=>l.id),unitId:g[0].unit,sub:g.length===1?g[0].kind:'一组相邻的探索线索'}));
  for(const l of diverseLeaves([],rank)){if(options.length>=4)break;if(!initial.some(x=>x.id===l.id))options.push({text:l.short,leafIds:[l.id],unitId:l.unit,sub:unitById[l.unit].name});}
 }
 if(index===17){
  const selected=question(16,answers)?.options[answers[16]];if(!selected)return null;
  options=diverseLeaves(selected.leafIds.map(id=>leafById[id]),rank).map(leafOption);
 }
 return {...template,id:'a'+(index-13),options};
}
function result(answers){
 if(answers.length!==18||answers.some(x=>!Number.isInteger(x)||x<0||x>3))throw new Error('需要完成18题');
 const selected=question(17,answers).options[answers[17]],leaf=leafById[selected.leafId],unit=unitById[leaf.unit],rank=ranking(answers);
 const traitScores={};D.personality.forEach((q,j)=>{for(const[k,v]of Object.entries(q.options[answers[j]].traits||{}))traitScores[k]=(traitScores[k]||0)+v;});
 const traits=Object.keys(traitScores).sort((a,b)=>traitScores[b]-traitScores[a]).slice(0,2);
 const interests=D.interest.map((q,j)=>q.options[answers[j+6]]);
 const reasons=interests.filter(o=>(o.units||{})[unit.id]).sort((a,b)=>b.units[unit.id]-a.units[unit.id]).slice(0,2).map(o=>o.text);
 const domains=new Set(interests.map(o=>o.domain));
 const second=rank.find(r=>r.unit.id!==unit.id)?.unit;
 const crossFaculty=rank.find(r=>r.unit.kind==='学院'&&r.unit.id!==unit.id)?.unit;
 return {unit,leaf,traits,reasons,second,crossFaculty,honours:domains.size>=5,rank:rank.slice(0,4).map(r=>({id:r.unit.id,score:r.score})),finalChoiceConfirmed:true};
}
function validateAnswers(a){
 if(!Array.isArray(a)||a.length>18)return[];const clean=[];
 for(let i=0;i<a.length;i++){if(!Number.isInteger(a[i])||a[i]<0||a[i]>3)break;const q=question(i,clean);if(!q||!q.options[a[i]])break;clean.push(a[i]);}return clean;
}
return{ranking,question,result,validateAnswers,leavesOf,unitById,leafById};
});
