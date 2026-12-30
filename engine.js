(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory;else root.UMEngine=factory(root.UM_DATA);})(typeof globalThis!=='undefined'?globalThis:this,function(D){
'use strict';
const units=D.units.filter(u=>u.id!=='hc'),unitById=Object.fromEntries(units.map(u=>[u.id,u])),leafById=Object.fromEntries(D.leaves.map(l=>[l.id,l]));
const leavesOf=id=>D.leaves.filter(l=>l.unit===id);
function baseRanking(answers){
 const raw={},caps={};for(const u of units){raw[u.id]=0;caps[u.id]=0;}
 D.interest.forEach((q,j)=>{const o=q.options[answers[j+6]];for(const u of units){caps[u.id]+=Math.max(...q.options.map(x=>(x.units||{})[u.id]||0));raw[u.id]+=(o?.units||{})[u.id]||0;}});
 return units.map(u=>({unit:u,raw:raw[u.id],cap:caps[u.id],score:caps[u.id]?raw[u.id]/caps[u.id]:0})).sort((a,b)=>b.score-a.score||b.raw-a.raw||a.unit.id.localeCompare(b.unit.id));
}
function question(index,answers){
 if(index<6)return D.personality[index];if(index<14)return D.interest[index-6];
 const template=D.adaptivePrompts[index-14];if(!template)return null;
 if(index===14)return{...template,id:'a1',options:baseRanking(answers.slice(0,14)).slice(0,4).map(r=>({text:r.unit.task,unitId:r.unit.id}))};
 return{...template,id:'a'+(index-13),options:template.options};
}
function ranking(answers){
 const base=baseRanking(answers);if(answers.length<=14)return base;
 const preference=question(14,answers).options[answers[14]]?.unitId;
 return base.map(r=>{
  let raw=0,cap=0;D.adaptivePrompts.slice(1).forEach((q,j)=>{raw+=(q.options[answers[j+15]]?.units||{})[r.unit.id]||0;cap+=Math.max(...q.options.map(o=>(o.units||{})[r.unit.id]||0));});
  return{...r,baseScore:r.score,score:r.score*.8+(preference===r.unit.id ? .05 : 0)+(cap?raw/cap*.15:0)};
 }).sort((a,b)=>b.score-a.score||b.baseScore-a.baseScore||b.raw-a.raw||a.unit.id.localeCompare(b.unit.id));
}
const facetPatterns={
 learning:/教育|教学|课程|学前|小学|中学|学习|测验|评核/,
 people:/心理|公共|社会|传播|人文|管理|澳门|人口|卫生/,
 story:/文学|语言|英文|葡文|日文|翻译|历史|中文|孔子|文化|传播|新闻/,
 creative:/设计|美术|艺术|视觉|建筑/,
 mechanism:/物理|化学|生物|材料|药|医学|生命|营养/,
 systems:/人工智能|数据|计算|机器人|电子|电机|通信|信息|工程|城市|能源|海洋|物联网/,
 planning:/管理|经济|金融|会计|商|旅游|创新|创业/,
 evidence:/数学|统计|数据|实证|检测|测验|科学/,
 practice:/工程|机器人|转化|临床|检测|创业|科普/,
 justice:/法|制度|机制|合规|犯罪/,
 integration:/跨|协同|创新|高等|通用/
};
function fieldRanking(unitId,answers){
 const profile={};D.interest.forEach((q,j)=>{for(const f of q.options[answers[j+6]]?.facets||[])profile[f]=(profile[f]||0)+1;});
 D.adaptivePrompts.slice(1).forEach((q,j)=>{for(const f of q.options[answers[j+15]]?.facets||[])profile[f]=(profile[f]||0)+.5;});
 return leavesOf(unitId).map((leaf,index)=>{const facets=Object.keys(facetPatterns).filter(f=>facetPatterns[f].test(leaf.name));const score=facets.reduce((n,f)=>n+(profile[f]||0),0)/Math.sqrt(facets.length||1);return{leaf,score,index};}).sort((a,b)=>b.score-a.score||a.index-b.index);
}
function result(answers){
 if(answers.length!==18||answers.some(x=>!Number.isInteger(x)||x<0||x>3))throw new Error('需要完成18题');
 const rank=ranking(answers),unit=rank[0].unit,leaf=fieldRanking(unit.id,answers)[0].leaf;
 const traitScores={};D.personality.forEach((q,j)=>{for(const[k,v]of Object.entries(q.options[answers[j]].traits||{}))traitScores[k]=(traitScores[k]||0)+v;});
 const traits=Object.keys(traitScores).sort((a,b)=>traitScores[b]-traitScores[a]).slice(0,2);
 const interests=D.interest.map((q,j)=>q.options[answers[j+6]]),late=D.adaptivePrompts.slice(1).map((q,j)=>q.options[answers[j+15]]);
 const reasons=[...interests,...late].filter(o=>(o.units||{})[unit.id]).sort((a,b)=>b.units[unit.id]-a.units[unit.id]).slice(0,2).map(o=>o.text);
 const domains=new Set(interests.map(o=>o.domain)),second=rank[1]?.unit,crossFaculty=rank.find(r=>r.unit.kind==='学院'&&r.unit.id!==unit.id)?.unit;
 return{unit,leaf,traits,reasons,second,crossFaculty,honours:domains.size>=5,rank:rank.slice(0,4).map(r=>({id:r.unit.id,score:r.score})),finalChoiceConfirmed:false};
}
function validateAnswers(a){if(!Array.isArray(a)||a.length>18)return[];const clean=[];for(let i=0;i<a.length;i++){if(!Number.isInteger(a[i])||a[i]<0||a[i]>3)break;const q=question(i,clean);if(!q||!q.options[a[i]])break;clean.push(a[i]);}return clean;}
return{ranking,question,result,validateAnswers,leavesOf,unitById,leafById,fieldRanking};
});
