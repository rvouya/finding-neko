"""Distrik baru + optimasi aset: batching, LOD, billboard impostor, trim sheet."""
from lib import *
import random, numpy as np
from props import *
import props   # setelah '*': props.py punya fungsi bernama props()
def trim(kind,i,w,h,loc,parent=None,rot=(0,0,0)):
    """Panel yang mengambil potongan trim sheet. kind: sign(0-7) poster(0-7) label(0-15)."""
    u,v,a,b=((i%2)*.5,.375-(i//2)*.125,.5,.125) if kind=="sign" else (i*.125,.5,.125,.25) if kind=="poster" else ((i%8)*.125,.875-(i//8)*.125,.125,.125)
    m=bpy.data.materials.get("trim_sheet")
    if not m:
        m=bpy.data.materials.new("trim_sheet"); m.use_nodes=True; N=m.node_tree.nodes; b_=next(n for n in N if n.type=="BSDF_PRINCIPLED"); t=N.new("ShaderNodeTexImage"); t.image=img(os.path.join(TEX,"trim_sheet.jpg")); m.node_tree.links.new(t.outputs[0],b_.inputs["Base Color"]); b_.inputs["Roughness"].default_value=.55
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new(p) for p in ((-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2))]); o=from_bm("trim",bm,m,parent,loc=loc,rot=rot)
    for l,(p,q) in zip(o.data.uv_layers["UVMap"].data,((u,v),(u+a,v),(u+a,v+b),(u,v+b))): l.uv=(p+(.002 if p==u else -.002),q+(.002 if q==v else -.002))
    return o
def lantern(x,y,z,c="#e2402c"):
    m=mat("lampion"+c,c,rough=.7,grunge=.1,emit=1.1); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=20,radius=.17)
    for v in bm.verts: k=1+.05*math.cos(v.co.z*95); v.co=Vector((v.co.x*k,v.co.y*k,v.co.z*1.25))
    from_bm("lampion",bm,m,loc=(x,y,z)); [cyl("lampion_t",.085,.04,(x,y,z+s*.21),props.black,bev=.008,n=24) for s in (-1,1)]
def noren(x,y,z,w,h,c,t=None):
    m=mat("noren"+c,c,tex="denim_fabric_03",size=.7,tint=1,grunge=.15); n=max(2,int(w/.38)); tube("noren_t",[(x-w/2-.1,y,z),(x+w/2+.1,y,z)],.018,props.wood2)
    for k in range(n):
        bm=bmesh.new(); W=w/n-.02; V=[[bm.verts.new((x-w/2+w*k/n+W*i/6,y+.03*math.sin(i*1.1+k*2)*(j/6),z-h*j/6)) for i in range(7)] for j in range(7)]; [bm.faces.new((V[j][i],V[j][i+1],V[j+1][i+1],V[j+1][i])) for i in range(6) for j in range(6)]; from_bm("noren",bm,m)
        if t and k<len(t): text("noren_teks",t[k],W*.75,(x-w/2+w*(k+.5)/n,y-.045,z-h*.45),props.cream)
def shop(name,wall,sign,W=4.4,H=4.7,tex="painted_plaster_wall",kind="ramen",roof="#4b5563"):
    use(name,props.LIB); M(); D=4.2; w=mat("w"+wall+tex,wall,tex=tex,size=2.2,tint=.95,grunge=.5); rf=mat("r"+roof,roof,rough=.5,grunge=.45); box("dinding",(W,D,H),(0,D/2,H/2),w,.03,3)
    box("parapet",(W+.12,D+.1,.14),(0,D/2,H),props.concrete,.03,3); box("papan",(W*.86,.12,.74),(0,-.08,3.05),props.wood2,.02,3); trim("sign",sign,W*.82,.66,(0,-.145,3.05)); [window(x,4.0,.95,.75,-.01,props.white,2,1) for x in (-W*.24,W*.24)]
    if kind in("ramen","toko"):
        prism("tenda",[(-W/2,2.55),(W/2,2.55),(W/2,2.62),(-W/2,2.62)],-.8,0,rf,.02); xdoor(W*.2,1.0,2.05,-.03); window(-W*.2,1.45,1.6,1.05,-.02,props.wood2,3,2)
    if kind=="ramen": noren(W*.2,-.2,2.2,1.25,.55,"#b9321f","ラメン"); [lantern(x,-.55,2.2) for x in (-W*.42,-W*.2,W*.44)]; trim("poster",4,.36,.6,(-W*.42,-.03,1.4)); box("bangku",(1.2,.32,.42),(-W*.22,-.55,.21),props.wood,.03,3); ac(-W*.42,-.3,0)
    if kind=="toko":
        for q in range(3): box("rak_l",(1.7,.42,.05),(-W*.2,-.5+.1*q,.35+.3*q),props.wood,.01,2); [box("peti",(.36,.32,.16),(-W*.2-.6+.4*k,-.5+.1*q,.46+.3*q),mat("prod"+c,c,rough=.5,grunge=.2),.02,3) for k,c in enumerate(R.sample(["#d8262e","#f08a1c","#f2d21b","#2f9e52","#e86aa0"],4))]
        [trim("label",R.randrange(16),.22,.22,(-W*.2-.6+.4*k,-.665,.46)) for k in range(4)]; trim("poster",7,.4,.75,(W*.45,-.02,1.5))
    if kind=="barber":
        window(-W*.18,1.5,1.9,1.5,-.02,props.white,2,1,"#cfe0e4"); xdoor(W*.27,.95,2.05,-.03); p=mat("barber","#f3f1ea",rough=.25,coat=1,grunge=.1); cyl("tiang_b",.11,.9,(W*.45,-.2,1.9),p,bev=.01)
        for c,o in (("#c8283a",0),("#2a52a8",math.pi)): tube("spiral",[(W*.45+.112*math.cos(a*.42+o),-.2+.112*math.sin(a*.42+o),1.47+.86*a/60) for a in range(61)],.02,mat("sp"+c,c,rough=.25,coat=1,grunge=0),res=2)
        [cyl("tiang_t",.13,.08,(W*.45,-.2,z),props.iron,bev=.02) for z in (1.42,2.38)]
    if kind=="tutup":
        ro=mat("rolling_tua","#8d958f",tex="rusty_painted_metal",size=2.2,tint=.85,grunge=.6); box("rolling",(W*.78,.08,2.35),(0,-.02,1.2),ro,.01,2); [box("bilah",(W*.76,.03,.018),(0,-.07,.1+.115*k),ro,.006,2) for k in range(20)]; trim("poster",0,.5,.8,(.3,-.092,1.5),rot=(0,.05,0)); trim("poster",1,.42,.66,(-1.0,-.092,1.35),rot=(0,-.08,0)); ivy([(-W*.46,-.06,0),(-W*.44,-.06,1.6),(-W*.4,-.06,3.2),(-W*.1,-.06,3.9)],420,.4,.14)
    cyl("talang",.05,H,(W/2-.1,-.07,H/2),props.iron); pot(-W*.47,-.35,sign+40,.8)
def sento():
    use("BGN_sento",props.LIB); M(); W,D=8.6,6; w=mat("sento_putih","#efe6d3",tex="plastered_wall_04",size=2.5,tint=.9,grunge=.4); r=mat("genteng_abu","#46566b",rough=.4,grunge=.4); box("dinding",(W,D,3.3),(0,D/2,1.65),w,.02,2); box("kayu_bawah",(W+.04,.08,1.1),(0,-.02,.55),props.wood,.02,2)
    def roof(cx,cy,z,hw,hd,h,flip=True): # gevel lengkung karahafu menghadap depan
        n=28; P=[(cx+hw*(2*i/n-1),z+h*(.5+.5*math.cos(math.pi*(2*i/n-1)))**1.15+.12*abs(2*i/n-1)**6) for i in range(n+1)]; prism("atap",P+[(x,q-.14) for x,q in P[::-1]],cy-hd,cy+hd,r,.02); [tube("genteng",[(x,cy-hd-.03,q+.03),(x,cy+hd,q+.03)],.05,r,res=2) for x,q in P[::1]]; prism("gevel",P,cy-hd+.25,cy+hd-.1,w)
    roof(0,D/2,3.25,W/2+.5,D/2+.45,1.9); roof(0,-.75,2.75,1.9,.95,.75); [cyl("tiang",.1,2.8,(s*1.5,-1.45,1.4),props.wood,bev=.015) for s in (-1,1)]
    noren(0,-.25,2.45,2.3,.85,"#23467e","ゆうやけ湯"); trim("sign",1,2.6,.55,(0,-1.52,2.62)); xdoor(-.62,1.05,2.1,-.04); xdoor(.62,1.05,2.1,-.04); [window(s*3,2.2,1.5,.9,-.02,props.wood2,4,2) for s in (-1,1)]
    ch=mat("cerobong","#c7bba6",tex="yellow_brick",size=1.8,tint=.7,grunge=.5); cyl("cerobong",.55,11,(2.6,D+1.2,5.5),ch,bev=.03,r2=.38); [cyl("cerobong_g",.47,.12,(2.6,D+1.2,z),props.iron) for z in (6.5,8.6)]; [lantern(s*1.15,-1.6,2.25,"#f0dfae") for s in (-1,1)]; [pot(x,-.4,60+int(x),.9) for x in (-3.9,3.9)]
def torii():
    use("BGN_kuil",props.LIB); M(); v=mat("torii_merah","#d8402a",tex="brown_planks_03",size=2,tint=1,rough=.5,grunge=.35); st=mat("batu","#a39f92",tex="concrete_wall_008",size=2,tint=.8,grunge=.6)
    for s in (-1,1): cyl("tiang",.2,4.2,(s*1.7,0,2.1),v,bev=.02,r2=.17,rot=(0,-s*.035,0)); cyl("kaki",.27,.35,(s*1.76,0,.17),props.black,bev=.03)
    box("nuki",(4.4,.18,.28),(0,0,3.25),v,.02,3); n=20; P=[(-2.75+5.5*i/n,4.15+.3*abs(2*i/n-1)**2.4) for i in range(n+1)]; prism("kasagi",P+[(x,z+.3) for x,z in P[::-1]],-.22,.22,v,.02); prism("kasagi_h",[(x*1.02,z+.3) for x,z in P]+[(x*1.02,z+.42) for x,z in P[::-1]],-.28,.28,props.black,.015); box("gakuzuka",(.4,.14,.55),(0,-.05,3.75),props.wood2,.02,2)
    tube("shimenawa",[(-1.6+3.2*k/16,-.18,3.08-.28*math.sin(math.pi*k/16)) for k in range(17)],.065,mat("tali","#d9c48a",rough=.9,grunge=.3)); [poly("shide",[(x+a*.09,-.2,2.72-.02*abs(k)+b) for a,b in ((0,0),(1,-.02),(.6,-.2),(1.5,-.2),(.7,-.42),(.5,-.24),(-.3,-.22))],props.white) for k,x in enumerate((-1,-.35,.3,.95))]
    for k in range(14): box("tangga",(3.0,.42,.17),(0,1.2+.4*k,.085+.17*k),st,.02,2)
    for s in (-1,1): # lentera batu
        for z,a,h in ((.1,.6,.2),(.6,.24,.8),(1.08,.5,.12),(1.3,.36,.32),(1.55,.68,.14),(1.68,.26,.14)): box("toro",(a,a,h),(s*2.6,-.4,z),st,.03,3)
        box("toro_api",(.2,.38,.18),(s*2.6,-.4,1.3),mat("lampu_hangat"),.01,1)
def crossing():
    use("BGN_rel",props.LIB); M(); by=mat("kuning_hitam","#f3c21c",rough=.4,coat=.4,grunge=.35); rl=mat("rel","#c3c6ca",rough=.42,metal=.35,grunge=.35); red=mat("lampu_palang","#ff3326",rough=.2,grunge=0,emit=4)
    R=__import__("random").Random(9); dk=mat("alur_rel","#2a2725",rough=.9,grunge=.3); kr=mat("kerikil","#93897c",tex="concrete_wall_008",size=.7,tint=.8,grunge=.5)
    for y0,y1,z in ((-30,-5.7,.06),(-5.7,-3.42,.143),(-3.42,2.42,.006),(2.42,5.15,.143),(5.15,42,.06)):   # tanah | trotoar | jalan | trotoar | tanah
        c,l=(y0+y1)/2,y1-y0; tepi=l>8
        if tepi:
            box("balas",(2.7,l,.1),(0,c,z-.05),kr,0); [box("bantalan",(1.9,.22,.07),(R.uniform(-.03,.03),y0+.3+.6*k,z+.02),props.wood2,.01,2) for k in range(int(l/.6))]
            bm=bmesh.new()
            for _ in range(int(l*34)): q=R.uniform(.022,.05); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1,matrix=Matrix.Translation((R.uniform(-1.35,1.35),R.uniform(y0,y1),z+.01))@Matrix.Rotation(R.uniform(0,6),4,'Z')@Matrix.Diagonal((q*1.3,q,q*.8,1)))
            from_bm("batu",bm,kr)
        else: [box("pelat",(w,l/n-.02,.02),(x,y0+l/n*(k+.5),z+.006),props.concrete,.004,2) for n in (max(1,round(l/1.4)),) for k in range(n) for x,w in ((0,.88),(-.98,.68),(.98,.68))]; box("alur",(2.6,l,.012),(0,c,z),dk,0)
        for x in (-.55,.55): box("rel",(.075,l,.07),(x,c,z+(.085 if tepi else .012)),rl,.012,3)
    for x,y in ((-2.2,2.75),(2.2,-3.7)):
        cyl("tiang",.07,3.4,(x,y,1.7),by,n=28); [cyl("belang",.072,.24,(x,y,.3+.48*k),props.black,bev=0,n=28) for k in range(7)]; [box("silang",(1.15,.03,.16),(x,y-.09,3.15),by,.01,2,rot=(0,s*.6,0)) for s in (-1,1)]
        for s in (-1,1): cyl("lampu_b",.17,.05,(x+s*.27,y-.1,2.45),props.black,'Y',.01,36); cyl("lampu",.1,.09,(x+s*.27,y-.12,2.45),red if s<0 else mat("lampu_mati","#4a1512",rough=.2,coat=1,grunge=0),'Y',.02,32)
        box("kotak",(.36,.34,.8),(x+.4,y,.5),by,.03,4); tube("palang",[(x+.4,y,.95),(x+.55,y,5.6)],.045,by); [tube("palang_h",[(x+.4+.15*k/8,y,.95+4.65*k/8),(x+.4+.15*(k+.45)/8,y,.95+4.65*(k+.45)/8)],.047,props.black) for k in range(8)]
def busstop():
    use("PR_halte",props.LIB); M(); [cyl("t",.05,2.3,(x,y,1.15),props.wood2) for x in (-1.3,1.3) for y in (0,1.1)]; box("dinding",(2.7,.05,1.7),(0,1.12,1.25),props.wood,.01,2); rf=mat("seng","#3f7f7a",tex="rusty_painted_metal",size=2,tint=.9,grunge=.5); box("atap",(3.2,1.9,.07),(0,.5,2.42),rf,.01,2,rot=(.12,0,0)); box("bangku",(2.1,.38,.06),(0,.8,.48),props.wood,.015,3); [box("bk",(.07,.34,.46),(x,.8,.23),props.wood2) for x in (-.8,.8)]; trim("poster",1,.45,.8,(-.7,1.085,1.45)); trim("poster",2,.4,.7,(.5,1.085,1.4)); cyl("rt",.03,2.2,(1.9,-.2,1.1),props.white); cyl("rb",.26,.03,(1.9,-.23,2.2),mat("rambu_biru"),'Y',.004,40); trim("poster",6,.36,.6,(1.9,-.24,1.65))
def lot():
    use("PR_lahan",props.LIB); M(); trim("poster",3,.8,1.2,(-2.9,-.03,1.35)); [cyl("t",.04,2,(x,0,1),props.wood) for x in (-3.25,-2.55)]; [tube("kawat",[(-4.6,.1,z),(-3.3,.1,z)],.008,props.iron) for z in (.5,.9)]
def misc():
    use("PR_sepeda",props.LIB); M(); c=mat("sepeda","#3f9a8c",rough=.3,coat=1,grunge=.3); bl=mat("ban","#20232b",rough=.85,grunge=.4,dirt="#6b5b50")
    for x in (-.52,.52): tube("roda",[(x+.32*math.cos(a),0,.34+.32*math.sin(a)) for a in [i*math.tau/36 for i in range(36)]],.022,bl,True); [tube("jari",[(x,0,.34),(x+.31*math.cos(a),0,.34+.31*math.sin(a))],.003,props.iron,res=1) for a in [i*math.tau/14 for i in range(14)]]
    [tube("rangka",p,.018,c) for p in ([(-.52,0,.34),(-.08,0,.32),(-.2,0,.8)],[(-.08,0,.32),(.36,0,.76),(-.16,0,.7)],[(.52,0,.34),(.36,0,.76),(.33,0,.98)],[(-.52,0,.34),(-.16,0,.66)])]; tube("stang",[(.2,-.24,1.0),(.33,-.1,1.0),(.33,.1,1.0),(.2,.24,1.0)],.014,props.iron,smooth=True); box("sadel",(.26,.15,.07),(-.21,0,.85),props.black,.03,4); box("keranjang",(.28,.34,.22),(.55,0,.88),props.wood,.02,3)
    use("PR_payung",props.LIB); n=16; bm=bmesh.new(); V=[[bm.verts.new((q*.48*math.cos(k*math.tau/n)*(1-.05*(k%2)),q*.48*math.sin(k*math.tau/n)*(1-.05*(k%2)),.27*(1-q*q))) for k in range(n)] for q in (.05,.4,.75,1)]; [bm.faces.new((a[k],a[(k+1)%n],b[(k+1)%n],b[k])) for a,b in zip(V,V[1:]) for k in range(n)]; o=from_bm("payung",bm,mat("payung_merah","#d8343a",rough=.4,coat=.4,grunge=.1),loc=(0,0,.5)); o.modifiers.new("s","SOLIDIFY").thickness=.006; tube("payung_t",[(0,0,.78),(0,0,.02),(.05,0,-.04),(.09,0,.02)],.011,props.wood2)
    use("PR_padi",props.LIB); rg=np.random.default_rng(9); V=[];F=[];n=2600
    for i in range(n):
        x,y=rg.uniform(-1.5,1.5),round(rg.uniform(-1.5,1.5)/.27)*.27+rg.normal(0,.03); h=rg.uniform(.45,.72); a,b=rg.normal(0,.12,2); w=.011; k=i*5; V+=[(x-w,y,0),(x+w,y,0),(x+w+a*.4,y+b*.4,h*.7),(x-w+a*.4,y+b*.4,h*.7),(x+a*1.5,y+b*1.5,h*.92)]; F+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
    m=bpy.data.meshes.new("padi"); m.from_pydata(V,[],F); m.attributes.new("rnd","FLOAT","POINT").data.foreach_set("value",np.repeat(rg.random(n),5)); link(bpy.data.objects.new("padi",m),leafmat("padi","#a4a63a","#ecc85a"))
    use("PR_perahu",props.LIB); P=[(-1.9,.5),(-1.6,0),(1.3,0),(2.2,.62),(1.2,.45)]; o=prism("perahu",fillet(P,.2,6),-.55,.55,mat("perahu_biru","#3d7fae",rough=.4,coat=.4,grunge=.5),.08,4); box("kabin",(.8,.7,.6),(-.7,0,.75),props.white,.04,4)
def flat(name,wall,W,H,D=5,tex="painted_plaster_wall",fl=3,balk=True,sg=None,seed=0,toko="#4b5563"):
    """Bangunan kota sempit/tinggi: toko di bawah, apartemen di atas. Pengisi celah dan lapis belakang."""
    use(name,props.LIB); M(); q=random.Random(seed); w=mat("w"+wall+tex,wall,tex=tex,size=2.4,tint=.95,grunge=.5); rf=mat("r"+toko,toko,rough=.5,grunge=.45); h=(H-2.9)/(fl-1)
    box("dinding",(W,D,H),(0,D/2,H/2),w,.03,3); box("parapet",(W+.08,D+.06,.22),(0,D/2,H+.02),props.concrete,.03,3); box("lis",(W+.05,.1,.12),(0,-.02,2.85),props.concrete,.02,2)
    n=max(1,round(W/2.1))
    for k in range(1,fl):
        z=2.9+h*(k-1)
        for i in range(n):
            x=-W/2+W*(i+.5)/n; window(x,z+h*.55,min(1.25,W/n*.62),h*.5,-.01,props.white,2,1)
            if q.random()<.45: ac(x+W/n*.28,-.28,z+.16)
        if balk and k%2==1:
            box("balkon",(W*.94,.62,.09),(0,-.3,z+.1),props.concrete,.015,2); [cyl("teralis",.012,.75,(-W*.46+W*.92*j/int(W*5),-.58,z+.52),props.iron,n=6,bev=0) for j in range(int(W*5)+1)]; tube("pegangan",[(-W*.46,-.58,z+.9),(W*.46,-.58,z+.9)],.022,props.iron)
            for j in range(3): c=q.choice(["#e8e2d2","#d8574a","#5f86b8","#e3b64a"]); box("jemuran",(.34,.02,.5),(-W*.3+j*.42,-.5,z+.72),mat("kain"+c,c,tex="denim_fabric_03",size=.6,grunge=.1),.006,1)
    window(-W*.18,1.45,W*.42,1.35,-.02,props.wood2,3,1); xdoor(W*.28,.9,2.05,-.03); prism("tenda",[(-W/2,2.5),(W/2,2.5),(W/2,2.58),(-W/2,2.58)],-.65,0,rf,.02)
    if sg is not None:
        trim("sign",sg,W*.8,W*.8*.2+.12,(0,-.7,2.72)); box("papan_tegak",(.12,.55,1.7),(-W/2+.12,-.36,H*.62),rf,.02,2); [text("papan_t",c,.36,(-W/2+.05,-.36,H*.62+.5-.48*j),props.cream,rot=(math.pi/2,0,-math.pi/2)) for j,c in enumerate(("酒場","喫茶","写真","薬局")[seed%4])]
    cyl("tangki",.55,1.0,(W*.2,D*.6,H+.75),mat("tangki","#b9c2c6",rough=.4,metal=.4,grunge=.5),bev=.05); cyl("talang",.05,H,(W/2-.12,-.07,H/2),props.iron); [tube("antena",[(-W*.25,D*.4,H),(-W*.25,D*.4,H+1.5)],.018,props.iron),tube("antena",[(-W*.25-.45,D*.4,H+1.4),(-W*.25+.45,D*.4,H+1.4)],.012,props.iron)]
# ---------- optimasi ----------
def batch(c):
    """Draw call batching: satu aset = satu mesh, material sama digabung."""
    ob=[o for o in c.objects if o.type in("MESH","CURVE","FONT")]
    if not ob: return
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in ob]; bpy.context.view_layer.objects.active=ob[0]
    par={o.parent for o in ob}
    bpy.ops.object.convert(target="MESH"); ob=[o for o in bpy.context.selected_objects]; bpy.context.view_layer.objects.active=ob[0]
    if len(ob)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=c.name+"_mesh"; return o
def lod(src,ratio):
    c=bpy.data.collections[src]; use(src+"_L1",props.LIB)
    for o in c.objects: q=o.copy(); q.data=o.data.copy(); q.name=o.name+"_L1"; link(q); m=q.modifiers.new("LOD","DECIMATE"); m.ratio=ratio; bake(q) if 0 else None
def impostor(src,res=512):
    """Render aset sekali ke PNG transparan, lalu pakai sebagai 1 bidang untuk jarak jauh."""
    c=bpy.data.collections[src]; pts=[o.matrix_world@Vector(v) for o in c.objects for v in o.bound_box]; x0,x1=min(p.x for p in pts),max(p.x for p in pts); z1=max(p.z for p in pts); w=max(x1-x0,z1); cx=(x0+x1)/2
    s=bpy.data.scenes.new("imp"); s.collection.children.link(c); cam=bpy.data.objects.new("ic",bpy.data.cameras.new("ic")); s.collection.objects.link(cam); s.camera=cam; cam.data.type="ORTHO"; cam.data.ortho_scale=w; cam.location=(cx,-30,w/2); cam.rotation_euler=(math.pi/2,0,0); s.world=bpy.data.worlds.new("iw"); s.world.use_nodes=True; s.world.node_tree.nodes["Background"].inputs[0].default_value=(1,1,1,1)
    s.render.engine="BLENDER_EEVEE_NEXT"; s.eevee.taa_render_samples=16; s.render.film_transparent=True; s.render.resolution_x=s.render.resolution_y=res; s.view_settings.view_transform="Standard"; s.render.image_settings.color_mode="RGBA"; f=os.path.join(ROOT,"assets","impostor",src+".png"); s.render.filepath=f; bpy.ops.render.render(write_still=True,scene=s.name); bpy.data.scenes.remove(s); bpy.data.objects.remove(cam)
    m=bpy.data.materials.new("imp_"+src); m.use_nodes=True; N=m.node_tree.nodes; b=next(n for n in N if n.type=="BSDF_PRINCIPLED"); t=N.new("ShaderNodeTexImage"); t.image=img(f); x=N.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; x.inputs[0].default_value=1; x.inputs[7].default_value=(.42,.5,.4,1); m.node_tree.links.new(t.outputs[0],x.inputs[6]); m.node_tree.links.new(x.outputs[2],b.inputs["Base Color"]); m.node_tree.links.new(t.outputs[1],b.inputs["Alpha"]); b.inputs["Roughness"].default_value=.9; m.surface_render_method="DITHERED"
    use(src+"_IMP",props.LIB); bm=bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((cx-w/2,0,0),(cx+w/2,0,0),(cx+w/2,0,w),(cx-w/2,0,w))]); o=from_bm(src+"_imp",bm,m)
    for l,q in zip(o.data.uv_layers["UVMap"].data,((0,0),(1,0),(1,1),(0,1))): l.uv=q
def build_all():
    props.build_lib()
    for a in (("BGN_ramen","#e8c49a",0,4.6,4.7,"painted_plaster_wall","ramen","#8e2f22"),("BGN_barber","#a9cdc6",2,4.0,4.5,"painted_plaster_wall","barber"),("BGN_tutup_a","#cbbfa9",4,4.6,4.6,"painted_plaster_wall","tutup"),("BGN_tutup_b","#b98a72",6,4.0,5.2,"red_brick_03","tutup"),("BGN_tabako","#e9dcae",3,4.0,4.4,"painted_plaster_wall","toko","#2f6f5a"),("BGN_udon","#c2ccd3",5,4.8,4.9,"painted_plaster_wall","ramen","#2d3a5c")): shop(*a)
    sento(); torii(); crossing(); busstop(); lot(); misc()
    small_house("BGN_rumah_d","#e8b9a0","#7a3a32",4.6,4.7,seed=5); small_house("BGN_rumah_e","#a8c0cf","#33415c",4.0,4.5,seed=6); small_house("BGN_rumah_f","#d9cf9a","#5b6b3c",4.8,4.9,seed=7)
    tree("PH_sakura",31,4.4,1.7,("#f2a7bd","#ffe0e6"),7500,.075); bush("SM_gelap_jauh",4,(3.2,1.8,2.6),1300,("#1f5a24","#6da536"),.34)
    for a in (("BGN_ruko_a","#c96f4a",2.6,6.9,4.4,"red_brick_03",3,False,6,0,"#2f6f5a"),("BGN_ruko_b","#d9d2bd",2.6,6.2,4.4,"plastered_wall_04",3,False,4,1,"#8e2f22"),("BGN_gedung_a","#b7c3c4",5,8.4,4.6,"painted_plaster_wall",4,True,5,2,"#2d3a5c"),("BGN_gedung_b","#d8a98c",5,7.6,4.6,"plastered_wall_04",3,True,0,3,"#4b5563"),
              ("BGN_apato_a","#cfc6b2",7,11.2,5,"plastered_wall_04",5,True,None,4),("BGN_apato_b","#a9764a",6,9.4,5,"yellow_brick",4,True,None,5),("BGN_apato_c","#9fb0b8",8,12.6,5,"concrete_wall_008",5,True,None,6)): flat(*a)
    n0=len(bpy.data.objects)
    for c in list(props.LIB.children): batch(c)
    for h in "abcdef": lod("BGN_rumah_"+h,.35)
    for x in ("SM_gelap","PH_b","PH_c"): impostor(x)
    print("BATCHING objek",n0,"->",len(bpy.data.objects))
