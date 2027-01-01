import numpy as np, subprocess, sys, glob, os
R=22050
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(R),"-f","f32le","-"],capture_output=True).stdout,"<f4").astype(float)
def f0(x):
    n,h=1024,256
    if len(x)<n*2: return np.array([]),np.array([])
    f=np.lib.stride_tricks.sliding_window_view(x,n)[::h]*np.hanning(n)
    f=f-f.mean(1,keepdims=True); p=np.fft.irfft(np.abs(np.fft.rfft(f,n*2))**2)[:,:n]
    lag=np.arange(R//520,R//75); s=p[:,lag]/(p[:,:1]+1e-9)/(1-lag/n*.8); b=s.argmax(1)
    e=np.sqrt((f**2).mean(1)); ok=(s[np.arange(len(s)),b]>.55)&(e>.05*e.max())
    return np.where(ok,R/lag[b],np.nan),e
if __name__=="__main__":
    for p in sorted(sys.argv[1:]):
        x=load(p); h,e=f0(x); v=h[~np.isnan(h)]; st=12*np.log2(v/np.median(v))
        loud=20*np.log10(e/e.max()+1e-6); 
        print(f"{os.path.basename(p):22s} {len(x)/R:5.1f}s  pitch {np.median(v):4.0f} Hz  range {np.percentile(st,95)-np.percentile(st,5):4.1f} st  std {st.std():3.1f}  dyn {np.percentile(loud,95)-np.percentile(loud[loud>-45],20):4.1f} dB")
