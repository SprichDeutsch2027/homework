"""Общее для tm_*.py: ключ предложения — так же, как sdTM.norm / sdTM.key в tm.js."""
import re, unicodedata
def norm(s):
    s = unicodedata.normalize("NFC", s).lower().replace("ß", "ss").replace("ё", "е")
    s = re.sub(r"[’‘`´]", "'", s)
    s = re.sub(r"(?<=\w)'(?=\w)", "", s)
    s = re.sub(r"[^\w\s]", " ", s)
    return " ".join(s.split())
WTOK = re.compile(r"[^\W_]+(?:['’][^\W_]+)*", re.U)
ART = {"de": {"der": "_d", "die": "_d", "das": "_d", "den": "_d", "dem": "_d", "des": "_d", "ein": "_e", "eine": "_e", "einen": "_e", "einem": "_e", "einer": "_e", "eines": "_e"},
       "en": {"the": "_a", "a": "_a", "an": "_a"}}
def gen_key(src, sl, names):
    """ключ с обобщением: имена из names → _n, числа → _0, артикли → _d / _e / _a (как sdTM.key в tm.js)"""
    out = []
    for w in WTOK.findall(unicodedata.normalize("NFC", src)):
        if w in names: out.append("_n")
        elif w.isdigit(): out.append("_0")
        else: n = norm(w); out.append(ART.get(sl, {}).get(n, n))
    return " ".join(x for x in out if x)
