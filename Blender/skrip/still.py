"""blender -b file.blend -P still.py -- kamera:frame:xvan ..."""
import bpy,sys,os,time
s=bpy.context.scene; s.render.resolution_percentage=int(os.environ.get("PCT","50")); v=bpy.data.objects["VAN_root"]; out=os.path.join(os.path.dirname(bpy.data.filepath),"renders")
for a in sys.argv[sys.argv.index("--")+1:]:
    c,f,x=a.split(":"); f=int(f); x=float(x); s.camera=next(o for o in bpy.data.objects if o.name.startswith(c)); v.animation_data_clear()
    for q,xx in ((f-1,x-.21),(f+1,x+.21)): v.location.x=xx; v.keyframe_insert("location",index=0,frame=q)
    for w in v.children:
        if "roda" in w.name:
            w.animation_data_clear()
            for q,xx in ((f-1,x-.21),(f+1,x+.21)): w.rotation_euler[1]=xx/.275; w.keyframe_insert("rotation_euler",index=1,frame=q)
    s.frame_set(f); s.render.filepath=os.path.join(out,c+".png"); t=time.time(); bpy.ops.render.render(write_still=True); print("RENDER",c,round(time.time()-t,1),"s")
