#!/usr/bin/env python3
"""Образец одной страницей (для показа): stadt.html + всё нужное внутри. eine_seite.py выход.html — берёт темы из stadt/t/index.json."""
import sys,json,os,base64,subprocess,re,glob
R=os.path.dirname(os.path.abspath(__file__))+'/../../';os.chdir(R);F={}
def add(p,q=None):
    b=open(p,'rb').read();F[q or p]=base64.b64encode(b).decode()
I=json.load(open('stadt/t/index.json'));O={'gasse','bruecke','park','tram'};P={'female-adult-02','medical-male-01'}
for tl in I:
    for x in I[tl]:
        c=json.load(open(f'stadt/t/{tl}/{x[0]:03d}.json'));O.add(c['ort']);P|={c['guide'][0],c['wirt'][0]};add(f'stadt/t/{tl}/{x[0]:03d}.json');add(f'welt/t/{x[0]:03d}.json')
for i in (1,2,3,4,5,8):add(f'welt/t/{i:03d}.json')
for f in ('stadt/t/index.json','stadt/t/n.json','welt/t/index.json','stadt/o/tram_maske.png'):add(f)
for o in O:
    add(f'stadt/o/{o}.webp');add(f'stadt/o/{o}_m.webp');add(f'stadt/o/{o}.json');add(f'stadt/o/{o}.png')
for o in ('karte','fluss'):add(f'stadt/o/{o}.webp')
F['stadt/o/karte_m.webp']='=stadt/o/karte.webp';F['stadt/o/fluss_m.webp']='=stadt/o/fluss.webp';add('stadt/o/kueche_m.webp')
for p in P:add(f'stadt/p/{p}.glb')
for s in 'fm':
    for c in 'idle talk1 talk2 talk3 listen ja nein wink walk'.split():add(f'stadt/b/{s}_{c}.bin')
E='/tmp/eine.js';open('/tmp/eine_in.js','w').write(f"import{{start}}from'{R}stadt/stadt.js';start().catch(e=>{{console.error(e);document.getElementById('unten').innerHTML='<div class=\"gl satz\">⚠ '+e.message+'</div>'}})")
import shutil
subprocess.run(['/tmp/wb/node_modules/.bin/esbuild','/tmp/eine_in.js','--bundle','--minify','--format=iife','--outfile='+E,'--log-level=error'],check=True)
js=open(E).read().replace('</script','<\\/script');css=open('stadt/stadt.css').read();h=open('stadt.html').read()
shim="""const T={json:'application/json',webp:'image/webp',png:'image/png',glb:'model/gltf-binary',bin:'application/octet-stream'},U={};window.SDX=p=>{const k=String(p).split('?')[0].replace(/^.*?(stadt|welt)\\/(?=[a-z]+\\/)/,'$1/');if(U[k])return U[k];let e=document.getElementById('f:'+k);if(!e)return p;let t=e.textContent;if(t[0]==='=')return U[k]=SDX(t.slice(1));const s=atob(t),a=new Uint8Array(s.length);for(let i=0;i<s.length;i++)a[i]=s.charCodeAt(i);e.remove();return U[k]=URL.createObjectURL(new Blob([a],{type:T[k.split('.').pop()]}))};const B0=new Map,c0=URL.createObjectURL.bind(URL);URL.createObjectURL=b=>{const u=c0(b);B0.set(u,b);return u};const f0=window.fetch.bind(window);window.fetch=(u,o)=>{const p=typeof u==='string'?u:u.url,x=SDX(p);if(B0.has(x))return Promise.resolve(new Response(B0.get(x)));if(/words\\/audio/.test(p))return Promise.reject(new Error('-'));return f0(u,o)};"""
h=re.sub(r'<link rel="stylesheet" href="stadt/stadt.css[^>]*>',lambda m:'<style>'+css+'</style>',h);h=re.sub(r'<script type="module">.*?</script>',lambda m:''.join(f'<script type="text/plain" id="f:{k}">{v}</script>\n' for k,v in F.items())+'<script>'+shim+'</script><script>'+js+'</script>',h,flags=re.S)
open(sys.argv[1],'w').write(h);print(len(F),'файлов',round(len(h)/1e6,1),'МБ')
