"""Soft melodies to read the Bible over. Every number gives another one: its own key, chords, speed, tune and instruments."""
import numpy as np
R=24000; hz=lambda m:440*2**((m-69)/12)
def tone(m,d,k,v=1):
    n=int(R*d); t=np.arange(n)/R; f=hz(m); end=np.minimum(1,(d-t)/min(.5,d/3))
    if k=='pad': return .10*v*sum(np.sin(2*np.pi*f*h*(1+w)*t+p)/h**2.1 for h in(1,2,3) for w,p in((-.0016,0),(.0019,1.1)))*np.sin(np.pi*np.minimum(1,t/d))**.8
    if k=='piano': return .30*v*sum(np.sin(2*np.pi*f*h*(1+.00035*h*h)*t)*np.exp(-t*(.75+.55*h))/h**1.75 for h in range(1,7))*np.minimum(1,t/.012)*end
    if k=='harp': return .30*v*sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(1.3+.9*h))/h**1.5 for h in range(1,6))*np.minimum(1,t/.006)*end
    if k=='flute': return .15*v*(np.sin(2*np.pi*f*t+.12*np.sin(2*np.pi*4.6*t)*np.minimum(1,t/.8))+.10*np.sin(4*np.pi*f*t))*np.minimum(1,t/.28)*end
    if k=='cello': return .11*v*sum(np.sin(2*np.pi*f*h*t+.10*h*np.sin(2*np.pi*4.8*t)*np.minimum(1,t))/h**1.7 for h in range(1,7))*np.minimum(1,t/.45)*end
MAJOR=[(0,4,5,0),(0,5,3,4),(0,3,0,4),(5,3,0,4),(0,2,3,4),(3,0,4,5),(0,1,4,0),(3,4,2,5)]; SCALE=(0,2,4,5,7,9,11)
def melody(n,bars=16):
    g=np.random.default_rng(1611+n); key=int(g.integers(-5,6)); q=60/g.uniform(50,62); bar=4*q; lead=('piano','harp','flute','cello')[(n*7+n//4)%4]; under=('harp','piano')[lead!='piano' and n%2]
    seq=[*MAJOR[int(g.integers(8))],*MAJOR[int(g.integers(8))],*MAJOR[int(g.integers(8))],*MAJOR[int(g.integers(4))]][:bars]
    N=int(R*bar*bars); x=np.zeros(N)
    def put(at,s): np.add.at(x,(np.arange(len(s))+int(at*R))%N,s)
    deg=lambda d,o=0:60+key+SCALE[d%7]+12*(d//7)+12*o
    at_=int(g.integers(4,8))
    for b,r in enumerate(seq):
        T=b*bar; ch=[r,r+2,r+4]
        for d in ch: put(T,tone(deg(d,-1),bar*1.35,'pad',.8))
        put(T,tone(deg(r,-2),bar*1.2,'pad',.7))
        for i,d in enumerate([r,r+4,r+7,r+9][:3+int(g.integers(2))]): put(T+(i+.02*g.random())*q,tone(deg(d,-1),2.6*q,under,.42))
        if b%4==3 or g.random()<.18: rh=[(0,3.2)]
        else: rh=[[(0,2),(2,1.9)],[(0,1.5),(1.5,.5),(2,2)],[(.5,1.5),(2,2)],[(0,1),(1,1),(2,2)]][int(g.integers(4))]
        for a,l in rh:
            near=min((c+7*o for c in ch for o in(0,1)),key=lambda c:abs(c-at_)); at_=near if a in(0,2) else at_+int(g.choice([-1,1])); at_=int(np.clip(at_+g.choice([0,0,2,-2]),2,10))
            if a in(0,2) and at_%7 not in [c%7 for c in ch]: at_=near
            put(T+a*q+.015*g.random(),tone(deg(at_, 1 if lead=='harp' else 0 if lead!='cello' else -1),l*q*1.25,lead,.75))
    e=np.zeros(N)
    for i in range(1,26): d=.031*i**1.28+.007*g.random(); e+=.36*.86**i*np.roll(x,int(d*R))*(1 if i%2 else -1)
    x=x+e; f=np.fft.rfft(x); w=np.fft.rfftfreq(N,1/R); f*=1/np.sqrt(1+(w/2600)**4); x=np.fft.irfft(f,N)
    return x/abs(x).max()*.9
