import json, subprocess, time, sys
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
srv = subprocess.Popen([sys.executable,"-m","http.server","8766"],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(1)
data=json.load(open(os.path.join(ROOT,"preguntas.json")))
byq={q["q"]:q for t in data["temas"] for q in t["preguntas"]}
errs=[]
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None,args=["--no-sandbox"])
    pg=b.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.route("**/fonts.googleapis.com/**",lambda r:r.abort())
    pg.goto("http://localhost:8766/index.html"); pg.wait_for_selector(".simcta")
    pg.click("[data-act=sim]"); pg.wait_for_selector("#simAvail")
    print(pg.inner_text("#simAvail"))
    assert pg.locator(".simt").count()==len([t for t in data["temas"] if t["preguntas"]])
    pg.click("[data-act=simsel][data-v='__none']"); print("none disabled:",pg.is_disabled("#simGo"))
    pg.click("[data-act=simsel][data-v='Urgencias y diagnóstico diferencial']")
    pg.fill("#sn-mc","6"); pg.fill("#sn-sa","3"); pg.fill("#sn-es","2"); pg.check("[name=st][value='30']")
    print(pg.inner_text("#simAvail"))
    pg.click("#simGo"); pg.wait_for_selector("#qtext")
    print("timer:",pg.inner_text("#timer"), "| tag:",pg.inner_text(".tag"))
    N=11; exp=0
    for i in range(N):
      q=byq[pg.inner_text("#qtext")]
      assert q["id"].split('-')[0][1:] in ['24','25','26'], q["id"]
      if i==N-1: break   # leave last unanswered
      if q["t"]=="mc":
        pick=q["a"] if i%2==0 else (q["a"]+1)%4
        pg.click(f".choice[data-opt='{pick}']"); assert pg.locator(".fb .v").count()==0  # no feedback in exam
        exp+= 1 if i%2==0 else 0
      elif q["t"]=="sa": pg.fill("#resp",q["a"]); exp+=1
      else: pg.fill("#resp",q["m"])
      pg.click("#nextBtn") if pg.locator("#nextBtn").count() else None
    print("last q type:",q["t"])
    # go back via grid and check answer persisted
    pg.click("[data-act=qgo][data-i='0']"); print("q1 selected kept:",pg.locator(".choice.sel").count())
    pg.click("[data-act=qgo][data-i='10']")
    # exit and resume
    pg.click("[data-act=exit]"); pg.wait_for_selector(".resume"); print("banner:",pg.inner_text(".resume span >> nth=0"))
    pg.reload(); pg.wait_for_selector(".resume"); pg.click("[data-act=resume]"); pg.wait_for_selector("#qtext")
    print("resumed:",pg.inner_text(".qtop .in span >> nth=0"),"|",pg.inner_text(".qtop .small"))
    pg.click("[data-act=qgo][data-i='10']")
    pg.locator("[data-act=submit]").first.click(); print("warn:",pg.inner_text("#warn").replace("\n"," "))
    pg.click("[data-act=submit-force]"); pg.wait_for_selector("#simP")
    print("score:",pg.inner_text("#simP"),pg.inner_text("#simN"),"expected pts",exp)
    print("table rows:",pg.locator(".bt tbody tr").count())
    # self-mark essays fully
    boxes=pg.locator("[data-spt]:not([disabled])")
    for k in range(boxes.count()): boxes.nth(k).check()
    print("after essay marks:",pg.inner_text("#simP"),pg.inner_text("#simN"))
    ov=pg.locator("[data-act=sovr][data-v='0']:not([disabled])")
    if ov.count():
      pg.locator("details[data-q]").all()  # ensure
      ov.first.evaluate("e=>e.closest('details').open=true"); ov.first.click(); print("after SA override:",pg.inner_text("#simP"))
    pg.click("[data-act=again]"); pg.wait_for_selector("#qtext"); print("again ->",pg.inner_text(".qtop .in span >> nth=0"))
    pg.click("[data-act=exit]"); pg.click("[data-act=discard]")
    # immediate mode + timeout
    pg.click("[data-act=sim]"); pg.wait_for_selector("#simAvail"); pg.check("[name=sm][value='inmediata']"); pg.check("[name=st][value='0']")
    pg.fill("#sn-mc","3"); pg.fill("#sn-sa","0"); pg.fill("#sn-es","0"); pg.click("#simGo")
    for i in range(3):
      q=byq[pg.inner_text("#qtext")]; pg.click(f".choice[data-opt='{q['a']}']"); assert "Correcto" in pg.inner_text(".fb .v"); pg.click("#nextBtn")
    print("immediate score:",pg.inner_text("#simP"))
    pg.click("[data-act=sim]"); pg.wait_for_selector(".hist"); print("history:",pg.inner_text(".hist").replace("\n"," | "))
    # timeout auto-submit
    pg.check("[name=st][value='30']"); pg.check("[name=sm][value='final']"); pg.click("#simGo"); pg.wait_for_selector("#timer")
    pg.evaluate("()=>{}")
    b.close()
finally: srv.terminate()
print("errors:",errs)
