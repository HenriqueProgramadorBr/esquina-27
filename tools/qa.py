"""Testes no Chromium (Playwright). Uso: python3 tools/qa.py [axe.min.js] [pasta-das-capturas]
Também gera assets/img/og.png.
"""
import datetime as dt
import functools
import json
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
AXE = Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else None
SHOTS = Path(sys.argv[2]) if len(sys.argv) > 2 else RAIZ / "docs" / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)


class Quieto(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quieto, directory=str(RAIZ)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_port}/index.html"
res = []


def ok(nome, cond, det=""):
    res.append((nome, bool(cond), det))


def axe(pg, nome):
    if not AXE:
        return
    pg.add_script_tag(content=AXE)
    v = pg.evaluate("async () => (await axe.run()).violations.map(v => ({id: v.id, alvos: v.nodes.slice(0,3).map(n => n.target.join(' '))}))")
    ok(nome, not v, json.dumps(v, ensure_ascii=False))


def proximo(dia_semana):  # segunda = 0
    d = dt.date.today() + dt.timedelta(days=7)
    while d.weekday() != dia_semana:
        d += dt.timedelta(days=1)
    return d.isoformat()


with sync_playwright() as p:
    nav = p.chromium.launch()
    pg = nav.new_page(viewport={"width": 1200, "height": 630})
    pg.goto(URL.replace("index.html", "assets/img/og.svg"))
    pg.screenshot(path=str(RAIZ / "assets/img/og.png"))
    pg.close()

    for w, h in [(320, 700), (360, 780), (768, 1024), (1280, 800), (1440, 900)]:
        pg = nav.new_page(viewport={"width": w, "height": h}, reduced_motion="reduce")
        erros = []
        pg.on("console", lambda m: m.type == "error" and erros.append(m.text))
        pg.on("pageerror", lambda e: erros.append(str(e)))
        pg.on("requestfailed", lambda r: erros.append(r.url))
        pg.on("response", lambda r: r.status >= 400 and erros.append(r.url))
        pg.goto(URL, wait_until="networkidle")
        pg.screenshot(path=str(SHOTS / f"capa-{w}.png"))
        pg.evaluate("""async () => { document.querySelectorAll('img').forEach(i => i.loading = 'eager');
            await Promise.all([...document.images].map(i => i.decode().catch(() => {}))); await document.fonts.ready; }""")
        sobra = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        ok(f"{w}px sem rolagem horizontal", sobra <= 0, f"sobra={sobra}")
        ok(f"{w}px sem erros de console ou rede", not erros, "; ".join(erros))
        pg.screenshot(path=str(SHOTS / f"pagina-{w}.png"), full_page=True)
        pg.close()

    pg = nav.new_page(viewport={"width": 1280, "height": 800}, reduced_motion="reduce")
    pg.goto(URL, wait_until="networkidle")
    quebrados = pg.evaluate("[...document.querySelectorAll('a[href^=\"#\"]')].map(a=>a.hash).filter(h=>!document.querySelector(h))")
    ok("âncoras internas existem", not quebrados, str(quebrados))
    ok("um único h1", pg.locator("h1").count() == 1)
    pg.keyboard.press("Tab")
    ok("primeiro Tab foca o link de salto", pg.evaluate("document.activeElement.className") == "pular")
    ok("uma linha de horário destacada como hoje", pg.locator("tr.hoje").count() == 1)
    pg.check("input[value=Corte]")
    pg.check("input[value=Sobrancelha]")
    ok("soma dos serviços", pg.inner_text("[data-total]") == "2 serviços · 60 min · R$ 75", pg.inner_text("[data-total]"))
    pg.click("[data-rolar='1']")
    pg.wait_for_timeout(500)
    ok("seta rola a galeria", pg.evaluate("document.querySelector('.trilho').scrollLeft") > 0)
    axe(pg, "axe-core sem violações (1280px)")

    pg.click(".resumo [data-agendar]")
    ok("diálogo abre com os serviços", pg.is_visible(".agenda") and "Corte, Sobrancelha" in pg.inner_text("[data-escolhidos]"))
    axe(pg, "axe-core sem violações (diálogo)")
    enviar = pg.locator(".agenda [type=submit]")
    enviar.click()
    ok("vazio mostra 3 erros", pg.locator(".agenda [aria-invalid=true]").count() == 3)
    ok("foco no primeiro erro", pg.evaluate("document.activeElement.id") == "nome")
    pg.fill("#nome", "Teste")
    pg.fill("#data", proximo(0))
    ok("segunda-feira é recusada", "Fechado" in pg.inner_text("#e-data"))
    pg.fill("#data", "2020-01-07")
    ok("data passada é recusada", "passou" in pg.inner_text("#e-data"))
    pg.fill("#data", proximo(5))
    ok("sábado oferece 9h a 17h", pg.locator("#hora option").count() == 10 and pg.locator("#hora option").nth(1).inner_text() == "09:00")
    pg.select_option("#hora", "09:00")
    enviar.click()
    ok("simulação avisa que nada foi reservado", "Nada foi reservado" in pg.inner_text(".confirmacao"))
    pg.keyboard.press("Escape")
    ok("Esc fecha o diálogo", not pg.is_visible(".agenda"))
    pg.close()

    pg = nav.new_page(viewport={"width": 360, "height": 780}, has_touch=True, reduced_motion="reduce")
    pg.goto(URL, wait_until="networkidle")
    b = pg.locator(".menu-botao")
    b.tap()
    ok("menu móvel abre", b.get_attribute("aria-expanded") == "true" and pg.is_visible("#menu"))
    pg.screenshot(path=str(SHOTS / "menu-360.png"))
    axe(pg, "axe-core sem violações (menu móvel)")
    pg.keyboard.press("Escape")
    ok("Esc fecha o menu e devolve o foco", not pg.is_visible("#menu") and pg.evaluate("document.activeElement.className") == "menu-botao")
    b.tap()
    pg.locator("#menu a", has_text="Serviços").tap()
    pg.wait_for_timeout(300)
    ok("link do menu navega e fecha", not pg.is_visible("#menu") and pg.evaluate("scrollY") > 300)
    pg.check("input[value=Corte]")
    pg.screenshot(path=str(SHOTS / "servicos-360.png"))
    pg.locator(".barra-agendar").tap()
    ok("barra fixa abre o agendamento", pg.is_visible(".agenda"))
    pg.screenshot(path=str(SHOTS / "agenda-360.png"))
    pg.close()

    pg = nav.new_page(viewport={"width": 360, "height": 780}, java_script_enabled=False)
    pg.goto(URL, wait_until="networkidle")
    ok("sem JavaScript: menu, serviços e horários visíveis; botões de agendar ocultos",
       pg.is_visible("#menu") and pg.is_visible(".lista") and pg.is_visible("table") and not pg.is_visible(".barra-agendar"))
    nav.close()
srv.shutdown()

arqs = [RAIZ / "index.html"] + [f for d in ("css", "js", "assets") for f in (RAIZ / d).rglob("*") if f.is_file()]
peso = sum(f.stat().st_size for f in arqs if f.name != "og.png" and f.suffix != ".txt")
ok("peso total abaixo de 1,5 MB", peso < 1_500_000, f"{peso/1024:.0f} KB")
for n, passou, det in res:
    print("PASSOU" if passou else "FALHOU", "|", n, "|", det if (not passou or "peso" in n) else "")
print(f"{sum(r[1] for r in res)}/{len(res)}")
sys.exit(0 if all(r[1] for r in res) else 1)
