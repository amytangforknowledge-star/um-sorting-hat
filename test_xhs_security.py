"""Exercise the delivered ZIP, not the browser/web source, with a mock album API."""
import json,os,tempfile,zipfile,re
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
BROWSER=os.environ.get('UM_TEST_BROWSER','/tmp/um-media-chrome/chrome-headless-shell-linux64/chrome-headless-shell')
bundle=ROOT/'dist/UM-XHS-1.0.2.zip'
mock='''
window.__albumCalls=[];window.__prepared=0;window.__denyAlbum=false;
window.xhs={miniTool:{
 getWindowInfo:async()=>({safeArea:{top:24}}),
 writeTempFile:async()=>{window.__prepared++;return {filePath:'temp-certificate.png'};},
 saveImageToPhotosAlbum:function(options){
  window.__albumCalls.push({filePath:options.filePath,active:navigator.userActivation.isActive});
  return window.__denyAlbum?Promise.reject(new Error('album permission denied')):Promise.resolve();
 }
}};
'''
with tempfile.TemporaryDirectory(prefix='um-xhs-security-') as directory:
    target=Path(directory)
    with zipfile.ZipFile(bundle) as z:
        z.extractall(target)
        app=z.read('app.js').decode()
        assert app.count('.saveImageToPhotosAlbum(')==1
        assert "albumButton.addEventListener('click',function(event){" in app
        assert 'api.saveImageToPhotosAlbum(' not in app
        assert not re.search(r'\b(fetch|XMLHttpRequest|WebSocket|sendBeacon|eval)\s*\(',app)
        for name in z.namelist():
            if name!='app.js':assert z.read(name)==(ROOT/name).read_bytes(),name
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=BROWSER,headless=True,args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
        errors=[];requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda req:requests.append(req.url) if req.url.startswith(('http://','https://')) else None)
        page.add_init_script(mock)
        page.goto((target/'index.html').as_uri())
        assert page.evaluate('window.__albumCalls.length')==0
        page.get_by_role('button',name='戴上分院帽').click()
        for _ in range(18):page.locator('.option').nth(0).click()
        page.wait_for_selector('.certificate')
        assert page.evaluate('window.__albumCalls.length')==0
        assert page.locator('#album-save-button').is_hidden()
        page.locator('#save-button').click()
        page.wait_for_function("!document.querySelector('#album-save-button').hidden")
        assert page.evaluate('window.__prepared')==1
        assert page.evaluate('window.__albumCalls.length')==0
        page.evaluate("document.querySelector('#album-save-button').click()")
        assert page.evaluate('window.__albumCalls.length')==0,'synthetic click must never write to album'
        page.locator('#album-save-button').click()
        page.wait_for_function('window.__albumCalls.length===1')
        assert page.evaluate('window.__albumCalls[0].active') is True
        assert page.evaluate('window.__albumCalls[0].filePath')=='temp-certificate.png'
        page.wait_for_function("!document.querySelector('#album-save-button').disabled")
        page.evaluate('window.__denyAlbum=true')
        page.locator('#album-save-button').click()
        page.wait_for_function("document.querySelector('#toast').textContent.includes('相册保存未完成')")
        assert page.evaluate('window.__albumCalls.length')==2
        assert not page.locator('#album-save-button').is_disabled()
        # Without the native temporary-file capability, display the PNG and do not call the album API.
        fallback=browser.new_page(reduced_motion='reduce')
        fallback.add_init_script(mock+"delete window.xhs.miniTool.writeTempFile;")
        fallback.goto((target/'index.html').as_uri())
        fallback.get_by_role('button',name='戴上分院帽').click()
        for _ in range(18):fallback.locator('.option').nth(0).click()
        fallback.wait_for_selector('.certificate');fallback.locator('#save-button').click()
        fallback.wait_for_selector('#result-image.ready')
        assert fallback.evaluate('window.__albumCalls.length')==0
        assert fallback.locator('#album-save-button').is_hidden()
        assert not requests,requests
        assert not errors,errors
        browser.close()
report={'archive':bundle.name,'checks':{
    'unchangedQuestionsLayoutMusicAssets':True,
    'noAlbumWriteOnLoadOrResultOrGeneration':True,
    'syntheticClicksCannotWriteAlbum':True,
    'trustedExplicitClickHasActiveUserGesture':True,
    'permissionDenialReportedWithoutAutomaticRetry':True,
    'missingTempFileApiFallsBackWithoutAlbumWrite':True,
    'automaticExternalNetworkRequests':0,
    'runtimeErrors':0},'platformReview':'not submitted; platform re-review required'}
(ROOT/'dist/UM-XHS-1.0.2-security-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False))
