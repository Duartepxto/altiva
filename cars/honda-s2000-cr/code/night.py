"""Pictures with the lights on, in the atelier at night, through the shared cars/shared/lights.py.

blender -b s2000.blend -P cars/honda-s2000-cr/code/night.py -- <out dir> <view,view|all> [samples] [width] [height]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(os.path.dirname(HERE)), "shared")]
import atelier  # noqa: E402, F401  (this car's room, loaded before lights.py asks for one)
import lights  # noqa: E402
from build import LAMPS  # noqa: E402

lights.CARS["s2000"] = LAMPS
lights.VIEWS = {
    "lights-front34": ("on", (-4.6, 3.9, 1.0), (1.45, -.05, .54), 61),
    "lights-front": ("on", (-7.2, .55, .90), (1.0, 0, .58), 92),
    "lights-headlight": ("on", (-1.55, 1.60, .86), (.31, .47, .54), 58),
    "lights-rear34": ("on", (8.4, 4.1, 1.25), (2.5, 0, .62), 66),
    "lights-brake34": ("brake", (8.4, 4.1, 1.25), (2.5, 0, .62), 66),
    "lights-rear": ("on", (10.5, .5, 1.08), (3.7, 0, .64), 94),
    "lights-brake": ("brake", (10.5, .5, 1.08), (3.7, 0, .64), 94),
}

if __name__ == "__main__":
    lights.render("s2000", *sys.argv[sys.argv.index("--") + 1:])
