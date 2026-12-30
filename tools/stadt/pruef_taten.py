# pruef_taten.py файл — проверка формата второго слоя
import sys,re
D={}
for l in open('/tmp/ag/orte.txt',encoding='utf8'):
    a=l.rstrip('\n').split(' | ');D[int(a[0])]=[x.split(' = ')[0] for x in a[4].split('; ')]
ort=None;n_=0;f=0;E=[]
SOLL={'E':5,'?':5,'+':4,'-':3,'~':3}
def ende():
    global f
    if ort and len(E)!=4: print(ort,'выражений',len(E));f+=1
    for i,e in enumerate(E,1):
        if e.count('+')!=1 or e.count('-')!=2 or e.count('~')!=2 or e.count('?')!=1: print(ort,i,'строки',e);f+=1
for n,l in enumerate(open(sys.argv[1],encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    if l[0]=='@': ende();ort=int(l[2:]);E=[];continue
    k,r=l[0],l[2:].split('|')
    if len(r)!=SOLL.get(k): print(n,'полей',len(r),l[:70]);f+=1;continue
    if k=='E':
        E.append('')
        if r[4] not in D[ort]: print(n,'нет вещи в сцене:',r[4],'·',D[ort]);f+=1
        if '_' not in r[0] or '_' not in r[1]: print(n,'нет _',r[:2]);f+=1
    else: E[-1]+=k
    if k=='?' and not(len(r[4])==2 and set(r[4])<=set('1234') and str(len(E)) not in r[4]): print(n,'номера',r[4]);f+=1
    if any(not x.strip() for x in r): print(n,'пустое поле');f+=1
    if re.search(r'\((ла|а|на)\)',l): print(n,'род ученика');f+=1
ende();print('замечаний',f)
