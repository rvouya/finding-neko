"""Sintesis suara murni dari rumus (tanpa sampel): mesin van, angin, jangkrik, lonceng jam 5 (melodi orisinal)."""
import sys,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=44100; rg=np.random.default_rng(5); out=sys.argv[1]; D=72; t=np.arange(D*SR)/SR
bp=lambda x,a,b:sosfilt(butter(2,(a,b),"band",fs=SR,output="sos"),x); lp=lambda x,a:sosfilt(butter(2,a,"low",fs=SR,output="sos"),x)
def save(n,x,g=.8): x=np.asarray(x); x=x/np.abs(x).max()*g; assert np.isfinite(x).all(); wavfile.write(f"{out}/{n}.wav",SR,(x*32767).astype(np.int16)); print(n,round(len(x)/SR,1),"s")
n=rg.normal(size=len(t))
f=31+2.5*np.sin(2*np.pi*.07*t)+lp(rg.normal(size=len(t)),.6)*60; ph=2*np.pi*np.cumsum(f)/SR
save("mesin",sum(np.sin(k*ph+k)*a for k,a in ((1,.6),(2,1),(3,.5),(4,.45),(6,.25),(8,.12)))*(1+.25*np.sin(ph/2))+.25*bp(n,120,900),.5)
save("angin",bp(n,180,900)*(.5+.5*np.sin(2*np.pi*.05*t+1)**2),.35)
c=np.sin(2*np.pi*4300*t+3*np.sin(2*np.pi*41*t))*np.clip(np.sin(2*np.pi*14*t),0,1)*np.clip(np.sin(2*np.pi*.16*t)+.35,0,1); save("jangkrik",c+.4*bp(n,3800,5200)*np.clip(np.sin(2*np.pi*.11*t+2),0,1),.22)
# lonceng: tangga pentatonik, melodi buatan sendiri, gema pengeras suara kota
N={"A4":440,"C5":523.25,"D5":587.33,"E5":659.26,"G5":783.99,"A5":880,"G4":392}; mel=[("E5",1),("G5",1),("A5",2),("G5",1),("E5",1),("D5",2),("C5",1),("D5",1),("E5",1.5),("A4",.5),("D5",2),("C5",1),("A4",1),("G4",1),("A4",1),("C5",3)]
b=np.zeros(18*SR); p=.2
for k,q in mel:
    u=np.arange(int(3.2*SR))/SR; s=sum(np.sin(2*np.pi*N[k]*m*u)*a*np.exp(-u*e) for m,a,e in ((1,1,1.3),(2.01,.45,2.2),(3.02,.22,3.6),(5.4,.08,7))); i=int(p*SR); b[i:i+len(s)]+=s[:len(b)-i]; p+=q*.62
e=b.copy()
for dl,g in ((.31,.42),(.67,.3),(1.13,.2)): k=int(dl*SR); e[k:]+=b[:-k]*g
save("lonceng_jam5",bp(e,280,3200),.7)
