"""Atlas kemasan & poster isi Lawson -> Assets/Model/toko.png (8x8 petak, petak 0-39 kemasan 256px, baris 5-7 besar). python Alat/toko.py"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter; import random,math
F=lambda u,f='YuGothB.ttc': ImageFont.truetype('C:/Windows/Fonts/'+f,u); random.seed(5); S=256; A=Image.new('RGB',(2048,2048),(235,235,230)); 
W=['#d62a2f','#f08a1c','#f2c81b','#2f9e52','#2a6fd0','#7a3fa0','#e86aa0','#12385f','#8a4a22','#1a1a1c','#f4efe2','#19a7a0']
def teks(d,x,y,t,u,w,g=None): d.text((x,y),t,font=F(u),fill=w,anchor='mm',stroke_width=0 if not g else max(3,u//12),stroke_fill=g)
def tegak(d,x,y,t,u,w,g=None): [teks(d,x,y+i*u*1.05,c,u,w,g) for i,c in enumerate(t)]
def petak(n,gambar):
    i=Image.new('RGB',(S,S)); gambar(i,ImageDraw.Draw(i)); A.paste(i,(n%8*S,n//8*S))
def camilan(nama,a,b,isi):
    def g(i,d):
        d.rectangle((0,0,S,S),fill=a); d.ellipse((-40,120,300,330),fill=b); d.rectangle((0,0,S,16),fill=b); d.rectangle((0,S-12,S,S),fill=a)
        for _ in range(9): x,y=random.randint(40,216),random.randint(165,225); r=random.randint(16,26); d.ellipse((x-r,y-r*.75,x+r,y+r*.75),fill=isi,outline='#7a4a18',width=2)
        teks(d,128,78,nama,72 if len(nama)<4 else 54,'#ffffff','#1a1a1c'); teks(d,128,132,'新発売' if random.random()<.4 else 'サクサク',26,'#ffffff')
        d.line((22,30,22,226),fill='#ffffff',width=3)
    return g
C=[('ポテト',0,2,'#f3cf6a'),('えびせん',6,10,'#f0a080'),('チョコ',8,1,'#5a2f16'),('グミ',3,2,'#e8384f'),('カレー',1,2,'#c07a28'),('せんべい',7,10,'#d79a4a'),('のり塩',3,10,'#e8d27a'),('キャラメル',2,8,'#c98a3a'),('クッキー',4,10,'#d9a860'),('まめ',11,2,'#7cae3a'),('わさび',3,10,'#b8d070'),('ドーナツ',6,2,'#a8683a')]
for n,(t,a,b,c) in enumerate(C): petak(n,camilan(t,W[a],W[b],c))
def cup(nama,a,b):
    def g(i,d):
        d.rectangle((0,0,S,S),fill='#f6f3ea'); d.rectangle((0,0,S,40),fill=b); d.rectangle((0,206,S,S),fill=b)
        for x in range(0,S,128): d.polygon([(x,60),(x+128,60),(x+108,190),(x+20,190)],fill=a); teks(d,x+64,126,nama,40,'#ffffff','#1a1a1c')
    return g
for n,(t,a,b) in enumerate([('醤油',0,2),('味噌',1,0),('塩',4,11),('豚骨',9,2)]): petak(12+n,cup(t,W[a],W[b]))
def botol(nama,a,b,isi):
    def g(i,d):
        d.rectangle((0,0,S,S),fill=isi); d.rectangle((0,70,S,190),fill=a); d.rectangle((0,70,S,80),fill=b); d.rectangle((0,180,S,190),fill=b)
        for x in (64,192): tegak(d,x,130-(len(nama)-1)*21,nama,40,'#ffffff','#14202c')
    return g
for n,(t,a,b,c) in enumerate([('お茶',3,2,'#8fae3a'),('水',4,10,'#cfe6ef'),('珈琲',8,2,'#3a2112'),('麦茶',1,10,'#a8622a'),('苺',6,10,'#f3b7c6'),('牛乳',4,10,'#f7f7f2'),('桃',6,2,'#f7cdb8'),('緑茶',3,10,'#b9c65a')]): petak(16+n,botol(t,W[a],W[b],c))
def onigiri(nama,w):
    def g(i,d):
        d.rectangle((0,0,S,S),fill='#f7f6f0'); d.rectangle((62,110,194,S),fill='#16211a'); d.rectangle((0,0,S,34),fill=w); d.polygon([(118,34),(138,34),(138,S),(118,S)],fill=w); d.rounded_rectangle((40,52,216,118),14,fill=w); teks(d,128,84,nama,50,'#ffffff')
    return g
for n,(t,a) in enumerate([('鮭',1),('梅',0),('ツナ',4),('昆布',3)]): petak(24+n,onigiri(t,W[a]))
def bento(i,d):
    d.rectangle((0,0,S,S),fill='#1c1614'); d.rectangle((14,14,150,242),fill='#f8f6ee'); [d.ellipse((x,y,x+7,y+4),fill='#2a2320') for x,y in [(random.randint(24,136),random.randint(30,220)) for _ in range(40)]]; d.ellipse((66,112,98,144),fill='#d6303a'); d.rectangle((162,14,242,100),fill='#c98434'); [d.line((168,y,236,y+10),fill='#8a5420',width=4) for y in range(24,96,16)]; d.rectangle((162,112,242,170),fill='#f4c93a'); d.rectangle((162,182,242,242),fill='#4f9a3c')
petak(28,bento)
def roti(i,d): d.rectangle((0,0,S,S),fill='#f3e3bf'); d.ellipse((30,60,226,200),fill='#c8813a',outline='#8a5420',width=5); [d.arc((60+k*34,70,110+k*34,190),200,340,fill='#e9b872',width=7) for k in range(4)]; d.rectangle((0,206,S,S),fill=W[0]); teks(d,128,230,'メロンパン',34,'#ffffff')
petak(29,roti)
def majalah(j,a,b,sub):
    def g(i,d):
        d.rectangle((0,0,S,S),fill=a); d.ellipse((60,90,210,270),fill=b); d.ellipse((95,70,175,155),fill='#f1cfae'); d.pieslice((85,55,185,150),180,360,fill='#3a2a22'); teks(d,128,34,j,46,'#ffffff','#1a1a1c'); tegak(d,28,96,sub,26,'#ffffff')
    return g
for n,(j,a,b,t) in enumerate([('ねこ通信',6,2,'特集三毛猫'),('旅日和',4,3,'春の京都'),('料理',1,0,'簡単弁当'),('週刊車',9,0,'新型軽'),('音楽',5,6,'夏の歌'),('園芸',3,2,'朝顔')]): petak(30+n,majalah(j,W[a],W[b],t))
def polos(w): return lambda i,d: d.rectangle((0,0,S,S),fill=w)
petak(36,polos('#f2f2ee')); petak(37,polos('#2a63c0')); petak(38,polos('#8b9096'))
def harga(i,d): d.rectangle((0,0,S,S),fill='#f7f7f3'); [ (d.rectangle((x+6,40,x+76,216),fill='#ffffff',outline='#d0d0cc',width=2),d.rectangle((x+6,40,x+76,84),fill=W[0] if x%3 else W[4]),teks(d,x+41,140,random.choice(['98','108','128','158']),32,'#1a1a1c')) for x in range(0,250,85)]
petak(39,harga)
# poster besar 512x683: tiga di baris 5-7, layar kasir & stiker pintu di sisa
def poster(x,g): i=Image.new('RGB',(512,768)); g(i,ImageDraw.Draw(i)); A.paste(i,(x,1280))
def p1(i,d):
    d.rectangle((0,0,512,768),fill=W[0]); d.ellipse((-60,190,572,700),fill=W[2]); d.polygon([(256,235),(440,560),(72,560)],fill='#fbfaf4'); d.line([(256,235),(440,560),(72,560),(256,235)],fill='#fbfaf4',width=50,joint='curve'); d.rectangle((190,430,322,590),fill='#16211a'); teks(d,256,95,'おにぎり',104,'#ffffff','#5c0d10'); teks(d,256,680,'全品100円',92,'#ffffff','#5c0d10')
def p2(i,d):
    d.rectangle((0,0,512,768),fill='#0f2f55'); d.polygon([(150,250),(362,250),(330,610),(182,610)],fill='#4a2a16'); d.polygon([(142,230),(370,230),(366,262),(146,262)],fill='#e9f3f8'); [d.rounded_rectangle((x,y,x+62,y+58),10,fill='#a87a55',outline='#e9d8c4',width=3) for x,y in ((175,290),(255,310),(205,365),(275,390))]; d.line((300,150,270,420),fill='#f4f4f0',width=14); teks(d,256,95,'アイス珈琲',84,'#ffffff'); teks(d,256,690,'挽きたて',80,W[2])
def p3(i,d):
    d.rectangle((0,0,512,768),fill=W[2]); random.seed(2); d.polygon([(130,420),(382,420),(350,640),(162,640)],fill=W[0]); 
    for x,y in ((190,400),(255,370),(320,400),(220,340),(290,335),(256,300)): d.ellipse((x-52,y-42,x+52,y+42),fill='#b5651d',outline='#7a3d0e',width=4); d.ellipse((x-30,y-26,x+6,y-4),fill='#dd9440')
    teks(d,256,110,'からあげ',108,W[0],'#ffffff'); teks(d,256,705,'揚げたて!',84,W[0],'#ffffff')
for x,g in ((0,p1),(512,p2),(1024,p3)): poster(x,g)
i=Image.new('RGB',(512,384),'#12385f'); d=ImageDraw.Draw(i); d.rectangle((0,0,512,70),fill='#ffffff'); teks(d,256,36,'レジ  いらっしゃいませ',38,'#12385f'); [d.rounded_rectangle((20+k%3*162,92+k//3*140,166+k%3*162,214+k//3*140),12,fill=W[[1,3,0,4,2,6][k]]) for k in range(6)]; A.paste(i,(1536,1280))
i=Image.new('RGB',(512,384),'#ffffff'); d=ImageDraw.Draw(i); d.rounded_rectangle((16,16,496,368),40,fill=W[3]); teks(d,256,130,'自動ドア',104,'#ffffff'); teks(d,256,280,'AUTO',88,'#ffffff'); A.paste(i,(1536,1664))
A.save('Assets/Model/toko.png'); A.resize((1000,1000)).save('Logs/toko_atlas.jpg')
