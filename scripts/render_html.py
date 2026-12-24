"""Render local academic slide HTML and record actual DOM geometry; never contact remote services."""
import argparse,json,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
p.add_argument('--html',required=True);p.add_argument('--out',required=True)
p.add_argument('--browser');p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080)
a=p.parse_args();src=Path(a.html).resolve();out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory() as profile, sync_playwright() as pw:
 c=pw.chromium.launch_persistent_context(profile,executable_path=a.browser or None,headless=True,viewport={'width':a.width,'height':a.height},device_scale_factor=1,args=['--disable-gpu','--disable-software-rasterizer'])
 c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('file:','data:','blob:','about:')) else r.abort())
 pg=c.pages[0];pg.goto(src.as_uri(),wait_until='load',timeout=120000)
 pg.evaluate('() => document.fonts.ready')
 assert pg.evaluate('() => Promise.all(Array.from(document.images,i=>i.decode().then(()=>true,()=>false))).then(x=>x.every(Boolean))'), 'Missing/undecodable image'
 data=pg.evaluate('''()=>Array.from(document.querySelectorAll('.slide'),sl=>{let b=sl.getBoundingClientRect();return {id:sl.dataset.slide,canvas:[b.width,b.height],objects:Array.from(sl.querySelectorAll(':scope>.obj'),e=>{let r=e.getBoundingClientRect();return {id:e.dataset.id,xy:[r.left-b.left,r.top-b.top,r.width,r.height],runs:Array.from(e.querySelectorAll('span.run'),r=>({text:r.textContent,size:parseFloat(getComputedStyle(r).fontSize)})),overflow:e.scrollWidth>e.clientWidth+2||e.scrollHeight>e.clientHeight+2}})}})''')
 assert data,'No .slide elements'
 nums=[int(x['id']) for x in data];assert nums==list(range(1,len(nums)+1)),'Use sequential data-slide IDs'
 for row in data:
  assert all(abs(x-y)<0.1 for x,y in zip(row['canvas'],[a.width,a.height])),row
  ids=[o['id'] for o in row['objects']];assert all(ids) and len(set(ids))==len(ids),'Missing/duplicate object IDs'
  pg.locator(f'.slide[data-slide="{row["id"]}"]').screenshot(path=str(out/f'slide-{row["id"]}.png'),animations='disabled',timeout=60000)
 (out/'dom.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf-8')
 print(f'{len(data)} slides rendered; {sum(len(x["objects"]) for x in data)} objects measured')
 c.close()
