"""Ручной словарь простых замен для «Чтива» (кнопка «Упростить до …»).
Синонимы из OpenThesaurus/WordNet дают мало надёжных замен для обычных текстов (новости: begrenzen, erheblich, purchase, considerable…),
поэтому частые трудные слова здесь сопоставлены простым словам того же значения и той же сочетаемости вручную.
Скрипт дописывает их в words/data/read/simp_<de|en>.json первой группой с меткой "c": 1 (edit.js считает её уверенной заменой),
формы берёт из morph_<язык>.json. Повторный запуск сначала убирает свои прошлые записи.
  python3 tools/reader/easy.py
Флаги: adv — только неизменяемая форма (häufig → oft, но не «häufige»); infl — только с окончанием (erhebliche → große); mid — не в начале предложения (jedoch → aber).
Замена берётся, только если простое слово по словарю ниже уровнем, чем трудное."""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "words", "data", "read")

DE = """
VERB erhalten bekommen | empfangen bekommen | erlangen bekommen | benötigen brauchen | erfordern brauchen | besitzen haben | beinhalten haben
VERB beschließen entscheiden | befürchten fürchten | erwerben kaufen | veräußern verkaufen | gestatten erlauben | genehmigen erlauben | untersagen verbieten
VERB erläutern erklären | verdeutlichen zeigen | veranschaulichen zeigen | demonstrieren zeigen | präsentieren zeigen | beweisen zeigen
VERB errichten bauen | erbauen bauen | erstellen machen | erzeugen machen | absolvieren machen | erledigen machen | tätigen machen | bewerkstelligen schaffen | bewältigen schaffen
VERB verwenden benutzen | nutzen benutzen | gebrauchen benutzen | verändern ändern | modifizieren ändern | überprüfen prüfen
VERB reinigen putzen | säubern putzen | verschließen schließen | liefern bringen | übermitteln schicken | senden schicken | übergeben geben | überreichen geben
VERB residieren wohnen | verweilen bleiben | gelangen kommen | geschehen passieren | versterben sterben | verzehren essen | speisen essen
VERB erblicken sehen | vernehmen hören | empfinden fühlen | spüren fühlen | begreifen verstehen | vermuten denken | beabsichtigen planen | erwägen überlegen
VERB beherrschen können | behaupten sagen | erwähnen sagen | verkünden sagen | erwidern antworten | entgegnen antworten | benennen nennen
VERB verfassen schreiben | schildern beschreiben | berichten erzählen | plaudern sprechen | debattieren diskutieren | erörtern diskutieren
VERB grinsen lächeln | schluchzen weinen | brüllen schreien | schlummern schlafen | schuften arbeiten | entrichten bezahlen | begleichen bezahlen
VERB verabscheuen hassen | siegen gewinnen | unterliegen verlieren | schleudern werfen | stürzen fallen | sinken fallen | rennen laufen | eilen laufen
ADJ erheblich groß infl | beträchtlich groß infl | gewaltig groß infl | enorm groß infl | immens groß infl | riesig groß infl | winzig klein | gering klein infl
ADJ bedeutend wichtig | wesentlich wichtig | relevant wichtig | entscheidend wichtig | maßgeblich wichtig | essenziell wichtig | zentral wichtig | bedeutsam wichtig
ADJ kompliziert schwer | anspruchsvoll schwer | mühsam schwer | schwierig schwer | simpel einfach | unkompliziert einfach | mühelos leicht
ADJ rasch schnell | zügig schnell | flink schnell | gemächlich langsam | allmählich langsam
ADJ wohlhabend reich | vermögend reich | bedürftig arm | mittellos arm | betagt alt | veraltet alt | antik alt | neuartig neu | jugendlich jung
ADJ attraktiv schön | angenehm schön | hervorragend toll | ausgezeichnet toll | exzellent toll | großartig toll | vorzüglich toll
ADJ entsetzlich schlimm | katastrophal schlimm | grässlich schlimm | miserabel schlecht | mangelhaft schlecht | unzureichend schlecht | scheußlich hässlich
ADJ heiter fröhlich | vergnügt fröhlich | betrübt traurig | bekümmert traurig | niedergeschlagen traurig | zornig böse | wütend böse
ADJ erschöpft müde | ermüdet müde | schläfrig müde | erkrankt krank | kränklich krank
ADJ zahlreich viel | gesamt ganz | vollständig ganz | komplett ganz | kostspielig teuer | preiswert billig | verschmutzt schmutzig
ADJ eisig kalt | frostig kalt | finster dunkel | fern weit
ADJ korrekt richtig | zutreffend richtig | fehlerhaft falsch | inkorrekt falsch | unrichtig falsch
ADJ notwendig nötig | erforderlich nötig | unerlässlich nötig | unabdingbar nötig | gefahrlos sicher | riskant gefährlich | bedrohlich gefährlich
ADJ gescheit klug | töricht dumm | liebenswürdig freundlich | berühmt bekannt | prominent bekannt
ADJ seltsam komisch | merkwürdig komisch | sonderbar komisch | eigenartig komisch | üblich normal | gewöhnlich normal
ADJ unterschiedlich verschieden | identisch gleich | offensichtlich klar | eindeutig klar | verständlich klar
ADJ vergangen letzt | kommend nächst | derzeitig jetzig | gegenwärtig jetzig
ADJ häufig oft adv | gelegentlich manchmal adv | ständig immer adv | umgehend sofort adv | unverzüglich sofort adv | ausgesprochen sehr adv
ADJ vermutlich wahrscheinlich adv | sicherlich sicher adv | zweifellos sicher adv | tatsächlich wirklich adv
ADV stets immer | oftmals oft | mitunter manchmal | bisweilen manchmal | lediglich nur | bloß nur | ausschließlich nur | nahezu fast | beinahe fast
ADV äußerst sehr | überaus sehr | höchst sehr | keineswegs nicht | keinesfalls nicht | möglicherweise vielleicht | eventuell vielleicht | womöglich vielleicht
ADV bereits schon | soeben gerade | momentan jetzt | derzeit jetzt | zurzeit jetzt | heutzutage heute | einst früher | ehemals früher | zuvor vorher
ADV anschließend dann | daraufhin dann | zunächst zuerst | erneut wieder | abermals wieder | nochmals wieder | sogleich sofort | ebenfalls auch | gleichfalls auch
ADV insbesondere besonders | daher deshalb | folglich deshalb | demnach also | dennoch trotzdem
ADV jedoch aber mid | allerdings aber mid | zudem auch mid | ferner auch mid
CCONJ sowie und
SCONJ sofern wenn | falls wenn | obgleich obwohl | obschon obwohl | wenngleich obwohl
NOUN Bundesregierung Regierung | Bürger Mensch | Einwohner Mensch | Gattin Frau | Gatte Mann | Ehefrau Frau | Ehemann Mann | Gemahlin Frau | Sprössling Kind | Säugling Baby
NOUN Gebäude Haus | Behausung Haus | Wohnsitz Wohnung | Fahrzeug Auto | Kraftfahrzeug Auto | Gefährt Auto | Gewässer Wasser
NOUN Mahlzeit Essen | Speise Essen | Nahrung Essen | Mediziner Arzt | Lehrkraft Lehrer | Pädagoge Lehrer | Dozent Lehrer
NOUN Debatte Diskussion | Anfrage Frage | Erwiderung Antwort | Schwierigkeit Problem | Dilemma Problem | Vorhaben Plan | Konzept Plan | Strategie Plan
NOUN Maßnahme Schritt | Tätigkeit Arbeit | Beschäftigung Arbeit | Anstellung Arbeit | Lohn Geld | Unternehmen Firma | Betrieb Firma | Konzern Firma
NOUN Erzeugnis Produkt | Gegenstand Ding | Objekt Ding | Zeitpunkt Zeit | Zeitraum Zeit | Augenblick Moment | Ortschaft Ort | Metropole Stadt | Pfad Weg
NOUN Erkrankung Krankheit | Arznei Medikament | Arzneimittel Medikament | Furcht Angst | Befürchtung Angst | Besorgnis Sorge | Empfindung Gefühl | Einfall Idee
NOUN Ansicht Meinung | Auffassung Meinung | Standpunkt Meinung | Mitteilung Nachricht | Botschaft Nachricht | Abbildung Bild | Gemälde Bild | Mannschaft Team
NOUN Nation Land | Vorschrift Regel | Richtlinie Regel | Verordnung Regel | Genehmigung Erlaubnis | Unterstützung Hilfe | Beistand Hilfe
NOUN Ursache Grund | Anlass Grund | Resultat Ergebnis | Beginn Anfang | Abschluss Ende | Bestandteil Teil | Anzahl Zahl | Sachverhalt Situation | Irrtum Fehler | Versehen Fehler
"""

EN = """
VERB purchase buy | acquire get | obtain get | receive get | gain get | retrieve get | fetch get | require need | inquire ask | assist help | aid help
VERB attempt try | endeavor try | endeavour try | commence start | initiate start | launch start | terminate end | conclude end | cease stop | halt stop | discontinue stop
VERB construct build | erect build | fabricate make | manufacture make | produce make | create make | utilize use | utilise use
VERB devour eat | dine eat | perceive see | observe see | witness see | comprehend understand | grasp understand | depart leave | exit leave
VERB reside live | dwell live | relocate move | deliver bring | transmit send | dispatch send | inform tell | notify tell
VERB state say | declare say | claim say | assert say | mention say | remark say | respond answer | reply answer
VERB indicate show | demonstrate show | illustrate show | reveal show | display show | exhibit show | depict show
VERB examine check | inspect check | verify check | investigate check | select choose | permit allow | cherish love | adore love
VERB detest hate | despise hate | loathe hate | suppose think | anticipate expect | desire want | intend plan | accomplish do | perform do | conduct do
VERB repair fix | mend fix | alter change | modify change | transform change | adjust change | reduce cut | expand grow
VERB rise "go up" | ascend "go up" | descend "go down" | proceed go | wander walk | stroll walk | hasten hurry | sprint run | weep cry | sob cry | yell shout
VERB chat talk | converse talk | discuss "talk about" | quarrel argue | battle fight | combat fight | defeat beat | triumph win | slay kill | perish die
VERB recover "get better" | injure hurt | wound hurt | harm hurt | possess have | contain have | reimburse "pay back" | grant give | donate give | award give
VERB retain keep | preserve keep | maintain keep | conceal hide | locate find | discover find | detect find | seek "look for" | gather collect | accumulate collect
VERB distribute "give out" | vanish disappear | occur happen | transpire happen | hesitate wait | linger stay | remain stay | slumber sleep | doze sleep | awaken "wake up" | sip drink | gulp drink
ADJ enormous big | immense big | vast big | massive big | gigantic big | tremendous big | considerable big | substantial big | major big | tiny small | minor small | slight small | petite small
ADJ crucial important | vital important | essential important | fundamental important | prominent famous | renowned famous
ADJ challenging hard | demanding hard | arduous hard | straightforward easy | effortless easy | rapid fast | swift fast | speedy fast | sluggish slow | gradual slow
ADJ wealthy rich | affluent rich | prosperous rich | impoverished poor | needy poor | elderly old | ancient old | antique old | youthful young | juvenile young
ADJ gorgeous beautiful | lovely nice | pleasant nice | delightful nice | enjoyable nice | excellent great | outstanding great | superb great | magnificent great | splendid great | terrific great | marvellous great | marvelous great
ADJ awful bad | dreadful bad | insufficient "not enough" | inadequate "not enough" | adequate enough | sufficient enough | numerous many | various different | diverse different | distinct different
ADJ entire whole | accurate correct | precise correct | incorrect wrong | erroneous wrong | genuine real | authentic real | actual real | feasible possible
ADJ apparent clear | evident clear | obvious clear | explicit clear | peculiar strange | odd strange | bizarre strange | weird strange | ordinary normal | customary usual
ADJ furious angry | irate angry | delighted happy | cheerful happy | joyful happy | miserable sad | depressed sad | gloomy sad | sorrowful sad | terrified scared | frightened scared
ADJ anxious worried | concerned worried | exhausted tired | weary tired | fatigued tired | unwell sick | ailing sick | intelligent clever | foolish stupid | courteous polite
ADJ hostile unfriendly | amiable friendly | cordial friendly | costly expensive | pricey expensive | inexpensive cheap | affordable cheap | filthy dirty | spotless clean
ADJ damp wet | moist wet | arid dry | chilly cold | freezing cold | scorching hot | dim dark | silent quiet | noisy loud
ADJ previous last | subsequent next | following next | upcoming next | forthcoming next | contemporary modern | initial first | primary main | principal main
ADV subsequently later | previously earlier | formerly earlier | presently now | currently now | nowadays today | rapidly fast | swiftly fast | gradually slowly
ADV frequently often | occasionally sometimes | constantly always | continually always | perpetually always | merely only | solely only | exclusively only
ADV approximately about | roughly about | virtually almost | extremely very | exceedingly very | highly very
ADV considerably "a lot" | significantly "a lot" | substantially "a lot" | dramatically "a lot" | slightly "a little" | somewhat "a little"
"""

# связки в начале предложения (с запятой): edit.js, EASY_START
START = {
    "en": {"however": "But", "nevertheless": "But", "nonetheless": "But", "moreover": "Also", "furthermore": "Also", "additionally": "Also",
           "therefore": "So", "consequently": "So", "thus": "So", "hence": "So", "subsequently": "Then", "afterwards": "Then"},
}

def parse(src):
    out = []
    for line in src.strip().splitlines():
        pos, rest = line.split(" ", 1)
        for item in rest.split("|"):
            m = re.match(r'\s*(\S+)\s+("[^"]+"|\S+)\s*(\S+)?\s*$', item)
            if not m: raise SystemExit("плохая строка: " + item)
            out.append((pos, m.group(1), m.group(2).strip('"'), m.group(3) or ""))
    return out

LV = ["A1", "A2", "B1", "B2", "C1", "C2"]
SIG = lambda fl: dict({"sig": "", "c": 1}, **({"mid": 1} if fl == "mid" else {}), **({"a": 1} if fl == "auto" else {}))
OWN = lambda g: isinstance(g, list) and g and isinstance(g[-1], dict) and (g[-1].get("c") or g[-1].get("s"))

def put(simp, key, pos, alt, fl):
    e = simp.setdefault(key, {})
    if not isinstance(e, dict): return
    if fl == "sug":                                    # подсказка модели: вариант в окне слова, сам не подставляется
        if any(isinstance(g, list) and any(isinstance(a, list) and a[1:2] == alt[1:2] for a in g[:-1]) for g in e.get(pos, [])): return
        e.setdefault(pos, []).append([alt, {"sig": "", "s": 1}]); e.setdefault(pos + "#", 1); return
    gs = [g for g in e.get(pos, []) if not (isinstance(g, list) and g and isinstance(g[-1], dict) and g[-1].get("c"))]
    e[pos] = [[alt, SIG(fl)]] + gs
    e.setdefault(pos + "#", 1)

# замены, найденные моделью (lsbert.py + meaning.py): уверенные — подставляются сами, остальные — только подсказка
AUTO_VOTES = float(os.environ.get("AUTO_VOTES", "0.05"))
BAD = {"de": set(), "en": set()}                    # пары, отвергнутые при просмотре: «hard>easy»
def auto_pairs(tl):
    p = os.path.join(os.path.dirname(__file__), f"auto_{tl}_ok.tsv")
    if not os.path.exists(p): return []
    bad = {l.strip() for l in open(os.path.join(os.path.dirname(__file__), f"auto_{tl}_bad.txt"))} if os.path.exists(os.path.join(os.path.dirname(__file__), f"auto_{tl}_bad.txt")) else set()
    out = []
    for line in list(open(p))[1:]:
        lem, pos, lv, cand, clv, votes, seen, ctx, rel = line.rstrip("\n").split("\t")
        if f"{lem}>{cand}" in bad: continue
        v = float(votes)
        if v < 0.005 or (rel == "hyper2" and v < 0.05): continue
        if tl == "de":                                   # немецкий шумнее: сами — только «слово → его последняя часть» и уверенные синонимы
            head = lem.lower().endswith(cand.lower()) and len(lem) > len(cand)
            ok = (head and v >= 0.02) or (v >= 0.15 and rel in ("syn", "sim"))
        else: ok = v >= AUTO_VOTES and rel in ("syn", "sim", "hyper1")
        out.append((pos, lem, cand, "auto" if ok else "sug"))
    return out

def clean(simp):                                     # убрать свои прошлые записи
    for k in list(simp):
        e = simp[k]
        if not isinstance(e, dict) or k in ("+", "X"): continue
        for p in [p for p in e if not p.endswith("#") and isinstance(e[p], list)]:
            e[p] = [g for g in e[p] if not OWN(g)]
            if not e[p]: del e[p]; e.pop(p + "#", None)
        if not e: del simp[k]

def level(L, F, w, want=None):
    i = F.get(w.lower())
    if i is None or L[i][0].lower() != w.lower(): return None
    return L[i][1]

def de():
    m = json.load(open(f"{ROOT}/morph_de.json")); d = json.load(open(f"{ROOT}/de.json")); L, F = d["L"], d["F"]
    simp = json.load(open(f"{ROOT}/simp_de.json")); clean(simp)
    cells = m["cells"]; sep = {v[0] for v in m["s"].values()}
    inv = {}
    for f, rs in m["f"].items():
        for r in rs: inv.setdefault(r[0], []).append((f, r[1], r[2]))
    LI = {}
    for i, e in enumerate(L): LI.setdefault(e[0].lower(), []).append(i)
    PP = {"VERB": "V", "ADJ": "A", "NOUN": "N"}
    def idx(w, pos):
        c = LI.get(w.lower(), [])
        for i in c:
            if pos not in PP or any(p == PP[pos] for f, p, t in inv.get(i, [])): return i
        return c[0] if c and pos not in PP else None
    lvl = lambda w, pos: (lambda i: L[i][1] if i is not None else None)(idx(w, pos))
    n = skip = 0; why = []
    for pos, hard, easy, fl in auto_pairs("de") + parse(DE):
        lh, le = lvl(hard, pos) or (lvl(hard, "ADV") if pos == "ADJ" else None), lvl(easy, pos) or lvl(easy, "X") or "A2"
        if not lh or LV.index(le) >= LV.index(lh): why.append(f"{hard}({lh})→{easy}({le})"); skip += 1; continue
        ih, ie = idx(hard, pos), idx(easy, pos)
        if pos == "VERB":
            if ih is None or ie is None or ih in sep or ie in sep: why.append(f"{hard}: глагол/отделяемый"); skip += 1; continue
            ef = {}
            for f, p, t in inv[ie]:
                if p == "V":
                    for x in t.split("|"): ef.setdefault(x, f)
            for f, p, t in inv[ih]:
                if p != "V": continue
                tags = [x for x in t.split("|") if not (x.startswith("Konj2") and any(y.startswith("Prät") for y in t.split("|")))]
                part = [ef.get(x) for x in tags if x == "Part2"]; rest = {ef.get(x) for x in tags if x != "Part2"}
                if None in rest or None in part or len(rest) > 1: continue
                if part and rest and part[0] not in rest: alt = [list(rest)[0], easy, le, None, None, {"aux": part[0]}]
                else: alt = [(part or list(rest))[0], easy, le]
                put(simp, f, "VERB", alt, fl); n += 1
        elif pos == "ADJ":
            hforms = sorted({f for f, p, t in inv.get(ih, []) if p == "A" and t == "Pos"} | {hard.lower()})
            eforms = {f for f, p, t in inv.get(ie, []) if p == "A" and "Pos" in t.split("/")} if ie is not None else set()
            stems = lambda w: [w.lower()] + ([w.lower()[:-2] + w.lower()[-1]] if re.search(r"[^e]e[lr]$", w.lower()) else [])
            for f in hforms:
                end = next((f[len(s):] for s in stems(hard) if f.startswith(s) and f[len(s):] in ("", "e", "em", "en", "er", "es")), None)
                if end is None or (fl == "adv" and end) or (fl == "infl" and not end): continue   # infl: «erheblich verbessern» ≠ «groß verbessern»
                cand = [s + end for s in stems(easy)]
                ef_ = next((c for c in cand if c in eforms), None) if eforms else cand[0]
                if not ef_ and end == "": ef_ = easy.lower()
                if not ef_: continue
                put(simp, f, "ADJ", [ef_, easy, le], fl); n += 1
                if fl == "adv": put(simp, f, "ADV", [ef_, easy, le], fl); n += 1
        elif pos == "NOUN":
            if ih is None or ie is None: why.append(f"{hard}: нет в словаре"); skip += 1; continue
            g = (m["n"].get(L[ie][0]) or [None])[0]
            if g not in ("M", "F", "N"): why.append(f"{easy}: род?"); skip += 1; continue
            cap = lambda w: w[0].upper() + w[1:]
            cand = {}
            for f, p, t in inv[ie]:
                if p == "N":
                    for k, c in enumerate(cells):
                        if t & (1 << k): cand.setdefault(c, []).append(cap(f))
            cs = {c: v[0] for c, v in cand.items()}
            if cs.get("Nom.Sg") in cand.get("Dat.Sg", []): cs["Dat.Sg"] = cs["Nom.Sg"]     # «zum Beginn», не устаревшее «zum Beginne»
            # n-Deklination (der Mensch — den Menschen): в словаре есть и разговорное «dem Mensch», берём литературное
            if g == "M" and cs.get("Gen.Sg", "").endswith("n") and cs.get("Gen.Sg") == cs.get("Nom.Pl") and cs.get("Gen.Sg") != cs.get("Nom.Sg"):
                cs["Dat.Sg"] = cs["Akk.Sg"] = cs["Gen.Sg"]
            for f, p, t in inv[ih]:
                if p == "N": put(simp, f, "NOUN", ["*", L[ie][0], le, g, cs], fl); n += 1
        else:                                         # ADV, CCONJ, SCONJ — не изменяются
            put(simp, hard.lower(), pos, [easy, easy, le], fl); n += 1
    json.dump(simp, open(f"{ROOT}/simp_de.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print(f"de: записей {n}, пар пропущено {skip}"); print("   ", "; ".join(why[:40]))

def en():
    m = json.load(open(f"{ROOT}/morph_en.json"))["f"]; d = json.load(open(f"{ROOT}/en.json")); L, F = d["L"], d["F"]
    simp = json.load(open(f"{ROOT}/simp_en.json")); clean(simp)
    inv = {}
    for f, rs in m.items():
        for lem, p, t in rs:
            for x in t.split("|"): inv.setdefault((lem, p), {}).setdefault(x, f)
    LI = {}
    for i, e in enumerate(L): LI.setdefault(e[0].lower(), i)
    lvl = lambda w: (lambda i: L[i][1] if i is not None else None)(LI.get(w.lower()))
    n = skip = 0; why = []
    P = {"VERB": "V", "ADJ": "A", "NOUN": "N"}
    for pos, hard, easy, fl in auto_pairs("en") + parse(EN):
        head, tail = (easy.split(" ", 1) + [""])[:2]; tail = (" " + tail) if tail else ""
        lh, le = lvl(hard), lvl(head) or "A2"
        if not lh or LV.index(le) >= LV.index(lh): why.append(f"{hard}({lh})→{easy}({le})"); skip += 1; continue
        if pos in P:
            hf, ef = inv.get((hard, P[pos]), {}), inv.get((head, P[pos]), {})
            if not hf: hf = {{"VERB": "VB", "ADJ": "JJ", "NOUN": "NN"}[pos]: hard}
            byform = {}
            for t, f in hf.items(): byform.setdefault(f, []).append(t)
            for f, tags in byform.items():
                if pos == "ADJ" and tail and tags != ["JJ"]: continue
                got = {t: ef.get(t) or (head if t in ("VB", "VBP", "JJ", "NN") else None) for t in tags}
                if None in got.values(): continue
                vals = set(got.values())
                if len(vals) == 1: alt = [vals.pop() + tail, easy, le]
                elif set(tags) >= {"VBD", "VBN"} and len(vals) == 2: alt = [got["VBD"] + tail, easy, le, None, None, {"aux": got["VBN"] + tail}]
                else: continue
                put(simp, f, pos, alt, fl); n += 1
        else:
            put(simp, hard, pos, [easy, easy, le], fl); n += 1
    json.dump(simp, open(f"{ROOT}/simp_en.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print(f"en: записей {n}, пар пропущено {skip}"); print("   ", "; ".join(why[:40]))

if __name__ == "__main__":
    de(); en()
