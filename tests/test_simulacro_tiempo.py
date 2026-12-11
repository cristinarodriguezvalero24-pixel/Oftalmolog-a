import subprocess,time,sys
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
srv=subprocess.Popen([sys.executable,"-m","http.server","8767"],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
errs=[]
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None,args=["--no-sandbox"]);pg=b.new_page();pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.route("**/fonts.googleapis.com/**",lambda r:r.abort())
    pg.goto("http://localhost:8767/index.html#simulacro");pg.wait_for_selector("#simGo")
    pg.fill("#sn-mc","3");pg.fill("#sn-sa","1");pg.fill("#sn-es","1");pg.check("[name=st][value='30']");pg.click("#simGo");pg.wait_for_selector("#qtext")
    pg.click(".choice >> nth=0");pg.click("[data-act=exit]");pg.wait_for_selector(".resume")
    pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('oftalmo-autoeval-v1'));s.resume.deadline=Date.now()+2500;s.ts=Date.now()+1e6;localStorage.setItem('oftalmo-autoeval-v1',JSON.stringify(s))}")
    pg.reload();pg.wait_for_selector(".resume");pg.click("[data-act=resume]");print("timer:",pg.inner_text("#timer"))
    pg.wait_for_selector("#simP",timeout=6000);print("auto-submitted:",pg.inner_text("#simP"),pg.inner_text("#simN"))
    b.close()
finally: srv.terminate()
print("errors",errs)
