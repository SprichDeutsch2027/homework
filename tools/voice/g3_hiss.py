# Где портятся согласные: исходный wav голоса → громкость → mp3 48 → повторное сжатие (страница). Ошибка относительно исходника по типам звуков.
import sys, os, glob, subprocess, tempfile, json
import numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/vc/tools/voice")
from g3_guard import level
from scipy.signal import stft, correlate
def enc(x, sr, br, extra=()):
    a=tempfile.mktemp(suffix=".wav"); b=tempfile.mktemp(suffix=".mp3"); sf.write(a,x,sr,subtype="FLOAT")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",a,"-ac","1",*extra,"-c:a","libmp3lame","-b:a",br,b],check=True)
    r=subprocess.run(["ffmpeg","-loglevel","error","-i",b,"-f","f32le","-ac","1","-ar",str(sr),"-"],capture_output=True); os.remove(a); os.remove(b)
    return np.frombuffer(r.stdout,np.float32)
def align(r,x):
    n=min(len(r),len(x)); c=correlate(x[:n],r[:n],mode="full",method="fft"); d=int(np.argmax(np.abs(c)))-(n-1)
    x=x[d:] if d>0 else np.concatenate([np.zeros(-d,np.float32),x]); n=min(len(r),len(x)); return r[:n],x[:n],d
def frames(x,sr):
    f,t,Z=stft(x,sr,nperseg=512,noverlap=384); return f,np.abs(Z)**2,Z
def classes(P,f):
    e=P.sum(0); hi=P[(f>=4000)].sum(0)/(e+1e-12); act=10*np.log10(e/e.max()+1e-12)
    fric=(hi>.4)&(act>-45); vow=(hi<.05)&(act>-20); return fric,vow
def nsr(ref,x,sr):
    r,y,d=align(ref,x); g=float((r@y)/(y@y+1e-9)); f,Pr,Zr=frames(r,sr); _,_,Zy=frames(y*g,sr); E=np.abs(Zr-Zy)**2; fr,vo=classes(Pr,f); o={}
    for n,m in (("согл",fr),("гласн",vo)):
        for b,(lo,hi) in (("2-4к",(2000,4000)),("4-8к",(4000,8000)),("8-12к",(8000,12001))):
            k=(f>=lo)&(f<hi); o[f"{n} {b}"]=10*np.log10(E[k][:,m].sum()/(Pr[k][:,m].sum()+1e-12)+1e-12) if m.any() else np.nan
    return o
S=sys.argv[1:]; R={}
for p in S:
    a,sr=sf.read(p,dtype="float32"); lv=level(a,sr)
    V={"громкость":level(a,sr),"mp3 48":enc(lv,sr,"48k"),"mp3 48→64 (страница)":enc(enc(lv,sr,"48k"),sr,"64k"),"mp3 64":enc(lv,sr,"64k"),"mp3 96":enc(lv,sr,"96k"),"mp3 128":enc(lv,sr,"128k")}
    for k,x in V.items(): R.setdefault(k,[]).append(nsr(a if k=="громкость" else lv,x,sr))
print(len(S),"записей; ошибка к сигналу, дБ (меньше — чище)")
for k,L in R.items(): print(f"{k:24s}"," | ".join(f"{q} {np.nanmedian([l[q] for l in L]):6.1f}" for q in L[0]))
