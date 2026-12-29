"""Frustum + occlusion culling per shot, murni hitungan (tanpa ray_cast). apply(scene,cam,frames) -> daftar objek yang disembunyikan."""
import bpy, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
MARGIN=9.0   # meter: objek di luar layar tapi masih bisa menjatuhkan bayangan/pantulan tetap dirender
OCC={"BGN_rumah_a":(4.4,4.6),"BGN_rumah_b":(5,5),"BGN_rumah_c":(3.8,4.4),"BGN_rumah_d":(4.6,4.7),"BGN_rumah_e":(4,4.5),"BGN_rumah_f":(4.8,4.9),"BGN_ramen":(4.6,4.7),"BGN_barber":(4,4.5),"BGN_tutup_a":(4.6,4.6),"BGN_tutup_b":(4,5.2),"BGN_tabako":(4,4.4),"BGN_udon":(4.8,4.9),"BGN_sento":(8.4,3.2),"BGN_kafe_bata":(3.5,5.6),"BGN_awning_biru":(5.4,3.1),"BGN_oranye":(5.2,3.0),"BGN_lawson":(8.8,7.5)}
_bb={}
def bbox(c):
    if c.name not in _bb:
        p=[o.matrix_basis@Vector(v) for o in c.objects if o.type=="MESH" for v in o.bound_box]; a=[min(q[i] for q in p) for i in range(3)]; b=[max(q[i] for q in p) for i in range(3)]
        _bb[c.name]=[Vector((x,y,z)) for x in (a[0],b[0]) for y in (a[1],b[1]) for z in (a[2],b[2])]
    return _bb[c.name]
def culled(s,cam):
    """Set nama objek yang aman disembunyikan pada posisi kamera sekarang."""
    M=cam.matrix_world; inv=M.inverted(); f=[Vector(v) for v in cam.data.view_frame(scene=s)]; tx=max(abs(v.x/v.z) for v in f); tz=max(abs(v.y/v.z) for v in f); eye=M.translation
    inst=[o for o in s.objects if o.instance_type=="COLLECTION" and o.instance_collection]; fr=set(); oc=set(); quads=[]
    for o in inst:
        w=OCC.get(o.instance_collection.name)
        if w and eye.y<o.location.y: q=[w2c(s,cam,o.matrix_world@Vector((x,.05,z))) for x,z in ((-w[0]/2,0),(w[0]/2,0),(w[0]/2,w[1]),(-w[0]/2,w[1]))]; quads.append((o,q)) if all(p.z>.1 for p in q) else None
    for o in inst:
        P=[o.matrix_world@v for v in bbox(o.instance_collection)]; L=[inv@p for p in P]
        if all(p.z>MARGIN for p in L) or all(p.x>-p.z*tx+MARGIN for p in L) or all(-p.x>-p.z*tx+MARGIN for p in L) or all(p.y>-p.z*tz+MARGIN for p in L): fr.add(o.name); continue
        S=[w2c(s,cam,p) for p in P]
        if o.instance_collection.name in ("PR_tiang",) or any(p.z<.1 for p in S): continue
        for b,q in quads:
            if b is o or min(p.y for p in P)<b.location.y+3: continue
            if all(((q[(i+1)%4].x-q[i].x)*(p.y-q[i].y)-(q[(i+1)%4].y-q[i].y)*(p.x-q[i].x))>=0 for p in S for i in range(4)): oc.add(o.name); break
    return fr,oc
def apply(s,cam,frames,key=False):
    """Sembunyikan hanya yang tidak terlihat di SEMUA frame contoh pada shot itu."""
    A=None;n=None
    for f in frames: s.frame_set(f); fr,oc=culled(s,cam); h=fr|oc; A=h if A is None else A&h; n=(len(fr),len(oc))
    for o in s.objects:
        if o.instance_type=="COLLECTION":
            o.hide_render=o.name in A
            if key: o.keyframe_insert("hide_render",frame=frames[0]); 
    return A,n
