"""Real TurboWarp browser acceptance; use local SB3 bytes via a scoped route.
No VM state writes or solution-key access. All interaction uses actual stage
touch events; native block edits are tested separately in the Scratch VM.
"""
import argparse
from pathlib import Path
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright
import time

parser=argparse.ArgumentParser()
parser.add_argument('--project',type=Path,default=Path('Geistreiche.sb3'))
parser.add_argument('--out',type=Path,default=Path('gui-evidence'))
parser.add_argument('--chromium')
parser.add_argument('--width',type=int,default=1180)
parser.add_argument('--height',type=int,default=820)
parser.add_argument('--start-only',action='store_true')
args=parser.parse_args()
args.out.mkdir(parents=True,exist_ok=True)
project=args.project.resolve()
local='https://raw.githubusercontent.com/alexdermohr/geistreiche/local-test/Geistreiche.sb3'
with sync_playwright() as pw:
    options=dict(headless=True,args=['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    if args.chromium:options['executable_path']=args.chromium
    browser=pw.chromium.launch(**options)
    context=browser.new_context(viewport={'width':args.width,'height':args.height},device_scale_factor=1,has_touch=True,locale='de-DE')
    page=context.new_page()
    page.route(local,lambda r:r.fulfill(path=project,content_type='application/octet-stream',headers={'Access-Control-Allow-Origin':'*'}))
    page.on('pageerror',lambda e: print('PAGE ERROR:',str(e)[:400],flush=True))
    def box():
        for _ in range(120):
            candidates=[b for x in page.locator('canvas').all() if (b:=x.bounding_box()) and b['width']>=240 and b['height']>=180 and abs(b['width']/b['height']-4/3)<.03]
            if candidates:return max(candidates,key=lambda b:b['width']*b['height'])
            page.wait_for_timeout(200)
        raise AssertionError('No stage canvas')
    def tap(x,y,delay=160):
        b=box()
        page.touchscreen.tap(b['x']+b['width']*x/480,b['y']+b['height']*y/360)
        page.wait_for_timeout(delay)
    def wait_text(s,timeout=20000):
        end=time.monotonic()+timeout/1000
        while time.monotonic()<end:
            if s in page.locator('body').inner_text():return
            page.wait_for_timeout(100)
        raise AssertionError(f'Visible text {s!r} absent; {page.locator("body").inner_text()[:1000]!r}')
    def snap(name):
        b=box();page.screenshot(path=args.out/(name+'.png'),clip=b)
        print(name,'stage',b,'monitors',page.locator('body').inner_text().split('TurboWarp ist')[0].replace('\n',' | '),flush=True)
    def word(s):
        positions={'E':(240,202),'K':(283,202),'A':(262,165),'R':(218,165),'T':(197,202),'N':(218,239),'S':(262,239)}
        for letter in s:tap(*positions[letter])
        wait_text(s);tap(261,287)
    page.goto('https://turbowarp.org/?'+urlencode({'project_url':local}),wait_until='domcontentloaded',timeout=60000)
    flag=page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first
    flag.wait_for(state='visible',timeout=60000)
    full=page.locator('img[alt="Enter full screen mode"]').first
    if full.count() and full.is_visible():full.click();page.wait_for_timeout(500)
    flag.click();page.wait_for_timeout(4000);snap('01-start')
    tap(131,202);wait_text('Hilf Summse');snap('02-region')
    word('KARTE');wait_text('Neu! +1 Honig');snap('03-word')
    tap(77,163);wait_text('1/4: 3 Körbe mit je 4.');snap('04-muffin')
    word('ENTE');wait_text('Neu! +1 Honig')
    word('SEE');wait_text('Neu! +1 Honig')
    snap('05-during-task-words')
    tap(190,334);wait_text('Vergleiche 3 Körbe. Was ist gleich?');snap('06-help1')
    tap(240,334);wait_text('Gib jedem Korb einen Muffin.');snap('07-help2')
    tap(290,334);wait_text('Eine Verteilrunde braucht 3 Muffins.');snap('08-help3')
    tap(190,334);wait_text('Vergleiche 3 Körbe. Was ist gleich?')
    assert '1/4: 3 Körbe mit je 4.' in page.locator('body').inner_text()
    if args.start_only:
        browser.close();raise SystemExit(0)
    for r in range(1,5):
        wait_text(f'{r}/4:')
        for x,y in [(47,141),(47,231),(370,141)]:
            for _ in range(4):tap(x,y,120)
        tap(390,288);wait_text({1:'12 = 3 × 4 + 0',2:'12 = 3 × 4 + 0',3:'14 = 3 × 4 + 2',4:'14 = 4 × 3 + 2'}[r])
        snap(f'09-muffin-round-{r}')
        tap(384,329,350)
    wait_text('Dorf: 3 Boxen');snap('10-packed')
    tap(403,293);wait_text('Weiler: Feld 7.');snap('11-route')
    tap(32,232);wait_text('Die Paketgans ist zurück!');snap('12-arrival')
    tap(384,329,350);wait_text('Lieferung beendet');snap('13-restored')
    tap(77,330,350);wait_text('Lernaufgaben geschafft.');snap('14-end')
    print('PASS real browser touch mission including words, hints, four learning rounds, route and return',flush=True)
    browser.close()
