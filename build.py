"""Build web, offline/editor, and XHS packages without network dependencies."""
import base64, json, re, zipfile
from pathlib import Path
from opencc import OpenCC
from build_xhs import build_xhs
ROOT=Path(__file__).parent
def jsjson(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def uri(path,mime):return 'data:'+mime+';base64,'+base64.b64encode((ROOT/path).read_bytes()).decode()
def build():
 data=json.loads((ROOT/'data.json').read_text())
 package=Path(__import__('opencc').__file__).parent
 tc={}
 for line in (package/'dictionary/STCharacters.txt').read_text().splitlines():
  if '\t' in line:
   a,b=line.split('\t',1)
   if len(a)==1:tc[a]=b.split(' ')[0]
 assets={'hat':uri('assets/hat.svg','image/svg+xml'),'icon':uri('assets/icon.svg','image/svg+xml'),'music':uri('assets/music.mp3','audio/mpeg')}
 datajs='window.UM_DATA='+jsjson(data)+';\nwindow.UM_TC='+jsjson(tc)+';\n'
 (ROOT/'data.js').write_text(datajs)
 html=(ROOT/'index.html').read_text()
 if '<script src="engine.js">' not in html:html=html.replace('<script src="app.js">','<script src="engine.js"></script>\n  <script src="app.js">')
 (ROOT/'index.html').write_text(html)
 css=(ROOT/'style.css').read_text();app=(ROOT/'app.js').read_text();engine=(ROOT/'engine.js').read_text()
 offline=html.replace('<link rel="stylesheet" href="style.css">','<style>'+css+'</style>').replace('<script src="data.js"></script>','<script>'+datajs+'window.UM_ASSETS='+jsjson({k:v for k,v in assets.items() if k!='music'})+';</script>').replace('<script src="engine.js"></script>','<script>'+engine+'</script>').replace('<script src="app.js"></script>','<script>'+app+'</script>').replace('src="assets/music.mp3"','src="'+assets['music']+'"').replace('href="assets/icon.svg"','href="'+assets['icon']+'"')
 dist=ROOT/'dist';dist.mkdir(exist_ok=True)
 (dist/('UM-Offline-'+data['version']+'.html')).write_text(offline)
 editor_payload={'original':data,'tc':tc,'assets':assets,'html':html,'css':css,'app':app,'engine':engine}
 editor=(ROOT/'editor.tpl').read_text().replace('__CSS__',css).replace('__EDITOR_PAYLOAD__','const UM_EDITOR='+jsjson(editor_payload)+';')
 (ROOT/'editor.html').write_text(editor)
 files=['index.html','style.css','data.js','engine.js','app.js','assets/hat.svg','assets/icon.svg','assets/music.mp3']
 for name,extra in [('UM-Web-'+data['version']+'.zip',['editor.html'])]:
  with zipfile.ZipFile(dist/name,'w',zipfile.ZIP_DEFLATED) as z:
   for f in files+extra:z.write(ROOT/f,f)
 (dist/('UM-Editor-'+data['version']+'.html')).write_text(editor)
 build_xhs()
 print(json.dumps({'outputs':[{'name':p.name,'bytes':p.stat().st_size}for p in dist.iterdir() if p.is_file()]},ensure_ascii=False))
if __name__=='__main__':build()
