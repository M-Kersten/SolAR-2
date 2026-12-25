"""Venera 14, the twin of Venera 13. It runs the script of Venera 13 with another number and more dust. The model is the same, so
only the picture with the colours is used: OUT/Textures/Venera14_BaseColor.png.
   SIZE=4096 SAMPLES=64 Blender -b --factory-startup -P build_twin.py -- OUT"""
import os
import sys

FAMILY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
VENERA = os.path.join(FAMILY, "Venera13", "source", "build_venera.py")
sys.dont_write_bytecode = True
sys.path.insert(0, FAMILY)
import robotkit  # noqa: E402

robotkit.LETTERS["4"] = "00010 00110 01010 10010 11111 00010 00010"  # Nobody else has one

with open(VENERA) as f:
    script = f.read()
for old, new in (('Cast("Venera13")', 'Cast("Venera14")'), ('"VENERA 13"', '"VENERA 14"'), (".44, UP, .42, .28))", ".78, UP, .60, .42))")):
    assert script.count(old) == 1, f"Venera 13 has changed: {old}"
    script = script.replace(old, new)
exec(compile(script, VENERA, "exec"), {"__name__": "__main__", "__file__": VENERA})
