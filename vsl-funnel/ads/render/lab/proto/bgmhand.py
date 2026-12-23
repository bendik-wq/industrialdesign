import numpy as np,cv2,time
src=open('/tmp/claude-0/s/215722619794/scratchpad/research/proto/lampplate.py').read(); exec(src[:src.index("t=[];ps=[]")])
import onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=1; s=ort.InferenceSession(B+'research/models/bgm/onnx_mobilenetv2_hd.onnx',so,providers=['CPUExecutionProvider']); r5=ort.InferenceSession(B+'models/rvm_r50.onnx',so,providers=['CPUExecutionProvider'])
f_=lambda x:np.ascontiguousarray(x[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255); rows=[]
for n in (6,58):
    I,m,G,Z,E,ok=plate(ims[n]); E=np.clip(E,0,255); E=np.where(ok[...,None],E,I).astype(np.uint8); up=lambda q:cv2.resize(q,(1920,1080),interpolation=cv2.INTER_CUBIC)
    a=s.run(['pha'],{'src':f_(up(I)),'bgr':f_(up(E))})[0][0,0]; rec=[np.zeros([1,1,1,1],np.float32)]*4
    for _ in range(4): o=r5.run([],{'src':f_(up(I)),'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':np.array([.375],np.float32)}); rec=o[2:]
    b=o[1][0,0]; J=up(I).astype(np.float32); y,x=np.nonzero(b>.5); x0=max(0,int(np.median(x[y<y.min()+200]))-330); y0=max(0,y.min()-30); r=[]
    for nm,q in (('rvm',b),('bgm + recovered plate',a)): c=J*q[...,None]+np.float32([70,120,60])*(1-q[...,None]); c=np.clip(c[y0:y0+420,x0:x0+700],0,255).astype(np.uint8).copy(); cv2.putText(c,nm+' %d'%n,(8,24),0,.7,(0,0,255),2); r.append(c)
    h=min(q.shape[0] for q in r); w=min(q.shape[1] for q in r); rows.append(np.hstack([q[:h,:w] for q in r]))
w=min(q.shape[1] for q in rows); cv2.imwrite(O+'bgmhand.jpg',np.vstack([q[:,:w] for q in rows]),[1,92])
