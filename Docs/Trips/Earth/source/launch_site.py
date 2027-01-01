"""Where everything stands at the launch site of Sputnik, in metres. x = right, y = ahead, z = up, and the floor of the deck is 0.
The painting (stop_launch.py), the models (build_rocket.py) and the scene in Unity all use these numbers.
The real pit is 250 x 100 metres and 45 metres deep. This one is smaller, or the player would see nothing but concrete."""
import math

PAD = (2., 36.)  # The middle of the rocket. Two eyes see depth up to about 44 metres, so it has to stand closer than that
LEVEL = -6.  # The concrete around it. The player stands on a hill of earth from the pit
TAIL = -10.5  # The lowest point of the rocket: it hangs with its engines under the platform
TALL, SIDE = 29.17, 19.6  # The whole rocket, and one of the four at its side
WAIST = 14.5  # Above the tail: there four arms hold it
HOLE = 5.2  # Radius of the hole that it hangs in
SLAB = (-7.5, 9., 27., 45., 2.2)  # Left, right, front, back and thickness of the platform
WALL = 8.  # Everything to the right of this is solid ground
NEAR, FAR, LEFT, DEEP = 14., 62., -92., 18.  # The edges of the pit, and how deep it is
ARM_FOOT, ARM_FOOT_HEIGHT = 7.0, .55  # Where the arms turn, from the middle of the rocket and above the platform
TOWERS = (29.4, 42.6)  # y of the two service towers, that lie flat now
POSTS = ((SLAB[0] + .6, SLAB[2] + .6), (SLAB[0] + .6, SLAB[3] - .6), (12., SLAB[2] + .4), (12., SLAB[3] - .4), (24., PAD[1] - .4))  # Small lamps on the platform
ARMS = (45., 135., 225., 315.)  # Degrees, seen from above
MASTS = ((-27., 70., 25.), (27., 66., 25.), (25., 20., 23.), (-50., 14., 23.))  # x, y and height of the floodlights

# In the picture of its skin the middle rocket fills the left half. One at its side fills the right half up to SPLIT, and above that
# are patches for everything of steel, from left to right
PATCHES = {"steel": 0, "dark": 1, "copper": 2, "arm": 3, "plate": 4, "soot": 5, "hose": 6, "weight": 7, "lamp": 8, "red": 9}
SPLIT = .70


def flat(yaw, away):
    return away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))
