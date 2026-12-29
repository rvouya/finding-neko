"""Rangka kucing + 6 gerakan -> FBX Unity. blender -b --factory-startup -P scripts/kucing_unity.py [-- foto]"""
import bpy,sys,os,numpy as np; from mathutils import Matrix,Vector
sys.path.insert(0,'scripts'); from kucing_muat import D; from kucing_rangka import TULANG
S0=.48; z=np.load(D+'rangka.npz'); X=z['X']*S0; W=z['W']; n0=int(z['n0']); n=len(TULANG); IX={t[0]:i for i,t in enumerate(TULANG)}; H=np.array([t[2] for t in TULANG])*S0
def rot(px=0,yaw=0,roll=0): return np.array(Matrix.Rotation(np.radians(yaw),3,'Z')@Matrix.Rotation(np.radians(px),3,'X')@Matrix.Rotation(np.radians(roll),3,'Y'))
def pose(sudut,akar=(0,0,0)):
    """sudut: tulang -> (angguk, toleh) terhadap dunia; tulang tanpa sudut ikut induknya. Balik R,T."""
    R=np.zeros((n,3,3)); T=np.zeros((n,3))
    for i,(nm,p,_,_) in enumerate(TULANG):
        s=sudut.get(nm,sudut.get(nm[:-2] if nm[-2]=='.' else nm)); R[i]=rot(*np.atleast_1d(s)) if s is not None else (R[p] if p>=0 else np.eye(3)); h=H[i]+np.array(akar) if p<0 else R[p]@H[i]+T[p]; T[i]=h-R[i]@H[i]
    return R,T
def kulit(R,T): return sum(W[:,i,None]*(X@R[i].T+T[i]) for i in range(n))
def lantai(sudut):                       # turunkan sampai menyentuh lantai
    v=kulit(*pose(sudut)); return -v[z['X'][:,1]<.6,2].min()     # ekor tidak dihitung: dia yang menyesuaikan
kelopak=lambda t,a,b: a+(b-a)*(.5-.5*np.cos(t*2*np.pi))
XR=z['X']; tapak=lambda v,dep: v[(XR[:,2]<.12)&((XR[:,1]<0) if dep else (XR[:,1]>0)),2].min()
perut=lambda v,dep: v[(XR[:,1]<-.15) if dep else (XR[:,1]>.1)&(XR[:,1]<.6),2].min()
def imbang(f,a,b,ukur):                  # cari satu parameter s supaya bagian depan & belakang sama-sama menyentuh lantai
    g=lambda s: (lambda v: ukur(v,1)-ukur(v,0))(kulit(*pose(f(0,s)))); ga=g(a)
    if ga*g(b)>0: print('UKUR TIDAK KETEMU',f.__name__,ga,g(b))
    for _ in range(14):
        m=(a+b)/2; gm=g(m)
        if gm*ga>0: a,ga=m,gm
        else: b=m
    print('UKUR imbang',f.__name__,round(a,2)); return a
def buat(f,N,a,b,ukur):                  # f(t 0..1, s) -> sudut, siklus tertutup
    s=imbang(f,a,b,ukur); h=lantai(f(0,s)); return [pose(f(k/N,s),(0,0,h)) for k in range(N+1)]
def duduk(t,s): return dict(pinggul=-46*s,punggung=-42*s,dada=-30*s,leher=-2+kelopak(t,0,2),kepala=(6+kelopak(t,0,-2),8*np.sin(t*2*np.pi)),lengan=-4,hasta=0,tapak=0,paha=-78,betis=-14,kaki=-58,ekor1=(-8,18),ekor2=(-4,60+6*np.sin(t*4*np.pi)),ekor3=(12,105+12*np.sin(t*4*np.pi)))
def tidur(t,s): b=kelopak(t,0,1.6); return dict(pinggul=-s-b*.5,punggung=-s-b,dada=2-s-b,leher=(30-b,14),kepala=(26-b*.5,26),lengan=66,hasta=-62,tapak=-28,paha=-72,betis=-8,kaki=-60,ekor1=(-14,30),ekor2=(-4,80),ekor3=(10,130))
def makan(t,s): b=np.sin(t*6*np.pi); return dict(pinggul=5,punggung=8,dada=14,leher=58+3*b,kepala=60+6*b,lengan=s,hasta=-s*1.1,tapak=4,paha=-10,betis=4,kaki=0,ekor1=(-14,8*np.sin(t*2*np.pi)),ekor2=(-22,14*np.sin(t*2*np.pi)),ekor3=(-10,20*np.sin(t*2*np.pi)))
def asli(a,b): return [(z['R'][k],z['T'][k]*S0) for k in range(a,b+1)]
G=dict(Diam=asli(0,207)+[None],Lari=asli(208,223),Jalan=asli(224,251),Duduk=buat(duduk,96,.3,1.2,tapak),Tidur=buat(tidur,84,-10,25,perut),Makan=buat(makan,48,5,75,tapak))
G['Diam'][-1]=G['Diam'][0]
for k in ('Lari','Jalan'): G[k][-1]=G[k][0]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.fps=24
arm=bpy.data.armatures.new('Rangka'); ao=bpy.data.objects.new('Rangka',arm); S.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
for nm,p,a,b in TULANG:
    e=arm.edit_bones.new(nm); e.head=Vector(a)*S0; e.tail=Vector(b)*S0; e.roll=0
    if p>=0: e.parent=arm.edit_bones[TULANG[p][0]]
bpy.ops.object.mode_set(mode='OBJECT'); M0=[np.array(arm.bones[t[0]].matrix_local) for t in TULANG]
me=bpy.data.meshes.new('Kucing'); tri=np.concatenate([z['tri0'],z['tri1']+n0]).astype(int); me.from_pydata(X.tolist(),[],tri.tolist()); uv=me.uv_layers.new(); li=np.zeros(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li); u=np.concatenate([z['uv0'],z['uv1']])[li]; u[:,1]=1-u[:,1]; uv.data.foreach_set('uv',u.ravel().astype('f4'))
for q,nm in enumerate(('bulu_kucing','badan_kucing')):
    m=bpy.data.materials.new(nm); m.use_nodes=True; N=m.node_tree; b=next(x for x in N.nodes if x.type=='BSDF_PRINCIPLED'); t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(D+f'tekstur{q}.png')); N.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8; me.materials.append(m)
    if q==0: N.links.new(t.outputs[1],b.inputs['Alpha'])
me.polygons.foreach_set('material_index',np.r_[np.zeros(len(z['tri0']),'i4'),np.ones(len(z['tri1']),'i4')]); me.shade_smooth()
o=bpy.data.objects.new('Kucing',me); S.collection.objects.link(o); o.parent=ao; o.modifiers.new('r','ARMATURE').object=ao
for i,t in enumerate(TULANG):
    g=o.vertex_groups.new(name=t[0])
    for v in np.where(W[:,i]>0)[0]: g.add([int(v)],float(W[v,i]),'REPLACE')
ao.animation_data_create()
for nama,fr in G.items():
    ac=bpy.data.actions.new(nama); ao.animation_data.action=ac; lalu=[None]*n
    for f,(R,T) in enumerate(fr):
        P=[]
        for i in range(n): m=np.eye(4); m[:3,:3]=R[i]; m[:3,3]=T[i]; P.append(m@M0[i])
        for i,t in enumerate(TULANG):
            p=t[1]; b=ao.pose.bones[t[0]]; B=np.linalg.inv(M0[i])@P[i] if p<0 else np.linalg.inv(P[p]@np.linalg.inv(M0[p])@M0[i])@P[i]; l,q,_=Matrix(B.tolist()).decompose()
            if lalu[i] and lalu[i].dot(q)<0: q.negate()
            lalu[i]=q; b.location=l; b.rotation_quaternion=q; b.keyframe_insert('location',frame=f); b.keyframe_insert('rotation_quaternion',frame=f)
    v=[kulit(*x)[:,2].min() for x in fr[::6]]; dp=[kulit(*fr[0])[(X[:,1]<0)&(X[:,2]<.05*S0*2)][:,2].min(),kulit(*fr[0])[(X[:,1]>0)&(X[:,2]<.05*S0*2)][:,2].min()]
    print('UKUR',nama,len(fr)-1,'frame; terendah %.3f..%.3f; telapak depan/belakang %.3f %.3f'%(min(v),max(v),*dp)); ac.use_fake_user=True; tr=ao.animation_data.nla_tracks.new(); tr.name=nama; st=tr.strips.new(nama,0,ac); tr.mute=True
if 'foto' in sys.argv:
    w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.7,1); S.world=w; l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=3; l.rotation_euler=(.7,.3,.5); S.collection.objects.link(l)
    bpy.ops.mesh.primitive_plane_add(size=6); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=1.25
    S.render.engine='BLENDER_EEVEE_NEXT'; S.eevee.taa_render_samples=8; S.render.resolution_x=S.render.resolution_y=400; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='JPEG'; k=0
    if 'poster' in sys.argv:
        ao.animation_data.action=bpy.data.actions['Duduk']; S.frame_set(0); w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.4,.38,1); l.data.energy=2.2; bpy.data.objects['Plane'].hide_render=True; c.data.ortho_scale=.62; ct=Vector((0,-.1,.27)); c.location=ct+Vector((.35,-1,.12)).normalized()*5; c.rotation_euler=(ct-c.location).to_track_quat('-Z','Y').to_euler(); S.render.resolution_x=S.render.resolution_y=512; S.eevee.taa_render_samples=32; S.render.filepath=os.path.abspath('../neko_detektif/Logs/foto_kucing.jpg'); bpy.ops.render.render(write_still=True); sys.exit()
    for nama,f in (('Duduk',0),('Tidur',0),('Makan',0),('Jalan',9),('Lari',6)):
        ao.animation_data.action=bpy.data.actions[nama]; S.frame_set(f)
        for a in ((1,0,.12),(.75,-1,.6),(.2,-1,.25)): ct=Vector((0,.05,.25)); c.location=ct+Vector(a).normalized()*5; c.rotation_euler=(ct-c.location).to_track_quat('-Z','Y').to_euler(); S.render.filepath=os.path.abspath(f'../neko_detektif/Logs/kr_{k:02d}.jpg'); bpy.ops.render.render(write_still=True); k+=1
else:
    ao.animation_data.action=None; bpy.ops.export_scene.fbx(filepath=os.path.abspath('../neko_detektif/Assets/Model/kucing.fbx'),object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=True,bake_anim_use_nla_strips=False,bake_anim_use_all_actions=True,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0,mesh_smooth_type='FACE'); print('UKUR fbx jadi')
