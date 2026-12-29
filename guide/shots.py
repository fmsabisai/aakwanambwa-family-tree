"""Runs the real app against guide/mock (an invented family) in headless Chrome, checks for errors, and takes the
screenshots used in the guides.   python guide/shots.py [outdir]      needs playwright"""
import sys, json, pathlib, threading, http.server, functools
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent; OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else R/'guide/img'; OUT.mkdir(parents=True, exist_ok=True)
FAM = json.loads((R/'guide/mock/family.json').read_text(encoding='utf8'))
def names(n): yield n['n']; yield from (x for c in n.get('c', []) for x in names(c))
def real(o): return [o['name'].lower()] + [x for c in o.get('children', []) for x in real(c)] if 'name' in o else [x for v in o.values() for x in real(v)]
for f in [R/'source/aakwanambwa_family.json', R.parent/'aakwanaamba_family_tree_app/source_data/aakwanaamba_data.json', R.parent/'aatundu_family_tree_app/data.json', R.parent/'okalyashanu_family_tree_app/data.json']:
    if f.exists():      # an invented name must never be a real relative's name
        bad = {x.lower() for x in names(FAM)} & set(real(json.loads(f.read_text(encoding='utf8')))); assert not bad, ('real relative', f.parent.name)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(R/'docs'))); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_port}/'; MOCK = (R/'guide/mock/firebase.js').read_text(encoding='utf8'); problems = []
def open_app(b, w, h, role=None, dpr=2, splash=False, settings=None, reduced=True, mobile=None):
    cx = b.new_context(viewport=dict(width=w, height=h), device_scale_factor=dpr, reduced_motion='reduce' if reduced else 'no-preference', service_workers='block', has_touch=w < 800, is_mobile=w < 800 if mobile is None else mobile)
    cx.add_init_script(f'window.__role={json.dumps(role)};window.__family={json.dumps(FAM)};window.__me="Selma Hamata";window.__admin="Hafeni Kandume";window.__helps="Frieda Hamata";window.__others=["Josef Hamata","Ester Hamata","Magdalena Kandume"];' + (f'localStorage.setItem("amb-settings",{json.dumps(json.dumps(settings))});' if settings else ''))
    pg = cx.new_page(); pg.route('**/firebasejs/**', lambda r: r.fulfill(body=MOCK, content_type='text/javascript', headers={'Access-Control-Allow-Origin': '*'}))
    pg.on('pageerror', lambda e: problems.append(f'{w}/{role}: {e}')); pg.on('console', lambda m: problems.append(f'{w}/{role}: {m.text}') if m.type == 'error' else None)
    pg.on('response', lambda r: problems.append(f'{r.status} {r.url}') if r.status >= 400 else None)
    pg.goto(URL, wait_until='load')
    if not splash: pg.wait_for_selector('#splash', state='detached', timeout=20000); pg.wait_for_timeout(900)
    return pg
# --- shoot
def click(pg, id): pg.evaluate('id=>document.getElementById(id).click()', id); pg.wait_for_timeout(700)
def nav(pg, word): pg.evaluate('w=>[...document.querySelectorAll(".nav-btn")].find(e=>e.textContent.toLowerCase().includes(w)).click()', word); pg.wait_for_timeout(700)
def shot(pg, n, **k): pg.evaluate("document.querySelector('#toast').className='toast'"); pg.wait_for_timeout(350); pg.screenshot(path=str(OUT/f'{n}.png'), **k); print(n)
def to(pg, sel, off=130): pg.evaluate('([s,o])=>scrollTo(0,document.querySelector(s).getBoundingClientRect().top+scrollY-o)', [sel, off]); pg.wait_for_timeout(300)
def person(pg, name):
    pg.evaluate('n=>{const id=[...window.__store.get("persons")].find(([,p])=>p.name===n)[0];location.hash="p="+id}', name); pg.wait_for_timeout(1500)
if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        pg = open_app(b, 390, 844, None, 2, splash=True, reduced=False); pg.evaluate('document.getAnimations().forEach(a=>{a.pause();a.currentTime=4300})'); pg.screenshot(path=str(OUT/'phone-splash.png'))
        pg = open_app(b, 390, 844, None, 2); shot(pg, 'phone-overview'); to(pg, '.tree-wrap', 190); shot(pg, 'phone-tree'); pg.evaluate('scrollTo(0,0)')
        pg.evaluate("[...document.querySelectorAll('.appbar button')].find(e=>/sign in/i.test(e.textContent)).click()"); pg.wait_for_timeout(600); shot(pg, 'phone-signin')
        pg.evaluate("document.querySelector('dialog[open] input[type=checkbox]')?.click()"); pg.wait_for_timeout(500); pg.evaluate("(()=>{const i=[...document.querySelectorAll('dialog[open] input')].find(e=>e.type==='text');if(i){i.value='Tuli Example';i.dispatchEvent(new Event('input',{bubbles:true}))}})()"); shot(pg, 'phone-nogoogle')
        pg = open_app(b, 1280, 800, 'member'); person(pg, 'Frieda Hamata'); shot(pg, 'split-computer'); pg = open_app(b, 390, 844, 'member', 2); person(pg, 'Frieda Hamata'); shot(pg, 'split-phone'); pg.evaluate("document.querySelector('#panel-grip').click()"); pg.wait_for_timeout(500); pg.evaluate("document.querySelector('[data-ptab=acts]').click()"); shot(pg, 'member-panel'); person(pg, 'Erastus Kandume'); shot(pg, 'memorial')
        pg = open_app(b, 390, 844, 'member', 2); nav(pg, 'people'); shot(pg, 'people'); nav(pg, 'chat'); pg.evaluate("[...document.querySelectorAll('#chat-body button, #chat-body li')].find(e=>/That is what/.test(e.textContent))?.click()"); pg.wait_for_timeout(600); shot(pg, 'chat')
        pg = open_app(b, 390, 844, 'member', 2); pg.fill('.search input', 'Ha'); pg.wait_for_timeout(500); shot(pg, 'search')
        pg = open_app(b, 390, 844, 'member', 2); nav(pg, 'people'); pg.evaluate("[...document.querySelectorAll('button')].find(e=>/^\\s*My profile/.test(e.textContent)).click()"); pg.wait_for_timeout(600); shot(pg, 'profile-form-1')
        pg.evaluate("[...document.querySelectorAll('dialog[open] legend')].find(e=>/skills/i.test(e.textContent)).scrollIntoView()"); shot(pg, 'profile-form-2')
        pg = open_app(b, 390, 844, 'member', 2); nav(pg, 'events'); pg.evaluate("[...document.querySelectorAll('button')].find(e=>/New announcement/.test(e.textContent)).click()"); pg.wait_for_timeout(600)
        pg.evaluate("(()=>{const f=(n,v)=>{const e=document.querySelector(`dialog[open] [name=${n}]`);if(e)e.value=v};f('title','Family gathering');f('location','Example Village');f('tasks','Cooking – 6\\nSetting up tents – 4\\nTransport for elders – 3');document.querySelector('dialog[open] [name=tasks]')?.scrollIntoView({block:'center'})})()"); shot(pg, 'event-form')
        pg = open_app(b, 390, 844, 'member', 2, settings={'hc': True, 'scale': 1.2}); to(pg, '.tree-wrap', 150); shot(pg, 'contrast')
        pg = open_app(b, 1360, 1500, 'member', 1.5); shot(pg, 'desktop-overview')
        pg = open_app(b, 390, 844, 'member', 2); pg.evaluate("document.querySelectorAll('button.col[data-f=gen]')[3].click()"); pg.wait_for_timeout(500); shot(pg, 'generation'); pg.evaluate("document.querySelector('#dialog').close()"); click(pg, 'print-tree'); shot(pg, 'print')
        pg = open_app(b, 1000, 820, 'admin', 1.6); nav(pg, 'admin'); pg.evaluate("[...document.querySelectorAll('button')].find(e=>e.textContent.trim()==='Settings').click()"); pg.wait_for_timeout(500); shot(pg, 'admin-settings')
        b.close()
    print('\n'.join(problems) or 'NO ERRORS'); sys.exit(bool(problems))
