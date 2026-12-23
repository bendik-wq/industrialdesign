import cv2,numpy as np,onnxruntime as ort,time,sys,resource
B='/tmp/claude-0/s/215722619794/scratchpad/'; O=B+'research/out/'; which=sys.argv[1]; fr=sys.argv[2]; th=int(sys.argv[3])
so=ort.SessionOptions(); so.intra_op_num_threads=th; so.inter_op_num_threads=1
im=cv2.imread(B+f'depth/_plate/{fr}.png')[...,::-1]; pl=cv2.imread(B+'depth/plate.jpg')[...,::-1]
f=lambda x:np.ascontiguousarray(x.astype(np.float32).transpose(2,0,1)[None]/255)
def tick(name,fn,n=1):
    c=time.process_time(); w=time.time()
    for _ in range(n): r=fn()
    print(name,'cpu %.1fs wall %.1fs per frame, threads %d, peak RSS %.1f GB'%((time.process_time()-c)/n,(time.time()-w)/n,th,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6),flush=True); return r
if which=='bgm':
    s=ort.InferenceSession(B+'research/models/bgm/onnx_mobilenetv2_hd.onnx',so,providers=['CPUExecutionProvider']); print([(i.name,i.shape) for i in s.get_inputs()],[o.name for o in s.get_outputs()])
    g=lambda:s.run(None,{'src':f(im),'bgr':f(pl)}); g(); r=tick('BGMv2 mobilenet 1080p',g,2); a=r[0][0,0]
if which=='rvm':
    s=ort.InferenceSession(B+'models/rvm_r50.onnx',so,providers=['CPUExecutionProvider']); rec=[np.zeros([1,1,1,1],np.float32)]*4; d=np.array([.375],np.float32)
    def g():
        global rec
        o=s.run([],{'src':f(im),'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':d}); rec=o[2:]; return o
    for _ in range(3): g()
    r=tick('RVM r50 1080p ds .375',g,2); a=r[1][0,0]
if which=='bi':
    s=ort.InferenceSession(B+'research/models/birefnet/'+sys.argv[4],so,providers=['CPUExecutionProvider']); i=s.get_inputs()[0]; print(i.name,i.shape,i.type)
    x0,y0,S=[int(v) for v in sys.argv[5].split(',')]; c=im[y0:y0+S,x0:x0+S]; N=i.shape[2] if isinstance(i.shape[2],int) else 1024
    x=cv2.resize(c,(N,N),interpolation=cv2.INTER_AREA if S>N else cv2.INTER_CUBIC).astype(np.float32)/255; x=((x-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]
    r=tick('BiRefNet '+sys.argv[4],lambda:s.run(None,{i.name:np.ascontiguousarray(x)})); m=r[-1][0,0]; print('range',m.min(),m.max()); m=1/(1+np.exp(-m)) if m.min()<-.01 or m.max()>1.01 else m
    a=np.zeros(im.shape[:2],np.float32); a[y0:y0+S,x0:x0+S]=cv2.resize(m,(S,S),interpolation=cv2.INTER_AREA)
np.save(O+f'a_{which}_{fr}.npy',a.astype(np.float32))
