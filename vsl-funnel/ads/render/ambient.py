"""Original ambient pad for the chalk intro: slow chords, soft plucks, long echo. python3 ambient.py out.wav seconds"""
import numpy as np, sys, wave
SR=48000; T=float(sys.argv[2]) if len(sys.argv)>2 else 32
n=int(SR*T); t=np.arange(n)/SR
def hz(m): return 440*2**((m-69)/12)
# Cmaj9 -> Am9 -> Fmaj9 -> G6/9 (8s each)
chords=[[48,55,59,62,64],[45,52,55,59,62],[41,48,52,55,60],[43,50,55,57,64]]
L=np.zeros(n); R=np.zeros(n); seg=T/len(chords)
for i,ch in enumerate(chords):
    a,b=i*seg-1.5,(i+1)*seg+1.5
    env=np.clip((t-a)/2.5,0,1)*np.clip((b-t)/2.5,0,1); env=env**1.5
    for k,m in enumerate(ch):
        for det,pan in((-0.07,0.3),(0.07,0.7)):
            f=hz(m)*2**(det/12)
            w=np.sin(2*np.pi*f*t+np.sin(2*np.pi*0.13*t+k)*0.6)+0.25*np.sin(4*np.pi*f*t)
            amp=0.05/(1+0.4*k)
            L+=w*env*amp*(1-pan); R+=w*env*amp*pan
# sparse glassy plucks (pentatonic, high)
rng=np.random.default_rng(7); notes=[72,74,76,79,81,84]
for s in np.arange(1.5,T-2,1.7)+rng.uniform(-.3,.3,len(np.arange(1.5,T-2,1.7))):
    m=rng.choice(notes); f=hz(m); i0=int(s*SR); d=int(3*SR); tt=np.arange(min(d,n-i0))/SR
    p=np.sin(2*np.pi*f*tt)*np.exp(-tt*1.6)*0.07*(1-np.exp(-tt*80))
    pan=rng.uniform(.2,.8); L[i0:i0+len(tt)]+=p*(1-pan); R[i0:i0+len(tt)]+=p*pan
# airy noise bed
noise=np.convolve(rng.normal(0,1,n),np.ones(400)/400,'same')*0.02
L+=noise; R+=np.roll(noise,900)
# long ping-pong echo as reverb
for dly,g in((0.37,.35),(0.61,.28),(0.89,.2),(1.31,.14)):
    k=int(dly*SR); L[k:]+=R[:-k]*g; R[k:]+=L[:-k]*g
fade=np.clip(t/2,0,1)*np.clip((T-t)/3,0,1)
st=np.stack([L,R],1)*fade[:,None]; st/=np.abs(st).max()/0.7
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st*32767).astype('<i2').tobytes()); w.close()
