"""Susun potongan jalan pertama (blockout) lalu simpan jalan_jepang.blend."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib; from lib import *; import van, props, random, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; r=random.Random(20)
props.build_lib(); bpy.context.view_layer.layer_collection.children["ASET"].exclude=True
root=van.build(); root["info"]="gerakkan objek ini; roda diputar driver"
def I(c,x,y,z=0,rz=0,sc=1):
    o=bpy.data.objects.new(c,None); o.instance_type="COLLECTION"; o.instance_collection=bpy.data.collections[c]; link(o); o.location=(x,y,z); o.rotation_euler[2]=math.radians(rz); o.scale=(sc,)*3; o.empty_display_size=.3; return o
use("BANGUNAN"); F=4.25
for c,x,dy in (("BGN_rumah_c",-18.7,.7),("BGN_rumah_a",-13.6,.25),("BGN_kafe_bata",-6.3,0),("BGN_awning_biru",.15,.1),("BGN_oranye",9.6,.35),("BGN_lawson",19.4,.5),("BGN_rumah_b",27.4,.3),("BGN_rumah_a",33.2,.8)): I(c,x,F+dy)
for c,x,y,rz in (("BGN_rumah_b",-9,13.5,8),("BGN_rumah_c",-1.5,14.5,-6),("BGN_rumah_a",3.6,13,4),("BGN_rumah_b",14.6,15,-10),("BGN_rumah_c",26,14,5)): I(c,x,y,1.6,rz)
use("PROPS")
for c,x,y,rz in (("VM_biru",-3.55,4.0,0),("VM_merah",3.75,4.05,0),("PR_sampah",4.72,3.95,-6),("PR_pos",-10.6,3.6,5),("PR_bangku",-11.9,3.75,2),("PR_cone",5.5,2.95,20),("PR_cone",13.5,2.8,-10),("PR_tiang",-9.95,2.95,0),("PR_tiang",5.25,3.0,3),("PR_tiang",24.2,2.95,0),("PR_rambu",13.2,2.95,-4),("PR_rambu",-16.2,2.95,3),("VM_merah",24.6,4.1,0),("VM_biru",25.0+.9,4.15,0),("PR_sampah",23.6,4.05,4)): I(c,x,y,.14,rz)
use("TANAMAN")
for c,x,y,sc in (("PH_a",5.1,5.6,1.0),("PH_b",14.1,5.2,1.0),("PH_c",-16.1,4.4,1),("PH_a",30.3,4.6,1.05),("PH_b",-10.3,7.6,1.2),("PH_c",3.6,7.4,1.3),("PH_b",-4.2,9,1.2),
    ("PH_b",-9.2,-6.6,1.05),("PH_a",7.0,-7.0,1.05),("PH_c",22.6,-6.6,1.1)): I(c,x,y,.1,r.uniform(0,360),sc)
for i in range(17): I("SM_gelap",-24+i*3.7+r.uniform(-.9,.9),10.3+r.uniform(-.6,1.4),r.uniform(-.2,.5),r.uniform(-25,25),r.uniform(.9,1.45))
for i in range(14): I("SM_gelap",-26+i*5+r.uniform(-1,1),19+r.uniform(-1,2),2,r.uniform(-30,30),r.uniform(1.6,2.4))
for c,x,y,sc in (("SM_a",-10.9,4.6,.7),("SM_a",4.75,4.7,.8),("SM_b",-15.9,4.8,.6),("SM_a",13.6,4.6,.8),("SM_b",30.3,4.9,.7),("SM_a",24.4,5.3,.9)): I(c,x,y,.14,r.uniform(-20,20),sc)
for _ in range(70): I("PR_rumput",r.uniform(-20,34),r.choice((2.36,2.4,4.15,4.22))+r.uniform(-.05,.05),.0 if r.random()<.35 else .13,r.uniform(-12,12),r.uniform(.5,1.05))
use("JALAN")
asp=mat("aspal","#6f7480",tex="asphalt_02",size=3,tint=.8,bump=1.3,grunge=.25,dirt="#2a2c34")
# genangan tipis: roughness turun di area noise -> terlihat di planar reflection
N=asp.node_tree.nodes; L=asp.node_tree.links; b=next(n for n in N if n.type=="BSDF_PRINCIPLED"); src=b.inputs["Roughness"].links[0].from_socket; tc=next(n for n in N if n.type=="TEX_COORD"); nz=N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=.35; nz.inputs["Detail"].default_value=3; L.new(tc.outputs["Object"],nz.inputs["Vector"])
mr=N.new("ShaderNodeMapRange"); mr.inputs[1].default_value=.63; mr.inputs[2].default_value=.72; mr.inputs[3].default_value=1; mr.inputs[4].default_value=.12; L.new(nz.outputs[0],mr.inputs[0]); mu=N.new("ShaderNodeMath"); mu.operation="MULTIPLY"; L.new(src,mu.inputs[0]); L.new(mr.outputs[0],mu.inputs[1]); L.new(mu.outputs[0],b.inputs["Roughness"])
tr=mat("trotoar","#cfc3b0",tex="concrete_pavement",size=2.4,tint=.9,grunge=.4); kb=mat("kerb","#aaa59b",tex="concrete_wall_008",size=2,tint=.8,grunge=.5); ln=mat("marka","#e9e6da",tex="asphalt_02",size=1.5,tint=1,grunge=.35); ty=mat("ubin_kuning","#e3b324",rough=.6,grunge=.5); gr=mat("tanah","#6f8a3a",tex="leafy_grass",size=2.5,tint=.6)
box("aspal",(80,5.6,.1),(5,-.45,-.05),asp,0); box("tanah",(140,60,.1),(5,32,-.02),gr,0); box("tanah2",(140,30,.1),(5,-20,-.02),gr,0)
for y,w in ((3.75,2.7),(-4.55,2.2)): box("trotoar",(80,w,.14),(5,y,.07),tr,0)
x=-35
while x<45: l=r.uniform(.92,.99); [box("kerb",(l-.012,.2,.17),(x+l/2,y,.075+r.uniform(-.006,.006)),kb,.022,3) for y in (2.36,-3.36)]; x+=l
box("ubin",(80,.3,.012),(5,2.85,.146),ty,0)
bm=bmesh.new()
for i in range(560):
    for j in range(3): v=bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=.032,radius2=.022,depth=.014)["verts"]; bmesh.ops.translate(bm,verts=v,vec=(-22+i*.1,2.75+j*.1,.158))
from_bm("ubin_bintik",bm,ty)
box("garis",(80,.11,.006),(5,2.05,.003),ln,0); box("garis",(80,.11,.006),(5,-3.05,.003),ln,0); [box("putus",(1.6,.11,.006),(-32+k*3.4,-.45,.003),ln,0) for k in range(23) if abs(-32+k*3.4-15.0)>2.4]
for k in range(8): box("zebra",(2.6,.36,.006),(15.0,-2.75+k*.66,.004),ln,0)
cyl("manhole",.32,.012,(-2.4,.9,.002),mat("besi_tutup","#4c4f55",rough=.5,metal=.7,grunge=.5),bev=.003,n=48); [tube("manhole_r",[(-2.4+q*math.cos(a),.9+q*math.sin(a),.01) for a in [i*math.tau/36 for i in range(36)]],.007,mat("besi_tutup"),True,res=1) for q in (.1,.18,.26)]
P=[-9.95-15,-9.95,5.25,24.2,39.5]; bk=mat("hitam")
for a,b_ in zip(P,P[1:]):
    for off,z,sag in ((-.8,8.2,.55),(-.35,8.2,.7),(.8,8.2,.5),(-.8,7.55,.8),(.35,7.5,.95),(0,6.2,1.0)):
        tube("kabel",[(a+(b_-a)*t/16,3.0+off*.12,.14+z-sag*4*(t/16)*(1-t/16)+r.uniform(-.01,.01)) for t in range(17)],.013,bk,res=1)
for x0,y1,z1 in ((-9.95,4.5,5.4),(5.25,4.7,3.4),(5.25,4.8,3.0),(24.2,5,6.6)): tube("kabel_rumah",[(x0+(2.6*t/10),3+(y1-3)*t/10,7.4+(z1-7.4)*t/10-.5*math.sin(math.pi*t/10)) for t in range(11)],.011,bk,res=1)
use("LANGIT"); cm=bpy.data.materials.new("awan"); cm.use_nodes=True; q=next(n for n in cm.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value=srgb("#fff0ee"); q.inputs["Roughness"].default_value=1; q.inputs["Emission Color"].default_value=srgb("#f3cfe0"); q.inputs["Emission Strength"].default_value=.28
for k,(cx,cy,cz,sz) in enumerate(((-32,95,24,1.2),(8,110,30,1.7),(46,100,22,1.25),(-70,120,34,1.6),(80,130,34,1.7))):
    bm=bmesh.new()
    for _ in range(34): u=r.gauss(0,.5); rad=r.uniform(2.2,4.6)*sz*(1-.45*min(1,abs(u))); v=bmesh.ops.create_icosphere(bm,subdivisions=3,radius=rad)["verts"]; bmesh.ops.translate(bm,verts=v,vec=(u*13*sz,r.uniform(-2,2),abs(r.gauss(0,4.2))*sz*(1-.6*min(1,abs(u)))))
    o=from_bm("awan",bm,cm,loc=(cx,cy,cz)); o.modifiers.clear(); m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=.55; m.use_smooth_shade=True; t=bpy.data.textures.get("aw") or bpy.data.textures.new("aw","CLOUDS"); t.noise_scale=2.2; t.noise_depth=3; d=o.modifiers.new("d","DISPLACE"); d.texture=t; d.strength=1.7; bake(o); o.data.shade_smooth()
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
box("Kabut_Volume",(120,70,16),(5,22,7.9),fm,0).display_type="WIRE"
pb=bpy.data.lightprobes.new("cermin_jalan","PLANE"); po=link(bpy.data.objects.new("cermin_jalan",pb)); po.location=(5,-.45,.004); po.scale=(40,2.9,1)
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
# kamera uji (blockout)
use("KAMERA")
def cam(n,p,t,lens,fs=None):
    c=bpy.data.cameras.new(n); c.lens=lens; c.clip_end=400; o=link(bpy.data.objects.new(n,c)); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    if fs: c.dof.use_dof=True; c.dof.focus_distance=(Vector(t)-Vector(p)).length; c.dof.aperture_fstop=fs
    return o
cam("CAM_1_samping",(-2.0,-11.5,1.75),(-2.0,4,2.55),32); cam("CAM_2_depan",(7.6,-2.6,.75),(-1.2,2.4,1.75),35,4); cam("CAM_3_vending",(2.7,-1.9,1.25),(3.75,4,1.2),40,2.8); cam("CAM_4_lawson",(13.2,-10.5,1.6),(17.6,4,2.9),30); cam("CAM_5_oranye",(8.4,-11,1.7),(8.9,4,3.0),32)
s.camera=bpy.data.objects["CAM_1_samping"]
root.location=(-40,-1.75+.0,0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"jalan_jepang.blend"),relative_remap=True); print("SIMPAN OK",len(bpy.data.objects),"objek")
