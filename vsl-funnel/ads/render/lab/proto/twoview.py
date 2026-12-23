"""One 3D drawing, two pictures. Every sample of drawing A (front, x-z) is a line of sight; the plane it shares with camera B crosses drawing B (side, y-z) in a few points; each crossing is a valid 3D point. Viterbi picks the crossing."""
import numpy as np, time, sys, cv2
def res(p,h=.006):
    p=np.asarray(p,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=max(2,int(np.ceil(s[-1]/h))+1); t=np.linspace(0,s[-1],n); return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]
def arc(cx,cy,rx,ry,a,b,n=60): t=np.radians(np.linspace(a,b,n)); return np.c_[cx+rx*np.cos(t),cy+ry*np.sin(t)]
def crossings(z,B):                                                   # all points of drawing B at height z: (stroke, position along stroke, y)
    o=[]
    for i,b in enumerate(B):
        z0,z1=b[:-1,1],b[1:,1]; k=np.nonzero((np.minimum(z0,z1)<=z)&(np.maximum(z0,z1)>=z))[0]
        for j in k:
            d=z1[j]-z0[j]; u=.5 if abs(d)<1e-9 else (z-z0[j])/d; o.append((i,j+u,b[j,0]+u*(b[j+1,0]-b[j,0])))
    return o
def solve(A,B,cut=.35,used=None):
    """strokes of A lifted to 3D over B. returns pieces [(n,3) x,y,z] and marks which samples of B were touched"""
    out=[]; hit=[np.zeros(len(b),bool) for b in B] if used is None else used; miss=0
    for a in A:
        C=[crossings(z,B) for z in a[:,1]]; ok=[len(c)>0 for c in C]; miss+=len(ok)-sum(ok); i=0
        while i<len(a):
            if not ok[i]: i+=1; continue
            j=i
            while j<len(a) and ok[j]: j+=1
            Y=[np.array([c[2] for c in C[k]]) for k in range(i,j)]; cost=np.zeros(len(Y[0])); back=[]
            for k in range(1,len(Y)):
                d=np.abs(Y[k][:,None]-Y[k-1][None]); st=np.minimum(d*6,cut)+cost[None]; b=st.argmin(1); back.append(b); cost=st[np.arange(len(b)),b]
            q=int(cost.argmin()); path=[q]
            for b in back[::-1]: q=int(b[q]); path.append(q)
            path=path[::-1]; P=np.array([(a[i+k,0],Y[k][path[k]],a[i+k,1]) for k in range(len(Y))])
            for k in range(len(Y)): s,t,_=C[i+k][path[k]]; hit[s][int(round(t))]=True
            br=np.nonzero(np.linalg.norm(np.diff(P,axis=0),axis=1)>.05)[0]+1
            out+= [p for p in np.split(P,br) if len(p)>1]; i=j
    return out,hit,miss
def both(A,B):
    A=[res(a) for a in A]; B=[res(b) for b in B]; P,hit,m1=solve(A,B)
    rest=[]                                                            # what B still lacks: runs of untouched samples (small gaps are closed by the pen)
    for b,h in zip(B,hit):
        g=cv2.dilate(h.astype(np.uint8)[:,None],np.ones((5,1),np.uint8))[:,0]>0; k=np.nonzero(~g)[0]
        for r in np.split(k,np.nonzero(np.diff(k)>1)[0]+1):
            if len(r)>2: rest.append(b[max(0,r[0]-3):r[-1]+4])
    Q,_,m2=solve([r for r in rest],A); P+=[q[:,[1,0,2]] for q in Q]; return P,A,B,m1,m2
def show(P,ang,S=420,extra=0):
    im=np.zeros((S,S,3),np.uint8)+np.uint8([38,34,32]); a=np.radians(ang)
    for p in P: u=(p[:,0]-.5)*np.cos(a)+(p[:,1]-.5)*np.sin(a); q=np.c_[(u*.72+.5)*S,(1-(p[:,2]*.72+.14))*S]; cv2.polylines(im,[np.int32(q*16)],False,(240,240,240),3,cv2.LINE_AA,4)
    return im
house=[[(0,0),(0,.58),(.5,1),(1,.58),(1,0),(0,0)],[(.12,0),(.12,.36),(.36,.36),(.36,0)],[(.56,.2),(.56,.46),(.84,.46),(.84,.2),(.56,.2)],[(.7,.2),(.7,.46)],[(.76,.78),(.76,.94),(.88,.94),(.88,.68)]]
key=[arc(.5,.76,.24,.24,-90,270),arc(.5,.80,.09,.09,0,360),[(.46,.53),(.46,0),(.56,0),(.56,.53)],[(.56,.06),(.74,.06),(.74,.15),(.64,.15),(.64,.21),(.74,.21),(.74,.30),(.56,.30)]]
heart=[np.r_[arc(.27,.72,.25,.28,200,20),arc(.73,.72,.25,.28,160,-20),[(.5,0)],[(.02,.66)]]]
bulb=[np.r_[arc(.5,.66,.33,.34,-55,235),[(.36,.30)]],[(.62,.30),(.69,.38)],[(.36,.30),(.62,.30),(.62,.10),(.36,.10),(.36,.30)],[(.36,.20),(.62,.20)],[(.42,.10),(.44,0),(.54,0),(.56,.10)],[(.44,.30),(.40,.60),(.47,.52),(.5,.62),(.53,.52),(.60,.60),(.56,.30)]]
if __name__=='__main__':
    rows=[]
    for nm,A,B in [('house/key',house,key),('bulb/house',bulb,house),('heart/bulb',heart,bulb)]:
        t=time.process_time(); P,a,b,m1,m2=both(A,B); t=time.process_time()-t
        L=lambda s:sum(np.linalg.norm(np.diff(x,axis=0),axis=1).sum() for x in s)
        print(nm,'cpu %.2fs'%t,'pieces',len(P),'3D length %.1f'%L(P),'A len %.1f B len %.1f'%(L(a),L(b)),'samples without partner',m1,m2)
        rows.append(np.hstack([show(P,g) for g in (0,25,50,70,90)]))
    cv2.imwrite(sys.argv[1],np.vstack(rows))
