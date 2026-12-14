"""Measure the music clock from AAC attacks. No video input."""
import numpy as np,subprocess,json
from pathlib import Path
sr=16000
a=np.frombuffer(subprocess.check_output(['.tools/ffmpeg','-v','error','-i','media/music.m4a','-ac','1','-ar',str(sr),'-f','f32le','-']),np.float32)
n=672
hop=64
s=np.lib.stride_tricks.sliding_window_view(a,n)[::hop]
spec=np.abs(np.fft.rfft(s*np.hanning(n),axis=1)).astype('f')
f=np.fft.rfftfreq(n,1/sr)
ts=(np.arange(len(spec))*hop+n*.5)/sr
beats={}
for name,lo,hi in [('kick',36,148),('body',152,2500),('hat',4010,8000)]:
    z=np.log1p(spec[:,(f>=lo)&(f<hi)]*3)
    delta=np.maximum(0,z[2:]-z[:-2]).mean(axis=1);t=ts[2:]
    bpm=np.arange(90,190.001,.10)
    strength=np.array([abs(np.sum(delta*np.exp(1j*2*np.pi*b/60*t))) for b in bpm])
    print('Strongest tempo candidates',[(round(bpm[i],2),round(strength[i],2)) for i in np.argsort(-strength)[:4]])
    bpm=bpm[strength.argmax()]
    phase=[]
    for start,end in [(0,219),(0,7.6),(8,26),(32,41),(58,70),(87,120),(120,147),(160,196),(204,218)]:
        sel=(t>=start)&(t<end)
        tau=60/138
        p=np.round(np.sum(delta[sel]*np.exp(1j*2*np.pi/tau*t[sel]))/np.sum(delta[sel]),6)
        peaks=[]
        for i in np.argsort(delta*sel)[::-1]:
            if all(abs(t[i]-j)>.12 for j in peaks):peaks.append(round(t[i],4))
            if len(peaks)==10:break
        phase.append(dict(window=[start,end],phase=round(float(np.angle(p)*tau/(2*np.pi))%tau,4),strength=round(abs(p),4),onsets=sorted(peaks)))
    beats[name]=dict(tempo=round(float(bpm),4),estimates=phase)
    print(name,bpm)
    for q in phase: print(*q.values())
Path('review/beat_validation.json').write_text(json.dumps(beats,indent=2))
