"""Campur suara mengikuti adegan. python mix.py <folder audio> <keluaran.wav>"""
import sys,numpy as np
from scipy.io import wavfile
d,out=sys.argv[1:]; SR=44100; T=74; n=T*SR; t=np.arange(n)/SR; L=lambda f:wavfile.read(f"{d}/{f}.wav")[1].astype(float)/32768
def pad(x): y=np.zeros(n); y[:min(n,len(x))]=x[:n]; return y
def gate(rs,fd=.35): g=np.zeros(n); [np.maximum(g,np.clip(np.minimum((t-a)/fd,(b-t)/fd),0,1)*v,out=g) for a,b,v in rs]; return g
m=pad(L("angin"))*.5+pad(L("jangkrik"))*gate([(0,42,.8),(59,74,.45)],2)+pad(L("mesin"))*gate([(16,23,.6),(23,29,.38),(29,36,.42),(42,47,.25),(47,54,.55),(54,59,.35)])
c=L("lonceng_jam5"); i=46*SR; m[i:i+len(c)]+=c*.55*np.clip((18-np.arange(len(c))/SR)/4,0,1)
for k in range(13): # bel palang kereta
    i=int((42.1+k*.38)*SR); u=np.arange(int(.35*SR))/SR; m[i:i+len(u)]+=.12*np.exp(-u*11)*(np.sin(2*np.pi*(700 if k%2 else 750)*u)+.5*np.sin(2*np.pi*1490*u))
def meow(at,dur,g):
    u=np.arange(int(dur*SR))/SR; x=u/dur; f=520+330*np.sin(np.pi*x**.7)-120*x; ph=2*np.pi*np.cumsum(f)/SR; s=sum(np.sin(k*ph)*np.exp(-((k*f-1350-700*np.sin(np.pi*x))/900)**2) for k in range(1,8)); i=int(at*SR); m[i:i+len(u)]+=g*s*np.sin(np.pi*x)**.6
meow(62.4,.6,.22); meow(67.4,.8,.26)
m*=np.clip((T-t)/2.5,0,1); m=np.tanh(m*1.2); m=m/np.abs(m).max()*.8; assert np.isfinite(m).all(); wavfile.write(out,SR,(m*32767).astype(np.int16)); print("mix ok")
