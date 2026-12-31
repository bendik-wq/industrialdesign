"""voice cut of glory: pieces of the original sound joined with short equal-power fades, one chain, -14 LUFS. writes raw.wav, final.wav, story.json (film time <-> source time)"""
import subprocess as sp,numpy as np,wave,json,re,sys
from scipy.signal import butter,sosfilt
import os; L=os.environ['LFX']+'/'; F=24000/1001; SR=48000
#      name  from    to      silence (room tone of the same take) before the next piece
P=[('a1',335.62,338.86,0),('a2',339.44,340.262,.36),('b1',45.97,50.40,0),('b2',50.80,56.55,.24),('c',61.755,67.50,.16),('d',340.275,348.28,0),('e',348.61,350.34,.38)]
def snd(a,b): return np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',f'{a:.5f}','-i',L+'src/oct22b.mp4','-map','0:a:0','-t',f'{b-a:.5f}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
tone={'x':snd(346.95,348.35),'y':snd(56.50,56.85)}
X=np.zeros(0,np.float32); S=[]; t=0
def join(X,y,ms):
    n=int(ms*SR/1000)
    if len(X)<n: return np.concatenate([X,y])
    r=np.linspace(0,np.pi/2,n,dtype=np.float32); q=X[-n:]*np.cos(r)+y[:n]*np.sin(r); return np.concatenate([X[:-n],q,y[n:]])
def join0(X,y,f): return np.concatenate([X[:-f],X[-f:]+y[:f],y[f:]])   # both ends are faded already
def sil(n,k):
    z=tone['x']; z=np.concatenate([z,z[::-1],z]); i=k*3001; return z[i:i+n]
fade=lambda n:np.sin(np.linspace(0,np.pi/2,n,dtype=np.float32))
f=int(.018*SR); k_=0
for k,(n,a,b,g) in enumerate(P):
    y=snd(a,b); y[:f]*=fade(f); m=int((.05 if n=='e' else .018)*SR); y[-m:]*=fade(m)[::-1]
    s0=max(0,len(X)-f)/SR if len(X) else 0.; X=join0(X,y,f) if len(X) else y; S.append([n,round(s0,4),round(s0+len(y)/SR,4),a])
    if g:                                                    # room tone, laid over the ends with the same fades
        q=sil(int(g*SR)+2*f,k); q[:f]*=fade(f); q[-f:]*=fade(f)[::-1]; X=join0(X,q,f)
D=int(np.ceil((len(X)/SR)*F/2)*2); q=sil(int(round(D/F*SR))-len(X)+f,3); q[:f]*=fade(f); X=join0(X,q,f)
def wav(p,x):
    x=np.clip(x,-1,1); w=wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.repeat(x[:,None],2,1)*32767).round().astype(np.int16).tobytes()); w.close()
O=L+'R/glory/voice/'; wav(O+'raw.wav',X)
chain="highpass=f=78,afftdn=nr=9:nf=-42:tn=1,equalizer=f=240:t=q:w=1.1:g=-1.5,equalizer=f=3400:t=q:w=1.1:g=2.2,acompressor=threshold=-21dB:ratio=2.6:attack=7:release=140:makeup=2.5"
y=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',O+'raw.wav','-af',chain,'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()[:len(X)]; y=np.pad(y,(0,len(X)-len(y)))
def lufs(y): return float(re.findall(r'I: +(-?[\d.]+) LUFS',sp.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','aformat=channel_layouts=stereo,ebur128','-f','null','-'],input=y.astype(np.float32).tobytes(),capture_output=True).stderr.decode())[-1])
c=10**(-1.5/20); T=c*.72; g=10**((-14-lufs(y))/20)
for _ in range(4):
    z=y*g; m=np.abs(z); z=np.where(m>T,np.sign(z)*(T+(c-T)*np.tanh((m-T)/(c-T))),z); e=-14-lufs(z); g*=10**(e/20)
wav(O+'final.wav',z); json.dump(dict(frames=D,pieces=S),open(O+'story.json','w'),indent=1); print(D,'frames',round(D/F,2),'s',lufs(z),'LUFS peak',20*np.log10(np.abs(z).max())); [print(*s) for s in S]
