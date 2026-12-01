# Клипы «знакомства» (img/fam/i) для жестов темы 6: python3 intro6.py ../../words/img/fam/i [часть/из]  (значки жеста рисуются и здесь)
import sys
import gest6, gestures, intro3d
intro3d.G = gest6.G
_icon = intro3d.icon
def _both(d, kind, k, t): _icon(d, kind, k, t); gestures.icon2(d, kind, k, t)
intro3d.icon = _both
out = sys.argv[1]; part, parts = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1/1").split("/"))
for k, n in enumerate(gest6.NEW):
    if k % parts == part - 1: intro3d.gest_clips(n, out); print(n, flush=True)
print("ok")
