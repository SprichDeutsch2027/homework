#!/usr/bin/env python3
"""Картинки и люди города (stadt/o, stadt/p) → ветка bilder (склад Cloudflare берёт их оттуда). bilder.py [--push]
Файлы лежат в рабочей папке, git их не видит (.gitignore). Меняет v.txt ветки и BV в stadt/lager.js. bilder.py --pull — выгрузить из ветки в папку."""
import os,re,subprocess,sys,tempfile
R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..');os.chdir(R)
def git(*a,inp=None,env=None): return subprocess.run(['git',*a],input=inp,env={**os.environ,**(env or {})},capture_output=True,text=True,check=True).stdout
git('fetch','-q','origin','+bilder:refs/remotes/origin/bilder');c=git('rev-parse','origin/bilder').strip();T={l.split('\t')[1]:l.split()[2] for l in git('ls-tree','-r',c).splitlines()}
E={'GIT_INDEX_FILE':tempfile.mktemp()};git('read-tree',c,env=E)
if '--pull' in sys.argv: subprocess.run(['git','checkout-index','-f','--stdin'],input='\n'.join(k for k in T if re.match(r'stadt/[op]/',k)),text=True,env={**os.environ,**E},check=True);sys.exit('выгружено')
F=sorted(os.path.relpath(os.path.join(d,f),R) for o in('stadt/o','stadt/p') for d,_,L in os.walk(o) for f in L if not f.startswith('.'))
H=git('hash-object','-w','--stdin-paths',inp='\n'.join(F)).split();ch=[(f,h) for f,h in zip(F,H) if T.get(f)!=h]
if not ch: sys.exit('нового нет: '+str(len(F)))
v=1+int(git('show',c+':v.txt'));ch.append(('v.txt',git('hash-object','-w','--stdin',inp=f'{v}\n').strip()))
git('update-index','--add','--index-info',env=E,inp=''.join(f'100644 {h}\t{f}\n' for f,h in ch));n=git('-c','user.name=Claude','-c','user.email=noreply@anthropic.com','commit-tree',git('write-tree',env=E).strip(),'-p',c,'-m',f'Картинки города v{v}: {len(ch)-1} файлов\n\nCo-Authored-By: Claude <noreply@anthropic.com>').strip()
print('версия',v,'файлов',len(ch)-1)
if '--push' in sys.argv:
    git('push','-q','origin',n+':refs/heads/bilder');p='stadt/lager.js';s=open(p,encoding='utf8').read();open(p,'w',encoding='utf8').write(re.sub(r'BV=\d+',f'BV={v}',s));print('отправлено; BV в lager.js =',v)
