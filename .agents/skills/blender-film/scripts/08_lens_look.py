# Lens look (no colour grade): soft bloom around bright lights (fog glow), very slight barrel distortion + dispersion.
# Blender 5.x compositor = a node group assigned to scene.compositing_node_group.
import os
_lib = os.path.join(os.environ.get("FILM_ROOT", os.path.expanduser("~/blender-film")), "tools", "lib.py")
if not os.path.isfile(_lib) and "__file__" in globals():
    _lib = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "lib.py")
exec(open(_lib, encoding="utf-8").read())
sc = bpy.context.scene
if get_or_create_compositor_tree is not None:
    ng = get_or_create_compositor_tree(sc, "Lens Look")
else:
    ng = bpy.data.node_groups.get("Lens Look")
    if ng: bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new("Lens Look", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
n = ng.nodes; l = ng.links
rl = n.new("CompositorNodeRLayers"); rl.location = (-600, 0); rl.scene = sc
gl = n.new("CompositorNodeGlare"); gl.location = (-300, 0)
gl.inputs["Type"].default_value = "Bloom"
gl.inputs["Quality"].default_value = "High"
gl.inputs["Threshold"].default_value = 1.2
gl.inputs["Smoothness"].default_value = 0.4
gl.inputs["Strength"].default_value = 0.35
gl.inputs["Size"].default_value = 0.55
ld = n.new("CompositorNodeLensdist"); ld.location = (0, 0)
ld.inputs["Distortion"].default_value = -0.012
ld.inputs["Dispersion"].default_value = 0.006
ld.inputs["Fit"].default_value = True
out = n.new("NodeGroupOutput"); out.location = (300, 0)
l.new(rl.outputs["Image"], gl.inputs["Image"]); l.new(gl.outputs["Image"], ld.inputs["Image"]); l.new(ld.outputs["Image"], out.inputs[0])
if hasattr(sc, "compositing_node_group"):
    sc.compositing_node_group = ng
sc.render.use_compositing = True
save()
print("compositor:", [x.bl_idname for x in n])
