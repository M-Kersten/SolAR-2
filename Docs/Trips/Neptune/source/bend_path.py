"""The path of Voyager 2 past Neptune, for the design of "The last bend".

    python3 bend_path.py

Prints how far the path bends for every height, and draws ../images/bend.svg. It needs nothing but Python.

Everything is measured in the radius of Neptune. The speed far away and the closest distance come from JPL Horizons
(Voyager 2 is target -32, seen from the middle of Neptune, 20 to 31 August 1989).
"""
import math
import os

NEPTUNE = 24764.0      # km, from the middle to the equator
PULL = 6836527.1       # km3/s2
FAR_SPEED = 16.71      # km/s, before Neptune pulls
CLOSEST = 29232.0      # km, from the middle

# How hard Neptune pulls, for something this fast
G = PULL / (NEPTUNE * FAR_SPEED ** 2)

# In the game: where Triton hangs, and which heights are good
TRITON_DISTANCE = 3.0
LOWEST, TOO_LOW, TOO_HIGH, HIGHEST = 1.4, 1.75, 2.2, 3.0
# In degrees, for the eyes of the player: half of the ball. "Comes in at" is in degrees above the middle of it
NEPTUNE_SIZE = 9.0


def turn(aim):
    """In degrees. The aim is how high above the middle Voyager would pass if Neptune didn't pull."""
    return 2 * math.degrees(math.atan(G / aim))


def closest(aim):
    return -G + math.sqrt(G * G + aim * aim)


def aim_for(distance):
    return math.sqrt(distance * distance + 2 * G * distance)


def fly(aim, left=-4.2, far=4.6):
    """From the left to the right. Stops in the clouds, or when it is far enough away."""
    x, y, u, w = -200.0, aim, 1.0, 0.0
    points = []
    while True:
        r = math.hypot(x, y)
        h = .002 * max(1, r)
        u, w = u - G * x / r ** 3 * h / 2, w - G * y / r ** 3 * h / 2
        x, y = x + u * h, y + w * h
        r = math.hypot(x, y)
        u, w = u - G * x / r ** 3 * h / 2, w - G * y / r ** 3 * h / 2
        if x > left:
            points.append((x, y))
        if r < 1 or x > left and x > 0 and r > far:
            return points


def triton(aim):
    return next(p for p in fly(aim) if p[0] > 0 and math.hypot(*p) >= TRITON_DISTANCE)


def draw(right, goal, file):
    size = 92

    def place(point):
        return 420 + point[0] * size, 330 - point[1] * size

    def line(aim, far=4.6):
        points = fly(aim, far=far)
        points = points[::25] + points[-1:]
        return "M" + " L".join("%.1f %.1f" % place(p) for p in points)

    def text(x, y, words, color="#f6ddb0", weight=400, size=17, anchor="start"):
        return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" '
                f'text-anchor="{anchor}">{words}</text>')

    x, y = place((0, 0))
    tx, ty = place(goal)
    # Every path between these two comes close enough to Triton
    band = fly(TOO_HIGH, far=TRITON_DISTANCE)[::25] + fly(TOO_LOW, far=TRITON_DISTANCE)[::-25]
    band = " ".join("%.1f,%.1f" % place(p) for p in band)
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 40 960 500" font-family="Avenir Next, Helvetica, Arial, sans-serif">',
        '<title>Three ways past Neptune: too low, just right and too high</title>',
        '<rect y="40" width="960" height="500" fill="#0d1830"/>',
        f'<polygon points="{band}" fill="#ff7f66" opacity=".22"/>',
        f'<circle cx="{x}" cy="{y}" r="{size}" fill="#1f3f86"/>',
        f'<path d="M{x - 84} {y - 34} q84 26 168 0 M{x - 90} {y + 14} q90 28 180 0" stroke="#8cc0ee" stroke-width="5" '
        'fill="none" opacity=".5" stroke-linecap="round"/>',
        f'<path d="{line(1.5)}" stroke="#8cc0ee" stroke-width="3" fill="none" stroke-dasharray="3 8" stroke-linecap="round"/>',
        f'<path d="{line(HIGHEST)}" stroke="#f6ddb0" stroke-width="3" fill="none" stroke-dasharray="3 8" stroke-linecap="round"/>',
        f'<path d="{line(right, TRITON_DISTANCE)}" stroke="#ff7f66" stroke-width="5" fill="none" stroke-linecap="round"/>',
        f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="17" fill="#e9d3cb"/>',
        f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="27" fill="none" stroke="#f6ddb0" stroke-width="2"/>',
        text(x, y + 60, "Neptune", weight=600, anchor="middle"),
        text(round(tx) + 38, round(ty) + 6, "Triton", weight=600),
        text(600, 150, "Too high: it bends, but not enough"),
        text(636, 462, "Just right: it bends %d degrees" % round(turn(right)), "#ff9a85", 600, anchor="end"),
        text(34, 250, "Too low: into the clouds", "#8cc0ee"),
        text(34, 512, "The orange line has the shape of the real one, of 25 August 1989. Everything in the lighter band "
             "gets to Triton.", size=15),
        '</svg>']
    with open(file, "w") as svg:
        svg.write("\n".join(parts) + "\n")


if __name__ == "__main__":
    right = aim_for(CLOSEST / NEPTUNE)
    goal = triton(right)
    print(f"The real one: aim {right:.2f}, closest {closest(right):.2f}, bends {turn(right):.1f} degrees")
    print("Triton in the game at %.2f, %.2f. In degrees: %.0f to the right, %.0f down"
          % (*goal, goal[0] * NEPTUNE_SIZE, -goal[1] * NEPTUNE_SIZE))
    print("   aim  comes in at  closest  bends  misses Triton by")
    for aim in (LOWEST, 1.6, TOO_LOW, 1.8, right, 2.0, 2.1, TOO_HIGH, 2.4, 2.7, HIGHEST):
        path = fly(aim)
        miss = min(math.dist(p, goal) for p in path)
        end = "in the clouds" if math.hypot(*path[-1]) < 1 else f"{miss:.2f}"
        print(f"{aim:6.2f} {path[0][1] * NEPTUNE_SIZE:8.1f} {closest(aim):10.2f} {turn(aim):7.1f}   {end}")
    draw(right, goal, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images", "bend.svg"))
