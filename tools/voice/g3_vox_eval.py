# (30.12: и английский — язык по началу имени записи, образец REF/ref_<язык>_<f|m>.wav) слова, высота, размах, темп, согласные, сходство с образцом v5 → json.   python3 g3_vox_eval.py OUT.json метка=папка …   (REF — папка образца, с которым сравнивать голос; итог — g3_vox_sum.py OUT.json; ≈ 7 с на запись, нужны faster-whisper, speechbrain, praat-parselmouth)
import sys,glob,json,os,re,numpy as np,soundfile as sf,parselmouth,torch
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from g3_cons import load,cons
from g3_whisper_check import norm,wer
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
from speechbrain.inference.speaker import EncoderClassifier
W=WhisperModel("large-v3-turbo",device="cpu",compute_type="int8",cpu_threads=2)
E=EncoderClassifier.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb",savedir=os.path.expanduser("~/.cache/sb_ecapa"),run_opts={"device":"cpu"})
def emb(x): v=E.encode_batch(torch.tensor(resample_poly(x,2,3).astype("float32"))[None]).squeeze().numpy(); return v/np.linalg.norm(v)
RC={}
def ref(tl,g):
    if (tl,g) not in RC: RC[tl,g]=emb(load(f"{os.environ.get('REF', H + '/g3_ref/v5')}/ref_{tl}_{g}.wav"))
    return RC[tl,g]
syl=lambda s:len(re.findall(r"[aeiouäöüy]+",s.lower()))
O=sys.argv[1]; R=json.load(open(O)) if os.path.exists(O) else {}
for a in sys.argv[2:]:
    lab,d=a.split("=",1); M={}
    for mf in glob.glob(d+"/meta_*.json"): M.update(json.load(open(mf)))
    for f in sorted(glob.glob(d+"/*.wav")):
        k=os.path.basename(f)[:-4]; b=k.split("__")[0]; t=M[b]["text"]; g=M[b].get("voice") or b[-1]; tl=k[:2]
        if f"{lab}|{k}" in R: continue
        x=load(f); h=" ".join(s.text for s in W.transcribe(resample_poly(x,2,3).astype("float32"),language=tl,beam_size=5,without_timestamps=True)[0]).strip()
        s=parselmouth.Sound(x,24000); p=s.to_pitch(time_step=.01,pitch_floor=65,pitch_ceiling=450).selected_array["frequency"]; p=p[p>0]; st=12*np.log2(p/np.median(p)) if len(p) else np.zeros(1); I=s.to_intensity(time_step=.01).values[0]
        c=cons(x); R[f"{lab}|{k}"]=dict(f=os.path.abspath(f),text=t,heard=h,wer=wer(norm(t),norm(h)),dur=len(x)/24000,f0=float(np.median(p)) if len(p) else 0,rng=float(np.percentile(st,95)-np.percentile(st,5)),tempo=syl(t)/max(.3,(I>I.max()-25).sum()*.01),front=float(c[0]),hiss=float(c[1]),spk=float(emb(x)@ref(tl,g)))
        json.dump(R,open(O,"w"),ensure_ascii=False,indent=0)
    print(lab,"готово",flush=True)
