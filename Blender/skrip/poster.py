"""Poster kucing hilang berisi foto calico -> assets/model/poster_kucing.png"""
import os; from PIL import Image,ImageDraw,ImageFont,ImageFilter; import random
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F="C:/Windows/Fonts/"
def font(s): return ImageFont.truetype(next(F+n for n in("YuGothB.ttc","meiryob.ttc","msgothic.ttc") if os.path.exists(F+n)),s)
W,H=1000,1440; p=Image.new("RGB",(W,H),"#fbf5e4"); d=ImageDraw.Draw(p)
def mid(y,t,s,c,b=0): f=font(s); d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=c,stroke_width=b,stroke_fill=c)
d.rectangle((0,0,W,250),fill="#d8362c"); mid(28,"迷いねこ",170,"#fff8e6",3)
a=Image.open(os.path.join(R,"assets/konsep/kucing_duduk.png")).convert("RGB").resize((760,760),Image.LANCZOS); d.rectangle((108,288,892,1072),fill="#ffffff",outline="#c9bfa8",width=4); p.paste(a,(120,300))
mid(1096,"探しています",92,"#2a2320",2); mid(1212,"三毛猫・ふとっちょ・いつも不機嫌",50,"#4a403a"); d.rectangle((60,1300,W-60,1400),fill="#f2c230"); mid(1312,"TEL 000-1234-5678",68,"#2a2320",1)
r=random.Random(3); n=Image.effect_noise((W,H),14).convert("RGB"); p=Image.blend(p,n,.05); p.save(os.path.join(R,"assets/model/poster_kucing.png")); p.resize((500,720)).save(os.path.join(R,"renders/cek_a.jpg"))
