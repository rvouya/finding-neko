"""tokoh_a.png -> tokoh_kaget.png, tokoh_senang.png (tekstur wajah 5x; koordinat = potongan (235,95) x5)."""
import os,cv2,numpy as np; from PIL import Image,ImageDraw,ImageFilter
M=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"assets","model"); K=5; OX,OY=235*K,95*K
src=Image.open(os.path.join(M,"tokoh_a.png")).convert("RGB"); big=src.resize((src.width*K,src.height*K),Image.LANCZOS); C=np.array(big.crop((OX,OY,OX+1050,OY+900)))
m=Image.new("L",(1050,900)); d=ImageDraw.Draw(m)
for x in (262,607): d.ellipse((x-88,72,x+88,192),fill=255)     # hapus mata dan mulut lama
d.ellipse((370,262,496,312),fill=255); clean=cv2.inpaint(C,np.array(m),9,cv2.INPAINT_TELEA); bl=cv2.GaussianBlur(clean,(0,0),9); a=cv2.GaussianBlur(np.array(m),(0,0),5)[...,None]/255.; clean=(clean*(1-a)+bl*a).astype(np.uint8)
DARK=(52,36,32)
def layer(f):
    S=3; l=Image.new("RGBA",(1050*S,900*S)); f(ImageDraw.Draw(l),S); return l.resize((1050,900),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
def el(d,S,x,y,rx,ry,c): d.ellipse([(x-rx)*S,(y-ry)*S,(x+rx)*S,(y+ry)*S],fill=c)
def arc(d,S,x,y,rx,ry,a,b,w,c):
    for t in np.linspace(np.radians(a),np.radians(b),160): el(d,S,x+rx*np.cos(t),y+ry*np.sin(t),w*(.55+.45*np.sin((t-np.radians(a))/np.radians(b-a)*np.pi)),w*(.55+.45*np.sin((t-np.radians(a))/np.radians(b-a)*np.pi)),c)
def kaget(d,S):
    for x in (262,607):
        el(d,S,x,137,68,54,(120,78,62,255)); el(d,S,x,138,65,51,(238,232,224,255)); el(d,S,x,136,41,42,DARK+(255,)); el(d,S,x,138,35,36,(92,60,46,255)); el(d,S,x,136,24,25,(34,24,22,255)); el(d,S,x-13,121,11,12,(255,255,255,255)); arc(d,S,x,140,70,58,190,350,7,DARK+(255,))
    el(d,S,432,292,25,30,(128,58,50,255)); el(d,S,432,294,20,25,(74,26,26,255)); el(d,S,432,308,13,9,(196,92,84,255))
def senang(d,S):
    for x in (262,607): arc(d,S,x,158,62,50,200,340,8,DARK+(255,))
    P=[(432+66*np.cos(t),272+52*np.sin(t)) for t in np.linspace(0,np.pi,60)]; P=[(x,y) for x,y in P]+[(432+66*np.cos(t),272+9*np.sin(t)) for t in np.linspace(np.pi,0,40)]
    d.polygon([(x*S,y*S) for x,y in P],fill=(92,32,30,255)); el(d,S,432,310,30,10,(205,98,90,255)); arc(d,S,432,272,66,9,0,180,4,(110,56,46,255)); arc(d,S,432,272,66,52,0,180,4,(140,70,58,255))
for n,f in (("kaget",kaget),("senang",senang)):
    c=Image.fromarray(clean).convert("RGBA"); c.alpha_composite(layer(f)); o=big.copy(); o.paste(c.convert("RGB"),(OX,OY)); o.save(os.path.join(M,f"tokoh_{n}.png")); c.convert("RGB").crop((0,0,900,450)).save(os.path.join(M,"..","..","renders",f"cek_{n}.png"))
