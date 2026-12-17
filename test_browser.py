from playwright.sync_api import sync_playwright
from pathlib import Path
import os
from bs4 import BeautifulSoup
import base64,mimetypes,json
root=Path(__file__).resolve().parent
def inline(f):
 s=BeautifulSoup((root/f).read_text(encoding='utf-8'),'html.parser')
 for tag in s.select('link[rel=stylesheet]'):
  new=s.new_tag('style');new.string=(root/tag['href'].lstrip('/')).read_text(encoding='utf-8');tag.replace_with(new)
 for tag in s.select('script[src]'):
  new=s.new_tag('script');new.string=(root/tag['src'].lstrip('/')).read_text(encoding='utf-8');tag.decompose();s.body.append(new)
 for tag in s.select('img[src], [data-image]'):
  attr='src' if tag.name=='img' else 'data-image';path=root/tag[attr].lstrip('/');tag[attr]='data:'+mimetypes.guess_type(path)[0]+';base64,'+base64.b64encode(path.read_bytes()).decode()
 return str(s)
with sync_playwright() as p:
 candidates=[os.environ.get('CHROMIUM_PATH'),'/usr/bin/chromium',r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',r'C:\Program Files\Google\Chrome\Application\chrome.exe']
 executable=next((x for x in candidates if x and Path(x).exists()),None)
 b=p.chromium.launch(executable_path=executable,args=['--no-sandbox']);results=[];errors=[]
 for lang in ['','en/']:
  markup=inline(lang+'index.html')
  for w in [390,768,1440]:
   pg=b.new_page(viewport={'width':w,'height':900});pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content(markup,wait_until='load');pg.wait_for_timeout(700)
   assert pg.locator('[data-product]').count()==17
   overflow=pg.evaluate("""[...document.querySelectorAll('*')].filter(e=>{const r=e.getBoundingClientRect();return r.right>innerWidth+1||r.left<-1||e.scrollWidth>e.clientWidth+1}).map(e=>({tag:e.tagName,class:e.className,left:e.getBoundingClientRect().left,right:e.getBoundingClientRect().right,scrollWidth:e.scrollWidth,clientWidth:e.clientWidth,text:(e.textContent||'').trim().slice(0,60)}))""")
   dimensions=pg.evaluate('({scrollWidth:document.documentElement.scrollWidth,innerWidth})')
   assert dimensions['scrollWidth']<=dimensions['innerWidth'],(lang,w,'overflow',dimensions,overflow[:8])
   if not lang and w in [390,1440]:pg.screenshot(path=str(Path(os.environ.get('TEMP',root))/f'Salima-V3.3-{w}.png'))
   pg.locator('#search').fill('tissues');assert pg.locator('[data-product]:visible').count()==6
   pg.locator('#search').fill('Atlantic');assert pg.locator('[data-product]:visible').count()==1
   pg.locator('#search').fill('');pg.locator('[data-filter=rice]').click();assert pg.locator('[data-product]:visible').count()==4
   pg.locator('[data-filter=tea]').click();assert pg.locator('[data-product]:visible').count()==1
   pg.locator('#theme').click();assert pg.locator('html').evaluate('(e)=>e.classList.contains("dark")');pg.locator('#theme').click()
   results.append({'language':lang or 'ar','width':w,'offline_search_filter_theme':'PASS'});pg.close()
 pg=b.new_page(viewport={'width':390,'height':844});pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content(inline('products/canned-tuna.html'));original=pg.locator('#detail-img').get_attribute('src');pg.locator('[data-image]').nth(1).click();assert original!=pg.locator('#detail-img').get_attribute('src');pg.locator('#zoom').click();assert pg.locator('#lightbox').is_visible();pg.locator('#close-zoom').click();assert not pg.locator('#lightbox').is_visible();pg.close();pg=b.new_page(viewport={'width':390,'height':844});pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content(inline('showcase.html'));pg.locator('#next').click();assert pg.locator('#slide-count').inner_text()=='2 / 5';results.append({'offline_gallery_showcase':'PASS'});assert not errors,errors;b.close()
 (root/'browser-test-report.json').write_text(json.dumps(results,indent=2));print(results)
