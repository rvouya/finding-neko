"""Tokoh (draf): pencari kucing gemuk bergaya mainan + kucing oranye. Menghadap +X, origin di telapak kaki."""
from lib import *
def ball(n,r,loc,m,p,sc=(1,1,1),rot=(0,0,0)):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=r); o=from_bm(n,bm,m,p,loc=loc,rot=rot); o.scale=sc; return o
def E(n,loc,p=None): o=bpy.data.objects.new(n,None); o.empty_display_size=.1; link(o,parent=p); o.location=loc; return o
def person(n):
    sk=mat("kulit","#f6b48f",rough=.5,grunge=.05,sss=.08); coat=mat("jaket_kuning","#f2b51f",rough=.55,coat=.2,grunge=.12); pan=mat("celana","#33538c",tex="denim_fabric_03",size=.4,tint=1,grunge=.15); boot=mat("sepatu","#d8412f",rough=.35,coat=.6,grunge=.2); hair=mat("rambut","#4a2a20",rough=.45,grunge=0); eye=mat("mata","#15110f",rough=.1,coat=1,grunge=0); pink=mat("pipi","#ef7f78",rough=.6,grunge=0); wh=mat("putih"); cap=mat("topi","#2f8f86",rough=.7,grunge=.1)
    P={"root":E(n,(0,0,0))}; P["hip"]=E(n+"_hip",(0,0,.42),P["root"]); h=P["hip"]; ball(n+"_badan",.23,(0,0,.2),coat,h,(.88,1,1.12)); ball(n+"_pinggul",.2,(0,0,.02),pan,h,(.95,1.02,.75)); tube(n+"_ritsleting",[(.2,0,.06),(.205,0,.2),(.165,0,.36)],.007,wh,parent=h,smooth=True)
    for s,k in ((-1,"R"),(1,"L")):
        l=P["leg"+k]=E(n+"_leg"+k,(0,s*.1,.0),h); cyl(n+"_kaki",.085,.32,(0,0,-.17),pan,bev=.03,parent=l,r2=.1); ball(n+"_sepatu",.1,(.035,0,-.355),boot,l,(1.35,.9,.7))
        a=P["arm"+k]=E(n+"_arm"+k,(0,s*.215,.36),h); tube(n+"_lengan",[(0,0,0),(0,s*.045,-.13),(.01,s*.05,-.26)],.066,coat,parent=a,smooth=True,res=8); ball(n+"_bahu",.07,(0,0,0),coat,a); ball(n+"_tangan",.062,(.015,s*.05,-.31),sk,a)
    H=P["head"]=E(n+"_head",(0,0,.45),h); ball(n+"_kepala",.27,(0,0,.22),sk,H,(.95,1.06,.95)); 
    for s in (-1,1):
        ball(n+"_mata",.031,(.243,s*.095,.235),eye,H,(.5,.85,1.35)); ball(n+"_kilau",.009,(.262,s*.095-.008,.255),wh,H); ball(n+"_pipi",.045,(.215,s*.165,.155),pink,H,(.35,1,.75),(0,0,s*.6)); ball(n+"_telinga",.055,(0,s*.28,.2),sk,H,(.7,.5,1)); tube(n+"_alis",[(.238,s*.06,.325),(.236,s*.1,.337),(.222,s*.135,.325)],.009,hair,parent=H,smooth=True)
    ball(n+"_hidung",.024,(.262,0,.185),mat("hidung","#e8936f",rough=.5,grunge=0),H); P["mouth"]=ball(n+"_mulut",.032,(.243,0,.115),mat("mulut","#7a2320",rough=.4,grunge=0),H,(.4,1,.45))
    ball(n+"_rambut",.285,(-.045,0,.245),hair,H,(.95,1.06,.98)); [ball(n+"_poni",.075,(.2,y,.36),hair,H,(.55,1.1,.62),(y*2,.3,0)) for y in (-.13,-.04,.06,.14)]
    cu=bmesh.new(); bmesh.ops.create_uvsphere(cu,u_segments=40,v_segments=20,radius=.318); bmesh.ops.delete(cu,geom=[v for v in cu.verts if v.co.z<.06],context="VERTS"); o=from_bm(n+"_topi",cu,cap,H,loc=(-.03,0,.28),rot=(0,-.12,0)); o.modifiers.new("t","SOLIDIFY").thickness=.02; ball(n+"_pompom",.06,(-.07,0,.62),wh,H); tube(n+"_lipat",[(-.03+.306*math.cos(a),.318*math.sin(a),.335+.035*math.cos(a)) for a in [i*math.tau/40 for i in range(40)]],.03,cap,True,H,res=6)
    return P
def _catmats():
    return (mat("bulu","#ee9440",rough=.8,grunge=.05,noise=9),mat("bulu_belang","#c4641f",rough=.8,grunge=0),mat("bulu_putih","#fff3e2",rough=.8,grunge=0),mat("mata"),mat("hidung_kucing","#e77f86",rough=.4,grunge=0))
def cathead(n,p,asleep):
    b,s_,w,e,nz=_catmats(); ball(n+"_kpl",.115,(0,0,0),b,p,(.95,1.12,.92))
    for s in (-1,1):
        cyl(n+"_kuping",.047,.085,(-.01,s*.075,.112),b,bev=.008,parent=p,r2=.006,rot=(-s*.28,0,0),n=20); cyl(n+"_kuping2",.028,.055,(.012,s*.074,.108),nz,bev=.004,parent=p,r2=.004,rot=(-s*.28,.12,0),n=16); ball(n+"_moncong",.034,(.092,s*.025,-.03),w,p)
        if asleep: tube(n+"_mt",[(.1,s*.03,.018),(.106,s*.05,.005),(.092,s*.075,.018)],.005,e,parent=p,smooth=True)
        else: ball(n+"_mt",.021,(.098,s*.05,.016),e,p,(.5,.85,1.2)); ball(n+"_mk",.006,(.11,s*.05-.004,.027),w,p)
        [tube(n+"_kumis",[(.1,s*.04,-.03+.012*k),(.1,s*.15,-.035+.028*k)],.0016,w,parent=p,res=1) for k in (-1,0,1)]
    ball(n+"_hdg",.012,(.124,0,-.012),nz,p); [tube(n+"_blg",[(.06,y,.093),(0,y*1.15,.112),(-.06,y,.093)],.009,s_,parent=p,smooth=True) for y in (-.03,0,.03)]
def cat_sleep(n):
    b,s_,w,e,nz=_catmats(); r=E(n,(0,0,0)); P={"root":r}; P["body"]=ball(n+"_bdn",.2,(0,0,.1),b,r,(1.15,.85,.6)); [tube(n+"_blg",[(x,-.165+abs(x)*.12,.1),(x,-.09,.2),(x,.09,.2),(x,.165-abs(x)*.12,.1)],.013,s_,parent=r,smooth=True) for x in (-.12,-.04,.04)]
    h=P["head"]=E(n+"_h",(.2,-.07,.105),r); h.rotation_euler=(0,.12,-.45); cathead(n,h,True); [ball(n+"_cakar",.036,(.24,y,.03),w,r,(1.4,1,.7)) for y in (-.02,.06)]
    t=P["tail"]=E(n+"_ekor",(-.2,-.08,.1),r); tube(n+"_e",[(0,0,0),(-.05,-.14,.03),(-.03,-.3,.01),(.0,-.38,-.12),(.02,-.4,-.27),(.07,-.41,-.36)],.026,b,parent=t,smooth=True,res=6); ball(n+"_e2",.029,(.065,-.41,-.355),w,t); return P
def cat_sit(n):
    b,s_,w,e,nz=_catmats(); r=E(n,(0,0,0)); P={"root":r}; ball(n+"_bdn",.13,(-.03,0,.13),b,r,(1,.95,1.15)); ball(n+"_dada",.075,(.06,0,.15),w,r,(.7,.9,1.2)); [cyl(n+"_kk",.028,.17,(.08,s*.045,.08),b,bev=.012,parent=r,n=20) or 1 for s in (-1,1)]; [ball(n+"_ck",.034,(.095,s*.045,.018),w,r,(1.25,1,.6)) for s in (-1,1)]; [ball(n+"_ph",.075,(-.04,s*.09,.07),b,r,(1.2,.7,.95)) for s in (-1,1)]
    h=P["head"]=E(n+"_h",(.045,0,.345),r); cathead(n,h,False); t=P["tail"]=E(n+"_ekor",(-.14,0,.05),r); tube(n+"_e",[(0,0,0),(-.13,.02,.0),(-.2,.05,.12),(-.17,.04,.25),(-.22,.0,.32)],.024,b,parent=t,smooth=True,res=6); return P
