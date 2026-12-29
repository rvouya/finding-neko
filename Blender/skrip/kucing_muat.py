"""Dipakai bersama: posisi kucing munchkin dalam meter, z ke atas, menghadap -Y."""
import numpy as np, os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/model/munchkin/')
def putar(x,y,z,w): return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
R=putar(0.453611820936203,-0.24743199348449707,0.10285783559083939,0.8499611616134644)*3.67355
T=[(-0.004426378756761551,0.007626175880432129,-0.0007860958576202393),(-0.006339415907859802,0.002705693244934082,-0.008596420288085938)]
def muat():
    z=np.load(D+'frame.npz'); P=[]
    for q in (0,1):
        p=z[f'pos{q}']@R.T+np.array(T[q])          # ruang Object_2: glTF y-atas
        P.append(np.stack([p[...,0],-p[...,2],p[...,1]],-1))
    return z,P
JALAN=(256,283); LARI=(208,223)      # frame akhir = frame awal (siklus tertutup)
def lurus(P):
    """Putar supaya telapak depan & belakang menyentuh lantai yang sama, badan lurus ke -Y; z=0 di lantai, x=y=0 di tengah kaki."""
    W=P[1][JALAN[0]:JALAN[1]]; tanda=np.zeros(W.shape[1],bool)
    for _ in range(4):
        r=W.mean(0); dep=r[:,1]<-.1; bel=(r[:,1]>.15)&(r[:,1]<.75)
        a=np.array([np.median(W[:,dep,1][np.unravel_index(np.argsort(W[:,dep,2].ravel())[:200],W[:,dep,2].shape)]),np.sort(W[:,dep,2].ravel())[:200].mean()])
        b=np.array([np.median(W[:,bel,1][np.unravel_index(np.argsort(W[:,bel,2].ravel())[:200],W[:,bel,2].shape)]),np.sort(W[:,bel,2].ravel())[:200].mean()])
        t=np.arctan2(b[1]-a[1],b[0]-a[0]); c,s=np.cos(-t),np.sin(-t); M=np.array([[1,0,0],[0,c,-s],[0,s,c]])
        m1,m2=r[dep].mean(0),r[bel&(r[:,2]>.4)].mean(0); y=np.arctan2(m2[0]-m1[0],m2[1]-m1[1]); c,s=np.cos(y),np.sin(y); M=np.array([[c,-s,0],[s,c,0],[0,0,1]])@M
        P=[p@M.T for p in P]; W=P[1][JALAN[0]:JALAN[1]]; print('UKUR miring',np.degrees(t).round(2),'belok',np.degrees(y).round(2))
    r=W.mean(0); L=np.array([(r[:,0].min()+r[:,0].max())/2,0,np.sort(W[...,2].ravel())[:400].mean()]); return [p-L for p in P]
