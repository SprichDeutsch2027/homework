# Sprich-Stimme: «какой голос живее» — английский (24.12): диалог темы 1 (10 реплик) — сайт, прежний голос v4 без замедления, три новые пары; ниже голоса отдельно (5 фраз).
#   python3 tools/voice/g3_live_page_en.py DESIGN_DIR LIVE_DIR V4_DIR SITE_WORDS PAGE
#   DESIGN_DIR/design-<голос>, LIVE_DIR/g3-live_en_<голос>, V4_DIR — папки проб темы 1 EN (id en_t1x…). Соответствие — g3_live_listen_en.json
import glob, hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g3_page; from g3_page import concat
D, L, V4, W, P = sys.argv[1:6]; os.makedirs(P + "/a", exist_ok=True)
T = {v: k for k, v in json.load(open(HERE + "/texts_en.json")).items()}
one = lambda pat: (sorted(glob.glob(pat, recursive=True)) or [sys.exit("нет " + pat)])[0]
# роль, текст, файл v4, новый голос (d — из первой пробы, r — из второй)
DLG = [("rosa","Hello, Amir! Good morning!","x000","fd00"),("amir","Good morning, Rosa! How are you?","x001","md00"),("rosa","I'm fine, thank you. And you?","x002","fr00"),("amir","Not bad. I am tired.","x003","mr00"),
 ("amir","Good morning, Mrs. Brandl! How are you?","x007","mr01"),("brandl","I'm fine, thank you. And you?","x002","fr00"),("rosa","We say “Good morning” to Mrs. Brandl, not “Hi”.","x008","fr01"),("amir","OK, got it!","x009","mr02"),
 ("rosa","Bye, Amir! See you tomorrow!","x012","fd04"),("amir","Goodbye! See you soon!","x011","mr03")]
CAST = {"A": ("ef1","em1","ef2"), "B": ("ef2","em2","ef4"), "C": ("ef4","em4","ef1")}
new = lambda v, i: one(f"{L}/g3-live_en_{v}/**/en_{i}.wav" if i[1] == "r" else f"{D}/design-{v}/**/en_{i}.wav")
def site(t, v):
    p = f"{W}/audio/en/{v}/{hashlib.sha1(T[t].encode()).hexdigest()[:12]}.mp3"; assert os.path.exists(p), t; return p
g = lambda r: "m" if r == "amir" else "f"
concat([site(t, g(r)) for r, t, a, b in DLG], P + "/a/d0.mp3")
concat([one(f"{V4}/**/en_t1{a}.wav") for r, t, a, b in DLG], P + "/a/dV.mp3")
for k, (ro, am, br) in CAST.items(): concat([new({"rosa": ro, "amir": am, "brandl": br}[r], b) for r, t, a, b in DLG], f"{P}/a/d{k}.mp3")
g3_page.TURN = 0.7
for n, v in enumerate(("v4_f","ef1","ef2","ef4")): concat([one((f"{L}/g3-live_en_v4_f" if n == 0 else f"{D}/design-{v}") + f"/**/en_fp{i:02d}.wav") for i in range(5)], f"{P}/a/w{n}.mp3")
for n, v in enumerate(("v4_m","em1","em2","em4")): concat([one((f"{L}/g3-live_en_v4_m" if n == 0 else f"{D}/design-{v}") + f"/**/en_mp{i:02d}.wav") for i in range(5)], f"{P}/a/m{n}.mp3")
json.dump({"диалоги (Rosa, Amir, Mrs. Brandl)": CAST, "d0": "сайт", "dV": "v4 без растягивания", "w0": "v4 f", "w1": "ef1", "w2": "ef2", "w3": "ef4", "m0": "v4 m", "m1": "em1", "m2": "em2", "m3": "em4"}, open(HERE + "/g3_live_listen_en.json", "w"), ensure_ascii=False, indent=1)
data = {"dlg": [[{"rosa":"Rosa","amir":"Amir","brandl":"Mrs. Brandl"}[r], t] for r, t, a, b in DLG], "ph": [x[1] for x in json.load(open(HERE + "/g3_lists/en_livex_f.json"))]}
h = open(HERE + "/g3_live_page.html").read()
for a, b in (("<title>Какой голос живее</title>", "<title>Какой голос живее (английский)</title>"), ("<h1>Какой голос живее</h1>", "<h1>Какой голос живее: английский</h1>"), ("Страница прослушивания немецких голосов", "Страница прослушивания английских голосов"),
  ("тремя парами новых голосов, ниже", "четырьмя новыми вариантами, ниже"), ("Новые немецкие голоса без замедления и без записей из аудиокниг. Слушайте и отмечайте: похоже ли это на живого немца?", "Английские голоса без искусственного замедления. Слушайте и отмечайте: ушли ли помехи и похоже ли это на живую речь?"),
  ("Один диалог, четыре озвучки", "Один диалог, пять озвучек"), ("Первая звучит на сайте сейчас, три другие новые. У Розы, Амира и фрау Брандль в каждой новой озвучке свой голос.", "Первая звучит на сайте сейчас. Вторая – голос, который вы уже слушали, но без замедления. Три последние – совсем новые голоса."),
  ("['dA','Озвучка А'", "['dV','Прежний новый голос','без замедления'],['dA','Озвучка А'"), ("w:[['w1'", "w:[['w0','Прежний женский','без замедления'],['w1'"), ("m:[['m1'", "m:[['m0','Прежний мужской','без замедления'],['m1'")):
    assert a in h, a; h = h.replace(a, b)
open(P + "/index.html", "w").write(h.replace("/*DATA*/{}", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")))
