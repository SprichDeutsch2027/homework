import re, glob, json, html, collections, os
import os; R=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
out={"de":[], "en":[]}
cnt={"de":collections.Counter(),"en":collections.Counter()}
first={"de":{},"en":{}}
def tl_of(slug):
    if re.match(r'(en|be)\d|eng|english|ielts|toefl', slug, re.I): return "en"
    return "de"
for f in sorted(glob.glob(R+"/lessons/*/part*.html")):
    slug=f.split("/")[-2]; tl=tl_of(slug)
    s=open(f,encoding="utf-8").read()
    s=re.sub(r"<(script|style)[^>]*>.*?</\1>"," ",s,flags=re.S)
    s=re.sub(r'<img[^>]*>',' ',s)
    s=re.sub(r"<br\s*/?>|</p>|</li>|</div>|</h\d>","\n",s)
    s=html.unescape(re.sub(r"<[^>]+>"," ",s))
    for line in s.split("\n"):
        line=re.sub(r"\s+"," ",line).strip()
        if not line or re.search(r"[Ѐ-ӿ]",line) and len(re.findall(r"[A-Za-zÄÖÜäöüß]{2,}",line))<3: continue
        for sent in re.split(r"(?<=[.!?])\s+",line):
            ws=re.findall(r"[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß'’-]*",sent)
            if len(ws)<2 or re.search(r"[Ѐ-ӿ]",sent): continue
            for w in ws:
                w=w.strip("'’-")
                if len(w)<2: continue
                cnt[tl][w]+=1
                if w not in first[tl]: first[tl][w]=sent[:200]
for tl in cnt:
    L=[[w,first[tl][w],n] for w,n in cnt[tl].most_common()]
    json.dump(L,open(f"/tmp/tr_audit/forms_{tl}.json","w"),ensure_ascii=False)
    print(tl,len(L),L[:5])
