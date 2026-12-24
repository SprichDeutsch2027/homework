# Sprich-Stimme: страница «какой голос живее» (24.12, по отзыву о теме 1 DE): диалог темы 1 тремя парами новых голосов и как сейчас на сайте + каждый голос отдельно (5 фраз).
#   python3 tools/voice/g3_live_page.py DESIGN_DIR SITE_WORDS PAGE   (DESIGN_DIR/design-<голос>/qwen_cl/*.wav)  → PAGE/a/*.mp3, PAGE/index.html; соответствие — g3_live_listen.json
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g3_page; from g3_page import concat
D, W, P = sys.argv[1:4]; os.makedirs(P + "/a", exist_ok=True)
T = {v: k for k, v in json.load(open(HERE + "/texts_de.json")).items()}
# реплики: (роль, файл голоса, текст на сайте)
DLG = [("rosa","fd00","Hallo, Amir! Guten Morgen!"),("amir","md00","Guten Morgen, Rosa! Wie geht's?"),("rosa","fd01","Mir geht's gut, danke. Und dir?"),("amir","md01","Es geht so. Ich bin müde."),
 ("rosa","fd02","Oh! Hier ist Kaffee. Und da kommt Frau Brandl."),("amir","md02","Guten Tag, Frau Brandl! Wie geht es Ihnen?"),("brandl","fd03","Guten Tag! Danke, gut. Und Ihnen?"),("amir","md03","Auch gut, danke!"),
 ("rosa","fd04","Zu Frau Brandl sagen wir „Sie“, zu mir sagst du „du“."),("amir","md04","Alles klar!"),("rosa","fd05","Tschüss, Amir! Bis morgen!"),("amir","md06","Bis morgen, Rosa!")]
CAST = {"A": ("f1","m1","f2"), "B": ("f2","m4","f4"), "C": ("f4","m2","f1")}
w = lambda v, i: f"{D}/design-{v}/qwen_cl/de_{i}.wav"
def site(t, v):
    p = f"{W}/audio/de/{v}/{hashlib.sha1(T[t].encode()).hexdigest()[:12]}.mp3"; assert os.path.exists(p), t; return p
concat([site(t, "m" if r == "amir" else "f") for r, i, t in DLG], P + "/a/d0.mp3")
for k, (ro, am, br) in CAST.items(): concat([w({"rosa": ro, "amir": am, "brandl": br}[r], i) for r, i, t in DLG], f"{P}/a/d{k}.mp3")
g3_page.TURN = 0.7
for n, v in enumerate(("f1","f2","f4"), 1): concat([w(v, f"fp{i:02d}") for i in range(5)], f"{P}/a/w{n}.mp3")
for n, v in enumerate(("m1","m4","m2"), 1): concat([w(v, f"mp{i:02d}") for i in range(5)], f"{P}/a/m{n}.mp3")
json.dump({"диалоги (Rosa, Amir, Frau Brandl)": CAST, "d0": "сайт (Pocket TTS)", "w1": "f1", "w2": "f2", "w3": "f4", "m1": "m1", "m2": "m4", "m3": "m2"}, open(HERE + "/g3_live_listen.json", "w"), ensure_ascii=False, indent=1)
data = {"dlg": [[{"rosa":"Rosa","amir":"Amir","brandl":"Frau Brandl"}[r], t] for r, i, t in DLG], "ph": [x[1] for x in json.load(open(HERE + "/g3_lists/de_live_f.json"))[-5:]]}
open(P + "/index.html", "w").write(open(HERE + "/g3_live_page.html").read().replace("/*DATA*/{}", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")))
