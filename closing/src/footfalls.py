"""Measure attacks only, off line. This script writes no animation controls."""
from pathlib import Path
import numpy as np,subprocess
sr=16000
a=np.frombuffer(subprocess.check_output(['.tools/ffmpeg','-v','error','-threads','1','-i','media/music.m4a','-ac','1','-ar',str(sr),'-f','f32le','-']),np.float32)
n=608
hop=32
s=np.lib.stride_tricks.sliding_window_view(a[173*sr:179*sr],n)[::hop]
spec=np.abs(np.fft.rfft(s*np.hanning(n),axis=1)).astype('f')
f=np.fft.rfftfreq(n,1/sr)
ts=(np.arange(len(spec))*hop+n*.5)/sr +173
print("columns: seconds, score offset (30 Hz from zero), F (1-based), strength")
for name,lo,hi in [('kick',36,148),('body',152,2500),('hat',4010,8000)]:
    z=np.log1p(spec[:,(f>=lo)&(f<hi)]*3)
    delta=np.maximum(0,z[4:]-z[:-4]).mean(axis=1);t=ts[4:]
    peaks=[]
    for i in np.argsort(-delta):
        if not (173.25<t[i]<178.55):continue
        if all(abs(t[i]-j[0])>.16 for j in peaks):peaks.append((round(float(t[i]),4),round(float(t[i])*30,1),round(float(t[i])*30+1,1),int(delta[i]*100)))
        if len(peaks)==36:break
    print(name,sorted(peaks))
