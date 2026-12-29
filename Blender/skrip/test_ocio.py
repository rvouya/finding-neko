import bpy
s=bpy.context.scene
img=bpy.data.images.new("t",8,1,float_buffer=True)
vals=[(0,0,0),(.18,.18,.18),(1,1,1),(4,4,4),(16,16,16),(1,0,0),(0,0,1),(.02,.1,.6)]
img.pixels=[c for v in vals for c in (*v,1)]
s.render.image_settings.file_format='PNG'
for v in ("ACES","AgX","Standard"):
    s.view_settings.view_transform=v
    p=bpy.app.tempdir+v+".png"; img.save_render(p,scene=s)
    q=bpy.data.images.load(p); q.colorspace_settings.name="Non-Color"
    px=list(q.pixels); print("RES",v,[tuple(round(x*255) for x in px[i*4:i*4+3]) for i in range(8)])
