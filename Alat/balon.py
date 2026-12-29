"""Gambar balon kata (PNG transparan). python Alat/balon.py"""
from PIL import Image,ImageDraw,ImageFont
import random,math
F='C:/Windows/Fonts/YuGothB.ttc'
def balon(teks,n,seed):
    random.seed(seed); W,H=1024,768; im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); cx,cy=W/2,H/2; N=17
    sud=[(i+random.uniform(-.28,.28))/N*2*math.pi for i in range(N)]; luar=[random.uniform(.86,1) for _ in range(N)]
    for sk,w in ((1,(12,12,14,255)),(.93,(255,255,255,255)),(.85,(214,22,34,255))):   # hitam, putih, merah
        q=[]
        for i in range(N):
            a=sud[i]; b=(a+(sud[(i+1)%N]+(2*math.pi if i==N-1 else 0)))/2
            q+=[(cx+math.cos(a)*490*luar[i]*sk,cy+math.sin(a)*365*luar[i]*sk),(cx+math.cos(b)*375*sk,cy+math.sin(b)*270*sk)]
        d.polygon(q,fill=w)
    lb=[215,215,125,125]; x=cx-sum(lb)/2   # tanda baca lebih sempit dari kana
    for i,c in enumerate(teks):   # tiap huruf jadi potongan kertas miring
        w=lb[i]; h=random.randint(235,265); g=i%2==0; k=Image.new('RGBA',(w+6,h)); e=ImageDraw.Draw(k); j=lambda:random.randint(0,9); hit,put=(14,14,16,255),(255,255,255,255)
        e.polygon([(j(),j()),(w+6-j(),j()),(w+6-j(),h-j()),(j(),h-j())],fill=hit if g else put)
        e.text(((w+6)/2,h/2),c,font=ImageFont.truetype(F,178),fill=put if g else hit,anchor='mm',stroke_width=4,stroke_fill=put if g else hit)
        k=k.rotate(random.uniform(-7,7),expand=True,resample=Image.BICUBIC); im.alpha_composite(k,(int(x+w/2-k.width/2),int(cy-k.height/2+random.randint(-22,22)))); x+=w
    im.save(f'Assets/Gambar/{n}.png'); return im
if __name__=='__main__':
    ims=[balon('ネコ？！','balon_neko',4),balon('ネコ！！','balon_ketemu',9),balon('ニャー！','balon_nya',6),balon('フン！！','balon_huh',12)]
    c=Image.new('RGB',(1500,1115),(120,150,170)); [c.paste(i.resize((740,555)),(k%2*750,k//2*560),i.resize((740,555))) for k,i in enumerate(ims)]; c.save('Logs/balon.jpg')
