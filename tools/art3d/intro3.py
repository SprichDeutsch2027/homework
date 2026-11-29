# Клипы «знакомства» (img/fam/i) для жестов темы 3: python3 intro3.py ../../words/img/fam/i [часть/из]
import sys
import gest3, intro3d
intro3d.G = gest3.G
if hasattr(intro3d, "icon2"): intro3d.icon2 = gest3.icon2
out = sys.argv[1]; part, parts = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1/1").split("/"))
for k, n in enumerate(gest3.NEW):
    if k % parts == part - 1: intro3d.gest_clips(n, out); print(n, flush=True)
print("ok")
