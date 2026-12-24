#!/usr/bin/env python3
"""Журнал игр (glog.js): python3 tools/test/glog_test.py — вход подставной. Проверяет: начало/ответы/конец занятия у Грозы, грома, Розморозки, Забега, Блискавки;
выход посреди игры; слияние с облаком; другой ученик на том же устройстве; ошибка журнала не ломает игру."""
import json, threading, http.server, functools, os
from playwright.sync_api import sync_playwright
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); bad = 0
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=REPO)); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/'
def ck(c, m, x=''):
    global bad; bad += 0 if c else 1; print('✓' if c else '✗', m, '' if c else x, flush=True)
ACC = "n=>{window.CLOUD=window.CLOUD||{};window.siteAcc={get:()=>({nick:n,tok:'x'}),nick:()=>n,data:async k=>{const o={};k.forEach(x=>{if(CLOUD[x])o[x]=CLOUD[x]});return o},put:(k,v)=>{CLOUD[k]=typeof v==='string'?v:JSON.stringify(v);return Promise.resolve(true)}}}"
L = lambda g: g.evaluate("SdGl._.read().L")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required']); c = b.new_context(viewport={'width': 1280, 'height': 800}); g = c.new_page(); er = []
    g.on('pageerror', lambda e: er.append(str(e)[:300])); g.on('dialog', lambda d: d.accept())
    c.add_init_script("window.__thTest=1;localStorage.wr_ui_l='uk';window.SpeechRecognition=undefined;window.webkitSpeechRecognition=undefined;window.LanguageModel=undefined;")
    def home(): g.goto(U + 'sprint.html?tl=de'); g.wait_for_selector('#groza .btn', timeout=30000); g.wait_for_timeout(1500)
    home(); g.evaluate(ACC, 'Anna'); g.evaluate("CLOUD.lx_sd_gl=JSON.stringify({v:1,L:[[1,'de','gz','hear','haus',1,20,0,'']]})")
    # Гроза: два ответа, выход
    g.click('#groza [data-g=open]'); g.wait_for_selector('#gz [data-n]', timeout=30000); g.click('#gz [data-s="l:A2"]'); g.wait_for_timeout(1500); g.click('#gz [data-n="10"]'); g.click('#gz [data-a=go]')
    for n in range(2):
        g.wait_for_selector('#gz .op [data-i="0"]', timeout=20000); g.wait_for_timeout(150); g.click('#gz .op [data-i="0"]'); g.wait_for_selector('#gz .ft .d, #gz .ft .nxt'); g.click('#gz .ft .d, #gz .ft .nxt')
    g.wait_for_timeout(300); g.click('#gz .x'); g.wait_for_timeout(1200); A = L(g); M = [x[3] for x in A if x[2] == 'gz' and x[0] > 1]
    ck(M[0] == '#go' and M[-1] == '#quit' and M.count('guess') == 2, 'Гроза: начало, 2 ответа, выход', A); ck(A[-1][4] == 'guess', 'выход помнит последнюю игру', A[-1])
    ck(any(x[4] == 'haus' for x in A), 'облако слито с устройством', A[:2]); cl = json.loads(g.evaluate("CLOUD.lx_sd_gl"))['L']; ck(cl == A, 'в облаке то же, что на устройстве', (len(cl), len(A)))
    # Розморозка: слова из памяти, пройти до конца подсказкой движка (станции сменяем сами)
    g.evaluate("()=>{const S=SdGroza._.C().S(),C=SdGroza._.C();C.pool('A2').slice(0,5).forEach(k=>{S.w[k]={b:3,due:1,ok:1,bad:0,t:Date.now()-3*864e5,lv:'A2'}});C.save()}"); home(); g.evaluate(ACC, 'Anna'); n0 = len(L(g))
    g.wait_for_function("document.querySelector('#th')&&!document.querySelector('#th').disabled", timeout=30000); g.click('#th'); g.wait_for_selector('.th-st', timeout=40000); g.wait_for_timeout(800)
    g.evaluate("Thaw._cur().avalanche()"); g.wait_for_timeout(400); g.click('.th [data-x]'); g.wait_for_timeout(400); T = L(g)[n0:]
    ck(T[0][3] == '#go' and T[0][7] == 5 and T[-1][3] == '#quit', 'Розморозка: начало (5 слов) и выход', T); ck(any('s' in x[8] and x[4] for x in T if x[3][0] != '#'), 'брошенная игра отмечена и видно слово', T); ck(any(x[3] == 'ava' and 'c' in x[8] for x in T), 'лавину выбрал сам — отмечено', T)
    # Блискавка
    n1 = len(L(g)); g.evaluate("document.querySelector('#oth').open=true"); g.click('#bz'); g.wait_for_selector('#run .opt', timeout=20000); g.click('#run .opt >> nth=0'); g.wait_for_timeout(1300); g.click('#rx'); g.wait_for_timeout(300); T = L(g)[n1:]
    ck([x[3] for x in T][:2] == ['#go', 'blitz'] and T[-1][3] == '#quit', 'Блискавка', T)
    # Забіг: повторение забывающихся слов — «напиши»
    n2 = len(L(g)); g.evaluate("()=>{const S=SdGroza._.C().S();for(const k in S.w){S.w[k].due=1;S.w[k].b=3;S.w[k].t=Date.now()-3*864e5;delete S.w[k].lt}SdGroza._.C().save()}"); g.click('#go'); g.wait_for_selector('#run #sh', timeout=20000); g.click('#sh'); g.wait_for_timeout(300); T = L(g)[n2:]
    ck(T[-1][3] in ('type', 'cloze') and T[-1][5] == 0 and 'i3' in T[-1][8], 'Забіг: повторение через 3 дня — видно, что забыто', T); g.click('#rx')
    # другой ученик
    g.evaluate("CLOUD={}"); g.evaluate(ACC, 'Boris'); g.evaluate("SdGl.start('th','de',3)"); ck(len(L(g)) == 1, 'другой ученик — свой журнал', len(L(g))); g.evaluate("SdGl.stop()")
    # журнал сломан — игра работает
    g.evaluate("Storage.prototype.setItem=()=>{throw new Error('full')};void 0"); g.evaluate("SdGl.start('th','de',3);SdGl.ev('ice','x',1,100)"); ck(True, 'нет места на устройстве — без ошибки')
    ck(not er, 'без ошибок JS', er); b.close()
print('ИТОГ:', 'всё прошло' if not bad else f'ошибок {bad}'); raise SystemExit(bad > 0)
