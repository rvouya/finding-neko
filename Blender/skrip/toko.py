"""Isi Lawson (koordinat lokal BGN_lawson: depan y=0, x -4..4) -> neko_detektif/Assets/Model/toko.fbx, satu atlas toko.png.  blender -b --factory-startup -P scripts/toko.py [-- foto]"""
import bpy,os,sys,random; from math import sin,cos,pi; from mathutils import Vector
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../neko_detektif")); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; random.seed(4)
V=[];F=[];UV=[];MI=[]
def petak(n): x,y=n%8/8,1-(n//8+1)/8; e=.004; return (x+e,y+e,x+.125-e,y+.125-e)
def px(x,y,w,h): return (x/2048,1-(y+h)/2048,(x+w)/2048,1-y/2048)
PUTIH,BIRU,ABU,HARGA=36,37,38,39
def muka(P,uv,m=0):
    k=len(V); V.extend(P); F.append(tuple(range(k,k+len(P)))); u0,v0,u1,v1=uv; UV.extend([(u0,v0),(u1,v0),(u1,v1),(u0,v1)] if len(P)==4 else [((u0+u1)/2,(v0+v1)/2)]*len(P)); MI.append(m)
def tepi(uv): u0,v0,u1,v1=uv; a=u0+(u1-u0)*.04; b=v0+(v1-v0)*.02; return (a,b,a+.0004,b+.0004)
def kotak(c,d,n,samping=None,m=0):
    """n: petak/uv untuk sisi depan (-y); sisi lain warna tepi."""
    uv=petak(n) if isinstance(n,int) else n; t=tepi(uv) if samping is None else petak(samping); (x,y,z),(a,b,h)=c,(d[0]/2,d[1]/2,d[2]/2); q=lambda i,j,k:(x+i*a,y+j*b,z+k*h)
    muka([q(-1,-1,-1),q(1,-1,-1),q(1,-1,1),q(-1,-1,1)],uv,m); muka([q(1,1,-1),q(-1,1,-1),q(-1,1,1),q(1,1,1)],t,m); muka([q(1,-1,-1),q(1,1,-1),q(1,1,1),q(1,-1,1)],t,m); muka([q(-1,1,-1),q(-1,-1,-1),q(-1,-1,1),q(-1,1,1)],t,m); muka([q(-1,-1,1),q(1,-1,1),q(1,1,1),q(-1,1,1)],t,m); muka([q(-1,1,-1),q(1,1,-1),q(1,-1,-1),q(-1,-1,-1)],t,m)
def kantong(x,y,z,w,h,n):
    """Kemasan menggembung: tengah lebih tebal."""
    u0,v0,u1,v1=petak(n); g=[(0,.0),(.25,.75),(.5,1),(.75,.75),(1,0)]; t=.055
    for i in range(4):
        for j in range(4):
            q=lambda a,b:(x+(g[a][0]-.5)*w,y-t*g[a][1]*g[b][1],z+g[b][0]*h); muka([q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)],(u0+(u1-u0)*g[i][0],v0+(v1-v0)*g[j][0],u0+(u1-u0)*g[i+1][0],v0+(v1-v0)*g[j+1][0]))
def putar(x,y,z,prof,n,seg=12,tutup=PUTIH):
    """prof [(r,h,v)]: v = posisi di petak 0..1, None = warna tutup"""
    u0,v0,u1,v1=petak(n); tt=petak(tutup) if isinstance(tutup,int) else tutup
    for (r0,h0,a),(r1,h1,b) in zip(prof,prof[1:]):
        for k in range(seg):
            c0,c1=k*2*pi/seg,(k+1)*2*pi/seg; P=[(x+r0*cos(c0),y+r0*sin(c0),z+h0),(x+r0*cos(c1),y+r0*sin(c1),z+h0),(x+r1*cos(c1),y+r1*sin(c1),z+h1),(x+r1*cos(c0),y+r1*sin(c0),z+h1)]
            muka(P,tt if a is None or b is None else (u0+(u1-u0)*k/seg,v0+(v1-v0)*a,u0+(u1-u0)*(k+1)/seg,v0+(v1-v0)*b))
    r,h,_=prof[-1]; muka([(x+r*cos(k*2*pi/seg),y+r*sin(k*2*pi/seg),z+h) for k in range(seg)],tt)
def botol(x,y,z,n): putar(x,y,z,[(.034,0,0),(.036,.02,.1),(.036,.15,.8),(.014,.195,1),(.014,.2,None),(.016,.2,None),(.016,.222,None)],n)
def cup(x,y,z,n): putar(x,y,z,[(.038,0,0),(.05,.1,1),(.052,.1,None),(.052,.108,None)],n,14)
def rak(x0,x1,y,susun,isi,dalam=.36,punggung=True):
    """Rak menghadap jendela. susun: tinggi tiap papan; isi[k](x,y,z) -> lebar yang dipakai."""
    xm,w=(x0+x1)/2,x1-x0; top=susun[-1]+.42
    if punggung: kotak((xm,y+dalam/2+.02,top/2+.04),(w,.04,top),PUTIH,PUTIH)
    for x in (x0,x1): kotak((x,y,top/2+.04),(.03,dalam+.06,top),PUTIH,PUTIH)
    kotak((xm,y,.09),(w,dalam,.12),ABU,ABU)
    for k,z in enumerate(susun):
        kotak((xm,y,z-.015),(w,dalam,.03),PUTIH,PUTIH); u=petak(HARGA)
        for q in range(max(1,round(w/.42))): a=x0+w*q/max(1,round(w/.42)); b=a+w/max(1,round(w/.42)); muka([(a,y-dalam/2-.012,z-.05),(b,y-dalam/2-.012,z-.05),(b,y-dalam/2-.004,z+.012),(a,y-dalam/2-.004,z+.012)],u)
        x=x0+.05
        while x<x1-.12:
            n=isi[k%len(isi)]; f,p=n; g=random.choice(p); L={"kantong":.2,"cup":.115,"botol":.085,"onigiri":.135,"bento":.25,"roti":.19,"majalah":.23}[f]
            for baris in range(random.randint(2,4)):          # satu macam barang berjajar 2-4
                if x+L>x1-.03: break
                c=x+L/2; r=random.uniform(-.008,.008)
                if f=="kantong":
                    if random.random()<.95: kantong(c,y-.06+r,z,L*.94,.25,g); kantong(c,y+.03,z,L*.94,.25,g)
                elif f=="cup": [cup(c,y+d,z+t,g) for d in (-.1,.02) for t in (0,.109)]
                elif f=="botol": [botol(c,y+d+r,z,g) for d in (-.1,.0)]
                elif f=="onigiri":
                    for d in (-.1,.0): u0,v0,u1,v1=petak(g); a=[(c-.058,y+d-.02,z),(c+.058,y+d-.02,z),(c+.012,y+d+.0,z+.11),(c-.012,y+d+.0,z+.11)]; b=[(p_[0],p_[1]+.05,p_[2]) for p_ in a]; muka(a,(u0,v0,u1,v1)); muka([b[1],b[0],b[3],b[2]],(u0,v0,u1,v1)); [muka([a[j],b[j],b[(j+1)%4],a[(j+1)%4]][::-1],tepi(petak(PUTIH))) for j in range(4)]
                elif f=="bento": k0=len(V); kotak((c,y-.02,z+.03),(L*.92,.2,.05),ABU,ABU); muka([(c-L*.45,y-.12,z+.056),(c+L*.45,y-.12,z+.056),(c+L*.45,y+.08,z+.057),(c-L*.45,y+.08,z+.057)],petak(g)); muka([(c-L*.45,y-.121,z+.005),(c+L*.45,y-.121,z+.005),(c+L*.45,y-.121,z+.055),(c-L*.45,y-.121,z+.055)],petak(g))
                elif f=="roti": kantong(c,y-.03+r,z,L*.95,.16,g)
                else: kotak((c,y+.02,z+.15),(L*.93,.02,.3),g)
                x+=L+.008
            x+=random.choice((0,.0,.03))
camilan,mie,minum,nasi=("kantong",list(range(12))),("cup",[12,13,14,15]),("botol",list(range(16,24))),("onigiri",[24,25,26,27])
# kiri: rak majalah di jendela; belakangnya dua gondola camilan
rak(-3.95,-1.25,.62,(.42,.82),[("majalah",list(range(30,36)))],.26)
rak(-3.95,-1.25,2.0,(.2,.62,1.04,1.46),[camilan,camilan,mie,camilan]); rak(-3.95,-1.25,3.2,(.2,.62,1.04,1.46),[mie,camilan,camilan,("roti",[29])])
# belakang: kulkas minuman menyala (bahan 1 = menyala)
kotak((-.9,4.72,1.2),(6.2,.05,2.3),PUTIH,PUTIH,1); kotak((-.9,4.4,2.44),(6.2,.6,.3),BIRU,BIRU,1); kotak((-.9,4.4,.1),(6.2,.6,.2),ABU,ABU)
for q in range(5):
    z=.24+.42*q; kotak((-.9,4.45,z-.012),(6.2,.42,.024),PUTIH,PUTIH); x=-3.95
    while x<2.15:
        g=random.choice(range(16,24))
        for _ in range(random.randint(3,6)):
            if x<2.15: k0=len(MI); botol(x,4.3,z,g); MI[k0:]=[1]*(len(MI)-k0); x+=.082
for k in range(9): kotak((-4.0+k*.775,4.13,1.25),(.05,.06,2.1),ABU,ABU)
for k in range(8): kotak((-3.72+k*.775,4.08,1.2),(.025,.03,.5),PUTIH,PUTIH)
# tengah belakang: lemari dingin onigiri & bento
rak(.0,1.75,3.1,(.3,.68,1.02,1.36),[("bento",[28]),nasi,nasi,nasi])
# kanan: kasir, mesin kasir, etalase gorengan, papan menu
kotak((3.05,2.0,.45),(1.9,.6,.9),PUTIH,PUTIH); kotak((3.05,1.69,.62),(1.9,.02,.22),BIRU,BIRU); kotak((3.05,2.0,.92),(2.0,.7,.04),ABU,ABU)
kotak((2.55,2.05,.98),(.36,.32,.09),ABU,ABU); kotak((2.55,2.0,1.17),(.38,.04,.27),px(1536,1280,512,384),ABU,1)
kotak((3.45,2.05,.97),(.8,.42,.06),BIRU,BIRU); kotak((3.45,2.05,1.36),(.8,.42,.05),BIRU,BIRU,1); [kotak((3.07+.76*k,2.05,1.16),(.025,.4,.36),ABU,ABU) for k in (0,1)]
for i in range(6):
    for j in range(2): x,y=3.16+i*.115,1.95+j*.13; putar(x,y,1.0,[(.03,0,.4),(.045,.025,.5),(.035,.055,.6)],29,8,tepi(petak(8)) if False else px(1536-512+230,1280+390,8,8))
for k in range(3): kotak((2.35+k*.72,4.6,2.05),(.66,.04,.5),(28,29,24)[k],ABU,1)
rak(2.35,3.95,4.3,(.9,1.3),[("kantong",[3,7,11])],.3)
# depan: pintu otomatis dua daun, stiker, keset, poster di kaca
for x0 in (-1.02,.04):
    for x in (x0+.03,x0+.95): kotak((x,.045,1.2),(.06,.05,2.3),BIRU,BIRU)
    for z in (.09,2.32): kotak((x0+.49,.045,z),(.98,.05,.09),BIRU,BIRU)
    kotak((x0+.49,.03,1.42),(.3,.008,.225),px(1536,1664,512,384),PUTIH)
kotak((0,-.32,.012),(1.7,.55,.02),ABU,ABU)
for x,q in ((-2.62,0),(1.58,512),(2.63,1024)): kotak((x,.07,1.5),(.62,.008,.93),px(q,1280,512,768),PUTIH)
m=bpy.data.meshes.new("toko"); m.from_pydata(V,[],F); u=m.uv_layers.new(); u.data.foreach_set("uv",[c for p in UV for c in p]); 
for n in ("toko","toko_terang"):
    b=bpy.data.materials.new(n); b.use_nodes=True; t=b.node_tree.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(R+"/Assets/Model/toko.png"); p=b.node_tree.nodes["Principled BSDF"]; b.node_tree.links.new(t.outputs[0],p.inputs["Base Color"]); b.node_tree.links.new(t.outputs[0],p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value=.9 if n!="toko" else .25; m.materials.append(b)
m.polygons.foreach_set("material_index",MI); o=bpy.data.objects.new("toko",m); s.collection.objects.link(o); print("UKUR toko muka",len(F))
if "foto" in sys.argv:
    w=s.world=bpy.data.worlds.new("w"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.75,.78,.8,1); c=s.camera=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(c); c.location=(0,-4.2,1.6); c.rotation_euler=(pi/2-.03,0,0); c.data.lens=26; s.render.engine="BLENDER_EEVEE_NEXT"; s.view_settings.view_transform="Standard"; s.render.resolution_x,s.render.resolution_y=1600,760; s.render.image_settings.file_format="JPEG"; s.render.filepath=R+"/Logs/toko.jpg"; bpy.ops.render.render(write_still=True)
bpy.ops.export_scene.fbx(filepath=R+"/Assets/Model/toko.fbx",object_types={"MESH"},apply_scale_options="FBX_SCALE_ALL",mesh_smooth_type="FACE",bake_anim=False)
