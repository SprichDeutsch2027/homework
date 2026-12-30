#!/usr/bin/env python3
"""Ответ своими словами → stadt/t/<de|en>/frei.json: реплики жителя (frei.txt), род немецких существительных, глаголы с формой он/она. Реплики — /tmp/rb/stimmen_frei.json."""
import json,re,glob,os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../../');Z={t:{'M':[],'W':[]} for t in('de','en')};ST=[]
for l in open('tools/stadt/frei.txt',encoding='utf8'):
    if l[0] in 'MW':
        r=l[2:].strip().split('|');assert len(r)==4,l
        for i,t in enumerate(Z): Z[t][l[0]].append([r[i],r[2],r[3]]);ST+=[[t,v,r[i]] for v in 'fm']
# род: только слова, у которых на всём сайте он один
G={};V=set();TX=set();FL=sorted(glob.glob('words/data/topics/**/*.json',recursive=True)+glob.glob('stadt/t/de/*.json')+glob.glob('words/data/wk/de/*.json')+glob.glob('words/data/kern/**/*.json',recursive=True)+glob.glob('words/data/loc/**/*.json',recursive=True))
for f in FL:
    if f.endswith('frei.json'): continue
    s=open(f,encoding='utf8').read()
    for a,b in re.findall(r'"(der|die|das) ([A-ZÄÖÜ][a-zäöüß]+)"',s): G.setdefault(b,set()).add(a)
    if '/topics/' in f or f.startswith('stadt/'): V|=set(re.findall(r'"(?:sich )?([a-zäöüß]{3,}(?:en|eln|ern))"',s));TX|=set(re.findall(r'(?<![\w"])[a-zäöüß]{3,}',s))
info=json.load(open('words/data/forms/info_de.json'));PL={v[4:] for v in info.values() if v.startswith('die ')}
MZ={'Stiefel','Schuhe','Tropfen','Orange','Socken','Handschuhe','Brille','Leute','Eltern','Möbel','Ferien','Geschwister','Kosten','Lebensmittel','Kopfhörer','Untertitel','Pommes','Daten','Haare','Nudeln','Jeans'}
MEHR={'See','Band','Teil','Gehalt','Leiter','Steuer','Kiefer','Tor','Verdienst','Erbe','Schild','Messer','Bauer','Junge','Alte','Kunde','Tau','Heide','Moment','Golf','Bekannte','Verwandte','Angestellte','Deutsche','Kranke','Fremde','Erwachsene','Gute','Neue'}
ges={k:next(iter(v)) for k,v in G.items() if len(v)==1 and k not in MZ|MEHR and not (next(iter(v))=='die' and k in PL and not re.search('(ung|heit|keit|schaft|ion|tät|ik|ur|ei)$',k))}
# составное слово наследует род последней части — такие не храним
def teil(k): return next((ges[q] for i in range(3,len(k)-3) if (q:=k[i:].capitalize()) in ges),None)
ges={k:a for k,a in ges.items() if teil(k)!=a}
D={a:' '.join(sorted(k for k,v in ges.items() if v==a)) for a in('der','die','das')}
v=json.load(open('words/data/forms/de.json'))['verbs'];UN={x['i']:x['e'] for x in v}
UN.update(dict(a.split(':') for a in 'schlafen:schläft laufen:läuft tragen:trägt waschen:wäscht helfen:hilft treffen:trifft vergessen:vergisst nehmen:nimmt geben:gibt lassen:lässt fallen:fällt fangen:fängt halten:hält raten:rät laden:lädt empfehlen:empfiehlt brechen:bricht sterben:stirbt werfen:wirft stehlen:stiehlt messen:misst fressen:frisst treten:tritt wachsen:wächst braten:brät schlagen:schlägt essen:isst lesen:liest sehen:sieht sprechen:spricht fahren:fährt geschehen:geschieht'.split()))
NICHT=set('gegen neben zwischen wegen gestern modern extern intern außen innen oben unten hinten morgen selten offen eigen trocken verschieden zufrieden bescheiden erwachsen gelegen betrunken verboten verlassen vergangen gefroren gebrochen dagegen daneben dazwischen deswegen meinetwegen allen beiden jeden einen keinen seinen ihren deren denen ihnen lieben guten schönen ganzen anderen unseren einigen vielen wenigen folgenden sondern insofern sofern tausenden hunderten besonnen'.split())
P2=re.compile(r'^(ge|be|ver|er|ent|zer|emp)?\w*(ge)\w+en$')
ST_=lambda w:w[:-2] if w.endswith('en') else w[:-1]
VB=sorted(w for w in V if (ST_(w)+'t' in TX or ST_(w)+'et' in TX or w in UN) and (ST_(w)+'e' in TX or len(w)>6 or w in UN) and w not in NICHT and not re.match(r'^(auf|an|ab|aus|ein|mit|vor|zu|nach|weg|zurück|los|fest|statt|teil|her|hin|vorbei|weiter|zusammen|kennen|um)(?=.{4})',w) and not re.match('^ge(?!ben|hen|hör|nieß|winn|fall|lten|lingen|schehen|nüg|stalt|nehmig|währ|fährd|brauch|wöhn|langen)',w))
Z['de']['ges']=D;Z['de']['un']=UN;Z['de']['vb']=' '.join(VB)
for t in Z: json.dump(Z[t],open(f'stadt/t/{t}/frei.json','w'),ensure_ascii=False,separators=(',',':'));print(t,os.path.getsize(f'stadt/t/{t}/frei.json')//1024,'К')
json.dump(ST,open('/tmp/rb/stimmen_frei.json','w'),ensure_ascii=False);print({a:len(D[a].split()) for a in D},len(VB),VB[:60])
