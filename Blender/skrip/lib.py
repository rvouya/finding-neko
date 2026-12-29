"""Helper bersama: material PBR, UV otomatis (box projection skala meter), primitif ber-bevel."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEX=os.path.join(ROOT,"assets","tex")
FONT=r"C:\Windows\Fonts\YuGothB.ttc"
_col=[None]
def use(name,parent=None):
    c=bpy.data.collections.get(name)
    if not c:
        c=bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c)
    _col[0]=c; return c
def srgb(h):
    h=h.lstrip('#'); f=lambda v:(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)
    return tuple(f(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
def img(path,data=False):
    i=bpy.data.images.load(path,check_existing=True)
    if data: i.colorspace_settings.name="Non-Color"
    return i
def mat(name,color="#ffffff",tex=None,size=2.0,rough=.6,metal=0,coat=0,tint=1.0,bump=1.0,grunge=.35,dirt="#3a2a22",
        emit=0,rust=0,noise=6.0,sss=0,two=None,stripe=.35):
    """tex: id Poly Haven. size: meter per ulangan. tint: 0=warna foto, 1=dikali warna. two: warna strip kedua."""
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links
    b=next(n for n in N if n.type=="BSDF_PRINCIPLED"); I=b.inputs
    I["Metallic"].default_value=metal; I["Coat Weight"].default_value=coat; I["Coat Roughness"].default_value=.06
    I["Subsurface Weight"].default_value=sss
    def mix(a,c,f,mode="MIX"):
        x=N.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type=mode
        for sock,v in ((x.inputs[6],a),(x.inputs[7],c),(x.inputs[0],f)):
            if hasattr(v,"links"): L.new(v,sock)
            else: sock.default_value=v
        return x.outputs[2]
    def ramp(src,lo,hi):
        r=N.new("ShaderNodeMapRange"); L.new(src,r.inputs[0]); r.inputs[1].default_value=lo; r.inputs[2].default_value=hi; return r
    uv=N.new("ShaderNodeTexCoord"); base=srgb(color); obj=uv.outputs["Object"]
    if two:
        sx=N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs["UV"],sx.inputs[0])
        w=N.new("ShaderNodeMath"); w.operation="PINGPONG"; L.new(sx.outputs[0],w.inputs[0]); w.inputs[1].default_value=stripe
        g=N.new("ShaderNodeMath"); g.operation="GREATER_THAN"; L.new(w.outputs[0],g.inputs[0]); g.inputs[1].default_value=stripe/2
        base=mix(base,srgb(two),g.outputs[0])
    n=N.new("ShaderNodeTexNoise"); L.new(obj,n.inputs["Vector"]); n.inputs["Scale"].default_value=noise/4; n.inputs["Detail"].default_value=6
    rsock=None
    if tex:
        mp=N.new("ShaderNodeMapping"); L.new(uv.outputs["UV"],mp.inputs[0]); mp.inputs["Scale"].default_value=(1/size,)*3
        def T(s,d):
            x=N.new("ShaderNodeTexImage"); x.image=img(os.path.join(TEX,f"{tex}_{s}.jpg"),d); L.new(mp.outputs[0],x.inputs[0]); return x.outputs[0]
        d=T("diff",False)
        if tint>0:
            hs=N.new("ShaderNodeRGBToBW"); L.new(d,hs.inputs[0])       # luminans foto dipakai sbg detail, warna dari kita
            r=ramp(hs.outputs[0],.0,.45); r.inputs[3].default_value=.35; r.inputs[4].default_value=1.15
            c=N.new("ShaderNodeCombineColor"); [L.new(r.outputs[0],c.inputs[k]) for k in range(3)]
            base=mix(d,mix(base,c.outputs[0],1.0,"MULTIPLY"),tint)
        else: base=d
        s=N.new("ShaderNodeSeparateColor"); L.new(T("arm",True),s.inputs[0]); rsock=s.outputs[1]
        nm=N.new("ShaderNodeNormalMap"); L.new(T("nor",True),nm.inputs["Color"]); nm.inputs["Strength"].default_value=bump; L.new(nm.outputs[0],I["Normal"])
    else:
        bp=N.new("ShaderNodeBump"); n2=N.new("ShaderNodeTexNoise"); L.new(obj,n2.inputs["Vector"]); n2.inputs["Scale"].default_value=noise*7
        L.new(n2.outputs[0],bp.inputs["Height"]); bp.inputs["Strength"].default_value=.06*bump; bp.inputs["Distance"].default_value=.01; L.new(bp.outputs[0],I["Normal"])
    if grunge:
        g=ramp(n.outputs[0],.45,.75); g.inputs[4].default_value=grunge*.5; base=mix(base,srgb(dirt),g.outputs[0])
        ao=N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value=.18; ao.samples=8
        a=ramp(ao.outputs["AO"],.75,.25); a.inputs[4].default_value=grunge; base=mix(base,srgb(dirt),a.outputs[0])
    if rust:
        g=ramp(n.outputs[0],.62-rust*.1,.66-rust*.1); base=mix(base,srgb("#6b3218"),g.outputs[0])
    if hasattr(base,"links"): L.new(base,I["Base Color"])
    else: I["Base Color"].default_value=base
    if rsock is None:
        r=ramp(n.outputs[0],.3,.7); r.inputs[3].default_value=max(.03,rough-.1); r.inputs[4].default_value=min(1,rough+.12); rsock=r.outputs[0]
    L.new(rsock,I["Roughness"])
    if emit:
        if hasattr(base,"links"): L.new(base,I["Emission Color"])
        else: I["Emission Color"].default_value=base
        I["Emission Strength"].default_value=emit
    return m
def glass(name="kaca",tint="#dfeef5",refl=.02):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links
    N.remove(next(n for n in N if n.type=="BSDF_PRINCIPLED")); o=next(n for n in N if n.type=="OUTPUT_MATERIAL")
    a=N.new("ShaderNodeBsdfTransparent"); a.inputs[0].default_value=srgb(tint); g=N.new("ShaderNodeBsdfAnisotropic"); g.inputs["Roughness"].default_value=.04
    f=N.new("ShaderNodeLayerWeight"); f.inputs[0].default_value=.25; ad=N.new("ShaderNodeMath"); ad.operation="ADD"; ad.use_clamp=True; ad.inputs[1].default_value=refl
    L.new(f.outputs["Fresnel"],ad.inputs[0]); x=N.new("ShaderNodeMixShader"); L.new(ad.outputs[0],x.inputs[0]); L.new(a.outputs[0],x.inputs[1]); L.new(g.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0])
    m.surface_render_method="BLENDED"; m.use_transparent_shadow=True; return m
def link(o,mt=None,parent=None):
    _col[0].objects.link(o)
    if mt: o.data.materials.append(mt)
    if parent: o.parent=parent
    return o
def box_uv(me):
    """UV otomatis: proyeksi kubus dari arah normal, 1 unit UV = 1 meter -> kepadatan tekstur sama di semua objek."""
    u=me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n=p.normal; k=max(range(3),key=lambda i:abs(n[i]))
        for li in p.loop_indices:
            v=me.vertices[me.loops[li].vertex_index].co
            u.data[li].uv=((v.y,v.z) if k==0 else (v.x,v.z) if k==1 else (v.x,v.y))
def finish(o,bev=0,seg=3,angle=35,smooth=True):
    if smooth: o.data.shade_smooth()
    if bev:
        b=o.modifiers.new("Bevel","BEVEL"); b.width=bev; b.segments=seg; b.limit_method="ANGLE"; b.angle_limit=math.radians(angle); b.harden_normals=False
        w=o.modifiers.new("WN","WEIGHTED_NORMAL"); w.keep_sharp=False
    return o
def from_bm(name,bm,mt=None,parent=None,bev=0,seg=3,loc=(0,0,0),rot=(0,0,0),smooth=True):
    me=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); box_uv(me)
    o=link(bpy.data.objects.new(name,me),mt,parent); o.location=loc; o.rotation_euler=rot
    return finish(o,bev,seg,smooth=smooth)
def box(name,size,loc,mt=None,bev=.02,seg=3,parent=None,rot=(0,0,0),taper=1):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        k=taper if v.co.z>0 else 1; v.co=Vector((v.co.x*size[0]*k,v.co.y*size[1]*k,v.co.z*size[2]))
    return from_bm(name,bm,mt,parent,bev,seg,loc,rot)
def cyl(name,r,h,loc,mt=None,axis='Z',bev=.01,n=40,parent=None,r2=None,rot=(0,0,0)):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if axis!='Z': bmesh.ops.rotate(bm,verts=bm.verts,matrix=Matrix.Rotation(math.pi/2,3,'Y' if axis=='X' else 'X'))
    return from_bm(name,bm,mt,parent,bev,2,loc,rot)
def fillet(pts,r,n=8):
    """Bulatkan sudut poligon 2D. r: angka atau list per titik."""
    out=[]; c=len(pts); R=r if isinstance(r,(list,tuple)) else [r]*c
    for i in range(c):
        p,a,b=Vector(pts[i]),Vector(pts[i-1]),Vector(pts[(i+1)%c]); u=(a-p); v=(b-p); lu,lv=u.length,v.length; u/=lu; v/=lv
        ang=u.angle(v); d=min(R[i]/math.tan(ang/2),lu*.48,lv*.48) if ang<3.1 else 0
        if d<1e-4: out.append(p); continue
        s,e=p+u*d,p+v*d
        for k in range(n+1): t=k/n; out.append(s*(1-t)**2+p*2*t*(1-t)+e*t*t)
    return out
def prism(name,pts,y0,y1,mt=None,bev=0,seg=3,parent=None,loc=(0,0,0),rot=(0,0,0)):
    """Poligon (x,z) ditarik sepanjang y."""
    bm=bmesh.new(); A=[bm.verts.new((p[0],y0,p[1])) for p in pts]; B=[bm.verts.new((p[0],y1,p[1])) for p in pts]; n=len(pts)
    bm.faces.new(A); bm.faces.new(B[::-1])
    for i in range(n): bm.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n]))
    return from_bm(name,bm,mt,parent,bev,seg,loc,rot)
def poly(name,pts3,mt=None,parent=None):
    bm=bmesh.new(); bm.faces.new([bm.verts.new(p) for p in pts3]); return from_bm(name,bm,mt,parent)
def tube(name,pts,r,mt=None,closed=False,parent=None,smooth=False,res=4):
    cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True
    s=cu.splines.new("NURBS" if smooth else "POLY"); s.points.add(len(pts)-1)
    for q,p in zip(s.points,pts): q.co=(*p,1)
    s.use_cyclic_u=closed
    if smooth: s.order_u=4; s.use_endpoint_u=True
    return link(bpy.data.objects.new(name,cu),mt,parent)
def text(name,s,size,loc,mt,rot=(math.pi/2,0,0),depth=.004,parent=None,font=FONT,align="CENTER",bev=0):
    cu=bpy.data.curves.new(name,"FONT"); cu.body=s; cu.size=size; cu.font=bpy.data.fonts.load(font,check_existing=True)
    cu.extrude=depth; cu.bevel_depth=bev; cu.align_x=align; cu.align_y="CENTER"
    o=link(bpy.data.objects.new(name,cu),mt,parent); o.location=loc; o.rotation_euler=rot; return o
def cut(o,*cs):
    for c in cs:
        m=o.modifiers.new("cut","BOOLEAN"); m.operation="DIFFERENCE"; m.solver="EXACT"; m.object=c
    bake(o)
    for c in cs: bpy.data.objects.remove(c,do_unlink=True)
def bake(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    o.modifiers.clear(); o.data=me; box_uv(me)
