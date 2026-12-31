import json,io,struct,hashlib,os,numpy as np
from PIL import Image,ImageFilter,ImageDraw
exec(open('/tmp/segs.py').read().split("for n,t,l,p in P:")[0])
S=320; OUT='/home/claude/kjv-bible-voices/faces/'; AS='/home/claude/kjv-holy-bible-app/assets/faces/'; os.makedirs(OUT,exist_ok=True); os.makedirs(AS,exist_ok=True)
def frame(i,k): return Image.open(f'/tmp/fc/{i}/{k+1:03d}.jpg').convert('RGB')
def crop(im,cx,cy,side):
    x0,y0=int(cx-side/2),int(cy-side/2); side=int(side); W,H=im.size
    L,T,R_,B=max(0,-x0),max(0,-y0),max(0,x0+side-W),max(0,y0+side-H)
    if L or T or R_ or B:
        a=np.pad(np.array(im),((T,B),(L,R_),(0,0)),mode='edge'); big=Image.fromarray(a); soft=big.filter(ImageFilter.GaussianBlur(9))
        mask=Image.new('L',big.size,255); d=ImageDraw.Draw(mask); d.rectangle((L,T,L+W-1,T+H-1),fill=0); mask=mask.filter(ImageFilter.GaussianBlur(3)); im=Image.composite(soft,big,mask); x0+=L; y0+=T
    return im.crop((x0,y0,x0+side,y0+side)).resize((S,S),Image.LANCZOS)
info={}; sheet=Image.new('RGB',(160*8,160*10))
for row,(n,t,l,p) in enumerate(P):
    box={}; H=np.median([x['h'] for x in R[t]])
    clips={}; frames=[]
    for w,i in (('talk',t),('look',l),('pray',p)):
        f=R[i]; g=[x for x in f if x and .36<x['yaw']<.64][:3] if w!='talk' else [x for x in f if x]
        h=np.median([x['h'] for x in g]); cx=np.median([x['x'] for x in g]); top=np.median([x['top'] for x in g])
        ims=[crop(frame(i,k),cx,top+.40*h,1.74*h) for k in range(len(f))]
        if w=='look' or w=='pray':
            g3=f[0]; nose=np.median([x['nose'] for x in g]); fr=[bool(x and .38<x['yaw']<.62 and abs(x['nose']-nose)<.12*h and abs(x['h']-h)<.12*h) for x in f]
            a=fr.index(False); b=len(fr)-fr[::-1].index(False)
            sm=[np.asarray(im.resize((40,40)).convert('L'),float) for im in ims]; m=np.array([0]+[np.abs(sm[k]-sm[k-1]).mean() for k in range(1,len(sm))]); m=np.convolve(m,np.ones(3)/3,'same'); pk=m[a:b].max()
            h0=a+int(np.argmax(m[a:(a+b)//2])); 
            while h0<(a+b)//2 and m[h0]>.3*pk: h0+=1
            h1=(a+b)//2+int(np.argmax(m[(a+b)//2:b]))
            while h1>h0+1 and m[h1]>.3*pk: h1-=1
            clips[w]=dict(at=len(frames),n=len(ims),front=a,h0=h0,h1=max(h1,h0+1),back=b)
        else:
            o=[(x or f[k-1])['open'] for k,x in enumerate(f)]; q=float(np.percentile(o,95)); clips[w]=dict(at=len(frames),n=len(ims),open=[round(min(1,v/q),2) for v in o])
        frames+=ims
    enc=[]
    for im in frames:
        b=io.BytesIO(); im.save(b,'WEBP',quality=72,method=6); enc.append(b.getvalue())
    head=json.dumps(dict(size=S,fps=15,clips=clips,long=[len(e) for e in enc]),separators=(',',':')).encode()
    raw=b'KJVFACE1'+struct.pack('<I',len(head))+head+b''.join(enc); open(OUT+n+'-1.bin','wb').write(raw)
    info[n]=(len(raw),hashlib.sha256(raw).hexdigest())
    pr=clips['pray']; lo=clips['look']; best=pr['at']+pr['n']-2
    frames[best].resize((192,192),Image.LANCZOS).save(AS+n+'.webp',quality=80,method=6)
    for c,k in enumerate([pr['at']+2,best,3,int(np.argmax(clips['talk']['open'])),lo['at']+(lo['front']+lo['h0'])//2,lo['at']+(lo['h0']+lo['h1'])//2,pr['at']+(pr['h0']+pr['h1'])//2,pr['at']+(pr['h1']+pr['back'])//2]):
        im=frames[k].resize((160,160)); mk=Image.new('L',(640,640),0); ImageDraw.Draw(mk).ellipse((8,8,632,632),fill=255); sheet.paste(im,(c*160,row*160),mk.resize((160,160)))
    print(n,len(raw)//1024,'KB',{w:{k:v for k,v in c.items() if k!='open'} for w,c in clips.items()})
json.dump(info,open('/tmp/faces.json','w')); sheet.save('/tmp/sheet.jpg',quality=88)
