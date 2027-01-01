"""The ways to play in a museum, one scene each. See hall.py for how to run it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hall import *  # noqa: E402,F403

HAND = "Arm_L -72 14 -10, Arm_R 0 0 24, Head 0 0 5"
TRIPS = "Docs/Trips/"
SIZES = dict(hero=(2000, 1000))


def together():
    """The advice: VR in the middle, the kiosk in front of it, and something to do for everybody else."""
    hall(4.4)
    rug((-2.35, 1.0), 1.95)
    deck((-2.35, 1.0, 0), 0)
    world("Docs/Planets/pictures/jupiter.jpg", (-2.35, 1.0, 1.55), 12, 0, 2.9, 86, 24, 1.05, -34, 74)
    person((-2.3, .95, .12), 138, 1.42, "f08a5d", "2b4a5e", 0, "6b4428", left=(.1, .36, .90), right=(-.16, .1, .6), headset=True, look=(-8, 0))
    wubbo((-1.38, 1.75, 1.2), -22, .55, "happy", also=HAND)
    kiosk((1.15, 2.3), -5, 1.95, .86, False, TRIPS + "Jupiter/images/photo.jpg", (0, .13, 1, .88))
    person((.62, 1.0), 190, 1.28, "5fa8a0", "3a3f58", 1, "20150f", right=(-.1, .3, .72))
    person((1.28, .82), 172, 1.72, "ebd3a6", "4a3a34", 2, "2a1c14", long_hair=True)
    person((1.95, 1.05), 158, 1.18, "9c2418", "2b4a5e", 0, "c78b4a", left=(.16, .28, .98))
    post = (3.45, .75)
    rug(post, .78)
    viewer(post, -48, 1.20)
    person(behind(post, -48, .40), 132, 1.36, "f6b45f", "24454a", 3, "15100c", left=(.15, .24, .80), right=(-.15, .24, .80), lean=8)
    model("Props/Models/KioskThings.fbx", (4.35, 3.0, 0), -24, 1.3, only=["PosterScreen", "PosterPrints", "PosterUranus"], leave=["PosterUranusPhoto"])
    person((-.42, -.35), 128, 1.76, "f3e6cc", "26383b", 4, "7a4a28", vest=TEAL, right=(-.16, .2, .62))
    spot((1.0, -1.4, 4.4), (1.15, 2.3, 1), 260, 1.2)
    spot((3.6, -1.8, 4.2), (3.4, .8, .9), 150, .7)
    spot((-2.3, -2.6, 4.4), (-2.35, .9, .9), 170, .9)
    spot((6, -5, 5), (0, 1, .5), 170, 4, (.62, .82, 1))
    return dict(eye=(.45, -5.5, 1.95), to=(.35, 1.5, 1.38), fov=62)


def corner():
    hall(3.6)
    rug((0, .3), 1.35)
    world("Docs/Planets/pictures/saturn_far.jpg", (0, .3, 1.5), 4, 0, 2.5, 84, 24, 1.2, -24, 70)
    person((.22, .2), 222, 1.45, "f08a5d", "2b4a5e", 1, "20150f", right=(-.06, .37, .86), left=(.16, .08, .56), headset=True, look=(-8, 0))
    wubbo((-.62, .85, 1.12), 32, .55, "happy", also=HAND)
    model("Props/Models/KioskThings.fbx", (-2.55, 1.3, 0), 38, 1.25, only=["PosterScreen", "PosterPrints", "PosterUranus"], leave=["PosterUranusPhoto"])
    person((1.95, -.25), 215, 1.76, "f3e6cc", "26383b", 0, "7a4a28", vest=TEAL, left=(.12, .22, .60), long_hair=True)
    kiosk((2.75, 2.1), -28, 1.12, .95, True)
    spot((.6, -2.4, 4.2), (0, .3, .9), 130, .8)
    spot((3, -1.2, 4.2), (2.75, 2, .9), 130, .8)
    spot((-3, -1.4, 4.2), (-2.5, 1.2, .8), 90, .8)
    spot((5, -5, 5), (0, 1, .5), 90, 4, (.62, .82, 1))
    return dict(eye=(.25, -4.9, 1.75), to=(.1, 1, 1.22), fov=57)


def audience():
    hall(3.8)
    rug((-1.6, .55), 1.35)
    world(TRIPS + "../Planets/pictures/neptune.jpg", (-1.6, .55, 1.45), 12, 0, 2.3, 78, 24, 1.05, -30, 68)
    person((-1.55, .5), 138, 1.5, "f6b45f", "2b4a5e", 2, "2a1c14", left=(.15, .34, .80), right=(-.15, .34, .80), headset=True, long_hair=True)
    kiosk((1.45, 2.2), -10, 1.9, .82, False, TRIPS + "Neptune/images/horn.jpg")
    person((.72, .95), 200, 1.22, "9c2418", "33475a", 0, "c78b4a", left=(.1, .3, 1.12), right=(-.12, .3, 1.1))
    person((1.4, .78), 178, 1.34, "5fa8a0", "3a3f58", 3, "15100c", right=(-.16, .34, .86))
    person((2.15, .95), 160, 1.70, "ebd3a6", "4a3a34", 4, "5c3a22", left=(.2, .2, .6))
    person((2.95, .55), 150, 1.35, "f08a5d", "26383b", 1, "20150f", sit=True, wheels=True, left=(.13, .28, .62))
    spot((1.2, -1.6, 4.4), (1.4, 2.2, .9), 200, 1)
    spot((-1.6, -2.6, 4.4), (-1.75, .5, .9), 110, .8)
    spot((5, -5, 5), (0, 1, .5), 100, 4, (.62, .82, 1))
    return dict(eye=(.25, -4.9, 1.8), to=(.2, 1.2, 1.2), fov=58)


def crew():
    hall(5.2)
    rug((0, .4), 2.0)
    deck((0, .4, 0), 0)
    world("Docs/Planets/pictures/jupiter_night.jpg", (0, .4, 1.6), 0, 0, 3.6, 92, 22, 1.5, -26, 72)
    person((-.95, .95, .12), 150, 1.70, "5fa8a0", "2b4a5e", 4, "5c3a22", right=(-.1, .2, .56), headset=True)
    person((-.28, 1.25, .12), 172, 1.32, "f08a5d", "3a3f58", 0, "c78b4a", right=(-.16, .36, .95), headset=True, look=(-14, 0))
    person((.42, 1.2, .12), 190, 1.46, "f6b45f", "24454a", 3, "15100c", left=(.12, .24, .60), headset=True)
    person((1.05, .75, .12), 212, 1.74, "9c2418", "33302e", 2, "2a1c14", left=(.16, .3, .88), headset=True, long_hair=True, look=(-8, 0))
    wubbo((.12, 2.6, 1.55), 0, .55, "surprised", also=HAND)
    person((-2.25, -.75), 140, 1.78, "f3e6cc", "26383b", 1, "20150f", vest=TEAL, right=(-.14, .22, .64))
    spot((0, -2.6, 4.6), (0, .6, .8), 130, 1.2)
    spot((-3, -3, 4.2), (-2.6, -.9, .9), 45, .6)
    spot((5, -5, 5), (0, 1, .5), 90, 4, (.62, .82, 1))
    return dict(eye=(.2, -5.3, 1.95), to=(0, 1.2, 1.35), fov=58)


def lookout():
    hall(3.8)
    one, two = (-1.0, .75), (.95, .55)
    for post in (one, two):
        rug(post, .85)
    viewer(one, 38, 1.27)
    viewer(two, 38, 1.0)
    world("Docs/Planets/pictures/mars_near.jpg", (-1.0, .5, 1.35), 14, 2, 2.7, 50, 24, 1.15, -30, 40)
    person(behind(one, 38, .41), 218, 1.44, "f08a5d", "2b4a5e", 0, "6b4428", left=(.145, .23, .80), right=(-.145, .23, .80), lean=8)
    person(behind(two, 38, .47), 218, 1.42, "5fa8a0", "26383b", 3, "15100c", sit=True, wheels=True, left=(.15, .22, .60), right=(-.15, .22, .60), lean=6)
    person((-2.35, .55), 230, 1.2, "9c2418", "33475a", 2, "2a1c14", right=(-.14, .34, .86))
    person((2.2, -.05), 160, 1.68, "ebd3a6", "4a3a34", 1, "20150f")
    kiosk((2.75, 2.2), -20, 1.12, .95, True)
    spot((-1.2, -2.6, 4.2), (-1.0, .5, .9), 140, .7)
    spot((1, -2.6, 4.2), (.95, .4, .9), 130, .7)
    spot((3, -1, 4.2), (2.7, 2, .9), 130, .8)
    spot((5, -5, 5), (0, 1, .5), 120, 4, (.62, .82, 1))
    return dict(eye=(.75, -4.3, 1.8), to=(-.02, 1, 1.15), fov=57)


def bigscreen():
    hall(3.4)
    rug((0, .35), 1.3)
    kiosk((0, 1.9), 0, 1.95, .82, False, TRIPS + "Uranus/images/along.jpg")
    telescope((.1, .55), 24, 1.06)
    person(behind((.1, .55), 24, .52), 204, 1.42, "f08a5d", "2b4a5e", 1, "20150f", left=(.13, .24, .70), right=(-.13, .24, .70), lean=5)
    person((-1.0, .35), 205, 1.72, "ebd3a6", "4a3a34", 0, "6b4428", long_hair=True)
    person((1.05, .75), 165, 1.2, "5fa8a0", "3a3f58", 4, "c78b4a", left=(.16, .32, 1.02))
    model("Props/Models/KioskThings.fbx", (2.55, 2.1, 0), -22, 1.3, only=["MapStand"])
    here = model("Props/Models/KioskThings.fbx", (2.55, 2.1, 1.66 * 1.3), -22, 1.3, only=["MapRods", "MapPrints"])
    model("Props/Models/KioskThings.fbx", (-2.6, 2.1, 0), 20, 1.35, only=["Bookcase", "BookcasePrints", "Ivy"])
    spot((0, -2, 4.3), (0, 1.9, .9), 190, 1)
    spot((2.6, -1, 4.2), (2.5, 2.1, 1), 80, .7)
    spot((-2.6, -1, 4.2), (-2.6, 2.1, .8), 80, .7)
    spot((5, -5, 5), (0, 1, .5), 90, 4, (.62, .82, 1))
    return dict(eye=(-1.35, -3.9, 1.75), to=(.12, 1.2, 1.2), fov=56)


def room360():
    """The front of the round wall is left out, so that you can look in."""
    ground = plain("26302f", .35)
    box((-14, -12, -.1), (14, 14, 0), ground, soft=0)
    world("Docs/Planets/pictures/mars_near.jpg", (0, 0, 1.55), 0, 0, 3.6, 118, 4, 1.0, -89, 89)
    thing = [o for o in bpy.data.objects if o.data and o.data.materials and o.data.materials[0].name.startswith("World")][0]
    mesh = bmesh.new()  # The same painting on a round wall
    sides, low, high, radius, half = 160, .02, 3.3, 3.6, 118
    old = None
    for i in range(sides + 1):
        t = math.radians(-half + 2 * half * i / sides)
        pair = [mesh.verts.new((math.sin(t) * radius, math.cos(t) * radius, z)) for z in (low, high)]
        if old:
            mesh.faces.new((old[0], pair[0], pair[1], old[1]))
        old = pair
    mesh.to_mesh(thing.data)
    mesh.free()
    for t0, z0, z1, thick in ((0, 3.3, 3.42, .1), (0, 0, .03, .1)):
        ring = bmesh.new()
        old = None
        for i in range(sides + 1):
            t = math.radians(-half + 2 * half * i / sides)
            quad = [ring.verts.new((math.sin(t) * r, math.cos(t) * r, z)) for r, z in ((radius - .02, z0), (radius + thick, z0), (radius + thick, z1), (radius - .02, z1))]
            if old:
                for k in range(4):
                    ring.faces.new((old[k], quad[k], quad[(k + 1) % 4], old[(k + 1) % 4]))
            old = quad
        solid(ring, plain(OAK, .5), False)
    back = bmesh.new()
    old = None
    for i in range(sides + 1):
        t = math.radians(-half + 2 * half * i / sides)
        pair = [back.verts.new((math.sin(t) * (radius + .06), math.cos(t) * (radius + .06), z)) for z in (0, 3.35)]
        if old:
            back.faces.new((old[0], pair[0], pair[1], old[1]))
        old = pair
    solid(back, plain(TEAL, .8), True)
    deck((0, 0, 0), 0)
    telescope((.25, .75), 40, 1.2)
    person((*behind((.25, .75), 40, .52), .12), 220, 1.40, "f08a5d", "2b4a5e", 0, "6b4428", left=(.13, .24, .74), right=(-.13, .24, .74), lean=4)
    person((-.8, .35, .12), 160, 1.74, "ebd3a6", "4a3a34", 3, "15100c", right=(-.14, .28, .9))
    person((.95, .3, .12), 205, 1.2, "5fa8a0", "3a3f58", 2, "2a1c14", left=(.16, .3, 1.02))
    person((-.75, -.7, .12), 170, 1.66, "9c2418", "2b4a5e", 4, "c78b4a", long_hair=True)
    spot((0, -1, 4.6), (0, 0, .5), 90, 1.2)
    spot((4, -6, 6), (0, 0, .5), 120, 4, (.62, .82, 1))
    return dict(eye=(0, -6.6, 4.1), to=(0, .6, 1.15), fov=55)


def hands():
    hall(3.4)
    wide, high, y = 4.2, 2.36, 3.3
    screen(TRIPS + "Saturn/images/umbrella.jpg", wide, high, None, (0, y, 1.62), 1.1)
    for z in (1.62 - high / 2 - .04, 1.62 + high / 2 + .04):
        tube((-wide / 2 - .16, y - .02, z), (wide / 2 + .16, y - .02, z), .045, .045, plain(OAK, .5), sides=32)
        for side in (-1, 1):
            tube((side * (wide / 2 + .16), y - .02, z), (side * (wide / 2 + .2), y - .02, z), .055, .055, plain(BRASS, .3, .9))
    box((-.22, y - .16, 2.98), (.22, y - .04, 3.05), plain(TEAL, .4), soft=.02)
    for x in (-.12, 0, .12):
        tube((x, y - .165, 3.015), (x, y - .15, 3.015), .02, .02, plain("101416", .1), caps=False)
    for x in (-1.15, 0, 1.15):
        rug((x, 1.2), .42)
    person((-1.15, 1.2), 178, 1.32, "f08a5d", "2b4a5e", 0, "c78b4a", left=(.17, .14, 1.14), right=(-.2, .12, 1.1))
    person((0, 1.2), 180, 1.52, "f6b45f", "24454a", 3, "15100c", left=(.12, .3, .98), right=(-.32, .06, .84))
    person((1.15, 1.2), 184, 1.22, "5fa8a0", "3a3f58", 2, "2a1c14", left=(.34, .04, .92), right=(-.12, .3, .9), long_hair=True)
    person((2.5, .35), 155, 1.72, "ebd3a6", "4a3a34", 1, "20150f")
    spot((0, -2.4, 4.2), (0, 1.2, .5), 100, 1)
    spot((5, -5, 5), (0, 1, .5), 90, 4, (.62, .82, 1))
    return dict(eye=(.7, -3.9, 1.75), to=(.1, 1.6, 1.3), fov=57)


def things():
    hall(2.9)
    oak, teal = plain(OAK, .5), plain(TEAL, .6)
    for x, name in ((-1.55, "launch"), (0, "horn"), (1.5, "record")):
        box((x - .52, .55, .0), (x + .52, 1.15, .74), teal, soft=.02)
        box((x - .56, .5, .74), (x + .56, 1.2, .79), oak, soft=.015)
    model("Minigames/Launch/Models/LaunchBox.fbx", (-1.55, .85, .50), 180, 1.15, leave=["LaunchCable", "LaunchButton", "LaunchKey", "LaunchFlap", "LaunchLamp"])
    model("Minigames/Shout/Models/Horn.fbx", (0, .9, .90), 0, 1.15, only=["HornBody"])
    model("Minigames/Shout/Models/Record.fbx", (1.5, .85, 1.10), 0, 1.7)
    panel = group((-1.55, .85, .50), 180, 1.15)
    tube((.09, .07, .625), (.09, .08, .645), .045, .042, plain("c8371e", .3), panel, caps=False)
    tube((.09, .07, .615), (.09, .075, .628), .06, .06, plain("d9d4c4", .4, .6), panel, caps=False)
    tube((-.09, .07, .62), (-.09, .09, .66), .012, .012, plain(BRASS, .3, .9), panel)
    tube((1.5, .9, .79), (1.5, .9, 1.0), .03, .03, plain(BRASS, .3, .9))
    for x, art in ((-1.55, "Earth/images/launch.jpg"), (0, "Neptune/images/light.jpg"), (1.5, "Neptune/images/hand.jpg")):
        box((x - .66, 2.80, 1.42), (x + .66, 2.86, 2.22), oak, soft=.012)
        screen(TRIPS + art, 1.22, .69, None, (x, 2.79, 1.82), 1.1)
    person((-1.62, -.02), 176, 1.36, "f08a5d", "2b4a5e", 1, "20150f", right=(-.1, .35, .72), lean=5)
    person((.02, -.1), 182, 1.70, "5fa8a0", "26383b", 0, "6b4428", left=(.1, .3, .68), long_hair=True)
    person((1.52, .02), 180, 1.24, "f6b45f", "3a3f58", 2, "2a1c14", left=(.02, .42, .86))
    for x in (-1.55, 0, 1.5):
        spot((x, -1.4, 4), (x, .8, .9), 60, .5)
    spot((5, -5, 5), (0, 1, .5), 90, 4, (.62, .82, 1))
    return dict(eye=(1.7, -3.5, 1.9), to=(.05, 1., 1.12), fov=57)


def suitcase():
    hall(2.8)
    rug((0, .4), 1.0)
    here = (0, .75, .72)
    model("Minigames/Suitcase/Models/Suitcase.fbx", here, 0, 1.25, only=["SuitcaseBase"])
    model("Minigames/Suitcase/Models/Suitcase.fbx", (0, .75, 0.72), 0, 1.25, only=["SuitcaseStand"])
    lid = model("Minigames/Suitcase/Models/Suitcase.fbx", (here[0], here[1] + .275, here[2] + .15), 0, 1.25, only=["SuitcaseLid"])
    box((-.29, .985, .92), (.29, 1.005, 1.34), plain("15191b", .3), soft=.012)
    screen(TRIPS + "Mars/images/landing.jpg", .54, .385, None, (0, .983, 1.13), 1.15)
    person((-.42, .05), 200, 1.18, "f08a5d", "2b4a5e", 0, "c78b4a", right=(-.02, .36, .84), lean=6)
    person((.38, .0), 165, 1.26, "5fa8a0", "3a3f58", 3, "15100c", left=(.14, .2, .6), long_hair=True, lean=6)
    person((1.15, .75), 118, 1.70, "ebd3a6", "4a3a34", 4, "5c3a22", right=(-.1, .26, .62), look=(12, 0))
    box((-2.1, 1.35, .42), (-1.2, 1.8, .47), plain(OAK, .5), soft=.012)
    model("Minigames/Suitcase/Models/Suitcase.fbx", (-1.65, 1.6, .47), 14, 1.05, only=["SuitcaseBase"])
    for x in (-2.02, -1.28):
        box((x - .025, 1.4, 0), (x + .025, 1.75, .42), plain(OAK, .5), soft=.005)
    spot((.4, -1.6, 3.8), (0, .7, .8), 105, .6)
    spot((-2, -.6, 3.6), (-1.6, 1.6, .5), 45, .6)
    spot((5, -5, 5), (0, 1, .5), 70, 4, (.62, .82, 1))
    return dict(eye=(.55, -2.6, 1.72), to=(.02, .8, .98), fov=52)


def phone():
    """At home: the paper passport on the table, and on the phone Curiosity drives out of it."""
    box((-14, -12, -.1), (14, 3, 0), plain("8a6746", .5), soft=0)
    box((-14, 2.6, 0), (14, 2.8, 6), plain("4f8580", .85), soft=0)
    box((-1.1, .02, .70), (1.1, 1.15, .74), plain(OAK, .45), soft=.015)
    book = group((.12, .55, .74), -8, 1.25)
    box((-.18, -.13, 0), (.18, .13, .008), plain(DEEP, .6), book, .004)
    for side in (-1, 1):
        box((min(side * .172, side * .002), -.122, .008), (max(side * .172, side * .002), .122, .014), plain("f3e6cc", .85), book, .003)
    sheet = screen("Assets/Art/Props/Textures/Stamp_Mars.png", .11, .11, book, (0, 0, 0), 0)
    sheet.matrix_local = Matrix.Translation((-.088, .0, .0146)) @ Matrix.Rotation(math.radians(9), 4, "Z") @ Matrix.Rotation(math.radians(-90), 4, "X")
    ink = sheet.data.materials[0].node_tree
    art = next(n for n in ink.nodes if n.type == "TEX_IMAGE")
    ink.links.new(art.outputs["Alpha"], ink.nodes["Principled BSDF"].inputs["Alpha"])
    for link in list(ink.links):
        if link.to_socket.name == "Base Color":
            ink.links.remove(link)
    ink.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgb("9c2418")
    cast.somebody(dict(who="Curiosity", at=(.23, .57, .757), turn=-28, scale=.085), None)
    wubbo((.05, .66, .765), 8, .15, "happy", also="Arm_L 0 0 -118, Arm_R 0 0 20, Head 0 0 6")
    hold = group((-.27, .27, 1.02), -20, 1, -14)
    box((-.088, -.005, -.044), (.088, .005, .044), plain("15191b", .25), hold, .006)
    screen(TRIPS + "Mars/images/landing.jpg", .162, .076, hold, (0, -.0056, 0), 1.2, (0, .1, 1, .73))
    person((-.44, -.17), 160, 1.50, "f08a5d", "2b4a5e", 0, "6b4428", left=(.076, .27, .668), right=(-.076, .27, .668), look=(20, 0))
    cup = plain("f3e6cc", .4)
    tube((.72, .8, .74), (.72, .8, .84), .042, .045, cup, caps=False)
    spot((1.6, -1.5, 3), (0, .6, .8), 95, 1)
    spot((-3, -2, 3), (0, .6, .8), 80, 2)
    return dict(eye=(.55, -1.05, 1.50), to=(-.06, .5, .93), fov=50)


ALL = dict(hero=together, corner=corner, audience=audience, crew=crew, lookout=lookout, bigscreen=bigscreen, room360=room360, hands=hands, things=things,
           suitcase=suitcase, phone=phone)

if __name__ == "__main__":
    folder, *names = sys.argv[sys.argv.index("--") + 1:]
    folder = os.path.abspath(folder)
    os.makedirs(folder, exist_ok=True)
    for name in names or ALL:
        start(name, SIZES.get(name, (1600, 1000)))
        finish(name, folder, **ALL[name]())
