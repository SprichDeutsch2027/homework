#!/usr/bin/env python3
"""Сквозная проверка домашних тестов на сайте (hwx.js + play.js): ответы не пропадают после обновления, «Проверить» с пустыми, ä ö ü ß,
список «что осталось», отправка (сервер подставной — письма не уходят). Из корня хранилища:
  python3 tools/test/hw_test.py                     — все тесты, компьютер 1280×800
  python3 tools/test/hw_test.py de12_U6 --phone     — тесты с этой строкой в имени, телефон 390×844
  --quick — только открыть каждую страницу: ошибок нет, все разделы найдены (≈ 3 с на тест; полный сценарий ≈ 15 с)
  --rec — ещё и запись голоса (подставной микрофон): запись переживает обновление и уходит с ДЗ"""
import glob, json, mimetypes, os, re, sys
from playwright.sync_api import sync_playwright
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); BASE = "https://site.test/homework/"
arg = [a for a in sys.argv[1:] if not a.startswith("-")]; PHONE = "--phone" in sys.argv; REC = "--rec" in sys.argv; QUICK = "--quick" in sys.argv
files = [os.path.basename(f) for f in sorted(glob.glob(R + "/*.html")) if 'id="who"' in open(f, encoding="utf-8", errors="ignore").read()]
files = [f for f in files if not arg or any(a in f for a in arg)]
POST = []
def route(rt):
    u = rt.request.url
    if u.startswith(BASE):
        p = os.path.join(R, u.split("?")[0].split("#")[0][len(BASE):]); p = p + "/index.html" if os.path.isdir(p) else p
        return rt.fulfill(body=open(p, "rb").read(), content_type=mimetypes.guess_type(p)[0] or "text/plain") if os.path.isfile(p) else rt.fulfill(status=404, body="")
    if "script.google.com" in u:
        if rt.request.method == "POST":
            try: POST.append(json.loads(rt.request.post_data))
            except Exception: pass
            return rt.fulfill(body="ok", content_type="text/plain")
        m = re.search(r"callback=(\w+)", u); return rt.fulfill(body=(m.group(1) if m else "x") + '({"status":"ok"})', content_type="application/javascript")
    rt.abort()
SNAP = """()=>JSON.stringify([[...document.querySelectorAll('#v1 input.inp,#g1 input.inp')].map(i=>i.value+(i.readOnly?'#':'')),[...document.querySelectorAll('#v2 .opt,#g2 .opt,#au .opt')].map(b=>b.className.replace(/[^okbad ]/g,'')+(b.disabled?'#':''))])"""
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
    for f in files:
        P = []; no = lambda c, m: None if c else P.append(m)
        cx = b.new_context(viewport={"width": 390, "height": 844} if PHONE else {"width": 1280, "height": 800}, is_mobile=PHONE, has_touch=PHONE); cx.route("**/*", route); c = cx.new_page()
        c.on("pageerror", lambda e: P.append("ошибка: " + str(e)[:120])); POST.clear()
        try:
            c.goto(BASE + f, wait_until="domcontentloaded"); c.wait_for_function("window.hwx", timeout=8000); c.wait_for_timeout(1500)
            c.evaluate("()=>{const i=document.getElementById('who');i.value='Проверка';i.dispatchEvent(new Event('input',{bubbles:true}))}")
            if QUICK:
                q = c.evaluate("()=>window.hwx.parts().map(p=>[p.need,p.have,p.say])"); no(len(q) >= 3, f"разделов найдено: {len(q)}"); no(all(x[2] for x in q), "раздел без подписи")
                no(c.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, "страница шире экрана")
                bad += bool(P); print("✓" if not P else "✗", f, "" if not P else "· " + " · ".join(dict.fromkeys(P)), flush=True); cx.close(); continue
            std = c.evaluate("!!document.querySelector('[data-check]')"); de = not re.match(r"en|be", f)
            if std:
                n = c.evaluate("()=>{const G=[...document.querySelectorAll('#v1 input.inp')];G.forEach((i,k)=>{if(k!=1){i.value='x'+k;i.dispatchEvent(new Event('input',{bubbles:true}))}});document.querySelector('[data-check=v1]').click();return G.length}")
                c.wait_for_timeout(1800)
                no(c.evaluate("()=>!!document.querySelector('.hwx-n')&&!document.querySelector('[data-check=v1]').disabled"), "«Проверить» с пустым: нет подсказки")
                no(c.evaluate("()=>{const i=document.querySelector('.hwx-e');const r=i&&i.getBoundingClientRect();return !!r&&r.width>0&&r.top>=0&&r.bottom<=innerHeight}"), "первый пустой пропуск не показан")
                c.evaluate("()=>{const i=document.querySelectorAll('#v1 input.inp')[1];i.value='y';i.dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('[data-check=v1]').click()}")
                no(c.evaluate("document.querySelector('[data-check=v1]').disabled"), "«Проверить» не сработало")
                c.evaluate("()=>['v2','g2','au'].forEach(id=>document.querySelectorAll('#'+id+' .opts').forEach((o,k)=>{if(k<3)o.querySelectorAll('.opt')[k%2].click()}))")
                c.evaluate("()=>{const i=document.querySelector('#g1 input.inp');window.hwx.jump(i)}"); c.wait_for_timeout(1700)
                c.evaluate("()=>{const i=document.querySelector('#g1 input.inp');i.focus();i.dispatchEvent(new FocusEvent('focusin',{bubbles:true}))}"); c.wait_for_timeout(700)
                # 30.12: буквы закрыты по умолчанию, открывает кнопка .hwx-uk; ни кнопка, ни буквы не лежат на полях и строках текста
                um = c.evaluate("()=>{const u=document.querySelector('.hwx-um');return !!u&&!u.hidden}"); no(not um, "ä ö ü ß показаны без нажатия кнопки")
                uk = c.evaluate("()=>{const k=[...document.querySelectorAll('.hwx-uk')].filter(x=>x.getClientRects().length),e=document.querySelector('#g1').closest('.ex');return k.findIndex(x=>x.matches('.rim')||e.contains(x))}"); no((uk >= 0) == de, "кнопка ä ö ü ß: " + ("нет" if de else "лишняя в английском"))
                if uk >= 0:
                    c.evaluate("n=>[...document.querySelectorAll('.hwx-uk')].filter(x=>x.getClientRects().length)[n].click()", uk); c.wait_for_timeout(300); no(c.evaluate("()=>document.querySelectorAll('.hwx-um button')[2].getClientRects().length>0"), "буквы не открылись")
                    hid = c.evaluate("""()=>{const B=[...document.querySelectorAll('.hwx-uk,.hwx-um button')].map(x=>x.getBoundingClientRect()).filter(r=>r.width),T=[],e=document.querySelector('#g1').closest('.ex'),w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);let n;
                        while(n=w.nextNode()){if(!n.data.trim()||n.parentElement.closest('.hwx-uk,.hwx-um'))continue;const r=document.createRange();r.selectNodeContents(n);T.push(...r.getClientRects())}e.querySelectorAll('input,textarea').forEach(x=>T.push(x.getBoundingClientRect()));
                        return B.filter(b=>T.some(t=>t.width&&Math.min(b.right,t.right)-Math.max(b.left,t.left)>2&&Math.min(b.bottom,t.bottom)-Math.max(b.top,t.top)>2)).length}"""); no(not hid, f"ä ö ü ß закрывают текст: {hid}")
                    c.evaluate("()=>document.querySelectorAll('.hwx-um button')[2].click()"); no("ü" in c.evaluate("document.querySelector('#g1 input.inp').value"), "ü не вставилась")
                else: c.evaluate("()=>{const i=document.querySelector('#g1 input.inp');i.value='q';i.dispatchEvent(new Event('input',{bubbles:true}))}")
            if REC and c.evaluate("!!document.getElementById('spgo')"):
                c.evaluate("()=>window.hwx.jump(document.getElementById('spgo'))"); c.wait_for_timeout(1500); c.click("#spgo"); c.wait_for_timeout(2600); c.click("#spend"); c.wait_for_timeout(900)
                no(c.evaluate("()=>{const r=document.getElementById('spa').getBoundingClientRect();return r.width>60&&r.height>10}"), "плеер записи не виден")
            c.wait_for_timeout(300); s1 = c.evaluate(SNAP); c.reload(wait_until="domcontentloaded"); c.wait_for_function("window.hwx", timeout=8000); c.wait_for_timeout(1600)
            if std: no(c.evaluate(SNAP) == s1, "после обновления ответы другие" + (" " + repr([(i, x, y) for i, (x, y) in enumerate(zip(sum(json.loads(s1), []), sum(json.loads(c.evaluate(SNAP)), []))) if x != y][:4]) if "-v" in sys.argv else ""))
            c.evaluate("()=>{const i=document.getElementById('who');if(!i.value){i.value='Проверка';i.dispatchEvent(new Event('input',{bubbles:true}))}}")
            c.evaluate("()=>(document.getElementById('send')||document.getElementById('a2-send')||document.getElementById('ep-send')).click()"); c.wait_for_timeout(300)
            rows = c.evaluate("()=>[...document.querySelectorAll('.hwx-r')].map(x=>x.innerText.replace(/\\n/g,' — '))"); no(rows, "нет списка «что осталось»"); no(not POST, "ушло без вопроса")
            no(all(r.split(" — ")[0].strip() for r in rows), "строка без названия")
            c.evaluate("()=>document.querySelectorAll('.hwx-b button')[1].click()"); c.wait_for_timeout(4200)
            no(len(POST) == 1, f"отправок: {len(POST)}")
            if POST:       # 24.12: итог по пунктам — для связи «урок → домашка» (tools/kern_hear/link.py)
                h = json.loads(c.evaluate("localStorage.sd_hwr||'{}'")); ID = (re.search(r"\nID: (\S+)", POST[0].get("report") or "") or [0, ""])[1]; no(ID and ID in h, f"итог по пунктам не записан ({ID})")
                if ID in h: r = h[ID][0]["r"]; no(len(r) > 5, f"в итоге мало строк: {len(r)}"); no(not any("<<<" in x for x in r), "в итог попало письмо"); print("   ", ID, len(r), r[:3], r[-2:]) if "-v" in sys.argv else 0
            if POST and std:
                q = POST[0]; no(q.get("name") == "Проверка", "имя"); no(re.match(r"\d+/\d+", str(q.get("v1"))), "1.1: " + str(q.get("v1"))); no(re.match(r"\d+/\d+", str(q.get("g1"))), "2.1: " + str(q.get("g1")))
                if REC and c.evaluate("!!document.getElementById('spgo')"): no(len(q.get("audio") or "") > 500, "запись не ушла после обновления")
            no(c.evaluate("()=>/✓/.test((document.getElementById('msg')||document.getElementById('a2-msg')||document.getElementById('ep-msg')).textContent)"), "нет «Отправлено ✓»")
            no(c.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, "страница шире экрана")
        except Exception as e: P.append("сбой: " + str(e).split("\n")[0][:160])
        bad += bool(P); print("✓" if not P else "✗", f, "" if not P else "· " + " · ".join(dict.fromkeys(P)), flush=True); cx.close()
    b.close()
print(f"Тестов: {len(files)} · с замечаниями: {bad}"); sys.exit(1 if bad else 0)
