import glob,subprocess as sp,numpy as np,json,os,mediapipe as mp
from multiprocessing import Pool
fs=sorted(glob.glob('/home/claude/faces/[ab]/**/*.mp4',recursive=True))
def go(i):
    d=f'/tmp/fc/{i}'; os.makedirs(d,exist_ok=True)
    sp.check_call(['ffmpeg','-v','error','-y','-i',fs[i],'-vf','fps=15','-q:v','2',d+'/%03d.jpg'])
    from PIL import Image
    m=mp.solutions.face_mesh.FaceMesh(static_image_mode=False,max_num_faces=1,refine_landmarks=True,min_detection_confidence=.4)
    out=[]
    for p in sorted(glob.glob(d+'/*.jpg')):
        a=np.array(Image.open(p).convert('RGB')); H,W=a.shape[:2]; r=m.process(a)
        if not r.multi_face_landmarks: out.append(None); continue
        L=np.array([(q.x*W,q.y*H) for q in r.multi_face_landmarks[0].landmark]); n=lambda x,y:float(np.linalg.norm(L[x]-L[y]))
        h=n(10,152); yaw=(L[1][0]-L[234][0])/(L[454][0]-L[234][0]+1e-6)
        out.append(dict(open=n(13,14)/h,wide=n(61,291)/h,eye=(n(159,145)+n(386,374))/2/h,yaw=float(yaw),h=h,top=float(L[10][1]),chin=float(L[152][1]),x=float((L[234][0]+L[454][0])/2),nose=float(L[1][1]),fw=n(234,454)))
    return i,out
if __name__=='__main__':
    with Pool(4) as p: R=dict(p.imap_unordered(go,range(30)))
    json.dump(R,open('/tmp/fc/m.json','w'))
    P=dict(david=(2,9,0))
    for i in range(30):
        o=[x for x in R[i] if x]; f=np.array([x['open'] for x in o]); print(i,len(R[i]),len(o),'open %.3f..%.3f'%(f.min(),f.max()),'h %.0f'%np.median([x['h'] for x in o]),'x %.0f chin %.0f top %.0f'%(np.median([x['x'] for x in o]),np.median([x['chin'] for x in o]),np.median([x['top'] for x in o])))
