"""Model Hunyuan3D -> siap animasi: skala, proyeksi warna dari gambar konsep, tulang. Hasil: assets/model/karakter.blend
blender -b --factory-startup -P model.py   (warna yang tak terlihat di gambar diisi dari sisi cermin / titik terdekat)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *; import numpy as np
from mathutils.kdtree import KDTree
KON=os.path.join(ROOT,"assets","konsep"); MOD=os.path.join(ROOT,"assets","model")
def pic(n):
    """Gambar konsep -> (warna linear tepi-diperluas, bbox tokoh). Latar polos dibuang memakai jarak warna ke tepi gambar."""
    i=bpy.data.images.load(os.path.join(KON,n+".png")); w,h=i.size; a=np.array(i.pixels[:],np.float32).reshape(h,w,4)[:,:,:3]   # baris 0 = bawah
    # latar bergradasi: cocokkan bidang linear pada piksel tepi
    yy,xx=np.mgrid[0:h,0:w]/w; e=(xx<.05)|(xx>.95)|(yy>.985); A=np.c_[np.ones(e.sum()),xx[e],yy[e],yy[e]**2]; X=np.linalg.lstsq(A,a[e],rcond=None)[0]; bg=np.stack([np.ones_like(xx),xx,yy,yy**2],-1)@X
    return a,np.abs(a-bg).max(-1)
def mask(d,th):
    m=d>th; h,w=m.shape; seen=np.zeros_like(m); st=[(0,x) for x in range(w)]+[(h-1,x) for x in range(w)]+[(y,0) for y in range(h)]+[(y,w-1) for y in range(h)]   # isi dari tepi: lubang di dalam tokoh tetap tokoh
    while st:
        y,x=st.pop()
        if 0<=y<h and 0<=x<w and not seen[y,x] and not m[y,x]: seen[y,x]=True; st+=[(y+1,x),(y-1,x),(y,x+1),(y,x-1)]
    m=~seen
    for _ in range(2): m[1:-1,1:-1]&=m[2:,1:-1]&m[:-2,1:-1]&m[1:-1,2:]&m[1:-1,:-2]
    return m
def extend(a,m,n=60):
    """Warna tepi tokoh merembes ke luar, agar latar abu tidak ikut terproyeksi."""
    a=a.copy(); m=m.copy()
    for _ in range(n):
        s=np.zeros_like(a); c=np.zeros(m.shape,np.float32)
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)): q=np.roll(m,(dy,dx),(0,1)); s+=np.roll(a,(dy,dx),(0,1))*q[...,None]; c+=q
        k=(~m)&(c>0); a[k]=s[k]/c[k][:,None]; m|=k
    return a
def save(a,n):
    h,w=a.shape[:2]; i=bpy.data.images.new(n,w,h); i.pixels[:]=np.dstack([a,np.ones((h,w),np.float32)]).ravel().tolist(); i.filepath_raw=os.path.join(MOD,n+".png"); i.file_format="PNG"; i.save(); return i
def load(n,H):
    """Impor, tegakkan, putar menghadap +X, skala tinggi H, telapak di z=0. Kembali: obj, posisi, normal."""
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(MOD,n+"_mentah.glb")); o=next(x for x in bpy.data.objects if x not in old and x.type=="MESH"); me=o.data.copy(); M=o.matrix_world.copy()
    for x in [x for x in bpy.data.objects if x not in old]: bpy.data.objects.remove(x,do_unlink=True)
    me.materials.clear(); me.transform(Matrix.Rotation(math.pi/2,4,'Z')@M); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",P); P=P.reshape(-1,3); s=H/np.ptp(P[:,2]); c=(P.min(0)+P.max(0))/2; c[2]=P[:,2].min(); P=(P-c)*s; me.vertices.foreach_set("co",P.ravel()); me.update()
    me.shade_smooth(); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); N=np.empty(len(P)*3,np.float32); me.vertices.foreach_get("normal",N); return o,P,N.reshape(-1,3)
def view(az,el):
    """Basis kamera ortografik: kanan, atas, arah-ke-kamera. az 0 = dari depan (+X)."""
    d=np.array([math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)]); r=np.array([-math.sin(az),math.cos(az),0]); return r,np.cross(d,r),d
def raster(u,v,n):
    m=np.zeros((n,n),bool); m[np.clip((v*(n-1)).astype(int),0,n-1),np.clip((u*(n-1)).astype(int),0,n-1)]=True; return m
def box01(u,v): s=max(np.ptp(u),np.ptp(v)); return (u-(u.min()+u.max())/2)/s+.5,(v-(v.min()+v.max())/2)/s+.5
def pose(P,m):
    """Cari sudut kamera gambar: cocokkan siluet mesh dengan siluet gambar (IoU)."""
    ys,xs=np.nonzero(m); a,b=box01(xs.astype(float),ys.astype(float)); n=72; T=raster(a,b,n); best=(0,0,0); Q=P[::7]
    for az in np.radians(np.arange(-75,76,5)):
        for el in np.radians(np.arange(-5,41,5)):
            r,u,_=view(az,el); S=raster(*box01(Q@r,Q@u),n); q=(S&T).sum()/(S|T).sum(); best=max(best,(q,az,el))
    for az in best[1]+np.radians(np.arange(-4,5,1)):
        for el in best[2]+np.radians(np.arange(-4,5,2)): r,u,_=view(az,el); S=raster(*box01(Q@r,Q@u),n); q=(S&T).sum()/(S|T).sum(); best=max(best,(q,az,el))
    return best
def project(P,N,m,az,el,tol=.03):
    """UV gambar per titik + bobot terlihat (menghadap kamera dan tidak terhalang)."""
    r,u,d=view(az,el); x,y,z=P@r,P@u,P@d; ys,xs=np.nonzero(m); h,w=m.shape
    U=(x-x.min())/np.ptp(x)*np.ptp(xs)+xs.min(); V=(y-y.min())/np.ptp(y)*np.ptp(ys)+ys.min(); n=260; k=np.ptp(y)/n; iu=((x-x.min())/k).astype(int); iv=((y-y.min())/k).astype(int); D=np.full((iv.max()+3,iu.max()+3),-9.); np.maximum.at(D,(iv+1,iu+1),z)
    vis=z>D[iv+1,iu+1]-np.ptp(P[:,2])*tol; f=N@d; return np.c_[(U+.5)/w,(V+.5)/h],np.clip((f-.12)/.3,0,1)*vis
def sample(a,uv): h,w=a.shape[:2]; return a[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)]
def near(P,C,ok,idx,alt=None):
    t=KDTree(int(ok.sum())); J=np.nonzero(ok)[0]; [t.insert(P[j],i) for i,j in enumerate(J)]; t.balance(); out=np.empty((len(idx),3),np.float32); Q=P if alt is None else alt
    for q,i in enumerate(idx): h=t.find_n(Q[i],6); out[q]=np.mean([C[J[k[1]]] for k in h],0)
    return out
def paint(o,P,views,fill,rough=.55):
    """views: [(gambar, uv, bobot)]. Node: isi warna titik, lalu tiap gambar ditimpa sesuai bobot."""
    me=o.data; li=np.empty(len(me.loops),np.int32); me.loops.foreach_get("vertex_index",li)
    c=me.attributes.new("isi","FLOAT_COLOR","POINT"); c.data.foreach_set("color",np.c_[fill,np.ones(len(fill))].astype(np.float32).ravel())
    m=bpy.data.materials.new("mat_"+o.name); m.use_nodes=True; T=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in T if n.type=="BSDF_PRINCIPLED"); a=T.new("ShaderNodeAttribute"); a.attribute_name="isi"; g=T.new("ShaderNodeGamma"); g.inputs[1].default_value=2.2; L.new(a.outputs["Color"],g.inputs[0]); col=g.outputs[0]
    for k,(im,uv,w) in enumerate(views):
        l=me.uv_layers.new(name=f"p{k}"); l.data.foreach_set("uv",uv[li].astype(np.float32).ravel()); at=me.attributes.new(f"w{k}","FLOAT","POINT"); at.data.foreach_set("value",w.astype(np.float32))
        u=T.new("ShaderNodeUVMap"); u.uv_map=f"p{k}"; t=T.new("ShaderNodeTexImage"); t.image=im; t.extension="EXTEND"; t.interpolation="Cubic"; L.new(u.outputs[0],t.inputs[0]); wa=T.new("ShaderNodeAttribute"); wa.attribute_name=f"w{k}"; x=T.new("ShaderNodeMix"); x.data_type="RGBA"; L.new(wa.outputs["Fac"],x.inputs[0]); L.new(col,x.inputs[6]); L.new(t.outputs[0],x.inputs[7]); col=x.outputs[2]
    hs=T.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value=1.12; hs.inputs["Value"].default_value=1.08; L.new(col,hs.inputs["Color"]); L.new(hs.outputs[0],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=rough; b.inputs["Subsurface Weight"].default_value=.04; me.materials.append(m)
def smooth(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def rig(o,P,J,W):
    """J: nama->titik poros. W: nama->bobot. Tulang menyalin transform empty kendali (lihat chars.py)."""
    ar=bpy.data.armatures.new("rig_"+o.name); ro=bpy.data.objects.new("rig_"+o.name,ar); bpy.context.scene.collection.objects.link(ro); bpy.context.view_layer.objects.active=ro; bpy.ops.object.mode_set(mode="EDIT")
    for n,p in J.items(): e=ar.edit_bones.new(n); e.head=p; e.tail=Vector(p)+Vector((0,0,.08))
    bpy.ops.object.mode_set(mode="OBJECT"); S=sum(W.values()); assert S.min()>.98 and S.max()<1.02,(S.min(),S.max())
    for n,w in W.items():
        g=o.vertex_groups.new(name=n); q=np.round(w*100).astype(int)
        for k in range(1,101):
            i=np.nonzero(q==k)[0]
            if len(i): g.add(i.tolist(),k/100,"REPLACE")
    md=o.modifiers.new("Rig","ARMATURE"); md.object=ro; return ro
def kaki(a,d,m):
    """Celah antar kaki dan bayangan lantai: abu-abu, di tengah bawah -> bukan tokoh."""
    ys,xs=np.nonzero(m); y0,h=ys.min(),np.ptp(ys); cx=(xs.min()+xs.max())/2; yy,xx=np.mgrid[0:m.shape[0],0:m.shape[1]]
    abu=(np.ptp(a,axis=2)<.07)&(d<.3)&(yy<y0+h*.42)&(np.abs(xx-cx)<h*.075); return m&~abu
def tokoh():
    o,P,N=load("tokoh",1.4); A,d=pic("tokoh_depan"); m=kaki(A,d,mask(d,.075)); B,e=pic("tokoh_belakang"); mb=kaki(B,e,mask(e,.075))
    ys=np.nonzero(m)[0]; print("MASK",m.mean().round(3),mb.mean().round(3))
    uf,wf=project(P,N,m,0,0); ub,wb=project(P,N,mb,math.pi,0); A=extend(A,m); B=extend(B,mb); C=sample(A,uf)*wf[:,None]+sample(B,ub)*wb[:,None]; w=wf+wb; ok=w>.6; C[ok]/=w[ok][:,None]; bad=np.nonzero(~ok)[0]; C[bad]=near(P,C,ok,bad)
    paint(o,P,[(save(A,"tokoh_a"),uf,wf),(save(B,"tokoh_b"),ub,wb)],C)
    x,y,z=P.T; s=np.sign(y); Y=np.abs(y)
    # batas anatomi (meter, tinggi 1.4)
    head=np.maximum(smooth(z,1.0,1.035),smooth(z,.985,1.0)*smooth(np.hypot(x,y),.12,.14)); neck=0
    arm_in=.115+.23*np.clip(.93-z,0,.5); bl=.006+.02*smooth(z,.66,.9)                                      # garis badan-lengan melebar ke bawah
    arm=smooth(Y,arm_in-bl,arm_in+bl)*(1-head)*smooth(z,.40,.46)*(1-smooth(x,.075,.10)*(1-smooth(z,.80,.86))); fore=smooth(.70-z,-.05,.05)
    leg=smooth(.53-z,-.07,.05)*(1-arm); shin=smooth(.29-z,-.045,.045); side=smooth(y,-.02,.02)
    body=(1-head)*(1-arm)*(1-leg); W={"head":head*(1-arm)*(1-leg),"hip":body}
    for k,q in (("L",side),("R",1-side)): W["arm"+k]=arm*(1-fore)*q; W["elb"+k]=arm*fore*q; W["leg"+k]=leg*(1-shin)*q; W["knee"+k]=leg*shin*q
    T=sum(W.values()); W={k:v/T for k,v in W.items()}
    J={"hip":(0,0,.5),"head":(0,0,1.0)}
    for k,q in (("L",1),("R",-1)): J.update({"arm"+k:(0,q*.145,.9),"elb"+k:(0,q*.225,.70),"leg"+k:(0,q*.1,.5),"knee"+k:(.0,q*.115,.29)})
    return o,rig(o,P,J,W)
def kucing(n,H):
    o,P,N=load(n,H); A,d=pic(n); m=mask(d,.045); q,az,el=pose(P,m); print("POSE",n,"IoU",round(q,3),"az",round(math.degrees(az)),"el",round(math.degrees(el)),"mask",m.mean().round(3)); assert q>.8,"sudut gambar tidak cocok"
    uv,w=project(P,N,m,az,el,.09); A=extend(A,m)
    # sisi yang tak ada di gambar: bulu putih + bercak calico tak beraturan; kepala belakang meneruskan warna depan
    from mathutils import noise; g=lambda s,k:np.array([noise.noise(Vector(p)*s+Vector((k,k*2,0))) for p in P.tolist()]); jag=g(38,3)*.02
    wh,og,br=(np.array(c) for c in ((.86,.81,.75),(.80,.44,.14),(.30,.23,.21))); C=np.tile(wh,(len(P),1)); n1=g(6.5,1)+g(26,5)*.16; n2=g(7.5,9)+g(26,7)*.16; C[n1>.17]=br; C[(n2>.24)&(n1<.13)]=og
    lo=P[:,2]+jag<H*(.36 if n=="kucing_tidur" else .22); C[lo]=wh   # cakar dan perut tetap putih
    if n=="kucing_duduk":
        x,y,z=P.T; hd=z+jag>.235; C[hd]=wh; C[hd&(y+jag*1.4<-.012)]=og; C[hd&(y+jag>.05)&(z+jag>.33)]=br
    paint(o,P,[(save(A,n+"_a"),uv,w)],C,.7)
    return o,P
if __name__=="__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True); O=[]
    O+=tokoh()
    if os.path.exists(os.path.join(MOD,"kucing_duduk_mentah.glb")):
        o,P=kucing("kucing_duduk",.42); h=smooth(P[:,2],.19,.245); O+=[o,rig(o,P,{"hip":(0,0,.02),"head":(0,0,.215)},{"head":h,"hip":1-h})]
    if os.path.exists(os.path.join(MOD,"kucing_tidur_mentah.glb")): O+=[kucing("kucing_tidur",.30)[0]]
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MOD,"karakter.blend")); print("SIMPAN karakter",[o.name for o in O])
    # lembar cek: 4 arah, cahaya netral
    s=bpy.context.scene; s.render.engine="BLENDER_EEVEE_NEXT"; s.eevee.taa_render_samples=16; s.view_settings.view_transform="Standard"; w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.75,.78,.82,1); l=bpy.data.objects.new("l",bpy.data.lights.new("l","SUN")); s.collection.objects.link(l); l.data.energy=2; l.rotation_euler=(.7,.3,1.2); c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(c); s.camera=c; c.data.type="ORTHO"; s.render.resolution_x=s.render.resolution_y=560
    ms=[o for o in O if o.type=="MESH"]; k=0
    for o in ms:
        for x in ms: x.hide_render=x is not o
        H=max(o.dimensions)
        for an in (0,60,180,300): q=math.radians(an); c.data.ortho_scale=H*1.1; c.location=Vector((math.cos(q)*4,math.sin(q)*4,o.dimensions.z/2+.8)); c.rotation_euler=(Vector((0,0,o.dimensions.z/2))-c.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=os.path.join(ROOT,"renders",f"mdl_{k}.png"); bpy.ops.render.render(write_still=True); k+=1
