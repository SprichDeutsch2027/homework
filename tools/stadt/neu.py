# neu.py: имя=лев/прав … → /tmp/g/имя.png + горизонт/высота/глубина/увеличение в фоне. имя:aussen — улица
import sys,subprocess,os
sys.path.insert(0,'/tmp/rb');os.chdir('/tmp/g')
for a in sys.argv[1:]:
    n,q=a.split('=');k='innen'
    if ':' in n:n,k=n.split(':')
    subprocess.run(['python3','pair.py',f'{n}={q}'],check=True)
    import hor
    x,y,g=hor.vp(f'/tmp/g/{n}.png');H=1.6
    if k=='innen':H=min(1.75,max(1.15,hor.hoehe(f'/tmp/g/{n}.png',True,y)[0]))
    r=subprocess.run(['python3','/tmp/rb/ort.py',n,f'/tmp/g/{n}.png',f'{y:.3f}' if k=='innen' or g>.4 else '-',f'{H:.2f}','52','--klein'],capture_output=True,text=True)
    print(n,k,'сход',round(x,2),round(y,3),round(g,2),'H',round(H,2),[l for l in r.stdout.split('\n') if 'пола' in l][-1:],flush=True)
