"""Barang game Finding Neko -> neko_detektif/Assets/Model/barang.fbx + ikon Assets/Gambar/i_*.png.  blender -b --factory-startup -P barang.py"""
import bpy,os,random
from math import sin,cos,pi,radians
from mathutils import Vector
R=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"neko_detektif","Assets"); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
W={"ikan_punggung":(.07,.17,.26),"ikan_belang":(.02,.05,.09),"ikan_perut":(.78,.82,.84),"ikan_sirip":(.2,.3,.36),"mata_putih":(.95,.93,.85),"hitam":(.01,.01,.012),"piring":(.9,.9,.88),"susu_putih":(.93,.94,.95),"susu_biru":(.04,.2,.6),"susu_merah":(.75,.05,.07),"nasi":(.94,.93,.88),"nori":(.02,.05,.025),"plum":(.7,.07,.1),"emas":(.86,.55,.1),"emas_tua":(.5,.28,.04),"keramik_biru":(.05,.16,.42),"keramik_putih":(.9,.9,.86),"logam":(.62,.64,.66),"kaleng_merah":(.7,.04,.04)}
mt={}
def B(n):
    if n not in mt: m=mt[n]=bpy.data.materials.new(n); m.use_nodes=True; p=m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value=(*W[n],1); p.inputs["Roughness"].default_value=.4
    return mt[n]
def jala(n,V,F,mat,halus=True):
    """F: daftar (indeks..., nama bahan)"""
    m=bpy.data.meshes.new(n); m.from_pydata(V,[],[f for f,_ in F]); nm=list(dict.fromkeys(b for _,b in F)); [m.materials.append(B(b)) for b in nm]
    for p,(f,b) in zip(m.polygons,F): p.material_index=nm.index(b); p.use_smooth=halus
    m.validate(); o=bpy.data.objects.new(n,m); s.collection.objects.link(o); return o
def putar(n,prof,seg=40,halus=True):
    """Benda putar: prof = [(r,z,bahan sampai titik berikutnya)]"""
    V=[(r*cos(a*2*pi/seg),r*sin(a*2*pi/seg),z) for r,z,_ in prof for a in range(seg)]; F=[((i*seg+a,i*seg+(a+1)%seg,(i+1)*seg+(a+1)%seg,(i+1)*seg+a),prof[i][2]) for i in range(len(prof)-1) for a in range(seg)]
    return jala(n,V,F,None,halus)
def gabung(n,L):
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); o=L[0]; o.name=o.data.name=n
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_auto_smooth(angle=radians(40)) if False else None; return o
def tebal(o,t): d=o.modifiers.new("t","SOLIDIFY"); d.thickness=t; d.offset=0; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier="t"); return o
random.seed(2)
# ikan saba rebah di piring: badan mengikuti profil, punggung berbelang
N,S=56,32; V=[];F=[]
prof=lambda u:max(.004,.062*(sin(pi*min(1,u*1.02)**.62))**.8*(1-.35*u)+.006)
for i in range(N+1):
    u=i/N; r=prof(u); 
    for a in range(S): t=a*2*pi/S; V.append((-.21+.4*u,sin(t)*r*1.12,cos(t)*r*.62+.02*sin(u*pi)))
for i in range(N):
    for a in range(S):
        y=sin((a+.5)*2*pi/S); u=i/N; pg=y>.18+.12*sin(u*9); b="ikan_punggung" if pg else "ikan_perut"
        if pg and u>.24 and sin(u*78+y*5+1.2*sin(u*23))>.45 and y>.3: b="ikan_belang"
        F.append(((i*S+a,i*S+(a+1)%S,(i+1)*S+(a+1)%S,(i+1)*S+a),b))
badan=jala("badan",V,F,None)
def sirip(P): return tebal(jala("sirip",P,[(tuple(range(len(P))),"ikan_sirip")],None,False),.006)
L=[badan,sirip([(.175,.0,0),(.27,.085,0),(.235,.0,0),(.27,-.085,0)]),sirip([(-.06,.055,0),(-.02,.1,0),(.04,.075,0),(.06,.045,0)]),sirip([(.05,-.045,0),(.09,-.085,0),(.12,-.032,0)]),sirip([(-.09,-.005,.052),(-.02,-.04,.058),(-.03,.005,.05)])]
for r,z,b in ((.017,.034,"mata_putih"),(.009,.042,"hitam")): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=20,ring_count=12,location=(-.165,.014,z)); e=bpy.context.object; e.scale.z=.6; e.data.materials.append(B(b)); [setattr(p,"use_smooth",True) for p in e.data.polygons]; L.append(e)
for o in L: o.location.z+=.055; o.rotation_euler.z+=0
pr=putar("p",[(0,.004,"piring"),(.12,.004,"piring"),(.17,.02,"piring"),(.19,.026,"susu_biru"),(.2,.026,"susu_biru"),(.17,.008,"piring"),(.12,-.002,"piring"),(0,-.002,"piring")],56); pr.scale=(1.35,.85,1); L.append(pr); gabung("ikan",L)
# susu kotak
a,h,q=.07,.2,.27; V=[(-a,-a,0),(a,-a,0),(a,a,0),(-a,a,0),(-a,-a,h),(a,-a,h),(a,a,h),(-a,a,h),(-a,0,q),(a,0,q),(-a,0,q+.03),(a,0,q+.03)]
kot=jala("k",V,[((3,2,1,0),"susu_putih"),((0,1,5,4),"susu_putih"),((1,2,6,5),"susu_putih"),((2,3,7,6),"susu_putih"),((3,0,4,7),"susu_putih"),((4,5,9,8),"susu_biru"),((6,7,8,9),"susu_biru"),((5,6,9),"susu_biru"),((7,4,8),"susu_biru")],None,False)
sir=tebal(jala("s",[(-a,0,q-.005),(a,0,q-.005),(a,0,q+.03),(-a,0,q+.03)],[((0,1,2,3),"susu_biru")],None,False),.012); L=[kot,sir]
e=a+.0015
for z0,z1,b in ((.015,.05,"susu_biru"),(.058,.066,"susu_merah")): L.append(jala("g",[(x*e,y*e,z) for z in (z0,z1) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],[((i,(i+1)%4,4+(i+1)%4,4+i),b) for i in range(4)],None,False))
for k,(x,y,r) in enumerate(((-.03,.12,.017),(.02,.155,.024),(.035,.1,.012),(-.035,.165,.011))):   # totol sapi di depan dan belakang
    for d in (-1,1): L.append(jala("t",[(x+r*cos(t*pi/8)*(1.2+.25*sin(t+k)),d*(e+.0005),y+r*sin(t*pi/8)*(1+.2*cos(t*2))) for t in range(16)],[(tuple(range(16)),"hitam")],None,False))
gabung("susu",L)
# onigiri
def segitiga(k,r=.05,n=10):
    P=[]
    for i in range(3):
        c=pi/2+i*2*pi/3; cx,cz=cos(c)*k,sin(c)*k
        for j in range(n+1): t=c-pi/3+j/n*2*pi/3; P.append((cx+r*cos(t),cz+r*sin(t)))
    return P
def tumpuk(n,L,b):
    m=len(L[0][1]); V=[(x,y,z) for y,P in L for x,z in P]; F=[((i*m+a,i*m+(a+1)%m,(i+1)*m+(a+1)%m,(i+1)*m+a),b) for i in range(len(L)-1) for a in range(m)]+[(tuple(range(m)),b),(tuple(range((len(L)-1)*m,len(L)*m)),b)]; return jala(n,V,F,None)
o=tumpuk("n",[(-.045,segitiga(.05,.03)),(-.038,segitiga(.055,.042)),(0,segitiga(.057,.048)),(.038,segitiga(.055,.042)),(.045,segitiga(.05,.03))],"nasi"); L=[o]
for _ in range(420):   # butir nasi
    p=random.choice(segitiga(random.uniform(.0,.057),.046)); d=random.choice((-1,1)); bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=5,radius=.0062,location=(p[0],d*random.uniform(.034,.045) if random.random()<.75 else random.uniform(-.035,.035),p[1])); e=bpy.context.object; e.scale=(1.7,.8,.8); e.rotation_euler=(0,random.uniform(0,pi),0); e.data.materials.append(B("nasi")); [setattr(q,"use_smooth",True) for q in e.data.polygons]; L.append(e)
V=[(x,y,z) for x,z in ((-.034,.004),(-.034,-.078),(.034,-.078),(.034,.004)) for y in (-.053,.053)]; L.append(tebal(jala("nori",V,[((0,2,3,1),"nori"),((2,4,5,3),"nori"),((4,6,7,5),"nori"),((0,2,4,6),"nori"),((1,3,5,7),"nori")],None,False),.003))
bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.015,location=(0,-.045,.045)); L.append(bpy.context.object); L[-1].data.materials.append(B("plum"))
o=gabung("onigiri",L); o.location.z=.078; bpy.ops.object.transform_apply(location=True)
# koin, mangkuk, kaleng
c=putar("c",[(0,.012,"emas"),(.03,.012,"emas"),(.03,.02,"emas"),(.092,.02,"emas"),(.092,.012,"emas_tua"),(.104,.012,"emas"),(.106,.02,"emas"),(.126,.02,"emas"),(.13,.014,"emas"),(.13,-.014,"emas"),(.126,-.02,"emas"),(.106,-.02,"emas"),(.104,-.012,"emas_tua"),(.092,-.012,"emas"),(.092,-.02,"emas"),(.03,-.02,"emas"),(.03,-.012,"emas"),(0,-.012,"emas")],48,False); c.name="koin"
def yen(y):
    L=[]
    for P in (((-.055,.075),(-.035,.075),(.01,.0),(-.01,.0)),((.055,.075),(.035,.075),(-.01,.0),(.01,.0)),((-.01,.01),(.01,.01),(.01,-.075),(-.01,-.075)),((-.045,-.008),(.045,-.008),(.045,-.022),(-.045,-.022)),((-.045,-.036),(.045,-.036),(.045,-.05),(-.045,-.05))): L.append(tebal(jala("y",[(x*(1 if y>0 else -1),z,y) for x,z in P],[((0,1,2,3),"emas_tua")],None,False),.008))
    return L
c=gabung("koin",[c]+yen(.022)+yen(-.022)); c.rotation_euler.x=pi/2; bpy.ops.object.transform_apply(rotation=True)
putar("mangkuk",[(0,.012,"keramik_putih"),(.085,.014,"keramik_putih"),(.115,.035,"keramik_putih"),(.135,.075,"keramik_putih"),(.145,.08,"keramik_biru"),(.15,.074,"keramik_biru"),(.142,.055,"keramik_putih"),(.137,.045,"keramik_biru"),(.12,.018,"keramik_biru"),(.1,.012,"keramik_biru"),(.1,0,"keramik_biru"),(0,0,"keramik_biru")],48)
putar("kaleng",[(0,.112,"logam"),(.026,.112,"logam"),(.028,.118,"logam"),(.031,.118,"logam"),(.036,.108,"kaleng_merah"),(.036,.075,"susu_putih"),(.036,.05,"kaleng_merah"),(.036,.014,"logam"),(.029,.003,"logam"),(.025,.003,"logam"),(0,.007,"logam")],32)
O=[o for o in s.objects if o.type=="MESH"]; print("UKUR",{o.name:(len(o.data.polygons),[round(x,2) for x in o.dimensions],[m.name for m in o.data.materials]) for o in O})
bpy.ops.object.select_all(action="SELECT"); bpy.ops.export_scene.fbx(filepath=os.path.join(R,"Model","barang.fbx"),object_types={"MESH"},apply_scale_options="FBX_SCALE_ALL",mesh_smooth_type="FACE",bake_anim=False)
import json; json.dump({k:[round(max(0,x)**(1/2.2),3) for x in v] for k,v in W.items()},open(os.path.join(R,"Model","barang.json"),"w"))
# ikon
s.render.engine="BLENDER_EEVEE_NEXT"; s.render.film_transparent=True; s.render.resolution_x=s.render.resolution_y=256; s.view_settings.view_transform="Standard"; w=s.world=bpy.data.worlds.new("w"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.8,.85,.9,1)
l=bpy.data.objects.new("l",bpy.data.lights.new("l","SUN")); l.data.energy=2.6; l.rotation_euler=(.6,.35,.3); s.collection.objects.link(l); k=s.camera=bpy.data.objects.new("k",bpy.data.cameras.new("k")); k.data.type="ORTHO"; s.collection.objects.link(k)
for n,arah in (("ikan",(.0,-.5,1)),("susu",(.6,-1,.5)),("onigiri",(.45,-1,.4)),("koin",(.35,-1,.2)),("mangkuk",(.3,-1,.8)),("kaleng",(.3,-1,.4))):
    for o in O: o.hide_render=o.name!=n
    o=bpy.data.objects[n]; c=sum((o.matrix_world@Vector(b) for b in o.bound_box),Vector())/8; d=Vector(arah).normalized(); k.location=c+d*2; k.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); k.data.ortho_scale=max(o.dimensions)*1.18; s.render.filepath=os.path.join(R,"Gambar","i_"+n+".png"); bpy.ops.render.render(write_still=True)
