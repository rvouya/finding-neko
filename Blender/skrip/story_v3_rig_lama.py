"""Cerita 'Kucing di Atap': 13 shot, 74 detik, 24 fps. blender -b jalan_jepang_v3_set.blend -P story.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib; from lib import *; from chars2 import *; import props2,props,cull,json
s=bpy.context.scene; V=bpy.data.objects["VAN_root"]; VB=bpy.data.objects["VAN_body"]; FPS=24; use("TOKOH")
F=lambda t:t*FPS+1
def key(o,path,i,ks,interp="LINEAR"):
    """Tulis keyframe langsung; pecahan frame dipakai agar motion blur tidak bocor di titik potong."""
    if not o.animation_data: o.animation_data_create()
    if not o.animation_data.action: o.animation_data.action=bpy.data.actions.new(o.name)
    ac=o.animation_data.action
    fc=ac.fcurves.find(path,index=i) or ac.fcurves.new(path,index=i)
    for f,v in ks: k=fc.keyframe_points.insert(f,v,options={"FAST"}); k.interpolation=interp; k.easing="AUTO"
    fc.update()
    if not o.animation_data.action_slot: o.animation_data.action_slot=ac.slots[0]   # wajib sejak 4.4
def vec(o,path,ks,interp="LINEAR"):
    for i in range(3): key(o,path,i,[(f,v[i]) for f,v in ks],interp)
A,B=person("ORANG"),person("SOPIR")
SL=cat_sleep("KUCING_TIDUR"); ST=cat_sit("KUCING_DUDUK")
def show(P,ranges):
    objs=[P["root"],P["mesh"]]+list(P["root"].children_recursive); ks=[(1,0. if any(a<=0 for a,b in ranges) else 1.)]
    for a,b in ranges: ks+=[(F(a),0.),(F(b),1.)]
    for o in objs:
        if o.type!="EMPTY": key(o,"hide_render",0,ks,"CONSTANT"); key(o,"hide_viewport",0,ks,"CONSTANT")
# --- SHOT: mulai, akhir, van x awal/akhir
SH=[("01_kota",0,6,-6.9,-6.9),("02_poster",6,11,-6.9,-6.9),("03_jalan_kaki",11,16,-6.9,-6.9),("04_depan_van",16,23,2,37),("05_dalam_van",23,29,33,63),("06_drone",29,36,64,97),("07_ngintip",36,42,79.6,79.6),("08_rel",42,47,107.2,107.2),("09_belakang",47,54,113,147),("10_sawah",54,59,149,176),("11_putus_asa",59,65,221,221),("12_lompat",65,69,221,221),("13_akhir",69,74,221,221)]
LANE=.85
for n,a,b,x0,x1 in SH:
    fa,fb=F(a)-.49 if a else 1,F(b)-.51; key(V,"location",0,[(fa,x0),(fb,x1)]); key(V,"location",1,[(fa,LANE),(fb,LANE)])
    for w in V.children:
        if "roda" in w.name: key(w,"rotation_euler",1,[(fa,x0/.275),(fb,x1/.275)])
    if x0!=x1: # guncangan halus suspensi
        z0=VB.location.z; ks=[(F(a)+k*3,.009*math.sin(k*1.9)+.006*math.sin(k*3.1)) for k in range(int((b-a)*8))]; key(VB,"location",2,ks,"BEZIER"); key(VB,"rotation_euler",0,[(f,v*.9) for f,v in ks],"BEZIER"); key(VB,"rotation_euler",1,[(f+1,v*.6) for f,v in ks],"BEZIER")
    else: key(VB,"location",2,[(F(a),0)]); key(VB,"rotation_euler",0,[(F(a),0)]); key(VB,"rotation_euler",1,[(F(a),0)])
key(VB,"location",0,[(1,VB.location.x)])
# --- kucing di rak: tidur, napas, ekor menggantung sebagai petunjuk
r=SL["root"]; r.parent=VB; r.location=(1.2,-.02,1.965); r.rotation_euler[2]=0; key(SL["body"],"scale",2,[(1+k*24,1+(.04 if k%2 else 0)) for k in range(80)],"BEZIER"); key(SL["tail"],"rotation_euler",0,[(1+k*17,(.0,.16,-.05,.12)[k%4]) for k in range(108)],"BEZIER"); show(SL,[(0,59)])
q=ST["root"]
# --- sopir
o=B["root"]; o.parent=VB; o.location=(1.2,-.3,.44); 
for k in "LR": B["leg"+k].rotation_euler[1]=-1.45; B["knee"+k].rotation_euler[1]=1.0; B["arm"+k].rotation_euler[1]=-.95; B["elb"+k].rotation_euler[1]=-.25
key(B["head"],"rotation_euler",2,[(F(16)+k*20,(0,.75,.1,-.8,-.2,.6)[k%6]) for k in range(60)],"BEZIER"); show(B,[(16,36),(42,59)])
# --- pencari
R=A["root"]; show(A,[(0,16),(36,42),(59,74)])
def P(f,x,y,z,rz): vec(R,"location",[(f,(x,y,z))]); key(R,"rotation_euler",2,[(f,rz)])
def rest(f): [key(A[k],"rotation_euler",1,[(f,0)],"BEZIER") for k in ("legL","legR","armL","armR","head","kneeL","kneeR")]; [key(A[k],"rotation_euler",1,[(f,-.25)],"BEZIER") for k in ("elbL","elbR")]; key(A["head"],"rotation_euler",2,[(f,0)],"BEZIER"); key(A["hip"],"location",2,[(f,.42)],"BEZIER")
P(1,-10.5,2.62,.155,.3); P(F(9.4),-10.5,2.62,.155,.3); rest(1)
key(A["armR"],"rotation_euler",1,[(F(6),-1.9),(F(6.6),-2.25),(F(7.1),-1.9),(F(7.6),-2.25),(F(8.4),-1.9),(F(9.2),0)],"BEZIER"); key(A["armL"],"rotation_euler",1,[(F(6),-2.0),(F(8.6),-2.0),(F(9.2),0),(F(9.8),-2.3),(F(10.9),-2.3)],"BEZIER")
P(F(9.8),-10.5,2.62,.155,-.7); P(F(10.95),-10.5,2.62,.155,-.7); key(A["head"],"rotation_euler",2,[(F(6),0),(F(9.7),0),(F(10.1),.7),(F(10.7),-.6)],"BEZIER"); key(A["mouth"],"scale",2,[(F(9.5),.45),(F(9.9),1.4),(F(10.3),.5),(F(10.6),1.4),(F(10.95),.45)],"BEZIER")
# jalan kaki 11-16
P(F(11)-.4,-10.2,3.25,.14,0); P(F(16)-.6,-6.3,3.25,.14,0)
for k in range(21):
    f=F(11)+k*6; w=(0,1,0,-1)[k%4]; key(A["kneeL"],"rotation_euler",1,[(f,.8 if k%4==0 else .12)],"BEZIER"); key(A["kneeR"],"rotation_euler",1,[(f,.8 if k%4==2 else .12)],"BEZIER"); key(A["legL"],"rotation_euler",1,[(f,.45*w)],"BEZIER"); key(A["legR"],"rotation_euler",1,[(f,-.45*w)],"BEZIER"); key(A["armL"],"rotation_euler",1,[(f,-.6*w if k<9 or k>14 else -2.4)],"BEZIER"); key(A["armR"],"rotation_euler",1,[(f,.6*w)],"BEZIER"); key(A["hip"],"location",2,[(f,.44 if w==0 else .405)],"BEZIER")
key(A["head"],"rotation_euler",2,[(F(11),.6),(F(12.2),-.0),(F(13),.7),(F(14.3),.75),(F(15.5),.1)],"BEZIER"); key(A["mouth"],"scale",2,[(F(13),.45),(F(13.3),1.5),(F(13.8),.5),(F(14.1),1.5),(F(14.6),.45)],"BEZIER")
# ngintip belakang vending 36-42
P(F(36)-.4,82.95,2.95,.14,2.2); rest(F(36)); P(F(40.1),82.95,2.95,.14,2.2); P(F(40.6),82.95,2.95,.14,4.6); P(F(41.9),82.95,2.95,.14,4.9); key(A["hip"],"rotation_euler",1,[(F(16),0),(F(36.2),0),(F(37),.55),(F(39.5),.6),(F(40.2),0),(F(59)-.6,0)],"BEZIER"); key(A["head"],"rotation_euler",2,[(F(37),.4),(F(38),-.5),(F(39),.4),(F(40.3),0),(F(41.0),.7),(F(41.7),.1)],"BEZIER"); key(A["armL"],"rotation_euler",1,[(F(37),-1.1),(F(39.5),-1.1),(F(40.2),0)],"BEZIER"); key(A["armR"],"rotation_euler",1,[(F(37),.4),(F(39.5),.4),(F(40.6),-2.5),(F(41.9),-2.5)],"BEZIER")
# duduk putus asa 59-74
P(F(59)-.4,223.55,2.38,-.23,-math.pi/2); P(F(74),223.55,2.38,-.23,-math.pi/2)
for k in "LR": key(A["knee"+k],"rotation_euler",1,[(F(59)-.4,1.12),(F(74),1.12)]); key(A["elb"+k],"rotation_euler",1,[(F(59)-.4,-.55),(F(66.2),-.55),(F(66.7),-.9),(F(74),-.7)],"BEZIER"); key(A["leg"+k],"rotation_euler",1,[(F(59)-.4,-1.3),(F(74),-1.3)]); key(A["arm"+k],"rotation_euler",1,[(F(59)-.4,-.85),(F(66.2),-.85),(F(66.7),-2.2),(F(67.6),-1.9),(F(68.5),-2.75),(F(74),-2.75)],"BEZIER")
key(A["hip"],"location",2,[(F(59)-.4,.42),(F(74),.42)]); key(A["head"],"rotation_euler",1,[(F(59)-.4,.42),(F(61),.48),(F(63),.38),(F(65),.42),(F(66.1),.3),(F(66.5),-.22),(F(68),-.12),(F(74),-.05)],"BEZIER"); key(A["head"],"rotation_euler",2,[(F(59)-.4,0),(F(61),.16),(F(62.6),-.16),(F(65),0),(F(70.5),.12),(F(72),-.12),(F(74),0)],"BEZIER"); key(A["mouth"],"scale",2,[(F(59),.3),(F(66.2),.3),(F(66.6),1.6),(F(74),1.1)],"BEZIER")
# kucing bangun, menengok, lompat ke kepala
show(ST,[(59,74)]); rk=Vector((221-.1,.62,2.02)); hd=Vector((223.55,2.42,1.115)); vec(q,"location",[(F(59)-.4,rk),(F(66),rk)]); key(q,"rotation_euler",2,[(F(59)-.4,-.6),(F(63.5),-.2),(F(64.5),.6),(F(66),.6)],"BEZIER")
key(q,"scale",2,[(F(59)-.4,.62),(F(61.2),.62),(F(62.2),1.12),(F(62.8),1),(F(65.6),1),(F(65.95),.72),(F(66.1),1.18),(F(66.55),.72),(F(66.9),1.05),(F(67.2),1)],"BEZIER")
vec(q,"location",[(F(66)+k,rk.lerp(hd,k/12)+Vector((0,0,.75*4*(k/12)*(1-k/12)))) for k in range(13)]); vec(q,"location",[(F(74),hd)]); key(q,"rotation_euler",2,[(F(66.5),-math.pi/2),(F(74),-math.pi/2)],"BEZIER"); key(ST["head"],"rotation_euler",2,[(F(59),0),(F(62.8),.5),(F(63.6),-.6),(F(64.6),0),(F(70),.3),(F(72),-.3)],"BEZIER"); key(ST["tail"],"rotation_euler",0,[(F(59)+k*14,(-.4,.4)[k%2]) for k in range(27)],"BEZIER")
# poster di tiang
use("CERITA"); po=props2.trim("poster",2,.34,.62,(-9.93,2.97-.172,1.3),rot=(0,.03,.08))
# palang: lampu berkedip
for c in bpy.data.materials:
    if c.name in("lampu_palang","lampu_mati"):
        b=next(n for n in c.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value=srgb("#ff3326"); 
        for k in range(12): b.inputs["Emission Strength"].default_value=7 if (k%2==0)==(c.name=="lampu_palang") else .1; b.inputs["Emission Strength"].keyframe_insert("default_value",frame=F(41.8)+k*11)
        for fc in c.node_tree.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation="CONSTANT"
# --- kamera: (posisi awal, akhir, target awal, akhir, lensa, ikut van?, f-stop)
K={"01_kota":((-36,-5.0,15),(-14.6,-4.2,2.0),(6,2,3),(-9.6,2.6,1.35),26,0,0),"02_poster":((-8.5,.1,1.2),(-8.75,.45,1.2),(-10.15,2.75,1.15),(-10.25,2.7,1.15),40,0,2.8),"03_jalan_kaki":((-6.9,2.75,.62),(-2.9,2.6,.75),(-10.2,2.55,1.15),(-6.6,2.3,1.3),30,0,0),
"04_depan_van":((3.9,-1.9,1.0),(3.3,.75,1.5),(.1,0,1.25),(.2,0,1.45),34,1,0),"05_dalam_van":((-.24,.12,1.55),(-.2,.1,1.54),(.95,.26,1.27),(.95,.16,1.27),16,1,0),"06_drone":((-3.2,-.6,8.6),(-1.5,-.75,4.1),(.6,.1,.6),(-.05,-.1,2.05),30,1,0),"07_ngintip":((85.6,-.9,.75),(85.0,-.3,.85),(81.9,2.5,1.05),(81.7,2.3,1.1),28,0,0),
"08_rel":((117.6,-3.9,2.0),(116.6,-3.5,1.75),(109.9,1.4,.75),(109.4,1.5,.95),26,0,0),"09_belakang":((-4.2,1.0,3.3),(-2.9,-.75,2.75),(4,.2,1.5),(5,.4,1.6),24,1,0),"10_sawah":((156,13.5,2.3),(166.5,11.0,1.7),(153,.8,1.5),(172,.8,1.6),32,0,0),
"11_putus_asa":((226.2,-3.2,1.0),(224.9,-1.6,1.0),(222.7,1.6,1.15),(222.8,1.7,1.3),32,0,0),"12_lompat":((224.6,-.95,1.05),(224.2,-.35,1.1),(222.9,2.1,1.3),(223.5,2.4,.95),28,0,0),"13_akhir":((223.7,-1.2,1.1),(230.5,-4.7,4.6),(223.3,2.4,.95),(219.5,2.2,1.7),28,0,0)}
use("KAMERA"); [bpy.data.objects.remove(o,do_unlink=True) for o in list(bpy.data.collections["KAMERA"].objects)]; s.timeline_markers.clear(); rng=random_=__import__("random").Random(4)
for n,a,b,x0,x1 in SH:
    p0,p1,t0,t1,lens,fol,fs=K[n]; c=bpy.data.cameras.new(n); c.lens=lens; c.clip_end=2000; c.clip_start=.05; co=link(bpy.data.objects.new("CAM_"+n,c)); tg=link(bpy.data.objects.new("AIM_"+n,None)); tg.empty_display_size=.15
    if fol: co.parent=V; tg.parent=V
    k=co.constraints.new("TRACK_TO"); k.target=tg; k.track_axis="TRACK_NEGATIVE_Z"; k.up_axis="UP_Y"; ip="SINE" if n!="10_sawah" else "LINEAR"
    vec(co,"location",[(F(a)-1,p0),(F(b),p1)],ip); vec(tg,"location",[(F(a)-1,t0),(F(b),t1)],ip)
    if fs: c.dof.use_dof=True; c.dof.focus_object=tg; c.dof.aperture_fstop=fs
    if n not in("01_kota","06_drone","13_akhir"): # sedikit gerak tangan
        for ax in (0,2):
            fc=co.animation_data.action.fcurves.find("location",index=ax); m=fc.modifiers.new("NOISE"); m.scale=38; m.strength=.045; m.phase=rng.uniform(0,99)
    mk=s.timeline_markers.new(n,frame=int(F(a))); mk.camera=co
s.camera=bpy.data.objects["CAM_01_kota"]; s.frame_start=1; s.frame_end=74*FPS
# --- waktu: siang -> senja, digeser ke durasi baru
for idb in (bpy.data.objects["matahari"],bpy.data.objects["matahari"].data,s.world.node_tree):
    for fc in idb.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.co.x=1 if kp.co.x<2 else (F(26) if kp.co.x<900 else F(68)); kp.interpolation="LINEAR"
        fc.update()
# shot 10 menghadap balik: matahari digeser agar sisi yang terlihat kena cahaya (trik film biasa)
so=bpy.data.objects["matahari"]; fa,fb=F(54)-.5,F(59)-.5
for i in range(3):
    fc=so.animation_data.action.fcurves.find("rotation_euler",index=i); v=[fc.evaluate(fa-.01),fc.evaluate(fb+.01)]; az,el=math.radians(132),math.radians(20); q=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),-math.sin(el))).to_track_quat('-Z','Y').to_euler()[i]
    for f,x in ((fa-.01,v[0]),(fa,q),(fb,q),(fb+.01,v[1])): fc.keyframe_points.insert(f,x).interpolation="LINEAR"
    fc.update()
# lampu isi lembut untuk wajah di adegan akhir
fl=link(bpy.data.objects.new("lampu_isi",bpy.data.lights.new("lampu_isi","AREA"))); fl.data.size=3; fl.data.color=(1,.78,.58); fl.location=(225.6,-2.6,2.6); fl.rotation_euler=(Vector((223.5,2.4,.9))-fl.location).to_track_quat('-Z','Y').to_euler(); fl.data.energy=170; key(fl,"hide_render",0,[(1,1.),(F(59),0.)],"CONSTANT")
for n,a,b,x0,x1 in SH:   # cek: animasi benar-benar terbaca
    s.frame_set(int(F(a))+1); c=bpy.data.objects['CAM_'+n].evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation; assert c.length>1,(n,tuple(c)); assert abs(V.matrix_world.translation.x-x0)<.6,(n,V.matrix_world.translation.x)
json.dump([(n,int(F(a)),int(F(b))-1) for n,a,b,_,_ in SH],open(os.path.join(ROOT,"scripts","shots.json"),"w"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"jalan_jepang_v3.blend")); print("SIMPAN v3")
