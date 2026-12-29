"""Trim sheet 2048: satu gambar dipakai bersama semua papan nama, poster, label. Semua desain buatan sendiri."""
import sys,random
from PIL import Image,ImageDraw,ImageFont
S=2048; im=Image.new("RGB",(S,S),"#ddd3bd"); d=ImageDraw.Draw(im); F=lambda s:ImageFont.truetype(r"C:\Windows\Fonts\YuGothB.ttc",s); r=random.Random(5)
def fit(box,t,fg,mx):
    s=mx
    while s>12:
        b=d.multiline_textbbox((0,0),t,font=F(s),spacing=s*.15,align="center")
        if b[2]-b[0]<(box[2]-box[0])*.86 and b[3]-b[1]<(box[3]-box[1])*.8: break
        s-=4
    d.multiline_text(((box[0]+box[2]-b[2]-b[0])/2,(box[1]+box[3]-b[3]-b[1])/2),t,font=F(s),fill=fg,spacing=s*.15,align="center")
signs=[("ラーメン 一番星","#c8281e","#ffe9b8"),("ゆうやけ湯","#23467e","#f6ead0"),("理容 さくら","#f0eadf","#b5304a"),("たばこ","#c63a2a","#fff6e2"),("金物 田中商店","#4d6b4a","#f2e7c4"),("うどん そば","#2d3a5c","#f2e7c4"),("ゆうひ書店","#d99a2b","#3a2418"),("のりば 夕日町","#e9e4d6","#1f5a8a")]
for i,(t,b,f) in enumerate(signs):
    x=(i%2)*1024; y=1024+(i//2)*256; d.rectangle((x,y,x+1023,y+255),fill=b); d.rectangle((x+14,y+14,x+1009,y+241),outline=f,width=6); fit((x,y,x+1024,y+256),t,f,170)
post=[("閉店\nありがとう","#efe6cf","#2b2b2b"),("夏祭り\n8.15","#e2572f","#fff1c9"),("迷い\nねこ","#f7f3e6","#333333"),("貸地","#f4c92c","#b3261c"),("氷","#e9f5fb","#c62d2d"),("とまれ","#c4261d","#ffffff"),("バス\n17:00","#1f5a8a","#ffffff"),("牛乳","#9ed0e6","#214a78")]
for i,(t,b,f) in enumerate(post): x=(i%8)*256; d.rectangle((x,512,x+255,1023),fill=b); d.rectangle((x+10,522,x+245,1013),outline=f,width=4); fit((x,512,x+256,1024),t,f,150)
for i in range(16): # label produk
    x=(i%8)*256; y=(i//8)*256; b=r.choice(["#d8262e","#f08a1c","#f2d21b","#2f9e52","#2a6fd0","#7a3fb0","#e86aa0"]); d.rectangle((x,y,x+255,y+255),fill=b); d.ellipse((x+38,y+38,x+217,y+217),fill="#fff6e0"); fit((x+50,y+60,x+206,y+196),r.choice(["茶","桃","水","力","柚","星","米","梅"]),b,130)
im.save(sys.argv[1],quality=93)
