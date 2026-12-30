#!/usr/bin/env python3
"""Ночь в комнатах: маски окон (/tmp/rb/fn/ID.png, строит fenster_nacht.py: OWLv2 + SAM2) → stadt/v/nacht.webp + nacht.json {o:{место:[номер, 1 — под открытым небом]}}."""
import glob,os,json,re
from PIL import Image
AUS=set('baustelle biergarten camping dachterrasse eisbahn flohmarkt fluss1 fluss2 fluss fussballplatz gasse gedenkpark hafen haltestelle hof kreuzung markt muell nordsee park platz recyclinghof safari schiff schloss schrebergarten see segeljacht skihotel stadion suedsee tankstelle ufer unfall wald weinberg windpark zoo cabrio bauernhof bruecke land'.split())
OHNE=set('brueckenacht raketenstart raumstation karte zug abteil tram taxi'.split());W,H,K=192,108,15
R=os.path.dirname(os.path.abspath(__file__))+'/../../stadt/v/';L=[f for f in sorted(glob.glob('/tmp/rb/fn/*.png')) if not re.match(r'z\d',os.path.basename(f)) and os.path.basename(f)[:-4] not in OHNE]
A=Image.new('L',(W*K,H*-(-len(L)//K)));O={}
for i,f in enumerate(L): n=os.path.basename(f)[:-4];A.paste(Image.open(f).resize((W,H),Image.BICUBIC),((i%K)*W,i//K*H));O[n]=[i,int(n in AUS)]
A.save(R+'nacht.webp',quality=60);json.dump({'w':W,'h':H,'k':K,'o':O},open(R+'nacht.json','w'),separators=(',',':'));print(len(L),os.path.getsize(R+'nacht.webp')//1024,'K')
