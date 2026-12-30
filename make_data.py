import json
from pathlib import Path
from opencc import OpenCC

ROOT=Path(__file__).parent
cc=OpenCC('t2s')
catalog=json.loads((ROOT/'catalog.json').read_text())
# Names and child units come from the official directory; narrative text is original.
metadata=[
('fah','人文學院','FAH','故事拾光者','把被忽略的文字、语言与记忆，重新放回世界的光里。','追寻语言与历史中被忽略的线索','文化、语言、意义'),
('fba','工商管理學院','FBA','远景织梦者','你愿意让一个想法走过现实，也关心它如何长久地留下。','让一个校园计划找到可持续的运营方式','经营、决策、远景'),
('fds','設計學院','FDS','日常造梦者','你留意日常细小的不便，也愿意为它想象另一种模样。','用空间、物件与视觉重新设计校园体验','体验、表达、创造'),
('fed','教育學院','FED','星火引路人','你愿意等一等理解发生的瞬间，也想知道怎样让它更常发生。','设计让不同学习者都能参与的学习体验','学习、成长、理解'),
('feg','工學院','FEG','未来筑造者','你希望想象有一天可以被触摸、被检验，成为可靠运行的事物。','把校园里的一个工程问题做成可工作的原型','系统、实践、建造'),
('fic','信息學院','FIC','星码编织者','在代码、信号与系统之间，你寻找让复杂世界彼此连接的方法。','用算法、计算与通信解决真实问题','算法、连接、智能'),
('fll','法學院','FLL','公平执灯者','你会停下来追问规则怎样被理解，以及谁的声音还没有被听见。','理解规则、权利与争议解决的边界','规则、权利、公平'),
('fmd','醫學院','FMD','生命守望者','你想理解生命的复杂，也关心知识最终怎样抵达具体的人。','探索生命、健康、食品与医学的问题','生命、健康、证据'),
('fsc','理學院','FSC','万象追问者','世界不总会立刻回答，但你愿意为一个好问题多停留片刻。','研究自然现象背后可以检验的规律','自然、规律、求知'),
('fss','社會科學學院','FSS','人间倾听者','你看见一个人，也想看见他身边关系、制度与生活的纹理。','理解心理、传播、社会关系与公共事务','社会、行为、关系'),
('hc','榮譽學院','HC','跨界探索','跨学科的兴趣，可以成为继续探索的起点。','跨越学科边界探索问题','跨界、整合、探索'),
('ias','人文社科高等研究院','IAS','文明渡桥人','在不同知识与文化相遇的地方，你寻找值得继续讨论的问题。','让人文与科学围绕同一个问题展开对话','文化、交叉、对话'),
('iapme','應用物理及材料工程研究院','IAPME','微光炼材者','你想知道，一小块材料怎样藏下改变世界的可能。','探索材料的结构、性质与应用','材料、物理、验证'),
('iaibs','人工智能與腦科學研究院','IAIBS','意识寻光者','你愿意在大脑与机器之间，追问感知、学习和智能怎样发生。','探索智能、机器人、数据与认知脑科学','智能、认知、交叉'),
('icms','中華醫藥研究院','ICMS','草木问知者','你愿意从草木与经验出发，也愿意让每一个解释接受证据的检验。','用现代研究方法检验药物与中医药问题','草木、药物、证据'),
('ici','協同創新研究院','ICI','灵感渡岸人','你关心好想法怎样走出纸面，与需要它的人和现实相遇。','推动检测、科普、创业与转化协作','协作、转化、行动'),
('ime','微電子研究院','IME','方寸织星者','微小的电路里，也可以藏着辽阔而精密的世界。','研究芯片与集成电路怎样可靠工作','电路、精密、芯片'),
('isct','智慧城市技術研究院','ISCT','城市听风者','你把城市看作相互连接的生命，想让它更安全、宜居与可持续。','研究感知、数据、能源和交通的城市系统','城市、连接、韧性'),
('apaem','亞太經濟與管理研究所','APAEM','远岸观潮者','你在区域、产业与人的选择之间，寻找变化的来路与去向。','探索经济、金融创新与智慧旅游的交叉问题','经济、区域、创新'),
('cms','澳門研究中心','CMS','城事拾忆者','你愿意为一座城市保存记忆，也想理解它正在成为的样子。','研究澳门的历史、社会与公共议题','澳门、记忆、社会')]
units=[]
for id,name,abbr,title,verse,task,keywords in metadata:
    u=next(u for u in catalog['units'] if u['name_zh_hant']==name)
    units.append(dict(u,id=id,name=cc.convert(name),abbr=abbr,title=title,verse=verse,task=task,keywords=keywords.split('、'),kind='学院' if id in ['fah','fba','fds','fed','feg','fic','fll','fmd','fsc','fss','hc'] else '研究中心' if id=='cms' else '研究所' if id=='apaem' else '研究院'))

extra={
 'iapme':[('创新材料','正式硕士课程'),('应用物理及材料工程','正式博士课程')],
 'icms':[('中药学','正式硕士课程'),('医药管理','正式硕士课程'),('药物科学','正式硕士课程'),('生物医药','正式博士课程')],
 'ime':[('微电子学','正式硕士课程')],
 'ias':[('人文与科学交叉探索','游戏概括方向')],
 'isct':[('智能传感与网络通信','研究方向'),('城市大数据与智能技术','研究方向'),('智慧能源','研究方向'),('智能交通','研究方向'),('城市安全与灾害防治','研究方向')],
 'apaem':[('亚洲经济','研究方向'),('金融创新','研究方向'),('智慧旅游','研究方向')],
 'cms':[('澳门研究','游戏概括方向')]
}
leaves=[]
for u in units:
    if u['id']=='hc':continue
    entries=[(cc.convert(c['name_zh_hant']),{'department':'学系','centre':'中心／学术单位','research_institute':'研究院／研究所'}[c['kind']],c.get('url') or u.get('url')) for c in u['children']]
    entries += [(n,k,u.get('url')) for n,k in extra.get(u['id'],[])]
    for index,(name,kind,url) in enumerate(entries):
        short=name
        for suffix in ['研究中心','研究院','研究所','学系','中心','系']:
            if short.endswith(suffix):short=short[:-len(suffix)];break
        if name=='孔子学院':short='中文与文化交流'
        leaves.append({'id':u['id']+'-'+str(index+1),'unit':u['id'],'name':name,'short':short,'kind':kind,'url':url,'task':'围绕「'+short+'」，提出一个能被认真研究的问题。'})
# Original option text, grounded in the listed subjects. These are game descriptions.
tasks={
 '通用人工智能研究中心':'研究机器怎样学习、推理，以及为何会犯错。',
 '机器人研究中心':'让机器感知环境，并把判断变成可靠的行动。',
 '认知与脑科学研究中心':'研究感知、记忆、注意与大脑活动之间的关系。',
 '数据科学研究中心':'从复杂数据中寻找规律，检验它是否可靠。',
 '生物医学系':'从细胞与分子层面寻找生命和疾病的线索。',
 '临床医学系':'把研究问题放回真实的诊疗与健康情境中。',
 '药用食品及营养科学系':'研究食物成分、营养与健康的联系。',
 '药学系':'理解药物怎样作用，以及安全有效使用的依据。',
 '公共卫生及医药管理学系':'研究健康服务怎样抵达更多需要它的人。',
 '心理学系':'研究人怎样感受、思考、学习与作出选择。',
 '传播系':'追踪信息怎样传播，以及谁能被看见和听见。',
 '计算机科学系':'用计算与程序设计解决复杂问题。',
 '人工智能系':'研究算法如何从例子中学习与作出判断。',
 '微电子系':'把复杂运算放进精密而微小的电路。',
 '生物学系':'研究生命系统的结构、变化与运行机制。',
 '化学系':'研究物质的组成、性质与变化。',
 '数学系':'用严谨的抽象与推理研究结构和规律。',
 '物理系':'通过模型与实验理解自然现象。',
 '中药学':'从草木与成分出发，检验中药作用和质量的证据。',
 '药物科学':'研究药物发现、作用与开发中的科学问题。',
 '医药管理':'研究医药资源、制度与实际服务怎样衔接。',
 '生物医药':'研究疾病机制与生物医学的基础问题。',
 '创新材料':'探索材料性质，让一个新想法接受实验检验。',
 '微电子学':'设计和研究集成电路，让微小系统可靠工作。'}
for leaf in leaves:leaf['task']=tasks.get(leaf['name'],leaf['task'])

def P(id,title,prompt,opts):
    return {'id':id,'title':title,'prompt':prompt,'options':[{'text':t,'traits':traits} for t,traits in opts]}
personality=[
P('p1','图书馆替你选了一本书','在伍宜孙图书馆，你抽出的书里掉下一张地图：“请前往校园里不存在的第十九间教室。”你会：',[
('沿路线找找，顺便探索没走过的地方。',{'探索':2}),('研究地图与书的联系，看看是谁留下的。',{'求知':2}),('叫上朋友：“我们好像接到隐藏任务了。”',{'联结':2}),('先拍照去上课，下课再认真调查。',{'规划':2})]),
P('p2','分院帽也要做小组作业','中央教学楼里，一顶帽子加入你们的小组，却只说：“我负责提供精神支持。”你更可能：',[
('问它擅长什么，试着找个合适的任务。',{'体察':2}),('先列分工，帽子也得有自己的截止日期。',{'规划':2}),('让它试讲，说不定精神支持能成为展示亮点。',{'探索':1,'联结':1}),('先完成自己的部分，再看看哪里需要补位。',{'沉静':1,'规划':1})]),
P('p3','书院晚餐多了一个座位','假设你参加书院聚餐，空位上坐来一位“十年后的自己”，却只顾着吃饭。你会：',[
('主动开聊：“别光吃，后来到底怎么样了？”',{'联结':2}),('先观察，看看未来的自己变了哪些习惯。',{'沉静':1,'求知':1}),('问大家能不能一起聊，未来的事可能都有关。',{'联结':1,'体察':1}),('等散场后，再找个地方单独说说话。',{'沉静':1,'体察':1})]),
P('p4','湖边出现一台情绪寄存机','机器可以暂存一种感受，明天原样归还。你此刻更想寄存：',[
('对没完成事情的牵挂，好好休息一晚。',{'规划':1,'沉静':1}),('被一句话反复绊住的心情，让脑袋透透气。',{'体察':1,'沉静':1}),('即将尝试新事物的紧张，先迈出第一步。',{'探索':2}),('暂时不存，想先弄清这种感受从哪里来。',{'求知':2})]),
P('p5','你的报告被猫踩了一脚','展示前，一只猫踩过键盘，封面变成了“关于人类为什么还不睡觉的研究”。你会：',[
('顺势用它开场，再自然转入正式内容。',{'探索':1,'联结':1}),('恢复原稿，快速检查其他页面有没有变化。',{'规划':2}),('跟组员交换眼神，一起决定怎么处理。',{'联结':1,'体察':1}),('先稳住节奏，能修多少修多少，继续展示。',{'沉静':2})]),
P('p6','平行世界的你来串门','对方选了完全不同的专业，看起来过得也不错。你最想：',[
('交换一天生活，亲自体验另一条路。',{'探索':2}),('问清楚当初的选择，以及后来怎样适应。',{'求知':2}),('带对方见朋友，看看大家认不认得出来。',{'联结':2}),('找个安静地方，聊聊彼此没告诉别人的事。',{'沉静':1,'体察':1})])]

def I(id,title,prompt,opts):
    return {'id':id,'title':title,'prompt':prompt,'options':[{'text':t,'units':weights,'domain':domain} for t,weights,domain in opts]}
interest=[
I('i1','荟萃坊的遗憾修理铺','一家新店不收钱，却请你帮一天忙。你最想负责：',[
('把没说出口的话，制作成匿名声音展。',{'fah':3,'fds':2,'fss':1,'ias':1},'人文创意'),
('修理总把人带错楼的导航机。',{'feg':3,'fic':2,'isct':2,'ici':1},'工程信息'),
('主持“截止日期前失联组员”调解室。',{'fss':3,'fll':2,'fed':1},'人文社会'),
('研究这家店怎样支付房租、持续经营。',{'fba':3,'apaem':2,'ici':2},'经营创新')]),
I('i2','科研基地的神秘招募','四张体验邀请都写着“欢迎零基础，但请带上好奇心”。你选：',[
('观察一小块材料怎样储存、释放能量。',{'iapme':3,'fsc':2,'feg':1,'ime':1},'基础材料'),
('追踪一种植物成分在细胞里发生了什么。',{'icms':3,'fmd':2,'fsc':1},'生命医药'),
('让机器学习识别信息，再检查它为什么出错。',{'fic':3,'iaibs':3,'ime':1},'智能数据'),
('研究人在困倦时，注意与决策怎样改变。',{'iaibs':3,'fss':2,'fmd':1,'fed':1},'认知行为')]),
I('i3','校园湖收到一封投诉信','信上写：“我是这片湖。最近有些事想和人类谈谈。”你最想调查：',[
('水质与生态发生了什么变化。',{'fsc':3,'feg':2,'iapme':1},'自然环境'),
('怎样设计更合适的监测与维护设施。',{'feg':3,'isct':3,'ime':1,'ici':1},'工程信息'),
('不同使用者怎样理解、共享这片空间。',{'fss':3,'fll':1,'cms':2,'ias':1},'人文社会'),
('怎样把湖的故事变成能被看见的作品。',{'fds':3,'fah':2,'cms':1},'人文创意')]),
I('i4','学生会收到一笔奇怪的预算','经费只能用于一个“让校园生活变好”的试点。你更想提案：',[
('设计帮助同学理解难点的互助学习活动。',{'fed':3,'iaibs':1,'ici':1},'教育成长'),
('研究校园服务的资源分配与运营方式。',{'fba':3,'apaem':2,'isct':1},'经营创新'),
('梳理同学遇到争议时可使用的规则与程序。',{'fll':3,'fss':1,'ias':1},'规则公共'),
('探索压力、睡眠与健康支持的实际需求。',{'fmd':3,'fss':2,'iaibs':2,'icms':1},'生命医药')]),
I('i5','图书馆藏着一份未完成的研究','你只能接手其中一个文件夹。哪个标题最吸引你？',[
('《一个词，为什么在不同语言里变了意思》',{'fah':3,'ias':2,'iaibs':1},'语言文化'),
('《一段程序，为什么对不同人作出不同判断》',{'fic':3,'iaibs':2,'fll':1,'ime':1},'智能数据'),
('《一项规则，怎样在现实争议中被解释》',{'fll':3,'ias':1,'cms':1},'规则公共'),
('《一次课堂改变，为什么有人受益、有人没有》',{'fed':3,'fss':2,'iaibs':1},'教育成长')]),
I('i6','校园开放日由你策展','你负责一个体验展位，可以借到设备、材料和同伴。你最想做：',[
('让观众改变装置结构，看它怎样工作。',{'feg':3,'ime':2,'ici':2,'iapme':1},'工程实践'),
('让观众体验视觉、声音与空间如何影响感受。',{'fds':3,'fah':1,'iaibs':1},'人文创意'),
('用可互动的数据解释一个自然现象。',{'fsc':3,'iapme':2,'iaibs':1},'基础材料'),
('让观众比较不同选择怎样影响成本与收益。',{'fba':3,'apaem':3,'fss':1},'经营创新')]),
I('i7','未来校园只允许带走一项研究','四个团队都邀请你加入。你愿意花一个学期研究：',[
('一种药用植物的成分与作用证据。',{'icms':3,'fmd':1,'fsc':1},'生命医药'),
('社区里不同群体如何获得健康服务。',{'fmd':3,'fss':2,'icms':1},'生命社会'),
('澳门的一段历史怎样留下不同版本的记忆。',{'cms':3,'fah':2,'ias':2},'语言文化'),
('城市怎样利用数据改善能源与交通运行。',{'isct':3,'fic':1,'ime':1,'apaem':1},'城市系统')]),
I('i8','分院帽最后借你一间房','这间房可以保留一年，设备由你申请。你最希望一年后推门看见：',[
('有人终于理解了一个曾经学不会的概念。',{'fed':3,'iaibs':1,'ici':1},'教育成长'),
('一个经过反复验证、能实际工作的原型。',{'ici':3,'feg':2,'ime':2,'iapme':1},'工程实践'),
('一组让我们重新理解生命或意识的证据。',{'iaibs':3,'fmd':2,'icms':2,'fsc':1},'认知生命'),
('一件让人愿意停下来、重新看待日常的作品。',{'fds':3,'fah':2,'ias':2,'cms':1},'人文创意')])]
undergraduate=json.loads((ROOT/'undergraduate.json').read_text())
for u in units:
    if u['id'] in undergraduate['units']:
        u['programme_groups'].insert(0,{'level':'本科','academicYear':undergraduate['academicYear'],'source':undergraduate['source'],'lines':undergraduate['units'][u['id']]+[undergraduate['note']],'links':[]})
    for g in u['programme_groups']:
        g['officialLines']=g['lines'][:]
        g['lines']=[cc.convert(s) for s in g['lines']]
        if g['level']=='本科':
            records=[{'name':s.split('〔')[0],'url':g['source']} for s in g['lines'][:-1]]
        else:
            records=g['links']
        for record in records:
            name=cc.convert(record['name']).strip()
            if not name or name in ['英汉)', '英漢)', 'English-Chinese'] or name.endswith('('):continue
            if '翻译 (' in name:name='翻译（英汉）'
            if record.get('pending') or '智能医学工程' in name or '生物人工智能' in name:continue
            if name in ['市场营销分析','金融科技','数据战略与合规管理','精准医学','计算语言学','教学分析','智慧政务','人工智能应用'] and u['id']=='iaibs':name='数据科学·'+name
            if any(l['unit']==u['id'] and l['name']==name for l in leaves):continue
            n=sum(l['unit']==u['id'] for l in leaves)+1
            category='本科课程' if g['level']=='本科' else '博士课程及方向' if g['level']=='博士' else '硕士课程及方向'
            leaves.append({'id':u['id']+'-'+str(n),'unit':u['id'],'name':name,'short':name,'kind':category,'category':category,'url':record['url'],'task':'围绕「'+name+'」，提出一个能被认真研究的问题。'})
for l in leaves:
    l.setdefault('category','学系、中心与研究方向')
facet_rows=[
 [['story','creative'],['systems','practice'],['people','justice'],['planning']],
 [['mechanism','evidence'],['mechanism','people'],['systems','evidence'],['people','mechanism']],
 [['mechanism'],['systems','practice'],['people','justice'],['story','creative']],
 [['learning','people'],['planning'],['justice'],['people','mechanism']],
 [['story'],['systems','justice'],['justice'],['learning','people']],
 [['practice','systems'],['creative'],['evidence','mechanism'],['planning']],
 [['mechanism','evidence'],['people'],['story'],['systems','planning']],
 [['learning','people'],['practice'],['mechanism','evidence'],['creative','story']]
]
for q,row in zip(interest,facet_rows):
    for o,facets in zip(q['options'],row):o['facets']=facets
data={'version':'1.0.1','checked':'2026-12-30','units':units,'leaves':leaves,'personality':personality,'interest':interest,
 'adaptivePrompts':[
 {'title':'四扇门，同时亮了灯','prompt':'地图走到这里，分院帽想再听一次你的选择。四份校园任务里，你更愿意投入哪一份？'},
 {'title':'闭馆之后，桌上的东西还醒着','prompt':'伍宜孙图书馆里，一张桌子忽然亮了起来。桌上的四件东西都在轻轻发光，你会先拿起：','options':[
  {'text':'一本被改了三次结尾的校园日记，空白页上写着“你觉得呢？”','facets':['story','creative'],'units':{'fah':3,'ias':2,'fds':2,'cms':1}},
  {'text':'一只走时忽快忽慢的怀表，背面留着几个奇怪刻度。','facets':['mechanism','evidence'],'units':{'fsc':3,'iapme':3,'feg':2,'ime':2,'icms':1,'fmd':1}},
  {'text':'一叠互相矛盾的匿名纸条，却都提到了同一件小事。','facets':['people','justice'],'units':{'fss':3,'fll':3,'cms':2,'fed':1,'iaibs':1}},
  {'text':'一张会随着人流改变的地图，角落一直闪着一个小点。','facets':['systems','planning'],'units':{'isct':3,'fic':3,'iaibs':2,'apaem':2,'ici':2,'fba':1}}]},
 {'title':'分院帽只够发一条消息','prompt':'同伴对同一条神秘留言提出了四种解释。分院帽的电量只够发一条消息，你想先发：','options':[
  {'text':'“哪一条新线索，能让我们分清这几种解释？”','facets':['evidence'],'units':{'fsc':2,'icms':2,'iapme':2,'fmd':2,'fic':2,'iaibs':2,'ime':2,'fll':1}},
  {'text':'“先问问留下它的人，当时究竟遇到了什么。”','facets':['people'],'units':{'fss':3,'fed':2,'fmd':2,'cms':2,'fll':2,'fah':1}},
  {'text':'“把几种说法摆在一起，也许它们各自看见了一部分。”','facets':['integration'],'units':{'ias':3,'apaem':2,'iaibs':2,'fsc':1,'fba':1,'fah':1}},
  {'text':'“先照其中一种办法做个小尝试，看看会发生什么。”','facets':['practice'],'units':{'ici':3,'feg':3,'fds':2,'ime':2,'isct':2,'fed':1}}]},
 {'title':'出发之前，再看一次地图','prompt':'校园奇遇快结束了。分院帽只能替你保管一件东西，等下一次见面时还给你。你交给它：','options':[
  {'text':'一份还没讲完的访谈记录，里面藏着不同人的日常。','facets':['people','story'],'units':{'fss':3,'fah':2,'cms':2,'fed':1,'fmd':1,'fll':1}},
  {'text':'一张删改了很多次的草图，终于有点接近心里的样子。','facets':['creative'],'units':{'fds':3,'feg':1,'fah':1,'ime':1,'iapme':1}},
  {'text':'一本记着失败和意外的观察本，下次还想接着验证。','facets':['mechanism','evidence'],'units':{'fsc':3,'iapme':3,'icms':3,'iaibs':2,'fic':2,'fmd':2,'ime':2}},
  {'text':'一份能让伙伴继续接手的行动计划，空白处留给未来。','facets':['planning','practice'],'units':{'fba':3,'ici':3,'apaem':2,'isct':2,'fed':1,'fll':1,'feg':1}}]}],
 'traits':{'探索':'愿意为新的可能留一扇门','求知':'习惯追问解释与证据','联结':'愿意通过交流理解世界','体察':'会留意他人的处境与感受','规划':'喜欢为想法安排可执行的下一步','沉静':'愿意先观察，再慢慢回应'},
 'method':'原创校园情境题，受大五人格概念启发，但不是标准大五量表。前6题只生成行为偏好叙述；其后12题综合计分，自动生成学术归属。答题时不显示候选单位或专业名称，没有自行选定学院的步骤。结果为娱乐兴趣匹配，不代表录取、能力评估或心理诊断。',
 'sources':[
 {'name':'现行学术单位及下属目录','url':'https://www.um.edu.mo/zh-hant/academics/'},
 {'name':'硕士及学士后课程目录（2027/2028）','url':'https://grs.um.edu.mo/index.php/prospective-students/master-postgraduate-certificate-diploma-programmes/?lang=zh-hant'},
 {'name':'博士课程目录（2027/2028）','url':'https://grs.um.edu.mo/index.php/prospective-students/doctoral-degrees-programmes/?lang=zh-hant'}]}
for q in interest:
 assert len(q['options'])==4
assert len(leaves)==len({l['id'] for l in leaves})
assert len(units)==20
for u in units:
 if u['id']=='hc':continue
 assert any(u['id'] in o['units'] for q in interest for o in q['options']),u['id']
 assert any(l['unit']==u['id'] for l in leaves),u['id']
(ROOT/'data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
print('Prepared',len(units),'units,',len(leaves),'leaf routes,',len(personality)+len(interest),'base questions')
