"""Build the XHS-only bundle with an explicit, synchronous album-click boundary."""
from pathlib import Path
import zipfile,json,re

ROOT=Path(__file__).resolve().parent
RELEASE='1.0.2'

def make_xhs_app(source):
    first=" copy.append(el('div',{class:'result-actions'},button('保存分院证书 ↓'"
    following="\n copy.append(el('div',{class:'result-actions'},button('返回修改答案'"
    if source.count(first)!=1 or source.count(following)!=1:
        raise ValueError('Unexpected result UI; review before updating the XHS build')
    start=source.index(first);end=source.index(following,start)
    source=source[:start]+(ROOT/'xhs_save_ui.js').read_text().rstrip()+source[end:]
    start=source.index('async function saveCard(data){')
    end=source.index('\nasync function safeArea()',start)
    fallback='''async function saveCard(data){
 const image=$('#result-image');if(image){image.src=data;image.classList.add('ready');}
 if(window.xhs&&window.xhs.miniTool){toast('可长按下方证书或截图保留。');return;}
 const a=document.createElement('a');a.href=data;a.download='UM-Sorting-Hat-Certificate.png';a.click();
 toast('已生成证书，也可长按下方图片保存。');
}'''
    source=source[:start]+fallback+source[end:]
    assert source.count('.saveImageToPhotosAlbum(')==1
    callback=source.split("albumButton.addEventListener('click',function(event){",1)[1].split("copy.append(el('div',{class:'result-actions'}",1)[0]
    before_call=callback.split('.saveImageToPhotosAlbum(',1)[0]
    assert 'event.isTrusted' in before_call
    assert 'await ' not in before_call
    assert 'api.saveImageToPhotosAlbum(' not in source
    for expression in [r'\beval\s*\(',r'\bnew\s+Function\s*\(',r'\bfetch\s*\(',r'\bXMLHttpRequest\b',r'\bWebSocket\b',r'\bsendBeacon\s*\(']:
        assert not re.search(expression,source),expression
    return source

def build_xhs():
    app=make_xhs_app((ROOT/'app.js').read_text())
    names=['index.html','style.css','data.js','engine.js','app.js','assets/hat.svg','assets/icon.svg','assets/music.mp3']
    html=(ROOT/'index.html').read_text()
    assert not re.search(r'<script[^>]+src=[\"\']https?://',html)
    target=ROOT/'dist'/('UM-XHS-'+RELEASE+'.zip');target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for name in names:
            if name=='app.js':z.writestr(name,app)
            else:z.write(ROOT/name,name)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        assert z.namelist()==names
        for name in names:
            if name!='app.js':assert z.read(name)==(ROOT/name).read_bytes(),name
    return target

if __name__=='__main__':
    p=build_xhs();print(json.dumps({'file':str(p),'bytes':p.stat().st_size,'protectedAlbumCalls':1,'automaticNetworkCalls':0},ensure_ascii=False))
