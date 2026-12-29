import bpy,sys,os,numpy as np,math
from mathutils import Vector
sys.path.insert(0,'scripts'); from kucing_muat import *
z,P=muat(); A=np.concatenate(P,1); 
d=np.linalg.norm(np.diff(A,axis=0),axis=2).mean(1); s=np.ptp(A[0],0); print('UKUR ukuran',s,'min',A[0].min(0),'max',A[0].max(0)); print('UKUR lompatan',[int(i) for i in np.where(d>s.max()*.06)[0]][:3],'nol',[int(i) for i in np.where(d<1e-6)[0]])
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
obs=[]
for q in (0,1):
    me=bpy.data.meshes.new(f'k{q}'); me.from_pydata(P[q][0].tolist(),[],z[f'tri{q}'].tolist()); uv=me.uv_layers.new(); 
    li=np.zeros(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li); u=z[f'uv{q}'][li].copy(); u[:,1]=1-u[:,1]; uv.data.foreach_set('uv',u.ravel())
    m=bpy.data.materials.new(f'k{q}'); m.use_nodes=True; N=m.node_tree; b=next(n for n in N.nodes if n.type=='BSDF_PRINCIPLED'); t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(D+f'tekstur{q}.png')); N.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8
    if q==0: N.links.new(t.outputs[1],b.inputs['Alpha'])
    me.materials.append(m); me.shade_smooth(); o=bpy.data.objects.new(f'k{q}',me); S.collection.objects.link(o); obs.append(o); print('UKUR gambar',q,t.image.size[:])
w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.7,1); S.world=w
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=3; l.rotation_euler=(.7,.3,.5); S.collection.objects.link(l)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=s.max()*1.35
S.render.engine='BLENDER_EEVEE_NEXT'; S.eevee.taa_render_samples=8; S.render.resolution_x=S.render.resolution_y=360; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='JPEG'
out=os.path.abspath('../neko_detektif/Logs/kc_'); k=0
def foto(fr,arah):
    global k
    for q in (0,1): obs[q].data.vertices.foreach_set('co',P[q][fr].astype('f4').ravel()); obs[q].data.update()
    ct=Vector((A[fr].min(0)+A[fr].max(0))/2); c.location=ct+Vector(arah).normalized()*5; c.rotation_euler=(ct-c.location).to_track_quat('-Z','Y').to_euler(); S.render.filepath=f'{out}{k:02d}.jpg'; bpy.ops.render.render(write_still=True); k+=1
for a in ((1,0,0),(0,-1,0),(.8,-1,.5),(0,0,1),(-.8,1,.6)): foto(0,a)
awal=int(np.where(d>s.max()*.06)[0][0])+1
for f in (100,awal,awal+4,awal+8,awal+12): foto(f,(1,0,0))
for f in (-28,-21,-14,-7,-1): foto(f,(1,0,0))
