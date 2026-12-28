#!/usr/bin/env python3
"""Звуки мест: петли из записей (remvze/moodist: CC0 и Pixabay Content License) + короткие звуки (колокол, касса, гонг, кукушка, Martinshorn), посчитанные здесь.
klang.py <папка moodist/public/sounds> → stadt/k/*.mp3. Петля: T секунд по кругу + запас по краям; в браузере loopStart=.1, loopEnd=.1+T."""
import subprocess,sys,os,json,numpy as np
S=sys.argv[1].rstrip('/')+'/';R=os.path.dirname(os.path.abspath(__file__))+'/../../stadt/k/';os.makedirs(R,exist_ok=True);F=44100;rng=np.random.default_rng(7)
def lies(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-t','150','-i',S+f+'.mp3','-ac','2','-ar',str(F),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2).copy()
def raus(n,a,q='64k'):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(F),'-ac',str(a.shape[1]),'-i','-','-c:a','libmp3lame','-b:a',q,R+n+'.mp3'],input=a.astype('f4').tobytes(),check=True)
L={'cafe':'places/cafe','restaurant':'places/restaurant','feier':'places/crowded-bar','menge':'urban/crowd','buero':'places/office','bibliothek':'places/library','supermarkt':'places/supermarket','flughafen':'places/airport','bahnhof':'places/subway-station','waschen':'places/laundry-room','baustelle':'places/construction-site','kirmes':'places/carousel','strasse':'urban/busy-street','verkehr':'urban/traffic','autos':'urban/road','zug':'transport/inside-a-train','boot':'transport/sailboat','wellen':'nature/waves','fluss':'nature/river','wind':'nature/wind','sturm':'nature/howling-wind','baeume':'nature/wind-in-trees','schnee':'nature/walk-in-snow','feuer':'nature/campfire','tropfen':'nature/droplets','voegel':'animals/birds','kraehen':'animals/crows','moewen':'animals/seagulls','uhr':'things/clock','tasten':'things/keyboard','papier':'things/paper','kochen':'things/boiling-water','blasen':'things/bubbles','luefter':'things/ceiling-fan','platte':'things/vinyl-effect','radio':'things/tuning-radio','schnurren':'animals/cat-purring'}
T={};X=int(1.6*F)
for n,f in L.items():
    a=lies(f);t=min(18.,len(a)/F-1.8)
    if n=='uhr': t=16.0 if len(a)/F>17.7 else 14.0
    N=int(t*F);h=F//4;e=np.log(np.sqrt((a[:len(a)//h*h]**2).mean(1).reshape(-1,h).mean(1))+1e-5);w=int((N+X)/h)+1
    k=min(range(max(1,len(e)-w)),key=lambda i:e[i:i+w].std()+.4*np.ptp(e[i:i+w])/6)*h if n!='uhr' else 0
    a=a[k:k+N+X]
    if n=='uhr':  # тик за тиком: круг ровно в целое число тиков
        m=np.abs(a).mean(1);p=[i for i in range(2000,len(m)-9000,200) if m[i:i+200].max()>.35*m.max() and m[max(0,i-9000):i].max()<.35*m.max()];d=np.median(np.diff(p));q=int((N-1)//d)//2*2;N=int(round(q*d));a=a[:N+X] if len(a)>=N+X else np.vstack([a,np.zeros((N+X-len(a),2),'f4')])
    X_=len(a)-N;r=np.linspace(0,np.pi/2,X_)[:,None].astype('f4');b=a[:N].copy();b[:X_]=b[:X_]*np.sin(r)+a[N:N+X_]*np.cos(r)
    g=.05/np.sqrt((b**2).mean());g=min(g,.7/np.abs(b).max());b*=g;m=np.vstack([b[-int(.1*F):],b,b[:int(.3*F)]]);raus(n,m);T[n]=round(N/F,4)
def hall(x,s=1.6,m=.35):
    n=int(s*F);i=rng.standard_normal((n,2))*np.exp(-np.linspace(0,7,n))[:,None];x=np.vstack([x,np.zeros((n,2))]);M=len(x)+n;y=np.stack([np.fft.irfft(np.fft.rfft(x[:,c],M)*np.fft.rfft(i[:,c],M),M)[:len(x)] for c in(0,1)],1);y/=np.abs(y).max()+1e-9;return x*(1-m)+y*m*np.abs(x).max()
def tief(x,f):
    W=np.fft.rfft(x,axis=0);q=np.fft.rfftfreq(len(x),1/F);return np.fft.irfft(W/(1+(q/f)**2)[:,None],len(x),axis=0)
st=lambda m:np.stack([m,m],1)
def glocke(f,d,P=((.5,.6,1.),(1,1,.8),(1.19,.8,.6),(1.5,.35,.5),(2,.9,.45),(2.51,.3,.3),(3.01,.35,.25),(4.1,.25,.16),(5.4,.18,.1))):
    t=np.arange(int(d*F))/F;return sum(a*np.sin(2*np.pi*f*r*(1+.0007*k)*t+k)*np.exp(-t/(d*.32*z)) for k,(r,a,z) in enumerate(P))*np.minimum(1,t/.002)
def lege(n,L):
    o=np.zeros(int(n*F))
    for t,x in L:i=int(t*F);x=x[:len(o)-i];o[i:i+len(x)]+=x
    return o
ton=lambda f,d,O=((1,1),),a=.01:(lambda t:sum(g*np.sin(2*np.pi*f*k*t) for k,g in O)*np.minimum(1,t/a)*np.minimum(1,(d-t)/a))(np.arange(int(d*F))/F)
K={'k_kirche':tief(hall(st(lege(11,[(i*1.7+(.1 if i%2 else 0),glocke(196 if i%2 else 233,5)) for i in range(4)])),2.6,.5),1700),
'k_tram':hall(st(lege(1.4,[(0,glocke(1180,1)),(.17,glocke(1180,1))])),.7,.2),
'k_tuer':hall(st(lege(2,[(0,glocke(1760,1.2)),(.16,glocke(2217,1.3)),(.36,.6*glocke(1760,1.2))])),.6,.2),
'k_kasse':hall(st(lege(2.6,[(t,ton(1950,.09,((1,1),(2,.12)))) for t in(0,.75,1.9)])),.5,.15),
'k_gong':hall(st(lege(3.4,[(0,glocke(659,2,((1,1,1),(2,.3,.5),(3,.1,.3)))),(.55,glocke(523,2.6,((1,1,1),(2,.3,.5),(3,.1,.3))))])),2.2,.45),
'k_klingel':hall(st(glocke(2093,1.6,((1,1,1),(2.4,.5,.5),(4.2,.25,.3)))),.6,.15),
'k_telefon':tief(hall(st(lege(3.4,[(t+i*.045,glocke(1500+240*(i%2),.14)) for t in(0,2) for i in range(20)])),.5,.25),3200),
'k_kuckuck':hall(st(lege(4.6,[(q*1.5+d,ton(f,l,((1,1),(2,.13),(3,.05)),.03)*(1+.05*rng.standard_normal(int(l*F)))) for q in range(3) for f,d,l in((660,0,.26),(528,.36,.42))])),.5,.2),
'k_horn':tief(hall(st(lege(8,[(i*.55,ton(f,.55,((1,1),(2,.55),(3,.5),(4,.3),(5,.25),(6,.12)),.02)*np.sin(np.pi*(i+.5)/14)) for i,f in enumerate([435,580]*7)])),2.,.5),1100),
'k_schiff':tief(hall(st(ton(146,2.4,((1,1),(2,.8),(3,.6),(4,.35),(5,.2)),.25)+ton(185,2.4,((1,.7),(2,.5),(3,.3)),.25)),2.8,.5),900)}
for n,x in K.items():x=x/np.abs(x).max()*.5;x[-2000:]*=np.linspace(1,0,2000)[:,None];raus(n,x,'56k')
a=lies('animals/dog-barking');raus('k_hund',hall(a[:int(1.35*F)]*.5,1.2,.3),'56k')
print(json.dumps(T));print(len(os.listdir(R)),'файлов',sum(os.path.getsize(R+f) for f in os.listdir(R))//1024,'КБ')
