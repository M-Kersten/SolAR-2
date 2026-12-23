"""Makes the two sheets of paper that need a model of their own.
Models/Ticket.fbx       a card of 1 mm with bitten corners, 96 x 118 mm, with its origin in the middle of the top edge
Models/PosterSheet.fbx  a flat grid of .48 wide, from 0 at the rod to -1 at the bar. PropPoster.shader hangs and bends it
Run: /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_paper_models.py"""
import math
import os

import bpy

W, H, BITE, THICK = .096, .118, .007, .001
COLUMNS, ROWS = 28, 40


def export(name, points, faces, place):
    """`place` gives the place on the picture for a point of the model."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        x, _, y = mesh.vertices[loop.vertex_index].co
        layer.data[loop.index].uv = place(x, y)
    mesh.materials.append(bpy.data.materials.new(name))
    sheet = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(sheet)
    bpy.context.view_layer.objects.active = sheet
    sheet.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.mesh.quads_convert_to_tris()
    bpy.ops.object.mode_set(mode="OBJECT")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Models", name + ".fbx")
    bpy.ops.export_scene.fbx(filepath=out, use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                             apply_scale_options="FBX_SCALE_ALL", bake_anim=False, mesh_smooth_type="FACE")


outline = []  # Clockwise from the top right corner
for cx, cy, start in ((W / 2, 0, 180), (W / 2, -H, 90), (-W / 2, -H, 0), (-W / 2, 0, 270)):
    for turn in range(0, 91, 15):
        angle = math.radians(start + turn)
        outline.append((cx + BITE * math.cos(angle), cy + BITE * math.sin(angle)))
n = len(outline)
export("Ticket",
       [(x, -THICK / 2, y) for x, y in outline] + [(x, THICK / 2, y) for x, y in outline],
       [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)],
       lambda x, y: (x / W + .5, 1 + y / H))

corner = lambda column, row: row * (COLUMNS + 1) + column
export("PosterSheet",
       [(.48 * (column / COLUMNS - .5), 0, -row / ROWS) for row in range(ROWS + 1) for column in range(COLUMNS + 1)],
       [(corner(c, r), corner(c, r + 1), corner(c + 1, r + 1), corner(c + 1, r)) for r in range(ROWS) for c in range(COLUMNS)],
       lambda x, y: (x / .48 + .5, 1 + y))
