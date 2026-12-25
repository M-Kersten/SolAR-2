"""Builds the things for the game "Listen" on Earth: a crate with an old radio, an alarm clock and a hand antenna in its stand.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_listen.py -- SIZE SAMPLES OUT
Materials and forms come from the props of the Mars trip, by way of build_craft.py. Metres, true size. The front is -Y."""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_craft import bar, box, tools  # noqa: E402

WIDE, DEEP, HIGH = .64, .40, .56


def circle(radius, y, count, x=0., z=0.):
    return [(x + radius * math.cos(a), y, z + radius * math.sin(a)) for a in (2 * math.pi * i / count for i in range(count))]


def crate(t):
    """A fruit crate on its side. It stands on the floor of the deck."""
    s = t["Shape"]()
    for x in (-1, 1):
        for y in (-1, 1):
            box(s, (x * (WIDE / 2 - .035), y * (DEEP / 2 - .035), HIGH / 2 - .012), (.036, .036, HIGH - .024), "poleZ")
    rows = 5
    step = (HIGH - .03) / rows
    for i in range(rows):
        z = .008 + step * (i + .5)
        for y in (-1, 1):
            lean = random.uniform(-.002, .002)
            box(s, (lean, y * (DEEP / 2 - .009), z), (WIDE - .004, .013, step - .014), "woodX", .003)
            for x in (-1, 1):
                for k in (-1, 1):
                    s.ball((x * (WIDE / 2 - .035) + k * .006, y * (DEEP / 2 - .001), z + k * step * .22), .0036, "iron", "Y", 8, .5)
        for x in (-1, 1):
            side = [(DEEP / 2 - .018, step / 2 - .007), (-DEEP / 2 + .018, step / 2 - .007), (-DEEP / 2 + .018, -step / 2 + .007), (DEEP / 2 - .018, -step / 2 + .007)]
            s.rings([[(x * (WIDE / 2 - .012) + edge, y, z + v) for y, v in t["shrink"](side, inside)]
                     for edge, inside in ((-.006, .002), (-.004, 0), (.004, 0), (.006, .002))], "woodZ")
    planks = 4
    deep = DEEP / planks
    for i in range(planks):
        box(s, (random.uniform(-.003, .003), -DEEP / 2 + deep * (i + .5), HIGH - .008), (WIDE + .012, deep - .005, .016), "woodDark" if i == 2 else "woodX", .003)
    return s.finish("Crate")


def radio(t):
    """From about 1950. Its middle is the middle of its foot."""
    s = t["Shape"]()
    w, h, d = .30, .205, .135
    s.slab(t["rounded"](w, h, .036, 0, h / 2 + .008, 7), d / 2, -d / 2, "woodDark", .006, 4)
    for x in (-1, 1):
        for y in (-1, 1):
            s.lathe([(0, .010), (.012, .012)], "rubber", (x * .115, y * .045, 0), "Z", 12)
    y = -d / 2
    # Cloth in front of the loudspeaker, with a brass edge and three bars
    s.slab(t["rounded"](.150, .118, .016, -.060, .134), y + .001, y - .0015, "card", .001, 1, False)
    s.frame(t["rounded"](.162, .130, .021, -.060, .134), t["rounded"](.150, .118, .016, -.060, .134), y + .001, y - .005, "brass")
    for x in (-.0975, -.060, -.0225):
        box(s, (x, y - .003, .134), (.006, .005, .120), "woodDark", .0015)
    # The scale, with a needle
    s.slab(t["rounded"](.250, .032, .008, 0, .044), y + .001, y - .002, "enamelSand", .001, 1, False)
    s.frame(t["rounded"](.260, .042, .012, 0, .044), t["rounded"](.250, .032, .008, 0, .044), y + .001, y - .0045, "brass")
    for i in range(21):
        tall = .013 if i % 5 == 0 else .007
        box(s, (-.110 + .011 * i, y - .0024, .054 - tall / 2), (.0014, .0009, tall), "hole", .0002)
    box(s, (.040, y - .0036, .044), (.0024, .0016, .028), "washer", .0004)
    # A place for the green eye, and two knobs under it
    s.lathe([(y + .002, .0235), (y - .004, .0245), (y - .007, .0225), (y - .007, .0185), (y - .001, .0175)], "brass", (.082, 0, .168), "Y", 28)
    s.lathe([(y + .002, .0175), (y - .0006, .0175)], "hole", (.082, 0, .168), "Y", 28)
    for x in (.056, .108):
        s.lathe([(y + .002, .0165), (y - .003, .0175), (y - .014, .0160), (y - .017, .0135), (y - .0175, .0020)], "keyCream", (x, 0, .108), "Y", 24)
        box(s, (x, y - .0178, .115), (.0022, .0012, .010), "washer", .0003)
    # The socket of the wire
    s.lathe([(w / 2 - .003, .0085), (w / 2 + .006, .0085), (w / 2 + .010, .0055)], "brass", (0, 0, .060), "X", 14)
    return s.finish("Radio")


def antenna(t):
    """Points to +Y. The origin is where the hand is, at the top of the grip."""
    s = t["Shape"]()
    s.lathe([(-.112, .010), (-.110, .0165), (-.098, .0185), (-.070, .0165), (-.040, .0175), (-.016, .0155), (.004, .0135)], "woodHandle", (0, -.004, 0), "Z", 20)
    s.lathe([(-.016, .0166), (-.010, .0172), (-.004, .0166)], "brass", (0, -.004, 0), "Z", 20)
    box(s, (0, .012, .016), (.030, .070, .026), "woodDark", .004)
    s.lathe([(-.055, .0062), (.420, .0062), (.424, .0030)], "brass", (0, 0, .018), "Y", 12)
    for y, reach in ((.052, .175), (.185, .155), (.330, .135), (.408, .120)):
        box(s, (0, y, .018), (.020, .016, .020), "keyCoral" if y == .185 else "woodDark", .003)
        s.lathe([(-reach, .0010), (-reach + .001, .0036), (reach - .001, .0036), (reach, .0010)], "polished", (0, y, .018), "X", 8)
        for side in (-1, 1):
            s.ball((side * reach, y, .018), .0062, "keyCoral", "X", 10, 1.)
    # The green eye looks back at the player
    s.lathe([(-.020, .0130), (-.052, .0205), (-.062, .0215), (-.066, .0200), (-.066, .0168), (-.058, .0160)], "brass", (0, 0, .030), "Y", 24)
    s.lathe([(-.054, .0160), (-.0585, .0160)], "hole", (0, 0, .030), "Y", 24)
    return s.finish("Antenna")


def stand(t):
    """A block that holds the grip. Its middle is the middle of its foot."""
    s = t["Shape"]()
    s.lathe([(0, .058), (.004, .060), (.012, .060), (.017, .056), (.019, .030), (.050, .0265), (.054, .0275), (.058, .0265), (.058, .0200), (.030, .0195)], "woodHandle", axis="Z", sides=32)
    s.lathe([(.0395, .0280), (.0410, .0288), (.0465, .0288), (.0480, .0280)], "brass", axis="Z", sides=32)
    return s.finish("AntennaStand")


def clock(t):
    """With two bells and a hammer. The middle of its face is the origin, so the hands turn around it."""
    s = t["Shape"]()
    r = .050
    s.lathe([(.024, .012), (.026, r * .8), (.020, r * .97), (.004, r), (-.016, r), (-.022, r * 1.03), (-.026, r), (-.026, r * .90), (-.0195, r * .88)], "enamelTeal", axis="Y", sides=40)
    s.lathe([(-.010, r * .875), (-.0207, r * .875)], "enamelSand", axis="Y", sides=40)
    for i in range(12):
        a = math.radians(30 * i)
        long = .0075 if i % 3 == 0 else .0045
        middle = r * .80 - long / 2
        c, k = math.cos(a), math.sin(a)
        line = [(middle * k + u * c + v * k, middle * c - u * k + v * c) for u, v in ((.0011, long / 2), (-.0011, long / 2), (-.0011, -long / 2), (.0011, -long / 2))]
        s.slab(line, -.0200, -.0212, "hole", .0002, 1, False)
    for x in (-1, 1):
        at = (x * .027, 0, r + .010)
        s.lathe([(0, .0030), (.004, .0190), (.010, .0175), (.016, .0120), (.019, .0040)], "brass", at, "Z", 20)
        bar(s, (x * .020, 0, r - .008), (x * .027, 0, r + .012), .0022, "iron")
        s.lathe([(-.013, .0022), (-.010, .0042), (.006, .0034)], "brass", (x * .030, 0, -r * .86), "Z", 12)
    bar(s, (0, 0, r - .004), (0, 0, r + .020), .0017, "iron")
    s.ball((0, 0, r + .021), .0050, "iron", "X", 10)
    s.wire([(.034 * math.cos(a), 0, r + .024 + .018 * math.sin(a)) for a in (math.pi * i / 12 for i in range(13))], .0019, "brass")
    hands = []
    for name, long, wide, y in (("HourHand", .023, .0032, -.0224), ("MinuteHand", .036, .0022, -.0238)):
        hand = t["Shape"]()
        hand.slab([(wide * .5, -.007), (wide, long * .55), (0, long), (-wide, long * .55), (-wide * .5, -.007)], y + .0005, y - .0004, "hole", .0002, 1, False)
        hand.lathe([(y + .0005, .0032), (y - .0010, .0032), (y - .0016, .0015)], "washer" if name == "MinuteHand" else "hole", axis="Y", sides=12)
        hands.append(hand.finish(name))
    return [s.finish("Clock"), *hands]


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    out = os.path.abspath(args[2])
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t = tools(args[:2])
    t["OUT"] = out
    t["KINDS"]["polished"] = lambda n: t["metal"](n, "d8dade", "8b8e94", .10)
    bpy.context.scene.world = bpy.data.worlds.new("World")
    random.seed(7)
    things = [crate(t), radio(t), antenna(t), stand(t), *clock(t)]
    t["unwrap"](things)
    t["bake"](things)
    for name in ("Color", "Surface", "Normal"):
        os.replace(os.path.join(out, f"Props_{name}.png"), os.path.join(out, f"Listen_{name}.png"))
    one = bpy.data.materials.new("Listen")
    for thing in things:
        thing.data.materials.clear()
        thing.data.materials.append(one)
        thing.data.polygons.foreach_set("material_index", [0] * len(thing.data.polygons))
    t["export"](things, "Listen")


if __name__ == "__main__":
    main()
