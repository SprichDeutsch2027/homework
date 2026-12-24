"""Эталон для mem_test.js: python3 tools/test/mem_ref.py /tmp/ref.json (pip install fsrs)"""
import sys,json,random
from datetime import datetime,timedelta,timezone
from fsrs import Scheduler,Card,Rating
random.seed(5); out=[]
for _ in range(400):
    sc=Scheduler(learning_steps=(),relearning_steps=(),enable_fuzzing=False); c=Card(); t=datetime(2026,1,1,tzinfo=timezone.utc); h=[]
    for i in range(random.randint(3,12)):
        el=0 if not i else random.choice([0,1,1,2,3,5,8,14,30,60]); t+=timedelta(days=el,seconds=1); g=random.choices([1,2,3,4],[2,2,6,1])[0]; c,_l=sc.review_card(c,Rating(g),t); h.append([el,g,c.stability,c.difficulty])
    out.append(h)
json.dump(out,open(sys.argv[1],'w')); print(len(out),'историй')
