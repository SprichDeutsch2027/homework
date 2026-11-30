# Клипы «знакомства» (img/fam/i) для жестов темы 4: python3 intro4.py ../../words/img/fam/i [часть/из]
# В отличие от intro3.py, значки-карточки жеста (€, 1 2 3, весы, копилка…) рисуются и в клипах знакомства.
import sys
import gest4, gestures, intro3d
intro3d.G = gest4.G
_icon = intro3d.icon
def _both(d, kind, k, t): _icon(d, kind, k, t); gestures.icon2(d, kind, k, t)
intro3d.icon = _both
out = sys.argv[1]; part, parts = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1/1").split("/"))
for k, n in enumerate(gest4.NEW):
    if k % parts == part - 1: intro3d.gest_clips(n, out); print(n, flush=True)
print("ok")
