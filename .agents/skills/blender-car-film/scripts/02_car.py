import bpy, os, sys
from mathutils import Vector
_HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
if _HERE and _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import _car_env as CE
sc = bpy.context.scene
car = bpy.data.collections.new("Car"); sc.collection.children.link(car)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(CE.get_car_film_root(), "assets", "peugeot_504.glb"))
new = [o for o in bpy.data.objects if o not in before]
for o in new:
    for c in list(o.users_collection): c.objects.unlink(o)
    car.objects.link(o)
roots = [o for o in new if o.parent is None]
print("roots", [r.name for r in roots])
bpy.context.view_layer.update()
for o in new:
    if o.type == "MESH":
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = [round(min(p[i] for p in bb), 3) for i in range(3)]; mx = [round(max(p[i] for p in bb), 3) for i in range(3)]
        print(o.name, "min", mn, "max", mx)
