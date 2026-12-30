"""Extract the official academic-unit directory, without inventing degree programmes."""
import json
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
class DirectoryParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.heading = None
        self.parts = []
        self.url = None
        self.units = []
        self.current = None
        self.finished = False

    def handle_starttag(self, tag, attrs):
        if tag == 'h4' and self.units:
            self.finished = True  # responsive duplicate of the same directory
        if not self.finished and tag in ('h2', 'h5'):
            self.heading, self.parts, self.url = tag, [], None
        if self.heading and tag == 'a':
            self.url = dict(attrs).get('href')

    def handle_data(self, data):
        if self.heading:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag != self.heading:
            return
        name = ''.join(self.parts).strip()
        if name and tag == 'h2':
            self.current = {'name_zh_hant': name, 'url': self.url, 'children': []}
            self.units.append(self.current)
        elif name and self.current:
            if name not in [x['name_zh_hant'] for x in self.current['children']]:
                kind = 'department' if name.endswith('系') else 'research_institute' if name.endswith(('研究院','研究所')) else 'centre'
                self.current['children'].append({'name_zh_hant': name, 'kind': kind, 'url': self.url})
        self.heading = None

p = DirectoryParser()
source=ROOT/'academics-source.html'
if not source.exists():
    source.write_text(urllib.request.urlopen('https://www.um.edu.mo/zh-hant/academics/',timeout=30).read().decode())
p.feed(source.read_text())
assert len(p.units) == 20, len(p.units)
iaibs = next(x for x in p.units if x['name_zh_hant'] == '人工智能與腦科學研究院')
assert len(iaibs['children']) == 4
record = {'checked_date': '2026-12-30', 'source': 'https://www.um.edu.mo/zh-hant/academics/',
          'scope': 'Official academic-unit directory only; departments and centres are not degree programmes.',
          'degree_programmes_verified': False, 'units': p.units}
(ROOT / 'academic-units.json').write_text(json.dumps(record, ensure_ascii=False, indent=2))
lines = ['# 澳大分院帽：学术单位目录审阅稿', '', '核对日期：2026-12-30', '',
         '来源：[澳大学术目录](https://www.um.edu.mo/zh-hant/academics/)。名称保留官网繁体原文，便于逐字核对。', '',
         '**范围说明：本稿完整提取该目录的20个顶层条目并去除响应式页面重复项；不声称覆盖全部学位课程或校外科研平台。学系、中心不能直接等同于招生专业。**', '',
         '## 已确认的游戏结构', '',
         '- 每次18题，全部四选一：6道人格、8道兴趣、4道自适应细分。',
         '- 学院与研究院／研究所可成为主匹配结果；IAIBS可继续细分到CCBS等中心。',
         '- 荣誉学院按跨学科培养单位处理，不将其解释成某一学科专业。',
         '- 正式学位课程将另表核对现行名称、层次、举办单位、招生状态与来源。',
         '- 无法区分的方向保留多个候选；不显示虚构的精确匹配概率。', '', '## 现行目录', '']
for u in p.units:
    lines += ['### ' + u['name_zh_hant'], '']
    if u['url']:
        lines += ['[单位官网](' + u['url'] + ')', '']
    if u['children']:
        lines += ['| 下属单位 | 类型 |', '| --- | --- |']
        for c in u['children']:
            kinds = {'department': '学系', 'centre': '中心／其他学术单位', 'research_institute': '研究院／研究所'}
            label = '['+c['name_zh_hant']+']('+c['url']+')' if c['url'] else c['name_zh_hant']
            lines.append('| '+label+' | '+kinds[c['kind']]+' |')
    else:
        lines += ['总目录未展开下属单位；不等于该单位没有细分领域，须继续核对单位官网。']
    lines.append('')
lines += ['## 下一阶段须核实', '',
          '- 本科、硕士、博士课程的完整现行清单，以及学术重组后的归属。',
          '- 研究院官网细分领域与各方向可支持的答题依据。',
          '- 院属研究所、研究中心与跨境科研平台的层级关系。',
          '- 小红书包沿用原项目实际格式；待读取原包确认，不能将普通H5 ZIP直接宣称为可上传小游戏包。',
          '- GitHub公开仓库um-sorting-hat尚未创建，需可用的仓库创建权限。', '']
(ROOT / 'UM-Academic-Catalog-Review.md').write_text('\n'.join(lines))
print(json.dumps({'top_level_units':len(p.units),'children':sum(len(x['children']) for x in p.units),'iaibs_centres':len(iaibs['children'])}))
