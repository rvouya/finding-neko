"""Van gemuk ala pin Pinterest. Maju ke +X, sisi kamera -Y. Origin di tengah, z=0 di aspal."""
from lib import *
CX=1.09; W=.72; WR=.275; AX=(.44,1.68)
def half(z): return W*(1-.17*max(0,min(1,(z-1.06)/.8))**1.15)-(.03*max(0,(.5-z)/.25) if z<.5 else 0)
def build():
    use("VAN")
    root=bpy.data.objects.new("VAN_root",None); link(root); body=bpy.data.objects.new("VAN_body",None); link(body,parent=root); P=body
    paint=mat("cat_van","#f3dcdc",rough=.32,coat=1,grunge=.16,dirt="#8a6a70",noise=3); navy=mat("karet_navy","#1d3566",rough=.45,grunge=.1)
    pink=mat("rak_pink","#eda3b4",rough=.35,coat=.6,grunge=.2); chrome=mat("krom","#d5dce6",rough=.18,metal=1,grunge=.15)
    dark=mat("gelap","#10141f",rough=.7,grunge=0); tyre=mat("ban","#20232b",rough=.85,grunge=.4,dirt="#6b5b50"); seat=mat("jok","#c9574b",rough=.8,grunge=.2)
    prof=[(.06,.27),(.0,.5),(.03,1.06),(.13,1.83),(.42,1.885),(1.2,1.895),(1.53,1.84),(1.87,1.2),(2.11,.9),(2.17,.36),(2.1,.27)]
    prof=fillet(prof,[.05,.2,.4,.12,.9,.9,.14,.12,.1,.08,.05],8)
    def shell(s,o):
        # irisan profil menuju sisi mengecil mengikuti seperempat lingkaran -> bahu bulat, mesh rapat
        bm=bmesh.new(); c=Vector((1.09,1.08)); R=.085; n=len(prof); st=[]
        for k in range(8):
            a=k/7*math.pi/2; st.append((W-R*(1-math.sin(a)),R*(1-math.cos(a))))
        st=[(-y,d) for y,d in reversed(st)]+st
        V=[[bm.verts.new((c.x+(p[0]-c.x)*s[0]*(1-d/1.09),y*s[1],c.y+(p[1]-c.y)*s[2]*(1-d/.82))) for p in prof] for y,d in st]
        for A,B in zip(V,V[1:]): [bm.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n])) for i in range(n)]
        bm.faces.new(V[0]); bm.faces.new(V[-1][::-1])
        for z in [.4,.55,.8,1.0,1.06,1.14,1.24,1.36,1.5,1.64,1.75]:
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,z),plane_no=(0,0,1))
        for v in bm.verts: v.co.y*=half(v.co.z)/W
        assert all(e.is_manifold for e in bm.edges),'shell bocor'
        return from_bm(o,bm,paint,P)
    b=shell((1,1,1),"VAN_bodi"); inner=shell((.945,.94,.94),"in")
    wins=[fillet(p,.045,5) for p in ([(.2,1.15),(.37,1.15),(.37,1.68),(.25,1.68)],[(.48,1.13),(.87,1.13),(.87,1.69),(.48,1.69)],[(.99,1.13),(1.75,1.13),(1.47,1.69),(.99,1.69)])]
    cs=[inner]+[prism("c",w,-1,1) for w in wins]
    for x in AX: cs.append(cyl("c",.325,.5,(x,-W,.3),axis='Y',bev=0,n=64)); cs.append(cyl("c",.325,.5,(x,W,.3),axis='Y',bev=0,n=64))
    def frame(a,c):  # bidang miring: fungsi (u=lebar,v=0..1,offset normal)->3D
        a,c=Vector((a[0],0,a[1])),Vector((c[0],0,c[1])); d=c-a; nn=Vector((-d.z,0,d.x)).normalized(); return lambda u,v,k:a+d*v+nn*k+Vector((0,u,0))
    ws=frame((1.875,1.2),(1.545,1.84)); rs=frame((.035,1.1),(.135,1.84))
    wq=fillet([(-.61,.06),(.61,.06),(.535,.9),(-.535,.9)],.07,6); rq=fillet([(-.55,.1),(.55,.1),(.49,.86),(-.49,.86)],.07,6)
    # fillet pd ruang campuran (u meter, v 0..1) cukup utk kaca
    for F,q in ((ws,wq),(rs,rq)):
        bm=bmesh.new(); A=[bm.verts.new(F(p.x,p.y,-.2)) for p in q]; B=[bm.verts.new(F(p.x,p.y,.2)) for p in q]; n=len(q)
        bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n])) for i in range(n)]; cs.append(from_bm("c",bm))
    cut(b,*cs); assert len(b.data.polygons)>300,'boolean gagal'; finish(b,.007,2,30)
    G=glass("kaca_van","#cfe6f4",.1)
    for F,q in ((ws,wq),(rs,rq)):
        poly("VAN_kaca",[F(p.x,p.y,-.012 if F is ws else .012) for p in q],G,P); tube("VAN_karet",[F(p.x,p.y,0) for p in q],.017,navy,True,P)
    for s in (-1,1):
        for w in wins:
            poly("VAN_kaca",[(p.x,s*(half(p.y)-.02),p.y) for p in w],G,P); tube("VAN_karet",[(p.x,s*(half(p.y)-.003),p.y) for p in w],.014,navy,True,P)
        def seam(pts,r=.0045): tube("VAN_garis",[(x,s*(half(z)+.0005),z) for x,z in pts],r,navy,False,P,res=2)
        door=lambda x:[(x,z/100) for z in range(36,180,6)]
        seam(door(.925)); seam(door(.425)[5:]); seam([(1.80,1.1),(1.84,1.0),(1.84,.62)]); seam([(x/100,.8) for x in range(8,206,6)],.006)
        for x in (.6,1.12):
            box("VAN_gagang",(.15,.03,.055),(x,s*(W+.004),.99),navy,.012,3,P)
        for k in range(3): box("VAN_ventilasi",(.09,.012,.014),(.2,s*W,.93+.035*k),navy,.004,2,P)
        for x in AX: # fender
            tube("VAN_fender",[(x+.335*math.cos(a),s*(half(.5)-.005),.3+.335*math.sin(a)) for a in [math.pi*(-.02+1.04*i/28) for i in range(29)]],.04,paint,False,P,res=6)
        box("VAN_side",(.62,.05,.09),(1.06,s*(W-.03),.3),paint,.02,3,P)
        tube("VAN_spion",[(1.68,s*.70,1.12),(1.71,s*.80,1.12)],.014,navy,False,P); box("VAN_spion",(.07,.12,.2),(1.72,s*.83,1.15),navy,.03,5,P)
        box("VAN_spion_kaca",(.006,.09,.16),(1.684,s*.83,1.15),chrome,.002,2,P)
    # depan
    box("VAN_bumper",(.14,1.46,.15),(2.13,0,.36),paint,.05,6,P); box("VAN_bumper",(.12,1.44,.14),(.0,0,.38),paint,.045,6,P)
    ang=math.atan2(.06,.54); gx=lambda z:2.11+.06*(.9-z)/.54
    box("VAN_grill",(.03,.82,.24),(gx(.66)+.004,0,.66),navy,.02,3,P,(0,-ang,0))
    for k in range(5): box("VAN_grill_bar",(.014,.8,.012),(gx(.57+.045*k)+.024,0,.57+.045*k),chrome,.004,2,P)
    lamp=mat("lampu_depan","#fff3d0",rough=.15,coat=1,grunge=0,emit=1.2); amb=mat("lampu_sein","#ff8a2a",rough=.2,coat=1,grunge=0,emit=.6); red=mat("lampu_rem","#e0202a",rough=.2,coat=1,grunge=0,emit=.6)
    for s in (-1,1):
        cyl("VAN_lampu_ring",.1,.05,(gx(.67)+.005,s*.54,.67),chrome,'X',.012,48,P); cyl("VAN_lampu",.082,.06,(gx(.67)+.012,s*.54,.67),lamp,'X',.02,48,P)
        box("VAN_sein",(.03,.12,.045),(2.19,s*.56,.46),amb,.012,3,P); box("VAN_rem",(.03,.13,.11),(.0,s*.56,.62),red,.015,3,P)
        box("VAN_wiper",(.02,.02,.36),(1.79,s*.24+.05,1.31),navy,.006,2,P,(s*0+.95,math.radians(-27),0))
    for x,s in ((2.21,1),(-.07,-1)):
        box("VAN_plat",(.012,.32,.16),(x,0,.37),mat("plat_kuning","#f4c51d",rough=.4,grunge=.2),.008,2,P)
        text("VAN_plat_no","す 20-26",.075,(x+s*.008,0,.37),mat("hitam","#0c0c0e",grunge=0),(math.pi/2,0,s*math.pi/2),.001,P)
    # interior
    for x in (.62,1.22):
        for s in (-1,1):
            box("VAN_jok",(.36,.44,.14),(x,s*.3,.78),seat,.05,4,P); box("VAN_jok",(.13,.44,.5),(x-.2,s*.3,1.06),seat,.05,4,P,(0,-.15,0)); box("VAN_jok",(.09,.24,.15),(x-.26,s*.3,1.39),seat,.04,4,P)
    box("VAN_lantai",(1.9,1.3,.04),(1.0,0,.6),dark,.01,1,P); box("VAN_dashboard",(.3,1.24,.16),(1.72,0,1.07),navy,.05,4,P)
    st=[Vector((1.55,-.3,1.2))+Matrix.Rotation(-.95,3,'Y')@Vector((.15*math.cos(a),.15*math.sin(a),0)) for a in [i*math.tau/28 for i in range(28)]]
    tube("VAN_setir",st,.014,dark,True,P); tube("VAN_setir",[(1.55,-.3,1.2),(1.7,-.3,1.05)],.014,dark,False,P)
    # isi kabin: spidometer, radio, spion + omamori, daruma, tuas, panel pintu, setumpuk poster kucing hilang
    amb2=mat("dial","#ffdf9a",rough=.3,grunge=0,emit=.9); wt=mat("putih","#fbf6ea",grunge=0); red2=mat("daruma","#d3302a",rough=.35,coat=.6,grunge=.1); gold=mat("emas","#d9a53a",rough=.35,metal=.8,grunge=0); br=mat("jaket_kain","#7d5a3c",rough=.7)
    box("VAN_klaster",(.16,.36,.13),(1.66,-.3,1.19),navy,.045,5,P)
    for y,r in ((-.37,.045),(-.25,.045),(-.31,.022)): cyl("VAN_dial",r,.012,(1.576,y,1.2),amb2,'X',.003,32,P); box("VAN_jarum",(.006,.006,r*.8),(1.567,y,1.2+r*.3),red2,.001,1,P,(.5,0,0))
    box("VAN_radio",(.03,.26,.075),(1.567,.02,1.07),dark,.008,2,P); box("VAN_radio_l",(.006,.12,.03),(1.55,.02,1.078),amb2,.002,1,P); [cyl("VAN_kenop",.017,.02,(1.548,.02+s*.1,1.07),chrome,'X',.003,20,P) for s in (-1,1)]
    [box("VAN_kisi",(.02,.13,.05),(1.565,.37,1.045+.0*k),dark,.006,2,P) for k in (0,)]; [box("VAN_kisi_b",(.012,.12,.006),(1.552,.37,1.03+.015*k),chrome,.001,1,P) for k in range(3)]
    box("VAN_spion_dalam",(.03,.24,.07),(1.5,0,1.70),navy,.014,4,P,(0,.15,0)); box("VAN_spion_kaca",(.004,.21,.05),(1.484,0,1.70),chrome,.006,2,P,(0,.15,0)); tube("VAN_spion_t",[(1.5,0,1.72),(1.54,0,1.82)],.008,navy,False,P)
    tube("VAN_omamori_t",[(1.5,.02,1.67),(1.5,.022,1.55)],.0025,red2,False,P); box("VAN_omamori",(.012,.05,.075),(1.5,.022,1.51),red2,.008,3,P,(0,0,.3)); box("VAN_omamori_e",(.014,.022,.05),(1.499,.022,1.508),gold,.002,1,P,(0,0,.3)); cyl("VAN_lonceng",.011,.016,(1.5,.022,1.462),gold,parent=P)
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=28,v_segments=18,radius=.048); o=from_bm("VAN_daruma",bm,red2,P,loc=(1.68,.12,1.193)); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=.03); o=from_bm("VAN_daruma_m",bm,wt,P,loc=(1.657,.12,1.2)); [cyl("VAN_daruma_i",.006,.006,(1.627,.12+s*.011,1.207),dark,'X',.001,12,P) for s in (-1,1)]
    box("VAN_tisu",(.12,.22,.06),(1.68,.42,1.18),mat("tisu","#7fb6c9",rough=.5,grunge=.05),.012,3,P,(0,0,.15)); [box("VAN_tisu_k",(.05,.09,.05),(1.68,.42,1.225),wt,.01,2,P,(.3,.2,.4))]
    tube("VAN_tuas",[(1.42,0,.62),(1.38,0,.93)],.011,chrome,False,P); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=14,radius=.03); from_bm("VAN_tuas_k",bm,wt,P,loc=(1.378,0,.945))
    for s in (-1,1):
        box("VAN_pintu",(.62,.02,.34),(1.32,s*.655,.9),seat,.02,3,P); box("VAN_sandaran",(.36,.07,.04),(1.28,s*.625,.93),navy,.015,3,P); box("VAN_gagang",(.09,.015,.02),(1.45,s*.635,1.02),chrome,.005,2,P); box("VAN_visor",(.15,.4,.018),(1.43,s*.32,1.80),mat("krem_visor","#e9dcc3",rough=.7,grunge=.1),.008,2,P,(0,.35,0))
    cyl("VAN_lampu_kabin",.05,.015,(1.0,0,1.835),amb2,parent=P); cyl("VAN_setir_pusat",.035,.02,(1.553,-.3,1.2),navy,parent=P,rot=(0,-.95,0)); [tube("VAN_setir_r",[(1.55,-.3,1.2),Vector((1.55,-.3,1.2))+Matrix.Rotation(-.95,3,'Y')@Vector((.15*math.cos(a),.15*math.sin(a),0))],.009,dark,False,P) for a in (0,2.1,4.2)]
    from props2 import trim
    for k in range(4): trim("poster",2,.2,.3,(1.26+.012*k,.3-.008*k,.862+.004*k),P,(-math.pi/2,0,-math.pi/2+(.25,-.1,.12,.02)[k]))
    # rak atap
    def rr(z,hx,hy): return [(.86+p.x,p.y,z) for p in fillet([(-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy)],.12,6)]
    tube("VAN_rak",rr(2.0,.56,.5),.014,pink,True,P); tube("VAN_rak",rr(2.09,.6,.54),.016,pink,True,P)
    for k in range(7): y=-.42+.14*k; box("VAN_rak_bilah",(1.1,.055,.014),(.86,y,2.0),pink,.005,2,P)
    for x in (.48,1.2):
        tube("VAN_rak",[(x,-.5,1.985),(x,.5,1.985)],.012,pink,False,P)
        for s in (-1,1): box("VAN_kaki",(.05,.035,.2),(x,s*.53,1.98),pink,.01,3,P); cyl("VAN_baut",.012,.05,(x,s*.545,2.03),chrome,'Y',.003,16,P)
    # stiker (desain sendiri)
    for x,z,w,h,c,s in ((1.62,.93,.22,.075,"#d8323c","ドライブ"),(1.62,.72,.2,.07,"#1f7a4c","のんびり")):
        box("VAN_stiker",(w,.004,h),(x,-half(z)-.003,z),mat("stiker"+c,c,rough=.35,coat=.5,grunge=.15),.002,2,P); text("VAN_stiker_t",s,h*.62,(x,-half(z)-.0065,z),mat("putih","#fbf6ea",grunge=0),depth=.0006,parent=P)
    cyl("VAN_stiker_b",.055,.004,(.7,-W-.002,.7),mat("stiker_o","#f58a1f",rough=.35,grunge=.1),'Y',.001,40,P); text("VAN_stiker_bt","65",.06,(.7,-W-.006,.7),mat("putih"),depth=.0006,parent=P)
    # roda: origin di poros, diputar sumbu Y
    for i,x in enumerate(AX):
        for s in (-1,1):
            w=bpy.data.objects.new(f"VAN_roda_{i}{'L' if s>0 else 'R'}",None); link(w,parent=root); w.location=(x,s*(W-.1),WR)
            bm=bmesh.new(); pr=[(.13,-.075),(.17,-.092),(.235,-.09),(.268,-.07),(.275,-.03),(.275,.03),(.268,.07),(.235,.09),(.17,.092),(.13,.075)]; n=56
            V=[[bm.verts.new((r*math.cos(k*math.tau/n),y,r*math.sin(k*math.tau/n))) for r,y in pr] for k in range(n)]
            for k in range(n):
                for j in range(len(pr)-1): bm.faces.new((V[k][j],V[k][j+1],V[(k+1)%n][j+1],V[(k+1)%n][j]))
            from_bm("VAN_ban",bm,tyre,w)
            bm=bmesh.new()
            for k in range(26):
                for q in (-1,1):
                    r=bmesh.ops.create_cube(bm,size=1); M=Matrix.Rotation(-(k+.25*q)*math.tau/26,4,'Y')@Matrix.Translation((.276,q*.046,0))@Matrix.Rotation(q*.5,4,'X')@Matrix.Diagonal((.018,.062,.034,1)); bmesh.ops.transform(bm,matrix=M,verts=r["verts"])
            from_bm("VAN_tapak",bm,tyre,w,.003,2)
            cyl("VAN_velg",.155,.12,(0,0,0),paint,'Y',.02,48,w); cyl("VAN_velg2",.095,.05,(0,s*.05,0),chrome,'Y',.018,48,w); cyl("VAN_dop",.04,.05,(0,s*.075,0),paint,'Y',.012,32,w)
            for k in range(6): a=k*math.tau/6; cyl("VAN_mur",.009,.02,(.068*math.cos(a),s*.078,.068*math.sin(a)),chrome,'Y',.002,6,w)
    # pusatkan
    for o in [body]+[o for o in root.children if o is not body]: o.location.x-=CX
    return root
if __name__=="__main__": pass
