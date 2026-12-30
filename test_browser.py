import json,os,tempfile,re
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
VERSION=json.loads((ROOT/'data.json').read_text())['version']
BROWSER=os.environ.get('UM_TEST_BROWSER','/tmp/um-chrome/chrome-headless-shell-linux64/chrome-headless-shell')
OUT=ROOT/'test-results';OUT.mkdir(exist_ok=True)
report=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=BROWSER,headless=True,args=['--no-sandbox'])
 context=b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce',accept_downloads=True)
 page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((ROOT/'index.html').as_uri())
 assert page.locator('#audio-button').get_attribute('aria-pressed')=='false'
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 page.screenshot(path=str(OUT/'home-mobile.png'),full_page=True)
 page.get_by_role('button',name='戴上分院帽').click()
 for i in range(7):page.locator('.option').nth(i%4).click()
 state=page.evaluate('UM_APP.getState()');assert len(state['answers'])==7
 page.locator('#lang-button').click();assert page.evaluate('UM_APP.getState().answers.length')==7
 assert page.locator('html').get_attribute('lang')=='zh-Hant'
 page.reload();page.get_by_role('button',name='繼續上次的校園奇遇').click();assert page.evaluate('UM_APP.getState().position')==7
 for i in range(7,18):
  if i>=14:
   assert page.locator('.option small').count()==0
   assert not re.search('学院|研究院|研究所|学系|本科|硕士|博士|确认.*归属',page.locator('.quiz').inner_text())
  page.locator('.option').nth(i%4).click()
 page.wait_for_selector('.certificate');assert page.locator('.certificate .credit').inner_text().find('唐杉')>=0
 page.locator('#participant-name').fill('参与者甲');page.get_by_role('button',name='更新署名').click();assert '参与者甲' in page.locator('.participant').inner_text()
 with page.expect_download() as info:page.locator('#save-button').click()
 download=info.value;download.save_as(str(OUT/'certificate.png'));assert (OUT/'certificate.png').stat().st_size>10000
 page.screenshot(path=str(OUT/'result-mobile.png'),full_page=True)
 page.get_by_role('button',name='返回修改答案').click();page.locator('.option').nth(0).click();assert page.evaluate('UM_APP.getState().answers.length')==14
 page.locator('#catalog-button').click();page.locator('.catalog-search').fill('IAIBS');assert page.locator('.catalog-card').count()==1
 page.locator('.catalog-card').click();assert '認知與腦科學' in page.locator('#dialog-content').inner_text();assert '認知神經科學' in page.locator('#dialog-content').inner_text()
 report.append('mobile flow,18 choices,language,persistence,backtracking,participant name,PNG,catalog: passed')
 offline=b.new_page(viewport={'width':1280,'height':900},reduced_motion='reduce');offlineErrors=[];offline.on('pageerror',lambda e:offlineErrors.append(str(e)))
 offline.goto((ROOT/f'dist/UM-Offline-{VERSION}.html').as_uri());offline.get_by_role('button',name='戴上分院帽').click();assert offline.locator('.option').count()==4
 assert offline.locator('audio').get_attribute('src').startswith('data:audio/mpeg')
 report.append('self-contained offline HTML: passed')
 editor=b.new_page(accept_downloads=True);editorErrors=[];editor.on('pageerror',lambda e:editorErrors.append(str(e)));editor.goto((ROOT/'editor.html').as_uri())
 editor.locator('#edit-0').fill('修改后的测试标题')
 with editor.expect_download() as info:editor.locator('#export-html').click()
 f=OUT/'custom-export.html';info.value.save_as(str(f))
 custom=b.new_page(reduced_motion='reduce');customErrors=[];custom.on('pageerror',lambda e:customErrors.append(str(e)));custom.goto(f.as_uri());custom.get_by_role('button',name='戴上分院帽').click();assert custom.locator('.quiz h1').inner_text()=='修改后的测试标题'
 report.append('editor draft and working standalone export: passed')
 editor.locator('#kind').select_option('adaptive');editor.locator('#item').select_option('1');assert editor.locator('#form textarea').count()==5
 report.append('last-three situational questions remain editable: passed')
 legacy=b.new_page(reduced_motion='reduce');legacyErrors=[];legacy.on('pageerror',lambda e:legacyErrors.append(str(e)))
 legacy.add_init_script('''localStorage.setItem('um-sorting-hat.v1',JSON.stringify({version:'1.0.0',answers:Array(18).fill(0),nickname:'旧版参与者',lang:'zh-Hant'}));''')
 legacy.goto((ROOT/'index.html').as_uri());old=legacy.evaluate('UM_APP.getState()');assert len(old['answers'])==15;assert old['nickname']=='旧版参与者';assert old['lang']=='zh-Hant'
 legacy.get_by_role('button',name='繼續上次的校園奇遇').click();assert legacy.evaluate('UM_APP.getState().position')==15
 for _ in range(3):legacy.locator('.option').nth(0).click()
 legacy.wait_for_selector('.certificate');assert '旧版参与者' in legacy.locator('.participant').inner_text()
 report.append('old progress keeps first15,nickname,language; revised final3 require new answers: passed')
 xhs=b.new_page(reduced_motion='reduce');xhsErrors=[];xhs.on('pageerror',lambda e:xhsErrors.append(str(e)))
 xhs.add_init_script('''window.xhs={miniTool:{getWindowInfo:async()=>({safeArea:{top:30},menuButtons:{capsule:{width:50,height:30,bottom:65}}}),writeTempFile:async()=>({filePath:'mock.png'}),saveImageToPhotosAlbum:async x=>{window.__saved=x.filePath}}};''')
 xhs.goto((ROOT/'index.html').as_uri());xhs.evaluate("localStorage.removeItem('um-sorting-hat.v1')");xhs.reload();xhs.get_by_role('button',name='戴上分院帽').click()
 for _ in range(18):xhs.locator('.option').nth(0).click()
 xhs.wait_for_selector('.certificate');xhs.locator('#save-button').click();xhs.wait_for_function("window.__saved==='mock.png'")
 assert xhs.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--roof').trim()")=='71px'
 report.append('mock XHS safe area and album-save bridge: passed; real client review still required')
 desktop=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');desktop.goto((ROOT/'index.html').as_uri());desktop.screenshot(path=str(OUT/'home-desktop.png'),full_page=True)
 allErrors=errors+offlineErrors+editorErrors+customErrors+xhsErrors+legacyErrors;assert not allErrors,allErrors
 (OUT/'browser-report.json').write_text(json.dumps({'checks':report,'errors':allErrors},ensure_ascii=False,indent=2))
 print(json.dumps({'checks':report,'errors':allErrors},ensure_ascii=False))
 b.close()
