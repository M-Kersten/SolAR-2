"""Where every print lies on the sheet of the travel kiosk, in pixels from the top left: x, y, width, height. build_kiosk_prints.py
draws them there, and build_kiosk_things.py lays them on the posters, books and cards."""
SIZE = 2048
PLACES = {
    "mercury": (0, 0, 480, 640), "venus": (488, 0, 480, 640), "jupiter": (976, 0, 480, 640), "saturn": (1464, 0, 480, 640),
    "uranus": (0, 648, 480, 640), "uranus-photo": (488, 648, 480, 640), "neptune": (976, 648, 480, 640),
    "magazine-solar": (1464, 648, 236, 312), "magazine-venus": (1708, 648, 236, 312),
    "magazine-wubbo": (1464, 968, 236, 312), "guide-cover": (1708, 968, 236, 312),
    "map": (0, 1300, 1120, 740),
    **{f"spine-{i}": (1128 + i * 62, 1300, 56, 340) for i in range(9)},
    "card-saturn": (1696, 1300, 264, 188), "card-moon": (1696, 1496, 264, 188),
    "price": (1128, 1650, 140, 210), "moon-rock": (1276, 1650, 300, 110), "box": (1276, 1768, 360, 110),
    "mug-saturn": (1276, 1886, 170, 140), "mug-guide": (1454, 1886, 170, 140), "leaflet": (1696, 1692, 160, 300), "plant": (1864, 1692, 170, 80),
}
