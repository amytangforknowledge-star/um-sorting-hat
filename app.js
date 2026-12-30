/* Original UI and game logic © 2026 唐杉. All participant data remains on this device. */
(()=>{'use strict';
const D=window.UM_DATA,E=window.UMEngine,$=s=>document.querySelector(s),main=$('#main'),bg=$('#bgm');
let lang='zh-Hans',answers=[],position=-1,nickname='',view='home',currentResult=null,revealTimer=null,renderToken=0,saveImage=null,audioEnabled=false,audioContext=null,previousView='home';
const KEY='um-sorting-hat.v1',t=s=>lang==='zh-Hant'?String(s).replace(/./gu,c=>window.UM_TC?.[c]||c):String(s);
function readStore(){try{const saved=JSON.parse(localStorage.getItem(KEY)||'null');if(saved&&saved.version===D.version){answers=E.validateAnswers(saved.answers);nickname=typeof saved.nickname==='string'?Array.from(saved.nickname).slice(0,12).join(''):'';lang=saved.lang==='zh-Hant'?'zh-Hant':'zh-Hans';}}catch{}}
function persist(){try{localStorage.setItem(KEY,JSON.stringify({version:D.version,answers,nickname,lang}));}catch{}}
function el(tag,props={},...children){const n=document.createElement(tag);for(const[k,v]of Object.entries(props)){if(k==='class')n.className=v;else if(k==='text')n.textContent=t(v);else if(k==='onClick')n.addEventListener('click',v);else if(k==='htmlFor')n.htmlFor=v;else n.setAttribute(k,v);}children.flat().filter(x=>x!==null&&x!==undefined).forEach(c=>n.append(c instanceof Node?c:document.createTextNode(t(c))));return n;}
function button(text,fn,cls='secondary'){return el('button',{class:cls,text,onClick:fn,type:'button'});}
function toast(message){$('#toast').textContent=t(message);$('#toast').classList.add('show');clearTimeout(toast.timer);toast.timer=setTimeout(()=>$('#toast').classList.remove('show'),3500);}
function focusMain(){main.focus({preventScroll:true});window.scrollTo({top:0,behavior:'instant'});}
function audioUI(){const b=$('#audio-button');b.textContent=t(audioEnabled?'♫ 音乐开':'♫ 音乐关');b.setAttribute('aria-pressed',String(audioEnabled));}
async function toggleAudio(){if(audioEnabled){audioEnabled=false;bg.pause();}else{try{bg.volume=.24;await bg.play();audioEnabled=true;}catch{audioEnabled=false;toast('音乐未能播放，请再点一次或检查设备音量。');}}audioUI();}
function cue(kind='select'){if(!audioEnabled)return;try{audioContext??=new(window.AudioContext||window.webkitAudioContext)();audioContext.resume();const o=audioContext.createOscillator(),g=audioContext.createGain();o.type='sine';o.frequency.setValueAtTime(kind==='reveal'?1040:720,audioContext.currentTime);g.gain.setValueAtTime(.035,audioContext.currentTime);g.gain.exponentialRampToValueAtTime(.001,audioContext.currentTime+.12);o.connect(g);g.connect(audioContext.destination);o.start();o.stop(audioContext.currentTime+.13);}catch{}}
function translateChrome(){document.documentElement.lang=lang;document.title=t('澳大分院帽 · UM Sorting Hat');$('.brand-type').firstChild.textContent=t('澳大分院帽');$('#catalog-button').textContent=t('学术图鉴');$('#about-button').textContent=t('方法与来源');$('#lang-button').textContent=lang==='zh-Hans'?'繁':'简';$('#lang-button').setAttribute('aria-label',lang==='zh-Hans'?'切换为繁体中文':'切換為簡體中文');$('footer span:first-child').textContent=t('© 2026 唐杉｜创作与开发');$('footer span:nth-child(2)').textContent=t('非澳大官方项目 · 趣味兴趣匹配');audioUI();}
function setView(next){clearTimeout(revealTimer);view=next;renderToken++;saveImage=null;render();focusMain();}
function render(){translateChrome();main.replaceChildren();if(view==='home')home();if(view==='quiz')quiz();if(view==='reveal')reveal();if(view==='result')result();if(view==='catalog')catalog();}
function home(){
 const copy=el('div',{class:'hero-copy'},el('div',{class:'eyebrow',text:'UNIVERSITY OF MACAU · A CAMPUS DAYDREAM'}),el('h1',{},'如果重选一次，',el('br'),el('em',{text:'你会属于哪里？'})),el('p',{class:'intro',text:'从伍宜孙图书馆的一张神秘地图出发，走过18场校园奇遇。让好奇心带路，寻找你的学院、研究院与下一条探索线索。'}),el('div',{class:'hero-meta'},el('span',{text:'18道四选一'}),el('span',{text:'约3—5分钟'}),el('span',{text:'可匿名生成'})));
 const start=button('戴上分院帽  ↗',()=>{if(answers.length){openDialog('重新开始？',el('div',{},el('p',{text:'重新开始会清除本次设备上的答题进度。昵称可以在新结果上重新填写。'}),button('确认重新开始',()=>{answers=[];nickname='';persist();$('#info-dialog').close();position=0;setView('quiz');},'primary')));}else{position=0;setView('quiz');}},'primary');copy.append(start);
 if(answers.length)copy.append(button(answers.length===18?'查看上次的分院结果':'继续上次的校园奇遇',()=>{if(answers.length===18){currentResult=E.result(answers);setView('result');}else{position=answers.length;setView('quiz');}},'text-button resume'));
 copy.append(el('p',{class:'micro',text:'原创校园人格与兴趣游戏，非官方项目。结果不是心理测评、专业能力评估或升学建议。'}));
 const art=el('div',{class:'hero-art'},el('span',{class:'star one',text:'✦'}),el('img',{src:window.UM_ASSETS?.hat||'assets/hat.svg',alt:'原创蓝金色分院帽与校园、湖面轮廓插画',width:'600',height:'600'}),el('span',{class:'star two',text:'✧'}),el('div',{class:'art-note',text:'A little curiosity. A different possibility.'}));main.append(el('section',{class:'hero fade-in'},copy,art));
}
function quiz(){
 const q=E.question(position,answers);if(!q){position=Math.min(answers.length,13);render();return;}
 const stage=position<6?'认识你的步调':position<14?'寻找兴趣坐标':'沿线索继续探索';
 const wrap=el('section',{class:'quiz fade-in'},el('div',{class:'section-top'},el('span',{text:stage}),el('span',{text:String(position+1).padStart(2,'0')+' / 18'})),el('div',{class:'progress-track',role:'progressbar','aria-valuemin':'0','aria-valuemax':'18','aria-valuenow':String(position),'aria-label':t('答题进度')},el('div',{class:'progress-fill',style:'width:'+(position/18*100)+'%'})),el('div',{class:'question-number',text:'Chapter '+String(position+1).padStart(2,'0')}),el('h1',{text:q.title}),el('p',{class:'question-prompt',text:q.prompt}));
 const options=el('div',{class:'options'});
 q.options.forEach((o,index)=>{const b=el('button',{class:'option'+(answers[position]===index?' selected':''),'aria-pressed':String(answers[position]===index),type:'button',onClick:()=>choose(index)},el('span',{class:'letter',text:'ABCD'[index]}),el('span',{class:'option-text'},o.text,position>=14&&o.sub?el('small',{style:'display:block;opacity:.65;font-size:10px;margin-top:4px',text:o.sub}):null));options.append(b);});
 wrap.append(options,el('div',{class:'quiz-bottom'},button(position?'← 上一题':'← 返回首页',()=>{if(position){position--;render();focusMain();}else setView('home');},'text-button'),el('span',{class:'quiz-note',text:position>=14?'按兴趣继续选择；可跨回其他方向。':'没有标准答案，选更像自己的那一项。'})));main.append(wrap);
}
function choose(index){
 cue();if(answers[position]!==index){answers=answers.slice(0,position);answers.push(index);}persist();
 if(position===17){currentResult=E.result(answers);setView('reveal');}else{position++;render();focusMain();}
}
function reveal(){const token=renderToken;main.append(el('section',{class:'reveal'},el('img',{src:window.UM_ASSETS?.hat||'assets/hat.svg',alt:'正在轻晃的分院帽'}),el('div',{class:'eyebrow',text:'YOUR NEXT POSSIBILITY'}),el('h1',{text:'地图上的微光，正慢慢聚拢。'}),el('p',{text:'你愿意停留的地方，藏着下一段探索。'}),button('跳过动画',()=>setView('result'),'text-button')));cue('reveal');revealTimer=setTimeout(()=>{if(view==='reveal'&&token===renderToken)setView('result');},matchMedia('(prefers-reduced-motion: reduce)').matches?150:3000);}
function makeCertificate(r){const participant=el('div',{class:'participant'});participant.textContent=nickname?nickname+' '+t('的分院证书'):t('一位校园漫游者的分院证书');const card=el('article',{class:'certificate',id:'certificate'},el('div',{class:'small-heading',text:'UM · A CERTIFICATE OF POSSIBILITY'}),el('img',{class:'campus-mark',src:window.UM_ASSETS?.hat||'assets/hat.svg',alt:''}),participant,el('h1',{text:r.unit.title}),el('div',{class:'keywords'},r.unit.keywords.map(k=>el('span',{class:'tag',text:k}))),el('div',{class:'unit-name',text:r.unit.name}),el('div',{class:'unit-abbr',text:r.unit.abbr}),el('div',{class:'field-name'},r.leaf.name,el('div',{class:'field-type',text:r.leaf.kind+' · 兴趣探索匹配'})),el('blockquote',{text:r.unit.verse}));if(r.honours)card.append(el('div',{class:'badge',text:'✦ 跨学科探索 · 荣誉学院灵感徽章'}));card.append(el('div',{class:'credit'},'© 2026 唐杉｜创作与开发',el('br'),'非澳大官方项目 · 娱乐兴趣匹配 · 非真实录取证书'));return card;}
function result(){
 const r=currentResult||E.result(answers);currentResult=r;
 const copy=el('section',{class:'result-copy'},el('div',{class:'eyebrow',text:'YOUR CAMPUS CONSTELLATION'}),el('h2',{text:'另一种可能，正在这里等你。'}));
 const traits=r.traits.map(x=>D.traits[x]);copy.append(el('p',{text:traits.join('；')+'。这些是本次选择里的叙事线索，不是固定的人格标签。'}));
 const ex=el('div',{class:'explain'},el('h3',{text:'为什么走到这里？'}));
 if(r.reasons.length)ex.append(el('p',{text:'你曾选择：'+r.reasons.map(x=>'「'+x.replace(/[。！]$/,'')+'」').join('，')+'。'}));
 ex.append(el('p',{text:'前8道兴趣选择生成探索候选；最后4题逐步细分。你最后确认保留的任务是：'+r.leaf.task}));
 if(!r.reasons.length)ex.append(el('p',{text:'你的最后选择跨出了最初的候选方向，因此这份结果主要依据后续细分与最终确认。'}));copy.append(ex);
 if(r.second)copy.append(el('h3',{text:r.unit.kind==='学院'?'也可以探索的归属':'另一条兴趣线索'}),el('p',{text:r.second.name+' · '+r.second.title}));
 if(r.unit.kind!=='学院'&&r.crossFaculty)copy.append(el('h3',{text:'跨学科学院推荐'}),el('p',{text:r.crossFaculty.name+'。这是兴趣关联，不是正式隶属或联合培养关系。'}));
 if(r.honours)copy.append(el('p',{class:'micro',text:'荣誉学院徽章依据本次选择涉及的兴趣类别生成，是游戏设定，不表示达到官方选拔要求。'}));
 const input=el('input',{id:'participant-name',type:'text',maxlength:'24',placeholder:t('可选；留空即匿名'),autocomplete:'off','aria-label':t('参与者昵称')});input.value=nickname;
 copy.append(el('label',{class:'name-label',htmlFor:'participant-name',text:'参与者署名（每次可改，最多12个字符）'}),el('div',{class:'name-row'},input,button('更新署名',()=>{nickname=Array.from(input.value.trim()).slice(0,12).join('');persist();render();toast('证书署名已更新。');})),el('p',{class:'micro',text:'昵称与答题进度仅保存在本设备。音乐默认关闭；无需登录，不收集联系方式。'}));
 copy.append(el('div',{class:'result-actions'},button('保存分院证书 ↓',async()=>{const b=$('#save-button');if(b)b.disabled=true;try{saveImage=await drawCard(r);await saveCard(saveImage);}catch{toast('证书未能保存，可截图保留。');}finally{if(b)b.disabled=false;}},'primary'),button('查看学科详情',()=>openUnit(r.unit),'secondary')));copy.querySelector('.result-actions .primary').id='save-button';
 copy.append(el('div',{class:'result-actions'},button('返回修改答案',()=>{position=13;setView('quiz');},'text-button'),button('重新遇见另一种可能',()=>setView('home'),'text-button')));
 const img=el('img',{id:'result-image',class:'result-image',alt:'可长按保存的个人分院证书'});copy.append(img);
 main.append(el('div',{class:'result-layout fade-in'},makeCertificate(r),copy));
}
function officialLink(url,label){if(!/^https:\/\//.test(url||''))return null;return el('a',{href:url,target:'_blank',rel:'noopener noreferrer',class:'official-link',text:label});}
function catalog(){
 const header=el('div',{class:'catalog-header'},el('div',{},el('div',{class:'eyebrow',text:'THE ACADEMIC ATLAS'}),el('h1',{text:'澳大学术图鉴'})),button('返回',()=>setView(previousView==='catalog'?'home':previousView),'text-button'));
 const intro=el('p',{class:'catalog-intro',text:'按现行官网整理学院、研究院、研究所与下属单位。学系、研究中心、学位课程分别标注。研究生招生目录含2027/2028条目，拟开设且待批准的课程不进入默认匹配池。资料核对：2026年12月30日。'});
 const search=el('input',{class:'catalog-search',type:'search',placeholder:t('搜索单位、缩写或课程，例如 IAIBS、心理、药物…'),'aria-label':t('搜索学术图鉴')});
 const grid=el('div',{class:'catalog-grid'});
 function update(){const query=search.value.trim().toLowerCase();grid.replaceChildren();for(const u of D.units){const searchable=[u.name,u.name_zh_hant,u.abbr,...u.children.map(c=>c.name_zh_hant),...u.programme_groups.flatMap(g=>g.lines)].join(' ').toLowerCase();if(query&&!searchable.includes(query)&&!t(searchable).includes(query))continue;const count=D.leaves.filter(l=>l.unit===u.id).length;grid.append(el('button',{class:'catalog-card',type:'button',onClick:()=>openUnit(u)},el('span',{class:'abbr',text:u.abbr}),el('h2',{text:u.name}),el('p',{text:u.id==='hc'?'附加探索徽章 · 不作学科主结果':count+'个游戏探索方向 · '+u.programme_groups.length+'组研究生课程目录'}),el('span',{class:'label',text:u.kind+' · 查看官方单位与课程 →'})));}if(!grid.children.length)grid.append(el('p',{class:'empty',text:'未找到对应条目，可试试中文名称或英文缩写。'}));}
 search.addEventListener('input',update);main.append(header,intro,search,grid);update();
}
function openUnit(u){
 const content=el('section',{class:'unit-detail'},el('p',{text:u.verse}),officialLink(u.url,'访问单位官网 ↗'));
 if(u.id==='hc')content.append(el('p',{text:'荣誉学院以跨学科培养为特色。本游戏仅以附加探索徽章致意，不模拟官方招生或选拔。'}));
 content.append(el('h3',{text:'学系、中心与探索方向'}));const routes=el('div',{class:'route-list'});
 D.leaves.filter(l=>l.unit===u.id).forEach(l=>routes.append(el('span',{class:'route-label',text:l.name+' · '+l.kind})));content.append(routes);
 for(const g of u.programme_groups){const group=el('div',{class:'programme-group'},el('h3',{text:g.level+'课程目录 · '+g.academicYear}),el('div',{class:'programme-lines',text:g.lines.join('\n')}),officialLink(g.source,'官方原始课程目录 ↗'));content.append(group);}
 if(!u.programme_groups.length&&u.id!=='hc')content.append(el('p',{class:'micro',text:'研究生院集中目录未单列该单位的课程组。上方探索方向不等于该单位独立开设同名学位。'}));
 content.append(el('p',{class:'micro',text:'带“*”及待批准说明的课程保留官网状态，不表示已正式运行。课程归属、名称与招生安排以官方最新资料为准。'}));openDialog(u.name,content);
}
function openDialog(title,content){$('#dialog-title').textContent=t(title);$('#dialog-content').replaceChildren(content);if(!$('#info-dialog').open)$('#info-dialog').showModal();}
function about(){const c=el('div',{},el('p',{text:D.method}),el('p',{text:'匹配规则：兴趣题积分除以各单位在题库中的可得分上限；所得顺序只用于产生下一阶段候选，不是录取概率。细分题覆盖下属方向，最后一题由参与者确认一条探索路径。6道人格题不参与学术归属排名。'}),el('p',{text:'所有题目、称号与匹配映射均为原创游戏设计。当前不是经过验证的心理测量工具；不会显示大五人格分数、百分位或能力结论。'}),el('p',{text:'隐私：不使用统计追踪、远程表单或云端数据库。音频与插画随包提供。答题与昵称保留在本设备，可随时清除。'}),el('p',{text:'创作者：唐杉。学校与第三方名称归各自权利人所有；本项目不使用官方校徽，不代表学校。'}),el('h3',{text:'官方资料来源'}));for(const s of D.sources)c.append(officialLink(s.url,s.name));c.append(button('清除本设备测试记录',()=>{answers=[];nickname='';persist();$('#info-dialog').close();setView('home');toast('本设备测试记录已清除。');},'secondary'));openDialog('方法、隐私与来源',c);}
async function drawCard(r){
 await document.fonts.ready;const canvas=document.createElement('canvas');canvas.width=1080;canvas.height=1540;const c=canvas.getContext('2d');
 c.fillStyle='#fcf7eb';c.fillRect(0,0,1080,1540);c.strokeStyle='#b58b48';c.lineWidth=2;c.strokeRect(35,35,1010,1470);c.lineWidth=1;c.strokeRect(48,48,984,1444);
 function txt(text,y,size=30,color='#15324e',font='serif',raw=false){c.fillStyle=color;c.font=`${size}px ${font==='serif'?'"Noto Serif CJK SC","Songti SC",serif':'"Noto Sans CJK SC",sans-serif'}`;c.textAlign='center';c.fillText(raw?text:t(text),540,y);}
 function wrap(text,y,size=30,maxWidth=830,lineHeight=54){c.font=`${size}px "Noto Serif CJK SC","Songti SC",serif`;let line='';for(const ch of Array.from(t(text))){if(c.measureText(line+ch).width>maxWidth&&line){txt(line,y,size);line=ch;y+=lineHeight;}else line+=ch;}if(line){txt(line,y,size);y+=lineHeight;}return y;}
 txt('UM · A CERTIFICATE OF POSSIBILITY',125,22,'#96713e','sans');txt('澳大分院帽',188,35);
 // An original architectural motif, not an official university mark.
 c.strokeStyle='#bcc7cd';c.lineWidth=2;for(let i=0;i<9;i++){const x=255+i*66;const h=i>2&&i<6?105:70;c.strokeRect(x,357-h,48,h);c.beginPath();c.moveTo(x+17,357-h+18);c.lineTo(x+17,340);c.stroke();}c.beginPath();c.arc(540,265,57,Math.PI,0);c.stroke();c.beginPath();c.ellipse(540,387,330,22,0,0,Math.PI);c.stroke();
 txt(nickname?nickname+' '+t('的分院证书'):t('一位校园漫游者的分院证书'),459,26,'#647482','sans',true);txt(r.unit.title,560,72);
 txt(r.unit.keywords.join('  /  '),635,26,'#98713a','sans');let y=wrap(r.unit.name,738,44,850,64);txt(r.unit.abbr,y+8,25,'#98713a','sans');
 c.strokeStyle='#d2bd94';c.beginPath();c.moveTo(175,y+48);c.lineTo(905,y+48);c.stroke();y=wrap(r.leaf.name,y+110,35,810,51);txt(r.leaf.kind+' · 兴趣探索匹配',y+4,21,'#647482','sans');
 y=wrap(r.unit.verse,Math.max(y+100,1035),30,800,53);
 if(r.honours)txt('✦ 跨学科探索 · 荣誉学院灵感徽章',Math.max(y+35,1235),24,'#98713a','sans');
 txt('非澳大官方项目 · 娱乐兴趣匹配 · 非真实录取证书',1395,20,'#647482','sans');txt('© 2026 唐杉｜创作与开发',1442,20,'#647482','sans');return canvas.toDataURL('image/png');
}
async function saveCard(data){
 const api=window.xhs?.miniTool;if(api&&typeof api.saveImageToPhotosAlbum==='function'){
  try{let filePath=data;if(typeof api.writeTempFile==='function'){try{const f=await api.writeTempFile({data});if(f?.filePath)filePath=f.filePath;}catch{}}
   await api.saveImageToPhotosAlbum({filePath});toast('已保存到相册。');return;
  }catch{toast('相册保存未完成，可长按下方证书或截图保留。');}
 }
 const image=$('#result-image');if(image){image.src=data;image.classList.add('ready');}
 if(!api){const a=document.createElement('a');a.href=data;a.download='UM-Sorting-Hat-Certificate.png';a.click();toast('已生成证书，也可长按下方图片保存。');}
 else toast('当前客户端未提供相册保存接口，可长按下方图片或截图保留。');
}
async function safeArea(){const api=window.xhs?.miniTool;if(!api||typeof api.getWindowInfo!=='function')return;try{const info=await api.getWindowInfo(),menu=info.menuButtons||{},valid=r=>r&&r.width>0&&r.height>0&&Number.isFinite(r.bottom);const buttons=valid(menu.capsule)?[menu.capsule]:[menu.back,menu.me,menu.share].filter(valid);const top=buttons.reduce((n,r)=>Math.max(n,r.bottom),Number(info.safeArea?.top)||0);if(top>0)document.documentElement.style.setProperty('--roof',(top+6)+'px');}catch{}}
$('#lang-button').addEventListener('click',()=>{lang=lang==='zh-Hans'?'zh-Hant':'zh-Hans';persist();$('#info-dialog').close();render();});$('#audio-button').addEventListener('click',toggleAudio);$('#catalog-button').addEventListener('click',()=>{if(view!=='catalog')previousView=view==='reveal'?'result':view;setView('catalog');});$('#about-button').addEventListener('click',about);$('#dialog-close').addEventListener('click',()=>$('#info-dialog').close());$('#info-dialog').addEventListener('click',e=>{if(e.target===$('#info-dialog')){const r=e.target.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.target.close();}});bg.addEventListener('error',()=>{if(audioEnabled){audioEnabled=false;audioUI();toast('当前环境无法播放音乐，仍可继续答题。');}});
readStore();safeArea();render();
window.UM_APP={getState:()=>({answers:[...answers],position,view,nickname,lang}),engine:E};
})();
