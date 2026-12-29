import bpy
from mathutils import Vector
def bb(c):
    P=[o.matrix_world@Vector(v) for o in c.all_objects if o.type=="MESH" for v in o.bound_box]; return [round(f(p[i] for p in P),2) for i in (0,1,2) for f in (min,max)] if P else None
for c in sorted(bpy.data.collections,key=lambda c:c.name):
    if c.name.startswith(("BGN","PR_halte","PR_padi","VM_")): print("BB",c.name,bb(c))
