"""Animasi bentuk (312 frame) -> rangka: cari putaran tiap tulang dan bobot kulit yang paling cocok. Hasil rangka.npz.  python scripts/kucing_rangka.py"""
import sys; sys.path.insert(0,'scripts'); from kucing_muat import *
TULANG=[('pinggul',-1,(0,.45,.62),(0,.2,.62)),('punggung',0,(0,.2,.62),(0,-.1,.58)),('dada',1,(0,-.1,.58),(0,-.4,.6)),('leher',2,(0,-.42,.65),(0,-.58,.8)),('kepala',3,(0,-.58,.8),(0,-.85,.87)),
 ('ekor1',0,(0,.58,.72),(0,.82,.67)),('ekor2',5,(0,.82,.67),(0,1.05,.6)),('ekor3',6,(0,1.05,.6),(0,1.35,.44))]
for s,x,g in (('L',.17,.06),('R',-.17,0)):
    n=len(TULANG); TULANG+=[('lengan.'+s,2,(x,-.38,.48),(x,-.40+g,.27)),('hasta.'+s,n,(x,-.40+g,.27),(x,-.46+g,.12)),('tapak.'+s,n+1,(x,-.46+g,.12),(x,-.58+g,.05))]
    n=len(TULANG); x*=.85; TULANG+=[('paha.'+s,0,(x,.38,.52),(x,.36,.33)),('betis.'+s,n,(x,.36,.33),(x,.56,.25)),('kaki.'+s,n+1,(x,.56,.25),(x,.45,.05))]
if __name__=='__main__':
    z,P=muat(); P=lurus(P); n0=P[0].shape[1]; A=np.concatenate(P,1); X=A[0]; N,Bn=len(X),len(TULANG)
    F=np.r_[0:208:10,LARI[0]:LARI[1],JALAN[0]:JALAN[1]]; Y=A[F]
    a=np.array([t[2] for t in TULANG]); b=np.array([t[3] for t in TULANG]); v=b-a; u=np.clip(((X[:,None]-a)*v).sum(2)/(v*v).sum(1),0,1); d=np.linalg.norm(X[:,None]-a-u[...,None]*v,axis=2)
    for i,t in enumerate(TULANG):
        n=t[0]
        if n[-2]=='.': d[(X[:,0]>0)!=(n[-1]=='L'),i]=9
        if n[-2]=='.': d[:,i]+=np.clip(X[:,2]-(.42 if n[:4] in('paha','leng') else .3),0,1)*3
        else: d[:,i]*=.42 if n[:4] in('ping','pung','dada') else .75 if n[:4]!='ekor' else .6
        if n[:4]=='ekor': d[X[:,1]<.56,i]=9
    d=np.maximum(d,.015); W0=1/d**5; k=np.argsort(-W0,1)[:,:4]; m=np.zeros_like(W0); np.put_along_axis(m,k,1,1); W0*=m; W0/=W0.sum(1,keepdims=True); W=W0.copy()
    R=np.tile(np.eye(3),(len(F),Bn,1,1)); T=np.zeros((len(F),Bn,3))
    def satu(R,T,W,i,j): return W[j,i][None,:,None]*(X[j]@np.swapaxes(R[:,i],1,2)+T[:,None,i])
    def jumlah(R,T,W):
        S=np.zeros((len(R),N,3))
        for i in range(Bn): j=np.where(W[:,i]>0)[0]; S[:,j]+=satu(R,T,W,i,j)
        return S
    def pas(Y,R,T,W,ulang):
        S=jumlah(R,T,W)
        for _ in range(ulang):
            for i in range(Bn):
                j=np.where(W[:,i]>0)[0]; w=W[j,i]; S[:,j]-=satu(R,T,W,i,j); q=Y[:,j]-S[:,j]     # sasaran sisa untuk tulang ini
                w2=(w*w).sum(); xm=(w[:,None]**2*X[j]).sum(0)/w2; qm=(w[None,:,None]*q).sum(1)/w2
                H=((X[j]-xm)*w[:,None]).T@(q-w[None,:,None]*qm[:,None]); U,_,V=np.linalg.svd(H); C=U@V; D=np.tile(np.eye(3),(len(Y),1,1)); D[:,2,2]=np.sign(np.linalg.det(C)); R[:,i]=np.swapaxes(U@D@V,1,2); T[:,i]=qm-xm@np.swapaxes(R[:,i],1,2); S[:,j]+=satu(R,T,W,i,j)
        return R,T
    def galat(Y,R,T,W): return np.linalg.norm(jumlah(R,T,W)-Y,axis=2)
    for it in range(8):
        R,T=pas(Y,R,T,W,3); e=galat(Y,R,T,W); print('UKUR putaran',it,'galat rata %.4f p95 %.4f maks %.4f'%(e.mean(),np.percentile(e,95),e.max()))
        B4=np.stack([X@np.swapaxes(R[:,i],1,2)+T[:,None,i] for i in range(Bn)],-1)            # f,j,3,bone
        L=np.take_along_axis(B4,k[None,:,None,:],3)-Y[...,None]; L=L.transpose(1,0,2,3).reshape(N,-1,4); G=np.swapaxes(L,1,2)@L/len(F); w0=np.take_along_axis(W0,k,1); lam=2e-4
        G+=lam*np.eye(4); h=lam*w0; o=np.ones((N,4,1)); g1=np.linalg.solve(G,h[...,None])[...,0]; g2=np.linalg.solve(G,o)[...,0]; w=g1+g2*((1-g1.sum(1))/g2.sum(1))[:,None]; w=np.clip(w,0,None); w[w<.01]=0; w/=w.sum(1,keepdims=True); W=np.zeros_like(W0); np.put_along_axis(W,k,w,1)
    E=np.r_[0:208,LARI[0]:LARI[1]+1,JALAN[0]:JALAN[1]+1]; Re=np.tile(np.eye(3),(len(E),Bn,1,1)); Te=np.zeros((len(E),Bn,3)); Re,Te=pas(A[E],Re,Te,W,12); e=galat(A[E],Re,Te,W); print('UKUR semua frame: rata %.4f p95 %.4f maks %.4f m (panjang badan 1.5 m)'%(e.mean(),np.percentile(e,95),e.max()))
    for nama,(p,q),fps in (('jalan',JALAN,24),('lari',LARI,24)):
        Q=A[p:q+1]; low=Q[...,2]; dy=np.diff(Q[...,1],axis=0)*fps; injak=low[:-1]<np.percentile(low,1.5); print('UKUR laju',nama,'%.2f m/detik (skala asli)'%np.median(dy[injak]),'telapak terendah %.3f'%low.min())
    print('UKUR diam awal-akhir beda %.4f'%np.linalg.norm(A[0]-A[207],axis=1).mean()); np.savez(D+'rangka.npz',X=X,W=W,R=Re,T=Te,n0=n0,uv0=z['uv0'],uv1=z['uv1'],tri0=z['tri0'],tri1=z['tri1'])
