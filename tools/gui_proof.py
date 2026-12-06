"""Experimental real TurboWarp UI probe; only public project and touch events.
No VM state writes or solution-key access. Screenshots include actual DOM monitors.
"""
from pathlib import Path
from urllib.parse import urlencode
import io, json, os, re, time, zipfile
from PIL import Image
from playwright.sync_api import sync_playwright

OUT = Path("gui-evidence")
OUT.mkdir(exist_ok=True)
BASE = os.environ.get("PROJECT_SHA", os.environ["GITHUB_SHA"])
URL = "https://turbowarp.org/?" + urlencode({"project_url": f"https://raw.githubusercontent.com/alexdermohr/geistreiche/{BASE}/Geistreiche.sb3"})
with zipfile.ZipFile("Geistreiche.sb3") as z:
    stage = json.loads(z.read("project.json"))["targets"][0]
    lists = {v[0]: v[1] for v in stage["lists"].values()}
    i = lists["Namen"].index("Konfettiwerk")
    target = (48 + 6*lists["X"][i], 43 + 6*lists["Y"][i])

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=["--enable-webgl","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    context = browser.new_context(viewport={"width":1180,"height":820}, device_scale_factor=1, has_touch=True, locale="en-US")
    page = context.new_page()
    page.set_default_timeout(12000)
    page.on("pageerror", lambda e: print("PAGE ERROR:", str(e)[:500], flush=True))
    def box():
        for _ in range(80):
            candidates = [b for x in page.locator("canvas").all() if (b:=x.bounding_box()) and b["width"]>=300 and b["height"]>=225 and abs(b["width"]/b["height"]-4/3)<.03]
            if candidates:
                return max(candidates,key=lambda b:b["width"]*b["height"])
            page.wait_for_timeout(250)
        raise RuntimeError("no visible 4:3 stage canvas")
    def tap(x,y, delay=650):
        b=box()
        page.touchscreen.tap(b["x"]+b["width"]*x/480,b["y"]+b["height"]*y/360)
        page.wait_for_timeout(delay)
    def stage_text():
        return page.locator("body").inner_text()
    def wait_text(s, timeout=16000):
        end=time.monotonic()+timeout/1000
        while time.monotonic()<end:
            if s in stage_text(): return
            page.wait_for_timeout(250)
        raise AssertionError(f"visible text {s!r} absent; text={stage_text()[:1000]!r}")
    def snap(name):
        b=box()
        img=Image.open(io.BytesIO(page.screenshot(clip=b))).convert("RGB")
        img.save(OUT/(name+".png"))
        img.thumbnail((600,450))
        img.save(OUT/(name+".jpg"),quality=68,optimize=True)
        print(name, "stage", b, "text:", stage_text()[:1500].replace("\n"," | "), flush=True)
    def color(expected, timeout=8000, x=9.6, y=36):
        end=time.monotonic()+timeout/1000
        e=tuple(bytes.fromhex(expected))
        while time.monotonic()<end:
            im=Image.open(io.BytesIO(page.screenshot(clip=box()))).convert("RGB")
            p=im.getpixel((int(im.width*x/480),int(im.height*y/360)))
            if max(abs(x-y) for x,y in zip(p,e))<18:return
            page.wait_for_timeout(300)
        raise AssertionError(f"expected background {e}, observed {p}")
    try:
        page.goto(URL, wait_until="domcontentloaded",timeout=60000)
        box()
        full=page.locator('img[alt="Enter full screen mode"]').first
        if full.count() and full.is_visible():
            full.click()
            page.wait_for_timeout(500)
        flag=page.locator('img[class*="green-flag_green-flag"], img[title="Go"]').first
        flag.wait_for(state="visible",timeout=60000)
        started=time.monotonic()
        flag.click()
        color("e5c27a",timeout=30000,x=35,y=240)
        print("START_READY_SECONDS",round(time.monotonic()-started,2),flush=True)
        snap("01-start")
        if os.environ.get("START_ONLY"): browser.close(); raise SystemExit(0)
        tap(131,247)
        wait_text("Buchstabiene", timeout=25000)
        snap("02-intro")
        tap(384,329)
        color("695d86",timeout=35000,x=440,y=132)
        snap("03-map")
        tap(24,275)
        color("695d86",x=8,y=267)
        snap("04-muted")
        tap(456,140)
        color("e5c27a",x=335,y=314)
        snap("05-inventory")
        tap(349,319)
        color("695d86",timeout=35000,x=440,y=132)
        tap(456,230)
        wait_text("Gelernt:")
        color("e5c27a",x=55,y=304)
        snap("06-code")
        tap(131,304)
        color("695d86",timeout=35000,x=440,y=132)
        tap(456,320)
        wait_text("Lerne zuerst CODE")
        color("e5c27a",x=336,y=314)
        snap("07-geistschmiede")
        tap(384,329)
        color("695d86",timeout=35000,x=440,y=132)
        tap(24,128)
        color("334d41")
        snap("08-hive")
        letters={"E":(322,160),"K":(322,105),"A":(370,132),"R":(370,188),"T":(322,215)}
        for letter in "KARTE": tap(*letters[letter],delay=220)
        snap("09-word")
        tap(301,324)
        wait_text("+1 Honig")
        snap("10-word-found")
        tap(418,324)
        color("695d86",timeout=35000,x=440,y=132)
        tap(*target,delay=1500)
        wait_text("Konfettiwerk",timeout=25000)
        snap("11-briefing")
        tap(240,154)
        for q in range(2):
            wait_text("Deine Zahl")
            snap(f"12-question-{q+1}")
            t=stage_text().replace("\n"," ")
            m=re.search(r"(\d+) Gnome brauchen je (\d+) Schrauben",t)
            n=re.search(r"(\d+) Kekse für (\d+) Gänse",t)
            if m: answer=int(m[1])*int(m[2])
            elif n: answer=int(n[1])//int(n[2])
            else: raise AssertionError("Unrecognized displayed math task: "+t[:1200])
            inputs=page.locator('input:visible').all()
            b=box()
            fields=[x for x in inputs if (r:=x.bounding_box()) and b["x"]-2 <= r["x"] < b["x"]+b["width"] and b["y"] <= r["y"] < b["y"]+b["height"]]
            assert len(fields)==1, f"expected one stage answer field, got {len(fields)}"
            fields[0].fill(str(answer))
            fields[0].press("Enter")
            wait_text("Lösung:")
            snap(f"13-feedback-{q+1}")
            tap(384,329)
        color("695d86",timeout=60000,x=440,y=132)
        assert re.search(r"Runde\s+2(?:\s|$)",stage_text()),stage_text()[:1000]
        snap("14-after-turn")
        print("GUI flow completed; inspect screenshots for exact visual layout and round/ownership.",flush=True)
    except Exception:
        page.screenshot(path=str(OUT/"failure-page.png"))
        raise
    finally:
        browser.close()
