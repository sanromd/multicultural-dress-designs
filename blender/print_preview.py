"""Clay render of the cleaned print STL (for the booklet). Run with bpy Python 3.11."""
import math, os, sys
import bpy
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "blender"))
import scene as S

for did in (sys.argv[1:] or list(S.SLUG)):
    sc = S.reset()
    d = os.path.join(ROOT, "designs", S.SLUG[did], "print")
    stl = [f for f in os.listdir(d) if f.endswith(".stl")][0]
    bpy.ops.wm.stl_import(filepath=os.path.join(d, stl))
    ob = bpy.context.selected_objects[0]
    ob.scale = (0.001 * 7.333,) * 3   # back to 1.1 m so the studio framing fits
    ob.data.materials.append(S.principled("clay", (0.62, 0.6, 0.57, 1), 0.6))
    bpy.ops.object.shade_smooth()
    S.studio(sc, 24, (900, 1100))
    cam = S.camera("threequarter", sc)
    sc.render.filepath = os.path.join(d, f"{did}_print_preview.png")
    bpy.ops.render.render(write_still=True)
    print("wrote", sc.render.filepath)
