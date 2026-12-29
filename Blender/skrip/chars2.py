"""Tokoh Hunyuan3D untuk story.py. Kendali = empty (hip, leg, knee, arm, elb, head); tulang menyalin transformnya."""
from lib import *
SRC={}
def _src():
    if "kucing_tidur" not in SRC:
        with bpy.data.libraries.load(os.path.join(ROOT,"assets","model","karakter.blend")) as (a,b): b.objects=[n for n in a.objects if n.replace("rig_","") in("kucing_duduk","kucing_tidur")]
        SRC.update({o.name:o for o in b.objects})
    return SRC
def E(n,loc,p=None): o=link(bpy.data.objects.new(n,None),parent=p); o.empty_display_size=.1; o.location=loc; return o
def body(n,src,ctl):
    m=_src()[src].copy(); m.name=n+"_mesh"; link(m); g=_src()["rig_"+src].copy(); g.name=n+"_rig"; link(g); g.hide_render=True
    next(x for x in m.modifiers if x.type=="ARMATURE").object=g
    for b in g.data.bones:
        t=E(f"{n}_t_{b.name}",(0,0,0),ctl[b.name]); t.matrix_local=b.matrix_local.to_3x3().to_4x4(); c=g.pose.bones[b.name].constraints.new("COPY_TRANSFORMS"); c.target=t
    return m
def person(n):
    """Tokoh ber-rig Mixamo. root menghadap +X, telapak di z=0."""
    if "rig_tokoh" not in SRC:
        with bpy.data.libraries.load(os.path.join(ROOT,"assets","model","tokoh_rig.blend")) as (a,b): b.objects=["tokoh","rig_tokoh"]; b.actions=[x for x in a.actions if x.startswith("M_")]
        SRC["orang"],SRC["rig_tokoh"]=b.objects
        for ac in b.actions:                      # buang laju maju Walking: perpindahan diatur root
            if ac.name in("M_Walking","M_Looking_Around"):
                for fc in ac.fcurves:
                    if fc.data_path.endswith('Hips"].location'):
                        k=fc.keyframe_points; f0,f1=k[0].co.x,k[-1].co.x; d=k[-1].co.y-k[0].co.y
                        for q in k: q.co.y-=d*(q.co.x-f0)/(f1-f0)
                        fc.update()
    P={"root":E(n,(0,0,0))}; g=P["rig"]=SRC["rig_tokoh"].copy(); g.name=n+"_rig"; M=g.matrix_world.copy(); g.animation_data_clear(); link(g,parent=P["root"]); g.matrix_parent_inverse=Matrix(); g.matrix_basis=Matrix.Rotation(math.pi/2,4,'Z')@SRC["rig_tokoh"].matrix_basis; g.hide_render=True
    m=P["mesh"]=SRC["orang"].copy(); m.name=n+"_mesh"; link(m,parent=P["root"]); m.matrix_basis=Matrix.Rotation(math.pi/2,4,'Z'); next(x for x in m.modifiers if x.type=="ARMATURE").object=g; return P
def play(P,clips):
    """clips: (gerakan, frame mulai, frame akhir, potong awal, potong akhir, frame lebur). Kecepatan mengikuti panjang; akhir None = ulang apa adanya."""
    g=P["rig"]; g.animation_data_create()
    for i,(ac,f0,f1,c0,c1,bl) in enumerate(clips):
        a=bpy.data.actions["M_"+ac]; r0,r1=a.frame_range; tr=g.animation_data.nla_tracks.new(); tr.name=f"{i}_{ac}"; st=tr.strips.new(ac,int(round(f0)),a); st.action_slot=a.slots[0]; st.action_frame_start=c0 if c0 else r0; st.action_frame_end=c1 if c1 else r1
        n=st.action_frame_end-st.action_frame_start; sc=(f1-f0)/n
        if sc>3.2 or ac=="Walking": st.scale=1.3 if ac=="Walking" else 1; st.repeat=(f1-f0)/(n*st.scale)
        else: st.scale=sc
        st.blend_type="REPLACE"; st.extrapolation="HOLD" if i==0 else "HOLD_FORWARD"; st.blend_in=bl
def cat_sit(n):
    P={"root":E(n,(0,0,0))}; P["hip"]=E(n+"_hip",(0,0,.02),P["root"]); P["head"]=E(n+"_head",(0,0,.215),P["root"]); P["tail"]=E(n+"_ekor",(0,0,0),P["root"]); P["mesh"]=body(n,"kucing_duduk",P); return P
def cat_sleep(n):
    P={"root":E(n,(0,0,0))}; P["body"]=E(n+"_napas",(0,0,0),P["root"]); P["tail"]=E(n+"_ekor",(0,0,0),P["root"]); m=P["mesh"]=_src()["kucing_tidur"].copy(); m.name=n+"_mesh"; link(m,parent=P["body"]); return P
