"""Gambar 2D untuk antarmuka dan particle. python Alat/gambar.py"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import random,math
O='Assets/Gambar/'; K='C:/Windows/Fonts/YuGothB.ttc'; L='C:/Windows/Fonts/impact.ttf'; M,H,P=(214,22,34,255),(14,14,16,255),(255,255,255,255)
def baru(w,h): i=Image.new('RGBA',(w*2,h*2)); return i,ImageDraw.Draw(i)
def simpan(i,n): i.resize((i.width//2,i.height//2),Image.LANCZOS).save(O+n+'.png')
def potongan(im,teks,font,uk,x,y,seed,tinta=None):
    """Huruf bergaya potongan koran; balik lebar total."""
    random.seed(seed)
    for n,c in enumerate(teks):
        f=ImageFont.truetype(font,uk)
        if c==" ": x+=uk//3; continue
        w=int(f.getlength(c))+uk//4; h=int(uk*1.35); k=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(k); j=lambda:random.randint(0,uk//16); bg,fg=[(H,P),(P,H),(M,P)][n%3]
        d.polygon([(j(),j()),(w-j(),j()),(w-j(),h-j()),(j(),h-j())],fill=bg); d.text((w/2,h/2),c,font=f,fill=fg,anchor='mm')
        k=k.rotate(random.uniform(-6,6),expand=True,resample=Image.BICUBIC); im.alpha_composite(k,(int(x),int(y+random.randint(-uk//12,uk//12)))); x+=w+uk//20
    return x
i,d=baru(900,420); d.polygon([(40,120),(1500,30),(1760,420),(1600,760),(120,800),(0,430)],fill=H); d.polygon([(80,150),(1470,68),(1715,420),(1570,725),(150,762),(45,430)],fill=M); potongan(i,'ネコ探し',K,270,150,120,3); potongan(i,'FINDING NEKO',L,120,190,540,8); simpan(i,'judul')
# Satu bahasa bentuk: potongan miring hitam, bayangan merah. Terpilih = warnanya dibalik
def miring(n,w,h,a,b,isi=None,tepi=None):
    i,d=baru(w,h); W,T=w*2,h*2; k=min(W,T)
    d.polygon([(k*.09,T*.08),(W-k*.02,T*.03),(W-k*.10,T*.99),(k*.02,T*.94)],fill=b); q=[(k*.12,T*.03),(W-4,T*.09),(W-k*.08,T*.88),(k*.05,T*.84)]; d.polygon(q,fill=a)
    if tepi: d.line(q+q[:2],fill=tepi,width=10,joint='curve')
    if isi: isi(d,W,T)
    simpan(i,n)
miring('persona',256,128,H,M); miring('tombol',420,96,H,M); miring('tombol_pilih',420,96,M,H,tepi=P)
i,d=baru(420,280); d.polygon([(26,26),(832,8),(800,556),(4,540)],fill=M); d.polygon([(34,8),(836,26),(806,536),(16,520)],fill=H); simpan(i,'buku')   # merahnya tipis: tingginya mengikuti isi
C=(250,243,224,255)
def pita(g): return lambda d,W,T: d.polygon([(W*.015,T*.66),(W*.99,T*.70),(W*.94,T*.93),(W*.05,T*.90)],fill=g)
miring('kartu',330,400,C,M,pita(H),H); miring('kartu_pilih',330,400,(255,214,92,255),H,pita(M),H); miring('slot',128,128,C,M,None,H)
for n,t,f,uk in (('judul_jeda','JEDA',L,150),('judul_toko','BELI UMPAN',L,130),('judul_buku','PETUNJUK',L,84)):
    i,d=baru(900,160); potongan(i,t,f,uk,40,40,5); i=i.crop(i.getbbox()); simpan(i,n)
i,d=baru(256,256); q=[(256,30),(470,300),(330,270),(330,480),(182,480),(182,270),(42,300)]; d.polygon(q,fill=M); d.line(q+q[:2],fill=P,width=26,joint='curve'); simpan(i,'panah')
i,d=baru(256,256); bentuk=[(150,240,362,440)]+[(x-46,y-60,x+46,y+60) for x,y in ((110,220),(205,120),(310,120),(405,220))]
for m,g in ((16,(70,48,34,255)),(0,(255,250,238,255))): [d.ellipse((a-m,b-m,c+m,e+m),fill=g) for a,b,c,e in bentuk]   # terang bergaris tepi, supaya terbaca di trotoar gelap
simpan(i,'jejak')
i,d=baru(64,64); d.polygon([(64,4),(110,50),(104,96),(74,122),(64,104),(54,122),(24,96),(18,50)],fill=(255,196,212,255)); i=i.filter(ImageFilter.GaussianBlur(3)); simpan(i,'kelopak')
i,d=baru(64,64); [d.ellipse((64-r,64-r,64+r,64+r),fill=(236,226,208,int(200*(1-r/62)**1.2))) for r in range(62,0,-2)]; simpan(i,'debu')
i,d=baru(512,360); d.polygon([(20,30),(1000,10),(1010,690),(12,705)],fill=(250,244,226,255)); f=ImageFont.truetype(K,74); d.text((60,60),'猫を見た！',font=f,fill=M); f=ImageFont.truetype(K,50); [d.text((60,190+n*84),t,font=f,fill=H) for n,t in enumerate(('ピンクのバンの','そばで寝てたよ。','そっと近づいてね。'))]; d.text((960,600),'店主より',font=f,fill=(90,80,70,255),anchor='ra'); simpan(i,'catatan')
# Kardus: serat, lakban, label. Bulu: gumpalan helai calico
random.seed(4); i,d=baru(512,512); d.rectangle((0,0,1024,1024),fill=(190,140,88,255))
for y in range(0,1024,8): a=random.randint(-9,9); d.rectangle((0,y,1024,y+7),fill=(190+a,140+a,88+a,255))
for _ in range(500): x,y=random.randint(0,1024),random.randint(0,1024); a=random.randint(-22,16); d.line((x,y,x+random.randint(8,60),y),fill=(188+a,138+a,86+a,255),width=2)
d.rectangle((0,0,1023,1023),outline=(128,88,50,255),width=16); d.line((0,512,1024,512),fill=(112,76,42,255),width=5)
d.rectangle((0,448,1024,576),fill=(222,192,140,255)); d.line((0,448,1024,448),fill=(168,130,82,255),width=4); d.line((0,576,1024,576),fill=(168,130,82,255),width=4); d.line((0,512,1024,512),fill=(204,172,120,255),width=4)
d.rectangle((610,640,950,900),fill=(246,242,232,255),outline=(120,110,100,255),width=4); f=ImageFont.truetype(K,76); d.text((780,700),'みかん',font=f,fill=M,anchor='mm')
x=640
while x<920: w=random.choice((4,7,12)); d.rectangle((x,770,x+w,870),fill=H); x+=w+random.choice((5,8,12))
d.text((230,790),'取扱注意',font=ImageFont.truetype(K,84),fill=(150,40,30,255),anchor='mm'); d.rectangle((40,725,420,855),outline=(150,40,30,255),width=8); simpan(i,'kardus')
i,d=baru(512,512); W=((238,140,52),(250,244,232),(46,38,36),(214,112,36),(255,250,240))
for n in range(1500):
    a=random.uniform(0,6.283); r=random.uniform(0,150); x,y=512+math.cos(a)*r*1.3,560+math.sin(a)*r*.8; b=a+random.uniform(-1.1,1.1); l=random.uniform(90,270); c=random.uniform(-1.8,1.8); g=W[int((a/6.283*3+random.uniform(-.25,.25))%3)] if random.random()<.8 else random.choice(W); t=random.randint(-14,10); p=[]
    for q in range(13): p.append((x,y)); b+=c/12; x+=math.cos(b)*l/12; y+=math.sin(b)*l/12
    d.line(p,fill=tuple(max(0,min(255,v+t)) for v in g)+(255,),width=random.choice((3,4,5)),joint='curve')
simpan(i,'bulu')
i,d=baru(256,256); t=[(256+15.2*16*math.sin(a/50*math.pi)**3,236-15.2*(13*math.cos(a/50*math.pi)-5*math.cos(a/25*math.pi)-2*math.cos(3*a/50*math.pi)-math.cos(4*a/50*math.pi))) for a in range(100)]; d.polygon(t,fill=P); d.line(t+t[:2],fill=H,width=34,joint='curve'); d.polygon([(256+(x-256)*.8,240+(y-240)*.8) for x,y in t],fill=M); simpan(i,'hati')
i,d=baru(256,256); d.line(t+t[:2],fill=(150,150,158,255),width=34,joint='curve'); simpan(i,'hati_kosong')
c=Image.new('RGB',(1500,900),(120,150,170)); x=y=0
for n in ('judul','tombol','persona','tombol_pilih','kartu','kartu_pilih','slot','buku','judul_jeda','judul_toko','judul_buku','panah','jejak','kelopak','debu','catatan','kardus','bulu'):
    k=Image.open(O+n+'.png'); k.thumbnail((720,300)); 
    if x+k.width>1500: x=0; y+=300
    c.paste(k,(x,y),k); x+=k.width+20
c.save('Logs/gambar.jpg')
