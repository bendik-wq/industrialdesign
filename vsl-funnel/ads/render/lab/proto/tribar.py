"""An impossible triangle that stays impossible while the camera moves: bars keep their real directions; their lengths are the components of the line of sight, so the last corner always lands on the first."""
import numpy as np,cv2,sys,time
def view(az,el): a,e=np.radians([az,el]); w=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)]); r=np.array([-np.sin(a),np.cos(a),0]); return r,np.cross(w,r),w      # right, up, towards the eye
def box(p,q,w):                                                       # box around two corner cubes of half size w: the three faces turned to an eye at (+,+,+)
    lo=np.minimum(p,q)-w; hi=np.maximum(p,q)+w; x0,y0,z0=lo; x1,y1,z1=hi
    return [np.array([(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)]),np.array([(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)]),np.array([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)])]
def draw(az,el,closed,S=330,ref=None):
    r,u,w=view(az,el); v=w if closed else view(*ref)[2]; k=5.4; h=.42; A=np.zeros(3); L=-v*k; B=A+[L[0],0,0]; C=B+[0,L[1],0]; D=C+[0,0,L[2]]; cen=(A+B+C)/3; im=np.zeros((S*2,S*2,3),np.uint8)+np.uint8([38,34,32])
    pj=lambda X:np.c_[(X-cen)@r,-(X-cen)@u]*S*.23+S; col=[(92,84,80),(62,56,53),(118,108,102)]
    def bar(p,q,cap0=True,cap1=True):
        for f_,c in zip(box(p,q,h),col): cv2.fillPoly(im,[np.int32(pj(f_)*16)],c,cv2.LINE_AA,4); cv2.polylines(im,[np.int32(pj(f_)*16)],True,(242,242,242),5,cv2.LINE_AA,4)
    bar(C,D); bar(B,C); bar(A,B)
    m=C+(D-C)*.45; bb=box(m,D,h)                                         # the lie: the last half of bar 3 goes over the first corner
    full=box(C,D,h); mask=np.zeros(im.shape[:2],np.uint8)
    for f_ in bb: cv2.fillPoly(mask,[np.int32(pj(f_)*16)],255,cv2.LINE_AA,4)
    lay=im.copy(); im2=im; im=lay
    for f_,c in zip(full,col): cv2.fillPoly(lay,[np.int32(pj(f_)*16)],c,cv2.LINE_AA,4); cv2.polylines(lay,[np.int32(pj(f_)*16)],True,(242,242,242),5,cv2.LINE_AA,4)
    mask=cv2.dilate(mask,np.ones((5,5)))[...,None]/255.; o=(lay*mask+im2*(1-mask)).astype(np.uint8); gap=np.linalg.norm(((D-A)@r,(D-A)@u)); return cv2.resize(o,(S,S),interpolation=cv2.INTER_AREA),gap,np.abs(L)
t=time.process_time(); rows=[]
for closed in (True,False):
    q=[draw(a,e,closed,ref=(45,35.3)) for a,e in ((45,35.3),(52,33),(60,30),(33,40),(27,30))]; rows.append(np.hstack([x[0] for x in q])); print('stays closed' if closed else 'ordinary sculpture','gap at the last corner',[round(float(x[1]),2) for x in q],'bar lengths',[tuple(round(float(y),1) for y in x[2]) for x in q])
print('cpu %.1f ms per picture'%(1000*(time.process_time()-t)/10)); cv2.imwrite(sys.argv[1],np.vstack(rows))
