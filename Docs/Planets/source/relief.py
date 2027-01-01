"""The true shape of everything in a painting, to lay the painting over.

A painting looks the same on every shape, as long as you see it from the point where it was painted. But two eyes, and a head that leans, see
the shape itself. So this measures how far away everything is, in every direction, and makes one net of triangles from that.

What eyes see is not metres but 1 / distance: a stone of 5 cm stands out at 2 m, and a house of 5 m disappears at 400 m. So the net may be wrong by
the same small step in 1 / distance everywhere. That makes it fine at your feet and coarse at the horizon, and flat ground costs nothing.

Where something near stands in front of something far, the net would hang between the two like a rubber sheet. There it is cut open, and a
simple sheet of ground lies a little behind it to close the holes. The rim of sky around the net is a mesh of its own, "Rim". It moves along with
what it surrounds, but it is drawn as far away as the sky (SolAR/Painted Rim), so stars and rockets are not hidden by it.

In Blender, after a scene is built:   relief.over(sheet, name, out, stones)     stones = the things that have a shape of their own
Without Blender:                      relief.net(near)                          near = 1 / distance for every pixel, 0 for the sky
Metres from the eyes of the painter. x = right, y = ahead, z = up. The first row of a picture is the top."""
import math
import os
import time

import numpy as np

WIDE = 4096          # Pixels around. One is 1.5 mm wide at 1 m
STEP = .006          # The largest mistake in 1 / distance (per metre). Leaning 15 cm then moves a point less than one pixel of the headset
FINEST = 2           # The smallest triangles, in pixels of the distances
LARGEST = 32         # The largest. The painting is stretched evenly over a triangle, and that is only right for a small one
HORIZON = 700.       # Further away than this nothing moves any more, so there the backdrop does it
MOST = 55000         # Triangles
FAT = 12             # So many pixels of sky go along with what stands in front of it: about 1 degree. The sky has a painted copy of every tree and
                     # rock, and that would show beside the real one when you lean
JUMP = .012          # Per metre. The net is only cut open where 1 / distance changes more than this over a triangle
STEEP = 4            # And that many times as fast as on flat ground, because a large triangle on flat ground has to stay
BEHIND = .005        # Per metre. So far the sheet lies behind the net
ROOM = .004          # Per metre. The net can be a bit too high, and then a loose stone would sink into it. So it makes room for each stone
EYE = 1.45           # Metres above the ground, where all places are painted
START = time.time()


def log(text):
    print(f"[relief {time.time() - START:5.1f}s] {text}", flush=True)


# --- The net ----------------------------------------------------------------------------------------------------------
def directions(rows, columns, high, wide):
    """The directions of pixels, from their row and column. The last row is straight down."""
    around = (columns + .5) / wide * 2 * np.pi - np.pi
    up = np.where(rows >= high, -np.pi / 2, np.pi / 2 - (rows + .5) / high * np.pi)
    return np.stack([np.sin(around) * np.cos(up), np.cos(around) * np.cos(up), np.sin(up)], -1)


def largest_around(values, size):
    """For every pixel the largest value within a square around it. The picture goes on at the other side."""
    out = values.copy()
    for shift in range(1, size + 1):
        out = np.maximum(out, np.maximum(np.roll(values, shift, 1), np.roll(values, -shift, 1)))
    wide = out.copy()
    for shift in range(1, size + 1):
        out[shift:] = np.maximum(out[shift:], wide[:-shift])
        out[:-shift] = np.maximum(out[:-shift], wide[shift:])
    return out


def calm(near, size):
    """Without everything that is thinner than half of `size` pixels. A field of grass then becomes one shape, about as high as half of
    the blades, and the edge of a stone stays where it is."""
    half = size // 2
    if not half:
        return near
    for axis in (1, 0):
        if axis:
            wide = np.concatenate([near[:, -half:], near, near[:, :half]], 1)  # The picture goes on at the other side
        else:
            wide = np.concatenate([near[:1].repeat(half, 0), near, near[-1:].repeat(half, 0)], 0)
        rows = np.array_split(np.arange(near.shape[0]), 16)
        near = np.concatenate([np.partition(np.stack([wide[part, shift:shift + near.shape[1]] if axis else wide[part + shift] for shift in range(2 * half + 1)]),
                                            half, 0)[half] for part in rows])
    return near


def mistakes(near):
    """What goes wrong when a point is left out, for every pixel. Triangles are cut in two at the middle of their longest side, so a point
    can only be there when the points of the larger triangles are there. So a point counts for as much as the worst point that needs it."""
    high, wide = near.shape[0] - 1, near.shape[1]
    wrong = np.zeros(near.shape, np.float32)

    def halfway(row, column, row_a, column_a, row_b, column_b):
        """How far 1 / distance is off, in the middle of a straight line between two points."""
        a, b = near[row_a, column_a % wide], near[row_b, column_b % wide]
        turn = (directions(row_a, column_a, high, wide) * directions(row_b, column_b, high, wide)).sum(-1)
        straight = (a + b) / np.sqrt(np.maximum(2 + 2 * turn, 1e-6))
        return np.abs(near[row, column % wide] - straight).astype(np.float32)

    size = 2
    while size <= high:
        half = size // 2
        if size > LARGEST:  # Always cut
            half_wrong = np.inf
        # The middle of the sides of the squares
        for lying in (True, False):
            rows = np.arange(0, high + 1, size) if lying else np.arange(half, high, size)
            columns = np.arange(half, wide, size) if lying else np.arange(0, wide, size)
            r, c = np.meshgrid(rows, columns, indexing="ij")
            own = halfway(r, c, r, c - half, r, c + half) if lying else halfway(r, c, r - half, c, r + half, c)
            if half > 1:
                quarter = half // 2
                for down, right in ((-quarter, -quarter), (-quarter, quarter), (quarter, -quarter), (quarter, quarter)):
                    inside = (r + down >= 0) & (r + down <= high)
                    own = np.maximum(own, np.where(inside, wrong[np.clip(r + down, 0, high), (c + right) % wide], 0))
            wrong[r, c % wide] = half_wrong if size > LARGEST else own
        # The middle of the squares. The long side goes from corner to corner, and the other way in the next square
        r, c = np.meshgrid(np.arange(half, high, size), np.arange(half, wide, size), indexing="ij")
        main = ((r // size + c // size) % 2 == 0)
        side = np.where(main, half, -half)
        own = halfway(r, c, r - half, c - side, r + half, c + side)
        for down, right in ((-half, 0), (half, 0), (0, -half), (0, half)):
            own = np.maximum(own, wrong[r + down, (c + right) % wide])
        wrong[r, c % wide] = half_wrong if size > LARGEST else own
        size *= 2
    return wrong


def cut(wrong, step, seen):
    """The triangles, as rows and columns of their corners. Columns go on past the edge of the picture, so a triangle is never torn there."""
    high, wide = wrong.shape[0] - 1, wrong.shape[1]
    found = []
    todo = []
    for tile in range(wide // high):
        left, right = tile * high, (tile + 1) * high
        if tile % 2 == 0:
            todo += [((0, left), (high, right), (0, right)), ((high, right), (0, left), (high, left))]
        else:
            todo += [((0, right), (high, left), (high, right)), ((high, left), (0, right), (0, left))]
    todo = np.array(todo, np.int32)  # Two ends of the long side, and the corner opposite to it
    while len(todo):
        a, b, c = todo[:, 0], todo[:, 1], todo[:, 2]
        middle = (a + b) // 2
        # Half of the long side of the smallest ones
        reach = np.abs(a - b).max(1)
        split = (reach > FINEST) & (wrong[middle[:, 0], middle[:, 1] % wide] > step)
        # Where nothing can be seen there is nothing to cut
        found.append(todo[~split])
        a, b, c, middle = a[split], b[split], c[split], middle[split]
        todo = np.concatenate([np.stack([c, a, middle], 1), np.stack([b, c, middle], 1)])
    found = np.concatenate(found)
    keep = np.all(seen[found[..., 0], found[..., 1] % wide], 1)
    return found[keep]


def net(near, step=STEP, horizon=HORIZON, fat=FAT, most=MOST):
    """Points in metres, triangles that you see from the inside, and for each of those if it is a part of the rim of sky.
    With too many triangles the mistakes may be larger, until it fits.
    near = 1 / distance for every pixel of a picture all around, twice as wide as high. 0 is the sky."""
    high, wide = near.shape
    assert wide == 2 * high and high & (high - 1) == 0, near.shape
    near = np.where(near < 1 / horizon, 0, near).astype(np.float32)
    grown = largest_around(near, fat)
    solid = np.vstack([near > 0, np.ones((1, wide), bool)])
    near = np.where(near > 0, near, grown)
    near = np.vstack([near, np.full((1, wide), near[-1].mean(), np.float32)])  # Straight down
    wrong = mistakes(near)
    corners = cut(wrong, step, near > 0)
    while len(corners) > most:
        step *= 1.12 if len(corners) < most * 1.3 else 1.35
        corners = cut(wrong, step, near > 0)
    flat = corners[..., 0].astype(np.int64) * (wide + 1) + corners[..., 1]
    used, triangles = np.unique(flat.ravel(), return_inverse=True)
    rows, columns = used // (wide + 1), used % (wide + 1)
    points = directions(rows, columns, high, wide) / near[rows, columns % wide][:, None]
    triangles = triangles.reshape(-1, 3)
    # Straight down all points of a row are the same one
    a, b, c = (points[triangles[:, k]] for k in range(3))
    real = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-10
    triangles, a, b, c = triangles[real], a[real], b[real], c[real]
    # Facing the eyes
    away = (np.cross(b - a, c - a) * (a + b + c)).sum(1) > 0
    triangles[away] = triangles[away][:, ::-1]
    rim = ~solid[rows, columns % wide][triangles].all(1)
    return points.astype(np.float32), triangles.astype(np.int32), rim, step


def cut_open(points, triangles):
    """Without the triangles that hang between something near and something far. A sheet like that is long and thin, so its narrow side counts."""
    length = np.linalg.norm(points, axis=1)
    near, way = (1 / length)[triangles], (points / length[:, None])[triangles]
    sides = ((0, 1), (1, 2), (2, 0))
    wide = np.stack([np.linalg.norm(way[:, a] - way[:, b], axis=1) for a, b in sides], 1)
    change = np.stack([np.abs(near[:, a] - near[:, b]) for a, b in sides], 1)
    # On flat ground 1 / distance changes at most 1 / EYE for every radian
    torn = (change.max(1) > JUMP) & ((change / np.maximum(wide, 1e-6)).max(1) > STEEP / EYE)
    return triangles[~torn]


def push_back(points, by):
    """A little further away, by this much in 1 / distance."""
    length = np.linalg.norm(points, axis=1)
    return points / (1 - np.minimum(by * length, .3))[:, None]


def used_only(points, triangles):
    """Without the points that no triangle needs."""
    used, triangles = np.unique(triangles.ravel(), return_inverse=True)
    return points[used], triangles.reshape(-1, 3).astype(np.int32)


def make_room(points, stones):
    """Under every stone the net goes down a little. stones = for each one its points."""
    way = points / np.linalg.norm(points, axis=1)[:, None]
    under = np.zeros(len(points), bool)
    for stone in stones:
        seen = stone / np.linalg.norm(stone, axis=1)[:, None]
        middle = seen.mean(0)
        middle /= np.linalg.norm(middle)
        size = np.degrees(np.arccos(np.clip(seen @ middle, -1, 1)).max())
        under |= way @ middle > math.cos(math.radians(min(size * 1.15 + .3, 80)))
    points = points.copy()
    points[under] = push_back(points[under], ROOM)
    return points


# --- In Blender -------------------------------------------------------------------------------------------------------
def measure(out, hidden=(), wide=WIDE):
    """How far away everything is, from the camera of the scene: 1 / distance, and 0 for the sky. One ray for every pixel."""
    import bpy
    scene, layer = bpy.context.scene, bpy.context.view_layer
    take, cycles = scene.render, scene.cycles
    layer.update()  # Or the camera still stands in the middle of the world
    kept = {thing: thing.visible_camera for thing in hidden}
    for thing in hidden:
        thing.visible_camera = False

    ruler = bpy.data.materials.new("Ruler")
    ruler.use_nodes = True
    nodes, links = ruler.node_tree.nodes, ruler.node_tree.links
    nodes.clear()
    place, eye = nodes.new("ShaderNodeNewGeometry"), nodes.new("ShaderNodeCombineXYZ")
    for i, value in enumerate(scene.camera.matrix_world.translation):
        eye.inputs[i].default_value = value
    length, light, result = nodes.new("ShaderNodeVectorMath"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
    length.operation = "DISTANCE"
    links.new(place.outputs["Position"], length.inputs[0])
    links.new(eye.outputs[0], length.inputs[1])
    links.new(length.outputs["Value"], light.inputs[0])
    links.new(light.outputs[0], result.inputs[0])

    settings = [(layer, "material_override", ruler), (scene, "world", bpy.data.worlds.new("Nothing")), (take, "resolution_x", wide), (take, "resolution_y", wide // 2),
                (take, "use_border", False), (take, "use_crop_to_border", False), (take, "film_transparent", False), (take.image_settings, "color_mode", "RGB"), (take.image_settings, "color_depth", "32"),
                (cycles, "samples", 1), (cycles, "use_denoising", False), (cycles, "use_adaptive_sampling", False), (cycles, "pixel_filter_type", "BOX"),
                (cycles, "filter_width", .01), (cycles, "max_bounces", 0), (cycles, "sample_clamp_direct", 0.)]
    before = [(thing, key, getattr(thing, key)) for thing, key, _ in settings]
    for thing, key, value in settings:
        setattr(thing, key, value)
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0
    path = os.path.join(out, "_distance.exr")
    take.filepath = path
    bpy.ops.render.render(write_still=True)
    shot = bpy.data.images.load(path)
    data = np.empty(shot.size[0] * shot.size[1] * shot.channels, np.float32)
    shot.pixels.foreach_get(data)
    far = data.reshape(shot.size[1], shot.size[0], -1)[::-1, :, 0].copy()
    bpy.data.images.remove(shot)
    os.remove(path)
    for thing, key, value in reversed(before):
        setattr(thing, key, value)
    for thing, seen in kept.items():
        thing.visible_camera = seen
    log(f"measured, from {far[far > 0].min():.2f} to {far.max():.0f} m, {(far <= 0).mean():.0%} sky")
    return np.where(far > .01, 1 / np.maximum(far, .01), 0).astype(np.float32)


def thing(name, points, triangles):
    """The net in Blender."""
    import bpy
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(points))
    mesh.vertices.foreach_set("co", points.ravel())
    mesh.loops.add(triangles.size)
    mesh.loops.foreach_set("vertex_index", triangles.ravel())
    mesh.polygons.add(len(triangles))
    mesh.polygons.foreach_set("loop_start", (np.arange(len(triangles)) * 3).astype(np.int32))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(triangles), bool))
    mesh.update()
    made = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(made)
    return made


def corners(made):
    """The points of a thing, where they are in the world."""
    points = np.empty(len(made.data.vertices) * 3, np.float32)
    made.data.vertices.foreach_get("co", points)
    turned = np.array(made.matrix_world)
    return points.reshape(-1, 3) @ turned[:3, :3].T + turned[:3, 3]


def over(sheet, name, out, stones=(), loose=(), step=STEP, most=MOST, plants=0):
    """Measures the scene and lays the true shape of everything over a simple sheet of ground. Gives back the ground, and the rim of sky.
    stones = what has a shape of its own. loose = what gets no shape at all, like straw, a lake that moves in the game, or a beam of light.
    plants = how wide leaves and blades are, in pixels: they are too small to get a shape each.
    The distances stay in OUT/NAME_distance.npz: with those a wind, mist or a light can know how far away something is."""
    import bpy
    eye = np.array(bpy.context.scene.camera.matrix_world.translation)
    seen = sheet.visible_camera
    sheet.visible_camera = False
    near = measure(out, [*stones, *loose])
    sheet.visible_camera = seen
    np.savez_compressed(os.path.join(out, f"{name}_distance.npz"), near=near.astype(np.float16))
    near = calm(calm(near, plants), plants)
    points, triangles, rim, step = net(near, step, most=most)
    sky, triangles = triangles[rim], cut_open(points, triangles[~rim])
    edge = used_only(points, sky)
    points = make_room(points, [corners(made) - eye for made in stones if len(made.data.vertices)])
    sheet.data.calc_loop_triangles()
    faces = np.empty(len(sheet.data.loop_triangles) * 3, np.int32)
    sheet.data.loop_triangles.foreach_get("vertices", faces)
    behind = push_back(corners(sheet) - eye, BEHIND)
    # The net comes first, so the headset draws almost nothing of what lies behind it
    both = thing("GroundLow", np.concatenate([points, behind]).astype(np.float32) + eye.astype(np.float32),
                 np.concatenate([triangles, faces.reshape(-1, 3) + len(points)]).astype(np.int32))
    around = thing("Rim", (edge[0] + eye).astype(np.float32), edge[1]) if len(sky) else None
    log(f"{name}: {len(triangles):,} triangles, at most {step:.4f} wrong, over a sheet of {len(faces) // 3:,}, and a rim of {len(sky):,}")
    bpy.data.objects.remove(sheet)
    both.name = "GroundLow"
    return both, around
