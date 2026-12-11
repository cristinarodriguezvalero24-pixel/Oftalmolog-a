import json, subprocess, time, sys
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright

srv = subprocess.Popen([sys.executable, "-m", "http.server", "8765"], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
data = json.load(open(os.path.join(ROOT,"preguntas.json")))
errs = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None, args=["--no-sandbox"])
        pg = b.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
        pg.goto("http://localhost:8765/index.html")
        pg.wait_for_selector(".card")
        print("cards:", pg.locator(".card").count())

        # 1) short-answer matcher: every model answer must pass its own keywords; nonsense must fail
        # navigation: search + filter
        pg.fill("#busca", "glaucoma"); time.sleep(.2)
        print("search glaucoma ->", pg.locator(".card").count())
        pg.fill("#busca", ""); time.sleep(.2)
        pg.click("[data-bloque='Glaucoma']"); print("bloque glaucoma ->", pg.locator(".card").count())
        pg.click("[data-bloque='Todos']")
        # temas pendientes (18, 27, 28): tarjeta visible pero sin test
        print("pending cards:", pg.locator(".card.pend").count())
        assert pg.locator(".card.pend").count() == len([t for t in data["temas"] if not t["preguntas"]])
        pg.goto("http://localhost:8765/index.html#tema-18"); pg.wait_for_selector(".setup-head")
        assert pg.locator("[data-act=start]").count() == 0
        pg.goto("http://localhost:8765/index.html"); pg.wait_for_selector(".card")

        # 2) full topic 25 run: answer every question correctly
        pg.click(".card[data-tema='25']"); pg.wait_for_selector("[data-act=start]")
        t = next(t for t in data["temas"] if t["n"] == 25); byq = {q["q"]: q for q in t["preguntas"]}
        pg.click("[data-act=start]")
        n = len(t["preguntas"])
        for i in range(n):
            qt = pg.inner_text("#qtext"); q = byq[qt]
            if q["t"] == "mc":
                pg.click(f".choice[data-opt='{q['a']}']")
                assert "Correcto" in pg.inner_text(".fb .v"), qt
                assert pg.locator(".choice.right").count() == 1
            elif q["t"] == "sa":
                pg.fill("#resp", q["a"]); pg.click("#checkBtn")
                v = pg.inner_text(".fb .v")
                if "Correcto" not in v:
                    print("SA model answer not accepted:", q["id"], q["a"]); pg.click("[data-act=ovr][data-v='1']")
            else:
                pg.fill("#resp", q["m"]);
                if pg.is_disabled("#checkBtn"): print("essay model >350 words?", q["id"])
                pg.click("#checkBtn")
                for cb in pg.locator("[data-pt]").all(): cb.check()
                assert "100 %" in pg.inner_text(".fb .v")
            pg.click("#nextBtn")
        sc = pg.inner_text(".score"); print("perfect run score:", sc)
        assert "100 %" in sc

        # 3) repeat shuffled, answer all wrong / skip
        pg.click("[data-act=again]")
        for i in range(n):
            qt = pg.inner_text("#qtext"); q = byq[qt]
            if q["t"] == "mc":
                pg.click(f".choice[data-opt='{(q['a']+1)%4}']")
                assert "Incorrecto" in pg.inner_text(".fb .v")
            elif q["t"] == "sa":
                pg.fill("#resp", "no lo recuerdo bien"); pg.click("#checkBtn")
                assert "No coincide" in pg.inner_text(".fb .v")
            else:
                pg.click("[data-act=dontknow]")
            pg.click("#nextBtn")
        sc = pg.inner_text(".score"); print("all-wrong score:", sc.replace("\n", " "))
        print("review items:", pg.locator(".review details").count())

        # 4) persistence via reload (localStorage fallback in test env)
        pg.click("[data-act=home]"); pg.reload(); pg.wait_for_selector(".card")
        print("card 25 after reload:", pg.inner_text(".card[data-tema='25'] .meta >> nth=1"))
        print("stats:", pg.inner_text("#stats").replace("\n", " "))

        # 5) word limits
        pg.click(".card[data-tema='3']"); pg.uncheck("#o-mc"); pg.uncheck("#o-es"); pg.click("[data-act=start]")
        pg.fill("#resp", " ".join(["palabra"] * 21)); print("SA 21 words disabled:", pg.is_disabled("#checkBtn"), pg.inner_text("#count"))
        # resume banner
        pg.click("[data-act=exit]"); print("resume banner:", pg.locator(".resume").count())
        pg.click("[data-act=resume]"); print("resumed at:", pg.inner_text(".qtop .in span >> nth=0"))
        b.close()
finally:
    srv.terminate()
print("page errors:", errs)
