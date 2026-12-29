"""Tanaman, props, dan bangunan. Tiap aset = 1 koleksi di origin; muka bangunan di y=0 menghadap -Y."""
from lib import *
import random, numpy as np
R=random.Random(7)
def leafmat(name,c1,c2):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=="BSDF_PRINCIPLED"); o=next(n for n in N if n.type=="OUTPUT_MATERIAL")
    a=N.new("ShaderNodeAttribute"); a.attribute_name="rnd"; x=N.new("ShaderNodeMix"); x.data_type="RGBA"; x.inputs[6].default_value=srgb(c1); x.inputs[7].default_value=srgb(c2); L.new(a.outputs["Fac"],x.inputs[0])
    L.new(x.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.45
    t=N.new("ShaderNodeBsdfTranslucent"); L.new(x.outputs[2],t.inputs[0]); s=N.new("ShaderNodeMixShader"); s.inputs[0].default_value=.4; L.new(b.outputs[0],s.inputs[1]); L.new(t.outputs[0],s.inputs[2]); L.new(s.outputs[0],o.inputs[0]); return m
def leaves(name,P,Nn,size,mt,parent=None,jit=.6,ratio=.62):
    """Satu mesh berisi banyak daun terlipat. P: posisi, Nn: arah hadap."""
    rg=np.random.default_rng(len(P)+int(size*1e4)); P=np.asarray(P,float); n=len(P); Nn=np.asarray(Nn,float)+rg.normal(0,jit,(n,3)); Nn/=np.linalg.norm(Nn,axis=1)[:,None]+1e-9
    d=rg.normal(0,.6,(n,3))+np.array([0,0,-.5]); d-=Nn*(d*Nn).sum(1)[:,None]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; s=np.cross(Nn,d); z=(size*rg.uniform(.65,1.25,n))[:,None]
    q=[P,P+z*(.35*d+.5*ratio*s+.1*Nn),P+z*(.75*d+.36*ratio*s+.06*Nn),P+z*(1.1*d-.12*Nn),P+z*(.75*d-.36*ratio*s+.06*Nn),P+z*(.35*d-.5*ratio*s+.1*Nn),P+z*.5*d]
    V=np.stack(q,1).reshape(-1,3); b=np.arange(n)[:,None]*7; F=np.concatenate([b+np.array([0,1,2,6]),b+np.array([6,2,3,3]),b+np.array([6,3,4,4]),b+np.array([0,6,4,5])],1).reshape(-1,4)
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],[tuple(dict.fromkeys(f)) for f in F.tolist()]); me.attributes.new("rnd","FLOAT","POINT").data.foreach_set("value",np.repeat(rg.random(n),7)); me.shade_smooth()
    return link(bpy.data.objects.new(name,me),mt,parent)
def blob(c,r,n,rg):
    d=rg.normal(0,1,(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; return np.asarray(c)+d*np.asarray(r)*(rg.uniform(.55,1.05,n)**.6)[:,None], d+np.array([0,0,.5])
def tree(name,seed,h=4.2,spread=1.5,cols=("#7fa81e","#d9e23f"),nl=5200,size=.14):
    use(name,LIB); r=random.Random(seed); rg=np.random.default_rng(seed); bark=mat("kulit_pohon","#7a6250",tex="bark_brown_02",size=1.2,tint=.6,grunge=.3); ends=[]
    def br(p,d,l,rad,lv):
        pts=[p]; 
        for k in range(4): d=(d+Vector((r.gauss(0,.16),r.gauss(0,.16),r.gauss(.05,.08)))).normalized(); p=p+d*l/4; pts.append(p)
        o=tube(name+"_batang",pts,rad,bark,smooth=True,res=5)
        for i,q in enumerate(o.data.splines[0].points): q.radius=1-.42*i/4
        if lv==0: ends.append(p); return
        for k in range(3 if lv>1 else 2):
            a=r.uniform(0,math.tau); br(pts[-1] if k<2 else pts[3],(d*.75+Vector((math.cos(a),math.sin(a),.25))*.75).normalized(),l*r.uniform(.6,.8),rad*.58,lv-1)
    br(Vector((0,0,-.1)),Vector((.05,0,1)),h*.42,.15,3)
    C=ends+[Vector((r.gauss(0,spread*.4),r.gauss(0,spread*.4),h*r.uniform(.62,.95))) for _ in range(5)]; P=[];D=[]
    for c in C: a,b=blob(c,(r.uniform(.38,.62),)*2+(r.uniform(.28,.42),),nl//len(C),rg); P.append(a);D.append(b)
    leaves(name+"_daun",np.concatenate(P),np.concatenate(D),size,leafmat("daun"+cols[0],*cols))
def bush(name,seed,size=(1,.6,.7),n=1500,cols=("#2f6b26","#86b335"),ls=.09):
    use(name,LIB); rg=np.random.default_rng(seed); P=[];D=[]
    for k in range(7): c=rg.uniform(-.5,.5,3)*np.array(size)*np.array([1.2,1,.5])+np.array([0,0,size[2]*.55]); a,b=blob(c,np.array(size)*rg.uniform(.35,.55),n//7,rg); P.append(a);D.append(b)
    P=np.concatenate(P); P[:,2]=np.abs(P[:,2]); leaves(name+"_daun",P,np.concatenate(D),ls,leafmat("daun"+cols[0],*cols))
def ivy(path,n,w=.16,size=.12,out=(0,-1,0)):
    rg=np.random.default_rng(n); pts=[Vector(p) for p in path]; P=[]
    for _ in range(n): i=rg.integers(0,len(pts)-1); q=pts[i].lerp(pts[i+1],rg.random()); P.append(np.array(q)+rg.normal(0,w/2,3)*np.array([1,.35,1])+np.array(out)*.05)
    leaves("ivy",P,np.tile(np.array(out,float),(n,1)),size,leafmat("daun_ivy","#2c7a2a","#8cc63a"),jit=.45,ratio=.95); tube("ivy_batang",path,.012,mat("sulur","#5a4630"),smooth=True)
def M():
    global wood,wood2,cream,white,iron,black,concrete
    wood=mat("kayu_pintu","#8a4f2c",tex="brown_planks_03",size=1.4,tint=.95,grunge=.4); wood2=mat("kayu_tua","#4d3022",tex="brown_planks_03",size=1.2,tint=.95,grunge=.4)
    cream=mat("krem","#f1e3a8",rough=.6,grunge=.25); white=mat("putih_cat","#e9e6df",rough=.5,grunge=.35); iron=mat("besi","#59606b",rough=.45,metal=.7,grunge=.4,rust=.6); black=mat("hitam","#0c0c0e",grunge=0)
    concrete=mat("beton","#b9b3a6",tex="concrete_wall_008",size=3,tint=.7,grunge=.4)
def window(x,z,w,h,y=0,fr=None,nx=2,nz=2,curt="#e9e0c8",depth=.07):
    fr=fr or wood2; box("jendela_dalam",(w,.02,h),(x,y+.0,z),mat("tirai"+curt,curt,rough=.9,grunge=.2,emit=.35),0); 
    for k in range(3): box("tirai",(w*.13,.02,h*.96),(x-w*.4+k*w*.13+(k==2)*w*.55,y-.018,z),mat("tirai2","#cbbfa3",rough=.9,grunge=.2,emit=.3),.008,2)
    box("jendela_kaca",(w,.006,h),(x,y-.036,z),glass("kaca_rumah","#a9b6c2",.05),0)
    t=.055
    for s in (-1,1): box("kusen",(t,depth,h+t),(x+s*w/2,y-.03,z),fr,.01,2); box("kusen",(w+t,depth,t),(x,y-.03,z+s*h/2),fr,.01,2)
    for i in range(1,nx): box("kusen",(.028,.04,h),(x-w/2+w*i/nx,y-.035,z),fr,.006,2)
    for i in range(1,nz): box("kusen",(w,.04,.028),(x,y-.035,z-h/2+h*i/nz),fr,.006,2)
    box("ambang",(w+.18,.13,.05),(x,y-.05,z-h/2-.05),fr,.012,2)
def xdoor(x,w=1.05,h=2.1,y=0,dbl=False):
    box("pintu",(w,.06,h),(x,y,h/2),wood,.01,2)
    for s in (-1,1): box("kusen",(.09,.14,h+.08),(x+s*(w/2+.04),y-.03,h/2),wood2,.015,2)
    box("kusen",(w+.17,.14,.09),(x,y-.03,h+.04),wood2,.015,2)
    for c in ((-w/4,w/4) if dbl else (0,)):
        ww=(w/2 if dbl else w)-.1
        for z,hh in ((h*.7,h*.5),(h*.23,h*.34)):
            for s in (-1,1):
                box("pintu_x",(math.hypot(ww,hh),.03,.055),(x+c,y-.045,z),wood2,.008,2,rot=(0,s*math.atan2(hh,ww),0)); box("pintu_r",(.05,.035,hh),(x+c+s*ww/2,y-.045,z),wood2,.008,2); box("pintu_r",(ww,.035,.05),(x+c,y-.045,z+s*hh/2),wood2,.008,2)
    cyl("gagang",.03,.07,(x+w*.36*(0 if dbl else 1)+(.05 if dbl else 0),y-.08,h*.48),mat("kuningan","#c79a45",rough=.25,metal=1),'Y',.008,24)
def ac(x,y,z):
    box("ac",(.78,.3,.56),(x,y,z+.3),white,.03,4); cyl("ac_ring",.22,.02,(x-.1,y-.155,z+.3),iron,'Y',.004,40)
    for k in range(4): tube("ac_grill",[(x-.1+(.05+.05*k)*math.cos(a),y-.17,z+.3+(.05+.05*k)*math.sin(a)) for a in [i*math.tau/28 for i in range(28)]],.004,white,True,res=1)
    for s in (-1,1): box("ac_kaki",(.06,.3,.05),(x+s*.28,y,z+.02),iron,.008,2)
    tube("ac_pipa",[(x+.4,y,z+.2),(x+.5,y,z+.2),(x+.52,y+.12,z+.6),(x+.52,y+.14,z+1.5)],.022,cream,smooth=True)
def pot(x,y,seed,h=.7):
    cyl("pot",.13,.26,(x,y,.13),mat("terakota","#a8563a",rough=.8,grunge=.4),bev=.015,r2=.17); rg=np.random.default_rng(seed); a,b=blob((x,y,.3+h/2),(h*.32,h*.32,h*.5),330,rg); leaves("pot_daun",a,b,.09,leafmat("daun_pot","#5f9a2a","#c5dc4a"))
def vending(name,col,red=True):
    use(name,LIB); M(); c=mat("vm"+col,col,rough=.3,coat=1,grunge=.8,dirt="#4a1210" if red else "#152238",noise=5); W,D,H=1.12,.78,1.95; lit=mat("vm_isi","#fff4dc",grunge=0,emit=1.6); g=glass()
    z0=.12
    box("vm_belakang",(W,D-.16,H),(0,.08,z0+H/2),c,.1,10); wx,ww,wz,wh=-.12,.76,z0+1.3,.98
    # bingkai depan mengelilingi etalase
    for (x,w,z,h) in ((-W/2+.03,.09,z0+H/2,H-.02),(W/2-.15,.3,z0+H/2,H-.02),(wx,ww+.06,z0+H-.075,.15),(wx,ww+.06,z0+.4,.8)): box("vm_depan",(w,.2,h),(x,-.31,z),c,.05,8)
    box("vm_dalam",(ww,.02,wh),(wx,-.24,wz),lit,0); cols=["#d8262e","#f08a1c","#f2d21b","#2f9e52","#2a6fd0","#f3eee2","#7a3fb0","#e86aa0"]
    for r in range(3):
        z=wz-wh/2+.05+r*.32; box("vm_rak",(ww,.16,.06),(wx,-.32,z),white,.012,3)
        for k in range(6):
            x=wx-ww/2+.075+k*.122; q=R.choice(cols); can=mat("kaleng"+q,q,rough=.25,coat=1,metal=.2,grunge=.05)
            if R.random()<.7: cyl("kaleng",.042,.19,(x,-.31,z+.13),can,bev=.012,n=24); cyl("kaleng_label",.0432,.06,(x,-.31,z+.13),white,bev=0,n=24)
            else: box("snack",(.09,.05,.2),(x,-.31,z+.135),can,.018,4,rot=(0,R.uniform(-.08,.08),0))
            box("vm_harga",(.05,.01,.025),(x,-.405,z),lit if not red else black,.003,1)
    box("vm_kaca",(ww,.008,wh),(wx,-.405,wz),g,0); 
    box("vm_laci",(ww,.03,.24),(wx,-.41,z0+.24),black,.03,5); box("vm_laci2",(ww-.1,.03,.15),(wx,-.42,z0+.24),mat("plastik_gelap","#22242b",rough=.25,coat=.6,grunge=.3),.02,4)
    px=W/2-.13; box("vm_keypad",(.15,.03,.2),(px,-.415,z0+1.32),black,.012,3); box("vm_lcd",(.11,.01,.03),(px,-.433,z0+1.39),mat("lcd","#7dff8a",grunge=0,emit=2),.003,1)
    for i in range(3):
        for j in range(3): box("vm_tombol",(.026,.012,.022),(px-.036+.036*i,-.433,z0+1.27+.034*j),white,.004,2)
    box("vm_koin",(.13,.02,.05),(px,-.415,z0+1.14),iron,.008,3); box("vm_koin2",(.07,.01,.01),(px,-.426,z0+1.14),black,.002,1); box("vm_kartu",(.11,.02,.11),(px,-.415,z0+1.0),black,.01,3); box("vm_kembalian",(.14,.03,.13),(px,-.415,z0+.42),iron,.02,4); box("vm_kembalian2",(.09,.02,.08),(px,-.43,z0+.42),black,.01,3)
    if red:
        box("vm_logo",(.27,.02,.19),(-.36,-.415,z0+.56),mat("vm_logo","#c4161f",rough=.3,coat=1,grunge=.1),.02,4); text("vm_logo_t","ゴクリ",.085,(-.36,-.43,z0+.56),white)
        for x,z,cc,r in ((.1,.6,"#2d8a4e",.035),(.0,.55,"#f2c21b",.03),(px,.72,"#111418",.035),(px+.03,1.62,"#3a5bb5",.03)): cyl("vm_stiker",r,.004,(x,-.412,z0+z),mat("stk"+cc,cc,rough=.4,grunge=.1),'Y',.001,28)
        poly("vm_segitiga",[(px-.08,-.413,z0+.56),(px+.08,-.413,z0+.56),(px,-.413,z0+.7)],mat("kuning_awas","#f5b81c",grunge=.1)); text("vm_awas","!",.09,(px,-.416,z0+.605),black)
        text("vm_coret","rise",.13,(px-.06,-.418,z0+.17),white,(math.pi/2,-.15,0),.001,font=r"C:\Windows\Fonts\Inkfree.ttf")
        box("vm_info",(.15,.006,.25),(px,-.412,z0+1.68),mat("info","#26346b",rough=.6,grunge=.2),.002,1)
    else:
        box("vm_100",(ww*.75,.02,.2),(wx,-.415,z0+.6),mat("merah_harga","#d8434a",rough=.4,grunge=.2),.01,3); text("vm_100t","100円",.16,(wx,-.43,z0+.6),cream)
    for x in (-.42,.42): cyl("vm_kaki",.05,.14,(x,0,.06),iron)
    box("vm_atap",(ww-.05,.02,.07),(wx,-.42,z0+H-.075),lit,.01,2)
def brick_cafe():
    use("BGN_kafe_bata",LIB); M(); W,H,D=3.5,5.7,3.6; br=mat("bata","#d9704c",tex="red_brick_03",size=1.5,tint=.8,bump=1.4,grunge=.35)
    box("dinding",(W,D,H),(0,D/2,H/2),br,.03,3); base=mat("bata_abu","#8d8577",tex="red_brick_03",size=1.2,tint=1,grunge=.5)
    for x,w in ((-1.03,1.44),(1.4,.7)): box("alas",(w+.04,.1,.6),(x,-.02,.3),base,.02,2)
    box("topi",(W+.1,D+.1,.12),(0,D/2,H),br,.03,3)
    sg=mat("sign_hijau","#2f9a5c",rough=.35,coat=.6,grunge=.3); sy=mat("sign_kuning","#f5dc2c",rough=.4,coat=.4,grunge=.15,emit=.25); bulb=mat("bohlam","#ffe9b0",grunge=0,emit=5)
    zs,ws,hs=5.05,3.1,1.0; box("sign",(ws,.16,hs),(0,-.1,zs),sg,.03,4); box("sign_isi",(ws-.42,.06,hs-.4),(0,-.17,zs),sy,.01,2)
    for s in (-1,1): box("sign_rim",(ws,.24,.05),(0,-.12,zs+s*hs/2),sg,.015,3); box("sign_rim",(.05,.24,hs),(s*ws/2,-.12,zs),sg,.015,3)
    pts=[(-ws/2+.12+i*(ws-.24)/17,s) for i in range(18) for s in (-hs/2+.11,hs/2-.11)]+[(s*(ws/2-.12),-hs/2+.11+(hs-.22)*k/6) for k in range(1,6) for s in (-1,1)]
    for x,z in pts: 
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=.034); from_bm("bohlam",bm,bulb,loc=(x,-.2,zs+z))
    text("sign_t","スゼー",.55,(.35,-.24,zs),wood2,depth=.03,bev=.008); box("sign_pil",(.62,.05,.24),(-.86,-.21,zs-.1),mat("pil","#e8837c",rough=.4,grunge=.1),.024,5); text("sign_p","えちづろ",.13,(-.86,-.245,zs-.1),wood2)
    # awning belang
    aw=mat("awning_belang","#3f9a63",tex="denim_fabric_03",size=.8,tint=1,rough=.9,grunge=.2,two="#e9e04a",stripe=.32); x0,x1=-.15,1.45
    grid_awning("awning",x0,x1,[(0,3.55),(-.25,3.45),(-.75,2.78),(-.78,2.72)],aw,scallop=.14); text("awning_t","えすじる",.17,(.35,-.44,3.26),wood2,(math.radians(53),0,0)); text("awning_t2","カフェ",.27,(.95,-.68,2.98),wood2,(math.radians(53),0,0))
    xdoor(.62,1.05,2.15,-.02); window(-1.0,1.75,.62,1.25,-.02,wood2,2,3); window(-1.0,3.55,.7,.8,-.02,wood2,2,2)
    box("lampu_pintu",(.16,.16,.1),(.62,-.2,2.35),mat("lampu_hangat","#ffd58a",grunge=0,emit=6),.03,3); ac(-1.0,-.32,0); box("kotak_listrik",(.32,.14,.4),(-1.55,-.08,1.5),mat("kotak_biru","#456a92",rough=.5,grunge=.5,rust=.5),.02,3)
    tube("kabel",[(-1.55,-.1,1.7),(-1.6,-.08,2.3),(-1.1,-.06,2.55),(-.2,-.05,2.5)],.012,black,smooth=True); pot(-.28,-.35,3,.9); box("keset",(.9,.5,.02),(.62,-.35,.01),mat("keset","#a0302a",rough=1,grunge=.4),.005,1)
    box("papan",(.6,.05,.75),(-1.75,-.75,.72),mat("papan_teal","#2f7f86",rough=.6,grunge=.4),.015,3); text("papan_t","えすじる\nカフェ",.14,(-1.75,-.78,.75),cream); [box("papan_kaki",(.04,.3,.36),(-1.75+s*.22,-.75,.18),iron,.008,2) for s in (-1,1)]
    # tangga samping
    for k in range(13): box("anak_tangga",(.24,.8,.05),(-1.98-.0-.2*(12-k)*.55,.6,.25+.22*k),white,.008,2)
    for y in (.2,1.0):
        tube("tangga_pipa",[(-3.35,y,.05),(-1.95,y,2.95)],.03,white); tube("tangga_rel",[(-3.35,y,1.0),(-1.95,y,3.9)],.022,white)
        for k in range(8): x=-3.35+1.4*k/7; tube("tangga_jeruji",[(x,y,.1+2.9*k/7),(x,y,1.0+2.9*k/7)],.012,white)
def grid_awning(name,x0,x1,prof,mt,nx=48,arch=None,scallop=0,rim=None,thick=.025):
    """prof: titik (y,z) atas->bawah. arch=(xc,r): tepi bawah melengkung naik di atas pintu."""
    P=[Vector(p) for p in prof]; S=[0]; [S.append(S[-1]+(b-a).length) for a,b in zip(P,P[1:])]
    def at(s):
        for a,b,s0,s1 in zip(P,P[1:],S,S[1:]):
            if s<=s1+1e-6: return a.lerp(b,(s-s0)/(s1-s0))
    ends=[]; bm=bmesh.new(); rows=26; V=[]; uv=[]
    for i in range(nx+1):
        x=x0+(x1-x0)*i/nx; e=S[-1]
        if arch and abs(x-arch[0])<arch[1]: e-=arch[1]*.95*math.sqrt(1-((x-arch[0])/arch[1])**2)
        c=[]
        for j in range(rows+1): s=e*j/rows; p=at(s); w=.012*math.sin(x*5+j*.3)*(j/rows); c.append(bm.verts.new((x,p.x-w,p.y))); 
        if scallop: a=abs(math.sin((x-x0)/.2*math.pi)); c.append(bm.verts.new((x,at(e).x-.004,at(e).y-.05-scallop*a)))
        V.append(c); p=at(e); ends.append((x,p.x-.012,p.y)); uv.append(x)
    for a,b in zip(V,V[1:]): [bm.faces.new((a[j],b[j],b[j+1],a[j+1])) for j in range(len(a)-1)]
    o=from_bm(name,bm,mt); m=o.modifiers.new("tebal","SOLIDIFY"); m.thickness=thick; m.offset=0
    for x in (x0,x1): poly(name+"_sisi",[(x,p.x,p.y) for p in P]+[(x,P[0].x,P[-1].y)],mt)
    if rim:
        tube(name+"_pipa",ends,.042,rim)
        L=0
        for a,b in zip(ends,ends[1:]):
            L+=math.dist(a,b)
            if L>.13: L=0; d=(Vector(b)-Vector(a)); q=cyl(name+"_ikat",.055,.022,a,wood2,bev=.004,n=16); q.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return o
def blue_shop():
    use("BGN_awning_biru",LIB); M(); W,D=5.6,3.6; pl=mat("plester_krem","#dcc7a0",tex="plastered_wall_04",size=2.5,tint=.85,bump=1.6,grunge=.4); box("dinding",(W-.2,D,3.2),(0,D/2,1.6),pl,.02,2)
    bl=mat("kain_biru","#3f86e0",tex="denim_fabric_03",size=1.5,tint=1,bump=3,grunge=.2,dirt="#23508f"); xd=1.35
    pr=[Vector(p) for p in ((1.6,4.95),(-.25,4.9),(-.72,4.45),(-.95,3.6),(-1.02,2.5))]; prof=fillet([(pr[0].x,2.5)]+[tuple(p) for p in pr],[0,0,.3,.6,.9,0],6)[1:]
    grid_awning("awning_biru",-W/2,W/2,prof,bl,96,(xd,.62),0,cream); a=math.atan2(.07,1.1)
    text("teks_besar","飲食",.86,(-.15,-1.012,3.05),cream,(math.pi/2-a,0,0),.003); text("teks_kecil","えすじる",.27,(-.75,-.962,3.72),cream,(math.pi/2-a*2.2,0,0),.003)
    for k in range(9): # motif kipas di plester
        for q in range(2): x=-2.35+k*.62+q*.31; z=.55+q*.35; abs(x)<2.38 and abs(x-1.35)>.95 and tube("motif",[(x+.3*math.cos(t),-.004,z+.3*math.sin(t)) for t in [math.pi*i/14 for i in range(15)]],.008,mat("motif","#efe2c2",grunge=.2),res=1)
    xdoor(xd,1.15,2.3,-.03,True); window(-1.35,1.45,1.35,.85,-.02,wood2,2,2); box("open",(.5,.05,.3),(-1.0,-.12,2.28),black,.012,3); text("open_t","OPEN",.1,(-1.0,-.15,2.34),white); text("open_p","→→→",.12,(-1.0,-.15,2.22),white)
    box("menu",(.55,.04,.95),(.25,-.05,1.65),mat("bingkai","#a5603a",rough=.5,grunge=.3),.015,3); box("menu_kertas",(.47,.02,.87),(.25,-.075,1.65),mat("kertas","#efe6d2",rough=.8,grunge=.2),0); [box("menu_teks",(.33-.05*(k%3),.004,.012),(.25,-.087,1.9-.05*k),wood2,0) for k in range(9)]
    ar=[(xd+.78*math.cos(t),-.12,2.3+.62*math.sin(t)) for t in [math.pi*i/12 for i in range(13)]]; ivy([(xd+.72,-.12,.5),(xd+.7,-.12,1.5)]+ar+[(xd-.72,-.12,1.6),(xd-.66,-.12,.75)],760,.24,.13); ivy([(-.1,-.1,2.35),(.3,-.1,2.42),(.62,-.1,2.3)],140,.2,.1)
    box("kotak_surat",(.36,.14,.32),(-2.35,-.08,1.35),cream,.02,4); pot(-1.9,-.4,5,1.1); pot(2.35,-.35,8,.6); [cyl("lampu_sorot",.05,.1,(x,-.35,2.4),mat("lampu_hijau","#79b75a",rough=.4),bev=.01,r2=.025,rot=(.5,0,0)) for x in (-1.75,-.45)]
    cyl("pipa",.06,4.4,(-W/2-.12,.1,2.2),iron,bev=.01); dish(1.9,1.8,5.3)
def dish(x,y,z,r=.45):
    bm=bmesh.new(); n=36; V=[[bm.verts.new((q*r*math.cos(k*math.tau/n),-.25*r+.35*r*q*q*-1+.0,q*r*math.sin(k*math.tau/n))) for k in range(n)] for q in (.05,.35,.65,.9,1)]
    for a,b in zip(V,V[1:]): [bm.faces.new((a[k],a[(k+1)%n],b[(k+1)%n],b[k])) for k in range(n)]
    bm.faces.new(V[0]); m=mat("parabola","#d8d6d0",rough=.45,grunge=.5,rust=.5); o=from_bm("parabola",bm,m,loc=(x,y,z),rot=(-.35,0,.5)); s=o.modifiers.new("t","SOLIDIFY"); s.thickness=.015; tube("parabola_tiang",[(x,y,z-.75),(x,y,z-.1)],.03,iron); tube("parabola_lengan",[(x,y-.1,z-.3),(x-.15,y-.5,z+.1)],.012,iron)
def orange_house():
    use("BGN_oranye",LIB); M(); W,D=6.6,4.6; og=mat("cat_oranye","#ee8322",tex="painted_plaster_wall",size=2.4,tint=1,bump=1.2,grunge=.4); rd=mat("atap_merah","#e8412a",tex="painted_plaster_wall",size=1.8,tint=1,grunge=.35); nv=mat("cat_navy","#24408f",tex="painted_plaster_wall",size=2,tint=1,grunge=.3); yl=mat("kuning_strip","#e0b52a",rough=.6,grunge=.4)
    box("dinding",(W-1.3,D,3.1),(0,D/2,1.55),og,.02,2); [(box("sayap",(.95,D-.1,1.7),(s*(W/2-.35),D/2,2.25),nv,.02,2),box("sayap_bawah",(.75,D-.3,1.4),(s*(W/2-.35),D/2,.7),white,.02,2),window(s*(W/2-.35),2.35,.72,.7,.03,white,2,1,"#8f97a3")) for s in (-1,1)]
    box("strip",(W-1.35,.1,.2),(0,-.03,2.45),yl,.015,2); n=11; [window(-2.35+.47*k,2.82,.36,.3,-.01,nv,1,1,"#2b3a55",.05) for k in range(n)]
    ov=.45; A=[(-W/2-ov,-ov,3.1),(W/2+ov,-ov,3.1),(W/2+ov,D+ov,3.1),(-W/2-ov,D+ov,3.1)]; T=[(-.75,D*.42,4.95),(.75,D*.42,4.95),(.75,D*.6,4.95),(-.75,D*.6,4.95)]
    bm=bmesh.new(); a=[bm.verts.new(p) for p in A]; t=[bm.verts.new(p) for p in T]; bm.faces.new(a); bm.faces.new(t[::-1]); [bm.faces.new((a[i],t[i],t[(i+1)%4],a[(i+1)%4])) for i in range(4)]; from_bm("atap",bm,rd,bev=.03)
    for k in range(-6,7): # lipatan atap
        x=k*.58; f=max(0,(abs(x)-.75)/(W/2+ov-.75)); y1=D*.42*(1-f)-ov*f; z1=4.95*(1-f)+3.1*f
        if f<1: tube("lipatan",[(x,-ov,3.13),(x,y1,z1+.02)],.024,rd,res=2)
    box("lisplang",(W+2*ov+.06,.08,.16),(0,-ov,3.08),rd,.02,3); box("bubungan",(1.7,1.0,.12),(0,D*.51,5.0),rd,.03,3)
    box("dormer",(.95,1.6,1.15),(0,1.1,4.35),white,.02,2); window(0,4.35,.5,.85,.28,black,1,2,"#39424f"); [box("jalusi",(.16,.05,.92),(s*.36,.27,4.35),cream,.01,2) for s in (-1,1)]; box("dormer_atap",(1.25,1.9,.12),(0,1.05,4.97),rd,.03,3)
    # rolling door + grafiti buatan sendiri
    dk=mat("rolling","#2a2f3b",rough=.5,metal=.4,grunge=.4); box("rolling",(1.5,.08,2.1),(.1,-.02,1.05),dk,.01,2); [box("rolling_bilah",(1.42,.03,.02),(.1,-.065,.12+.1*k),dk,.006,2) for k in range(20)]
    ink=r"C:\Windows\Fonts\Inkfree.ttf"
    for s,x,z,sz,r in (("GOTCHA",.05,1.8,.34,.05),("ZUZU",-.25,1.35,.42,-.08),("nori!",.45,1.05,.36,.12),("K.O.",-.3,.75,.36,.05),("mochi",.4,.42,.3,-.06)): text("grafiti",s,sz,(x,-.085,z),white if R.random()<.7 else mat("graf_pink","#e78bb0",grunge=.1),(math.pi/2,-r,0),.001,font=ink)
    for x in (-1.35,1.75): box("label",(.72,.03,.2),(x,-.02,1.75),mat("hijau_limau","#b5d334",rough=.6,grunge=.3),.006,2)
    mt=mat("meteran","#6d747b",rough=.5,metal=.5,grunge=.5,rust=.6); box("meteran",(.36,.2,.5),(-1.6,-.14,1.45),mt,.06,6); cyl("meteran_k",.09,.04,(-1.6,-.25,1.52),glass(),'Y'); box("meteran_t",(.2,.14,1.2),(-1.6,-.1,.6),mt,.02,3)
    box("genset",(1.0,.45,.7),(2.1,-.35,.38),mat("biru_kotak","#2f8fb5",rough=.5,grunge=.5,rust=.5),.03,4); [bag(x,-.45,k) for k,x in enumerate((-2.6,-2.95))]
    # rumah abu di belakang
    gy=mat("abu_panel","#b9b9b4",tex="painted_plaster_wall",size=2.5,tint=1,grunge=.4); box("belakang",(5.2,3.5,7.6),(-.9,D+2.2,3.8),gy,.03,2); [window(x,6.1,.95,1.3,D+.43,white,2,1,"#c9d2d6") for x in (-1.9,.3)]; box("kanopi",(4.2,.5,.16),(-.7,D+.25,7.05),white,.05,4); [box("panel",(.03,.03,2.7),(-3.3+.8*k,D+.44,6.2),gy,.008,1) for k in range(7)]
    prism("atap2",[(-4.0,7.6),(2.2,7.6),(1.8,8.35),(-3.6,8.35)],D+.05,D+4.2,rd,.04); dish(-1.6,D+.0,7.8,.6); ac_y=D+.25; box("ac_atas",(.8,.3,.5),(-.8,ac_y,5.5),white,.03,4); cyl("ac_kipas",.18,.02,(-.85,ac_y-.16,5.5),mat("biru_kotak"),'Y')
def bag(x,y,k):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=.24); r=random.Random(k)
    for v in bm.verts: a=math.atan2(v.co.y,v.co.x); v.co*=1+.05*math.sin(a*9+v.co.z*14+k); v.co.z=v.co.z*.95+(.14*max(0,v.co.z/.24)**6); 
    from_bm("kantong",bm,mat("plastik_biru","#2f62d8",rough=.25,coat=.5,grunge=.1),loc=(x,y,.2))
def lawson():
    use("BGN_lawson",LIB); M(); W,D,H=9.0,5.5,7.6; mv=mat("mauve","#a898a8",tex="painted_plaster_wall",size=2.6,tint=1,grunge=.35); al=mat("alumunium","#a9adb2",rough=.35,metal=.8,grunge=.3)
    box("lantai_atas",(W,D,H-3.1),(0,D/2,3.1+(H-3.1)/2),mv,.03,3); [box("pilar",(.4,D,3.1),(s*(W/2-.2),D/2,1.55),mv,.03,3) for s in (-1,1)]; box("dinding_blk",(W-.5,.1,3.1),(0,D-.6,1.55),white,0); box("lantai_dlm",(W-.6,D-.6,.06),(0,D/2-.2,.03),mat("lantai_toko","#d9dad6",rough=.15,grunge=.1),0); box("plafon",(W-.6,D-.6,.06),(0,D/2-.2,2.75),white,0)
    [box("neon",(.12,3.6,.04),(x,2.2,2.7),mat("neon","#f4fbff",grunge=0,emit=7),.01,2) for x in (-3.2,-1.6,0,1.6,3.2)]
    cols=["#d8262e","#f08a1c","#f2d21b","#2f9e52","#2a6fd0","#f3eee2","#e86aa0"]
    for y,x0,x1 in ((1.3,-3.8,-1.2),(1.3,1.0,3.8),(4.4,-3.9,3.9)):
        for q in range(4):
            z=.3+.42*q; box("rak",(x1-x0,.4,.03),((x0+x1)/2,y,z),white,.004,1); x=x0+.08
            while x<x1-.1: w=R.uniform(.09,.2); h=R.uniform(.16,.3); c=R.choice(cols); box("produk",(w,.22,h),(x+w/2,y-.05,z+.02+h/2),mat("prod"+c,c,rough=.4,grunge=.05),.012,2); x+=w+.015
    for x in [-4.2+1.05*k for k in range(9)]: box("tiang_kaca",(.06,.09,2.7),(x,.12,1.35),al,.008,2)
    for z in (.1,.95,2.05,2.68): box("rel_kaca",(W-.7,.07,.05),(0,.12,z),al,.008,2)
    box("kaca_toko",(W-.7,.01,2.6),(0,.12,1.4),glass("kaca_toko","#e6f0f2",.03),0); [box("poster",(.45,.01,.62),(x,.09,1.35),mat("poster"+c,c,rough=.6,grunge=.1),0) for x,c in ((-2.6,"#c93434"),(-.55,"#efe9dc"),(2.65,"#f0c53a"),(3.4,"#4f8fd8"))]
    # papan nama
    bl=mat("lawson_biru","#1f56c4",rough=.25,coat=.8,grunge=.12,emit=.25); wt=mat("lawson_putih","#f7f8fa",rough=.25,coat=.6,grunge=.12,emit=.35); z=3.35
    box("ls_papan",(W+.1,.42,.86),(0,-.16,z),wt,.03,4); box("ls_biru",(W+.1,.02,.5),(0,-.38,z+.06),bl,.004,1); box("ls_pink",(W+.1,.02,.05),(0,-.38,z-.3),mat("lawson_pink","#d8437c",rough=.3,grunge=.1,emit=.25),.003,1)
    text("ls_teks","LAWSON",.46,(-1.3,-.395,z+.06),wt,depth=.012,font=r"C:\Windows\Fonts\georgiab.ttf" if os.path.exists(r"C:\Windows\Fonts\georgiab.ttf") else FONT); [box("ls_sambung",(.015,.02,.86),(-W/2+1.5*k,-.385,z),mat("sambungan","#9fb0cf",grunge=0),0) for k in range(1,6)]
    box("spanduk",(2.6,.02,.32),(-1.1,-.02,2.55),mat("spanduk","#f1c232",rough=.7,grunge=.15),.004,1); text("spanduk_t","おにぎり 全品100円",.2,(-1.1,-.035,2.55),black)
    for q in range(2): # balkon
        z=4.15+q*1.95; box("balkon",(W+.05,.7,.75),(0,-.2,z+.1),mv,.03,3); box("balkon_atas",(W+.1,.8,.08),(0,-.2,z+.5),concrete,.02,2); [window(x,z+1.0,1.7,.85,-.01,al,2,1,"#8b98a8") for x in (-3,-.4,2.4)]
    ac(3.7,-.3,4.62); cyl("pipa",.05,H,(-W/2+.15,-.06,H/2),white)
def small_house(name,wall,roof,W=4.2,H=4.6,tex="painted_plaster_wall",seed=0):
    use(name,LIB); M(); D=4; w=mat("w"+wall+tex,wall,tex=tex,size=2.2,tint=.9,grunge=.4); r=mat("r"+roof,roof,rough=.45,grunge=.4); box("dinding",(W,D,H),(0,D/2,H/2),w,.02,2)
    a=math.atan2(1.2,D/2+.4)
    for s in (-1,1):
        box("atap",(W+.3,math.hypot(1.2,D/2+.4),.1),(0,D/2+s*(D/4+.2),H+.6),r,.02,2,rot=(-s*a,0,0)); 
        for k in range(int((W+.3)/.24)+1): x=-W/2-.1+.24*k; tube("genteng",[(x,D/2,H+1.26),(x,D/2+s*(D/2+.4),H+.06)],.05,r,res=2)
    cyl("bubungan",.09,W+.35,(0,D/2,H+1.27),r,'X'); prism("gevel",[(0,0),(1,0)] and [(-.01,H),(D+.01,H),(D/2,H+1.1)],-W/2,W/2,w,rot=(0,0,math.pi/2),loc=(0,0,0))
    window(-W*.22,3.45,1.2,.95,-.01,white,2,1); window(W*.25,3.45,.8,.8,-.01,white,2,2); window(-W*.24,1.45,1.3,1.0,-.01,wood2,3,2); xdoor(W*.22,.95,2.05,-.03); box("kanopi",(1.5,.7,.07),(W*.22,-.3,2.4),r,.015,2,rot=(.15,0,0)); ac(-W*.05,-.3,0); pot(W*.42,-.35,seed+20,.8); pot(-W*.42,-.35,seed+30,.6)
def props():
    M()
    use("PR_pos",LIB); pr=mat("merah_pos","#cf2a24",rough=.35,coat=1,grunge=.45,dirt="#4a1210"); cyl("pos_t",.07,.75,(0,0,.37),iron); box("pos",(.5,.42,.62),(0,0,1.05),pr,.06,7); box("pos_topi",(.56,.48,.1),(0,0,1.38),pr,.04,6); box("pos_celah",(.34,.03,.12),(0,-.215,1.2),iron,.015,3); box("pos_lubang",(.28,.02,.03),(0,-.232,1.2),black,.004,1); text("pos_teks","〒",.2,(0,-.215,.95),white,depth=.008)
    use("PR_sampah",LIB); b=mat("biru_sampah","#2f63c4",rough=.4,coat=.5,grunge=.45); box("sampah",(.42,.4,.62),(0,0,.31),b,.04,5,taper=1.12); box("sampah_k",(.52,.5,.09),(0,0,.66),b,.03,5); box("sampah_tutup",(.5,.48,.26),(0,0,.8),b,.05,6,taper=.72); [cyl("lubang",.065,.05,(s*.1,-.225,.8),black,'Y',.004,28,rot=(-.27,0,0)) for s in (-1,1)]
    use("PR_cone",LIB); o=mat("oranye_cone","#ef5a26",rough=.45,grunge=.35); box("cone_alas",(.4,.4,.045),(0,0,.025),o,.015,4); cyl("cone",.14,.6,(0,0,.34),o,bev=.01,r2=.035); cyl("cone_p",.108,.16,(0,0,.36),white,bev=.002,r2=.083)
    use("PR_bangku",LIB); [box("bilah",(1.5,.14,.05),(0,y,z),wood,.02,4,rot=(r,0,0)) for y,z,r in ((-.18,.45,0),(-.02,.45,0),(.14,.45,0),(.24,.66,1.35),(.28,.86,1.35))]; [(box("kaki",(.06,.42,.45),(s*.55,0,.22),iron,.01,2),box("kaki2",(.06,.05,.55),(s*.55,.27,.68),iron,.01,2)) for s in (-1,1)]
    use("PR_tiang",LIB); cyl("tiang",.15,8.6,(0,0,4.3),concrete,bev=.01,r2=.11); [box("palang",(1.8,.09,.09),(0,-.1,z),iron,.01,2) for z in (7.9,7.3)]; [cyl("isolator",.045,.13,(x,-.1,z+.1),white,bev=.015,n=20) for x in (-.8,-.35,.35,.8) for z in (7.9,7.3)]; cyl("trafo",.24,.7,(.38,-.05,6.5),mat("abu_trafo","#9aa3a8",rough=.5,metal=.3,grunge=.4),bev=.03); [cyl("gelang",.155,.03,(0,0,z),iron) for z in (2.2,2.35,5.9,6.2)]; [cyl("pijakan",.012,.4,(0,0,2.6+.4*k),iron,'X') for k in range(8)]; box("iklan",(.34,.03,.8),(0,-.17,2.9),mat("iklan","#f0c53a",rough=.6,grunge=.3),.004,1); text("iklan_t","銭\n湯\n→",.22,(0,-.19,3.12),mat("iklan_m","#b5281f",grunge=0))
    use("PR_rambu",LIB); cyl("t",.03,2.5,(0,0,1.25),white); cyl("r",.3,.02,(0,-.04,2.35),mat("rambu_biru","#1f5fc0",rough=.35,coat=.5,grunge=.2),'Y',.004,48); text("p","↑",.42,(0,-.055,2.33),white); box("s",(.5,.02,.2),(0,-.04,1.92),white,.004,1); text("s2","一方通行",.105,(0,-.055,1.92),mat("rambu_teks","#1f4fa0",grunge=0))
    use("PR_pagar",LIB); [cyl("pg_t",.055,.8,(x,0,.4),white) for x in (-1,1)]; [cyl("pg_b",.085,.06,(x,0,.87),mat("reflektor","#ff7a3c",rough=.2,coat=1,grunge=.1,emit=.4),'Y',.02,28) for x in (-1,1)]; [cyl("pg_r",.035,2.0,(0,0,z),white,'X') for z in (.35,.6)]
    use("PR_rumput",LIB); rg=np.random.default_rng(1); n=260; P=np.c_[rg.normal(0,.2,n),rg.normal(0,.08,n),np.zeros(n)]; me=[]; V=[];F=[]
    for i,p in enumerate(P): h=rg.uniform(.08,.24); d=rg.normal(0,.07,2); w=.007; V+=[(p[0]-w,p[1],0),(p[0]+w,p[1],0),(p[0]+w*.7+d[0]*.4,p[1]+d[1]*.4,h*.6),(p[0]-w*.7+d[0]*.4,p[1]+d[1]*.4,h*.6),(p[0]+d[0],p[1]+d[1],h)]; k=i*5; F+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
    m=bpy.data.meshes.new("rumput"); m.from_pydata(V,[],F); m.attributes.new("rnd","FLOAT","POINT").data.foreach_set("value",np.repeat(rg.random(n),5)); link(bpy.data.objects.new("rumput",m),leafmat("rumput","#4d7a22","#a9c243"))
def build_lib():
    global LIB
    LIB=use("ASET")
    M(); brick_cafe(); blue_shop(); orange_house(); lawson(); vending("VM_merah","#d4231f"); vending("VM_biru","#2d6fae",False); props()
    small_house("BGN_rumah_a","#e6d9bd","#3e5f73",4.4,4.6,seed=1); small_house("BGN_rumah_b","#c9a06a","#6b3f33",5,5.0,"yellow_brick",2); small_house("BGN_rumah_c","#dfe3df","#2f7a68",3.8,4.4,seed=3)
    tree("PH_a",3); tree("PH_b",11,4.8,1.8); tree("PH_c",23,3.6,1.2,("#4f8f2a","#b9d43e")); bush("SM_a",1); bush("SM_b",2,(1.6,.7,.9),2300); bush("SM_gelap",4,(3.2,1.8,2.6),5200,("#1f5a24","#6da536"),.17)
