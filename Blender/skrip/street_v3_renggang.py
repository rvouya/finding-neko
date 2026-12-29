"""Jalan panjang ~270 m, 6 distrik. Simpan ke jalan_jepang_v2.blend."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib; from lib import *; import van, props, props2, random, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; r=random.Random(20)
props2.build_all(); LC=bpy.context.view_layer.layer_collection.children["ASET"]
root=van.build(); V=bpy.data.collections["VAN"]
for p in [o for o in V.objects if o.type=="EMPTY" and o.name!="VAN_root"]:
    k=[o for o in p.children if o.type in("MESH","CURVE","FONT")]; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in k]; bpy.context.view_layer.objects.active=k[0]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); bpy.context.view_layer.objects.active.name=p.name+"_mesh"
LC.exclude=True
def I(c,x,y,z=0,rz=0,sc=1):
    o=bpy.data.objects.new(c,None); o.instance_type="COLLECTION"; o.instance_collection=bpy.data.collections[c]; link(o); o.location=(x,y,z); o.rotation_euler[2]=math.radians(rz); o.scale=(sc,)*3; o.empty_display_size=.3; return o
X0,X1=-45,250; RIV=(41,59); PAD=(146,177)   # sungai/laut terbuka dan sawah
use("BANGUNAN"); F=4.25
for c,x,dy in (("BGN_rumah_e",-29.5,.5),("BGN_rumah_d",-24.2,.9),("BGN_rumah_c",-18.7,.7),("BGN_rumah_a",-13.6,.25),("BGN_kafe_bata",-6.3,0),("BGN_awning_biru",.15,.1),("BGN_oranye",9.6,.35),("BGN_lawson",19.4,.5),("BGN_rumah_b",27.4,.3),("BGN_rumah_f",34.4,.8),
    ("BGN_ramen",64.2,.15),("BGN_barber",69.1,.4),("BGN_tutup_a",73.8,.2),("BGN_tabako",79.4,0),("BGN_sento",87.6,1.7),("BGN_tutup_b",95.3,.3),("BGN_udon",100.1,.1),("BGN_rumah_d",106,.7),
    ("BGN_rel",112,-F),("BGN_kuil",122.5,.9),("BGN_rumah_e",130.8,.4),("BGN_rumah_a",135.9,.9),("BGN_rumah_c",141.4,.3),
    ("BGN_rumah_f",180.6,.6),("BGN_tutup_a",186.0,.2),("BGN_rumah_b",197.4,.5),("BGN_tutup_b",202.3,.1),("BGN_tabako",206.8,.4),("BGN_rumah_d",212.3,.9),("BGN_rumah_e",233.5,.6),("BGN_rumah_f",239.6,.2)): I(c,x,F+dy,0 if c=="BGN_rel" else .0)
for c,x,y,rz in (("b",-27,13.2,-5),("b",-9,13.5,8),("c",-1.5,14.5,-6),("a",3.6,13,4),("d",14.6,15,-10),("c",26,14,5),("f",34,14.5,-7),("e",66.5,13.4,6),("a",74,14.6,-4),("f",80.2,12.8,9),("c",97,14,-8),("b",103.6,13,3),("d",134,14,7),("a",184,14,-6),("e",192,15.5,4),("c",200,13,-3),("f",208.6,14.2,8),("b",236,14,-5)): I(f"BGN_rumah_{c}_L1",x,y,1.4,rz)
use("PROPS")
for c,x,y,rz in (("VM_biru",-3.55,4.0,0),("VM_merah",3.75,4.05,0),("PR_sampah",4.72,3.95,-6),("PR_pos",-10.6,3.6,5),("PR_bangku",-11.9,3.75,2),("PR_cone",5.5,2.95,20),("PR_cone",13.5,2.8,-10),("PR_rambu",13.2,2.95,-4),("PR_rambu",-16.2,2.95,3),("VM_merah",24.6,4.1,0),("VM_biru",25.9,4.15,0),("PR_sampah",23.6,4.05,4),
    ("PR_sepeda",-8.6,3.75,6),("PR_sepeda",67.0,3.8,-8),("PR_sepeda",80.9,3.7,172),("PR_payung",76.4,4.05,40),("VM_merah",82.2,4.1,0),("PR_pos",83.2,3.7,-4),("PR_bangku",92.6,3.8,1),("PR_sampah",71.4,4.0,8),("PR_cone",109.6,2.9,0),("PR_cone",110.1,3.3,30),("PR_rambu",61.2,2.95,2),("VM_biru",127.4,4.0,0),("PR_halte",163.5,3.15,0),("VM_merah",167.6,3.9,0),("PR_sepeda",160.4,3.8,14),
    ("PR_pos",190.2,3.7,3),("PR_bangku",192,3.8,-3),("PR_sampah",209.6,4,-12),("PR_rambu",194.6,2.95,-5),("PR_cone",217.2,3.1,12),("PR_lahan",221.8,4.4,0)): I(c,x,y,.14,rz)
[I("PR_pagar",42+2.06*k,4.95,.14) for k in range(9)]; [I("PR_pagar",x,4.95,.14) for x in (147.6,149.7,151.8,170.9,173,175.1)]; I("PR_perahu",53,17,-1.62,24); I("PR_perahu",46.5,34,-1.62,-15,1.2)
use("TANAMAN")
for c,x,y,sc in (("PH_a",5.1,5.6,1.0),("PH_b",14.1,5.2,1.0),("PH_c",-16.1,4.4,1),("PH_a",30.7,4.9,1.05),("PH_b",-10.3,7.6,1.2),("PH_c",3.6,7.4,1.3),("PH_b",-4.2,9,1.2),("PH_b",-9.2,-6.6,1.05),("PH_a",7.0,-7.0,1.05),("PH_c",22.6,-6.6,1.1),
    ("PH_sakura",38.6,5.2,1.1),("PH_sakura",61.2,5.6,1.0),("PH_a",83.0,6.6,1.0),("PH_sakura",92.9,6.2,.95),("PH_sakura",117.6,5.6,1.15),("PH_sakura",126.6,6.4,1.0),("PH_b",119.4,10.5,1.4),("PH_a",125.4,11,1.5),("PH_c",138.7,5.6,1),("PH_b",157.8,7.2,1.25),("PH_sakura",189.4,5.8,1.1),("PH_a",209.6,6.6,1),("PH_sakura",226.6,8.4,1.35),("PH_c",216.6,9.6,1.1),
    ("PH_sakura",52,-7,1.1),("PH_a",76.6,-6.8,1.1),("PH_c",98,-7,1),("PH_b",131.5,-6.8,1.1),("PH_sakura",171,-7,1.1),("PH_a",199,-6.7,1.05)): I(c,x,y,.1,r.uniform(0,360),sc)
free=lambda x,m=0:not(RIV[0]-m<x<RIV[1]+m or PAD[0]-m<x<PAD[1]+m)
x=X0+5
while x<X1:                                   # pagar semak: LOD1 dekat, impostor jauh; jarak acak
    if free(x,1.5): I("SM_gelap_jauh",x,(16 if 119<x<126 else 10.4)+r.uniform(-.6,1.5),r.uniform(-.3,.5),r.uniform(-25,25),r.uniform(.9,1.5))
    x+=r.uniform(2.9,4.6)
x=X0-20
while x<X1+30:
    if not RIV[0]-3<x<RIV[1]+3: k=r.choice(("SM_gelap_IMP","SM_gelap_IMP","PH_b_IMP","PH_c_IMP")); I(k,x,r.uniform(42,50) if PAD[0]-3<x<PAD[1]+3 else r.uniform(19,24),r.uniform(-.7,-.1),r.uniform(-9,9),r.uniform(1.6,2.3) if k[0]=="S" else r.uniform(1.5,1.95))
    x+=r.uniform(2.6,5.2)
for c,x,y,sc in (("SM_a",-10.9,4.6,.7),("SM_a",4.75,4.7,.8),("SM_b",-15.9,4.8,.6),("SM_a",13.6,4.6,.8),("SM_b",30.9,5.2,.7),("SM_a",24.4,5.3,.9),("SM_b",60.8,5.3,.9),("SM_a",77,4.8,.6),("SM_b",118.4,5.4,1),("SM_b",126.8,5.2,.9),("SM_a",178,5,.9),("SM_b",183.4,5.1,.6),("SM_b",217.5,6,1),("SM_a",227.8,5.6,1.1),("SM_b",224.2,9.8,1.3)): I(c,x,y,.14,r.uniform(-20,20),sc)
for _ in range(230): I("PR_rumput",r.uniform(X0+5,X1-5),r.choice((2.36,2.4,4.15,4.22))+r.uniform(-.05,.05),.0 if r.random()<.35 else .13,r.uniform(-12,12),r.uniform(.5,1.05))
for _ in range(95): I("PR_rumput",218+r.uniform(0,10.5),4.7+r.uniform(0,5.5),.05,r.uniform(0,360),r.uniform(1.2,3))   # lahan kosong
for i in range(11):
    for j in range(9): I("PR_padi",147.6+2.9*i,7.6+3.05*j+(j//3)*.7,-.05,r.choice((0,180))+r.uniform(-2,2),r.uniform(.97,1.05))
use("JALAN"); LEN=X1-X0; MX=(X0+X1)/2
asp=mat("aspal","#6f7480",tex="asphalt_02",size=3,tint=.8,bump=1.3,grunge=.25,dirt="#2a2c34")
# genangan tipis: roughness turun di area noise -> terlihat di planar reflection
N=asp.node_tree.nodes; L=asp.node_tree.links; b=next(n for n in N if n.type=="BSDF_PRINCIPLED"); src=b.inputs["Roughness"].links[0].from_socket; tc=next(n for n in N if n.type=="TEX_COORD"); nz=N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=.35; nz.inputs["Detail"].default_value=3; L.new(tc.outputs["Object"],nz.inputs["Vector"])
mr=N.new("ShaderNodeMapRange"); mr.inputs[1].default_value=.63; mr.inputs[2].default_value=.72; mr.inputs[3].default_value=1; mr.inputs[4].default_value=.12; L.new(nz.outputs[0],mr.inputs[0]); mu=N.new("ShaderNodeMath"); mu.operation="MULTIPLY"; L.new(src,mu.inputs[0]); L.new(mr.outputs[0],mu.inputs[1]); L.new(mu.outputs[0],b.inputs["Roughness"])

tr=mat("trotoar","#cfc3b0",tex="concrete_pavement",size=2.4,tint=.9,grunge=.4); kb=mat("kerb","#aaa59b",tex="concrete_wall_008",size=2,tint=.8,grunge=.5); ln=mat("marka","#e9e6da",tex="asphalt_02",size=1.5,tint=1,grunge=.35); ty=mat("ubin_kuning","#e3b324",rough=.6,grunge=.5); gr=mat("tanah","#6f8a3a",tex="leafy_grass",size=2.5,tint=.6)
box("aspal",(LEN,5.6,.1),(MX,-.45,-.05),asp,0); box("tanah2",(LEN+400,130,.1),(MX,-68.2,-.02),gr,0)
for a,b_ in ((X0-40,RIV[0]),(RIV[1],X1+40)): box("tanah",(b_-a,60,2.2),((a+b_)/2,34.2,-1.07),gr,0); box("tanggul",(.4,60,1.95),((a if a>0 else b_),34.2,-.9),mat("beton"),.03,2)
wt=mat("air","#2f6f96",rough=.08,grunge=0,noise=1.2,bump=9); box("air",(1300,1000,.1),(100,200,-1.75),wt,0)
for y,w in ((3.75,2.7),(-4.55,2.2)): box("trotoar",(LEN,w,.14),(MX,y,.07),tr,0)
# kerb digabung jadi satu mesh (batching)
bm=bmesh.new(); x=X0
while x<X1:
    l=r.uniform(.92,.99)
    for y in (2.36,-3.36): v=bmesh.ops.create_cube(bm,size=1)["verts"]; bmesh.ops.transform(bm,matrix=Matrix.Translation((x+l/2,y,.075+r.uniform(-.006,.006)))@Matrix.Diagonal((l-.012,.2,.17,1)),verts=v)
    x+=l
from_bm("kerb",bm,kb,bev=.022)
box("ubin",(LEN,.3,.012),(MX,2.85,.146),ty,0)
bm=bmesh.new()   # 1 m ubin timbul, diulang dgn Array
for i in range(10):
    for j in range(3): v=bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=.032,radius2=.022,depth=.014)["verts"]; bmesh.ops.translate(bm,verts=v,vec=(i*.1,2.75+j*.1,.158))
o=from_bm("ubin_bintik",bm,ty,loc=(X0,0,0)); a=o.modifiers.new("ulang","ARRAY"); a.count=int(LEN); a.use_relative_offset=False; a.use_constant_offset=True; a.constant_offset_displace=(1,0,0)
box("garis",(LEN,.11,.006),(MX,2.05,.003),ln,0); box("garis",(LEN,.11,.006),(MX,-3.05,.003),ln,0); ZB=(15.0,97.8,195.0); [box("putus",(1.6,.11,.006),(X0+3+k*3.4,-.45,.003),ln,0) for k in range(int(LEN/3.4)) if all(abs(X0+3+k*3.4-z)>2.4 for z in ZB+(112,))]
[box("zebra",(2.6,.36,.006),(z,-2.75+k*.66,.004),ln,0) for z in ZB for k in range(8)]; [box("henti",(.35,2.3,.006),(112-3.4,-1.75,.004),ln,0)]
for q in (-2.4,72.5,133): cyl("manhole",.32,.012,(q,.9,.002),mat("besi_tutup","#4c4f55",rough=.5,metal=.7,grunge=.5),bev=.003,n=48); [tube("manhole_r",[(q+w*math.cos(a),.9+w*math.sin(a),.01) for a in [i*math.tau/36 for i in range(36)]],.007,mat("besi_tutup"),True,res=1) for w in (.1,.18,.26)]
# tiang dan kabel: jarak tidak seragam
P=[-41,-26.2,-9.95,5.25,24.2,40.2,60.1,77.6,93.8,108.7,128.6,145.1,161.0,178.3,194.0,214.9,231.1,246]; bk=mat("hitam"); use("PROPS"); [I("PR_tiang",p,2.97,.14,r.uniform(-3,3)) for p in P]; use("JALAN")
for a,b_ in zip(P,P[1:]):
    for off,z,sag in ((-.8,8.2,.55),(-.35,8.2,.7),(.8,8.2,.5),(-.8,7.55,.8),(.35,7.5,.95),(0,6.2,1.0)): tube("kabel",[(a+(b_-a)*t/16,2.97+off*.12,.14+z-sag*4*(t/16)*(1-t/16)) for t in range(17)],.013,bk,res=1)
for x0,y1,z1 in ((-9.95,4.5,5.4),(5.25,4.7,3.4),(24.2,5,6.6),(77.6,4.5,4.4),(93.8,4.8,5),(194,4.9,4.6),(214.9,5,4.4)): tube("kabel_rumah",[(x0+(2.2*t/10),3+(y1-3)*t/10,7.4+(z1-7.4)*t/10-.5*math.sin(math.pi*t/10)) for t in range(11)],.011,bk,res=1)
# gunung: plane bersiluet, 4 lapis melingkari kota; detail dari noise di material
def ridge(n,seed,oct=7,rough=.52):
    g=np.random.default_rng(seed); y=np.zeros(n); amp=1; u=np.arange(n)/n
    for o in range(oct): k=7*2**o; v=g.random(k); p=u*k; i=p.astype(int); f=p-i; y+=amp*(1-abs(2*(v[i%k]*(1-f)+v[(i+1)%k]*f)-1)); amp*=rough
    return (y-y.min())/(y.max()-y.min())
def mountmat(name,lo,hi,haze,snow=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=="BSDF_PRINCIPLED"); uv=N.new("ShaderNodeTexCoord").outputs["UV"]
    def noise(sx,sy,d,dist=0): mp=N.new("ShaderNodeMapping"); L.new(uv,mp.inputs[0]); mp.inputs["Scale"].default_value=(sx,sy,1); q=N.new("ShaderNodeTexNoise"); L.new(mp.outputs[0],q.inputs["Vector"]); q.inputs["Scale"].default_value=1; q.inputs["Detail"].default_value=d; q.inputs["Distortion"].default_value=dist; return q.outputs[0]
    def mr(s,a,b_,c=0,d=1): q=N.new("ShaderNodeMapRange"); L.new(s,q.inputs[0]); [setattr(q.inputs[i],"default_value",v) for i,v in ((1,a),(2,b_),(3,c),(4,d))]; return q.outputs[0]
    def mix(x,y,f): q=N.new("ShaderNodeMix"); q.data_type="RGBA"; [L.new(v,q.inputs[i]) if hasattr(v,"links") else setattr(q.inputs[i],"default_value",v) for i,v in ((6,x),(7,y),(0,f))]; return q.outputs[2]
    big=noise(.032,.017,5,1.1); trees=noise(.55,.8,5)                                       # lereng & tekstur hutan
    c=mix(srgb(lo),srgb(hi),mr(big,.42,.6)); c=mix(c,srgb(lo),mr(trees,.5,.7,0,.75))
    sp=N.new("ShaderNodeSeparateXYZ"); L.new(uv,sp.inputs[0])
    if snow: ad=N.new("ShaderNodeMath"); ad.operation="MULTIPLY_ADD"; L.new(big,ad.inputs[0]); ad.inputs[1].default_value=34; L.new(sp.outputs[1],ad.inputs[2]); c=mix(c,srgb("#f4f1f6"),mr(ad.outputs[0],snow,snow+3))
    c=mix(srgb(haze),c,mr(sp.outputs[1],-2,34,.1,.8)); L.new(c,b.inputs["Base Color"])  # kabut lembah
    h=N.new("ShaderNodeMath"); h.operation="MULTIPLY_ADD"; L.new(trees,h.inputs[0]); h.inputs[1].default_value=.07; L.new(big,h.inputs[2]); bp=N.new("ShaderNodeBump"); L.new(h.outputs[0],bp.inputs["Height"]); bp.inputs["Distance"].default_value=9; bp.inputs["Strength"].default_value=.28; L.new(bp.outputs[0],b.inputs["Normal"]); L.new(mr(trees,.3,.7,.75,1),b.inputs["Roughness"]); return m
for k,(ra,rb,H,lo,hi,hz) in enumerate(((255,125,30,"#1f4a34","#5f9048","#8fb3a6"),(320,185,50,"#2b5a55","#6b9a76","#9dbccb"),(390,255,78,"#46708a","#83a9b0","#b3cbe0"),(460,330,96,"#6885ad","#93adca","#c3d3ea"))):
    n=1500; rg=ridge(n,40+k); th=np.arange(n)/n*math.tau; px=100+ra*np.cos(th); py=20+rb*np.sin(th); sea=np.exp(-((px-50)/(60+22*k))**2)*(py>20); hh=H*(.28+.72*rg)*(1-.93*sea)
    if k==3: hh=np.maximum(hh*.72,(py>20)*(142/(1+(np.abs(px-262)/62)**1.7)-12+1.6*rg))      # kerucut ala Fuji
    s_=np.r_[0,np.cumsum(np.hypot(np.diff(px),np.diff(py)))]; bm=bmesh.new(); lay=bm.loops.layers.uv.new("UVMap"); A=[bm.verts.new((px[i],py[i],-4)) for i in range(n)]; B=[bm.verts.new((px[i],py[i],hh[i])) for i in range(n)]
    for i in range(n-1):
        f=bm.faces.new((A[i],A[i+1],B[i+1],B[i]))
        for l,uvv in zip(f.loops,((s_[i],-4),(s_[i+1],-4),(s_[i+1],hh[i+1]),(s_[i],hh[i]))): l[lay].uv=uvv
    me=bpy.data.meshes.new("gunung"); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(f"gunung_{k}",me),mountmat(f"gunung_{k}",lo,hi,hz,66 if k==3 else None)); o.visible_shadow=False
# seberang jalan, supaya kamera bisa menghadap balik
use("SEBERANG")
x=X0+4
while x<X1-4:
    if r.random()<.62: I("BGN_rumah_"+r.choice("abcdef")+"_L1",x,-16.5-r.uniform(0,2.6),0,180+r.uniform(-7,7))
    else: I(r.choice(("PH_a","PH_b","PH_c","PH_sakura")),x,-14.5-r.uniform(0,4),0,r.uniform(0,360),r.uniform(1,1.4))
    I("SM_gelap_jauh",x+r.uniform(-2,2),-22.5-r.uniform(0,2),0,r.uniform(-25,25),r.uniform(1,1.5)); x+=r.uniform(4.9,7.6)
for _ in range(16): I(r.choice(("SM_a","SM_b")),r.uniform(X0+5,X1-5),-12.8-r.uniform(0,1.2),0,r.uniform(0,360),r.uniform(.6,1))
use("LANGIT"); cm=bpy.data.materials.new("awan"); cm.use_nodes=True; q=next(n for n in cm.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value=srgb("#fff0ee"); q.inputs["Roughness"].default_value=1; q.inputs["Emission Color"].default_value=srgb("#f3cfe0"); q.inputs["Emission Strength"].default_value=.28
for k,(cx,cy,cz,sz) in enumerate(((-32,95,24,1.2),(8,110,30,1.7),(46,100,18,1.25),(-70,120,34,1.6),(88,125,32,1.7),(132,98,20,1.1),(168,120,26,1.8),(214,104,22,1.3),(262,125,34,1.6),(300,110,24,1.2))):
    bm=bmesh.new()
    for _ in range(34): u=r.gauss(0,.5); rad=r.uniform(2.2,4.6)*sz*(1-.45*min(1,abs(u))); v=bmesh.ops.create_icosphere(bm,subdivisions=3,radius=rad)["verts"]; bmesh.ops.translate(bm,verts=v,vec=(u*13*sz,r.uniform(-2,2),abs(r.gauss(0,4.2))*sz*(1-.6*min(1,abs(u)))))
    o=from_bm("awan",bm,cm,loc=(cx,cy,cz)); o.modifiers.clear(); m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=.8; m.use_smooth_shade=True; t=bpy.data.textures.get("aw") or bpy.data.textures.new("aw","CLOUDS"); t.noise_scale=2.2; t.noise_depth=3; d=o.modifiers.new("d","DISPLACE"); d.texture=t; d.strength=1.7; bake(o); o.data.shade_smooth(); o.visible_shadow=False
# cahaya
use("CAHAYA"); su=bpy.data.lights.new("matahari","SUN"); so=link(bpy.data.objects.new("matahari",su)); su.angle=math.radians(1.6)
w=bpy.data.worlds.new("langit"); s.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; bg=next(k for k in n if k.type=="BACKGROUND"); tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); cr=n.new("ShaderNodeValToRGB"); cr.name="GRAD"; l.new(tc.outputs["Generated"],sp.inputs[0]); l.new(sp.outputs[2],cr.inputs[0]); l.new(cr.outputs[0],bg.inputs[0]); cr.color_ramp.elements[1].position=.55
SK={0:("#bfdcf0","#2f6fc9",1.0),1:("#f9b48f","#5b74c4",.85)}
def time(f,t):  # t 0 siang .. 1 sore
    lp=lambda a,b:a+(b-a)*t; el=math.radians(lp(47,17)); az=math.radians(lp(28,52))
    d=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),-math.sin(el))); so.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); so.keyframe_insert("rotation_euler",frame=f)
    su.energy=lp(5.2,5.0); su.color=[lp(a,b) for a,b in zip((1,.93,.82),(1,.62,.36))]; su.keyframe_insert("energy",frame=f); su.keyframe_insert("color",frame=f)
    for e in (0,1): cr.color_ramp.elements[e].color=[lp(a,b) for a,b in zip(srgb(SK[0][e]),srgb(SK[1][e]))]; cr.color_ramp.elements[e].keyframe_insert("color",frame=f)
    bg.inputs[1].default_value=lp(1.0,.8); bg.inputs[1].keyframe_insert("default_value",frame=f)
END=1560; time(1,0); time(500,.15); time(END,1)   # 65 detik @24fps
fm=bpy.data.materials.new("kabut"); fm.use_nodes=True; fn=fm.node_tree.nodes; fl=fm.node_tree.links; fn.remove(next(k for k in fn if k.type=="BSDF_PRINCIPLED")); v=fn.new("ShaderNodeVolumeScatter"); v.inputs["Density"].default_value=.0045; v.inputs["Anisotropy"].default_value=.55; fl.new(v.outputs[0],next(k for k in fn if k.type=="OUTPUT_MATERIAL").inputs["Volume"])
box("Kabut_Volume",(330,70,16),(100,22,7.9),fm,0).display_type="WIRE"
pb=bpy.data.lightprobes.new("cermin_jalan","PLANE"); po=link(bpy.data.objects.new("cermin_jalan",pb)); po.location=(100,-.45,.004); po.scale=(150,2.9,1)
# render
s.render.engine="BLENDER_EEVEE_NEXT"; e=s.eevee; e.use_raytracing=True; e.taa_render_samples=32; e.use_shadows=True; e.volumetric_tile_size="8"; e.volumetric_end=130; e.use_volumetric_shadows=True
s.render.fps=24; s.frame_start=1; s.frame_end=END; s.render.resolution_x=1920; s.render.resolution_y=1080; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; s.view_settings.view_transform="ACES"; s.view_settings.exposure=.45
s.use_nodes=True; ct=s.node_tree; rl=next(k for k in ct.nodes if k.type=="R_LAYERS"); co=next(k for k in ct.nodes if k.type=="COMPOSITE"); g=ct.nodes.new("CompositorNodeGlare"); g.glare_type="BLOOM"
for k in g.inputs:
    if k.name=="Threshold": k.default_value=1.4
    if k.name=="Strength": k.default_value=.35
    if k.name=="Size": k.default_value=.5
if hasattr(g,"threshold"): g.threshold=1.4
if hasattr(g,"mix"): g.mix=-.55
if hasattr(g,"size"): 
    try: g.size=7
    except Exception as ex: print(ex)
ct.links.new(rl.outputs[0],g.inputs[0]); ct.links.new(g.outputs[0],co.inputs[0])

print("TREE SHAKING blok yatim dihapus:",bpy.data.orphans_purge(do_recursive=True))
use("KAMERA")
def cam(n,p,t,lens,fs=None):
    c=bpy.data.cameras.new(n); c.lens=lens; c.clip_end=1200; o=link(bpy.data.objects.new(n,c)); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    if fs: c.dof.use_dof=True; c.dof.focus_distance=(Vector(t)-Vector(p)).length; c.dof.aperture_fstop=fs
for a in (("CAM_1_samping",(-2.0,-11.5,1.75),(-2.0,4,2.55),32),("CAM_A_laut",(50,-11.5,1.8),(50,4,2.6),30),("CAM_B_toko",(71.5,-11.5,1.7),(71.5,4,2.6),30),("CAM_C_sento",(88,-12,1.8),(88,4,3.2),28),("CAM_D_kuil",(117,-12,1.8),(117.5,4,2.9),27),("CAM_E_sawah",(161.5,-11.5,1.8),(161.5,4,2.7),28),("CAM_F_lahan",(219.5,-9.5,1.6),(221.5,6,2.4),30),("CAM_Z_atas",(-20,-42,34),(95,14,0),30)): cam(*a)
s.camera=bpy.data.objects["CAM_1_samping"]; root.location=(-40,.85,0)
dg=bpy.context.evaluated_depsgraph_get(); n=0; T=0; seen={}
for i in dg.object_instances:
    if i.object.type=="MESH":
        n+=1; k=i.object.data.name; seen.setdefault(k,sum(len(p.vertices)-2 for p in i.object.data.polygons) if k not in seen else 0); T+=seen[k]
print(f"STAT instance mesh {n}, segitiga tampil {T/1e6:.1f} jt, segitiga unik {sum(seen.values())/1e6:.1f} jt")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"jalan_jepang_v3_set.blend"),relative_remap=True); print("SIMPAN OK",len(bpy.data.objects),"objek")
