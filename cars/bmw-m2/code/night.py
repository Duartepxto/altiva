"""Pictures with the lights on, in the atelier at night, through the shared cars/shared/lights.py.

blender -b m2.blend -P cars/bmw-m2/code/night.py -- <out dir> <view,view|all> [samples] [width] [height]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(os.path.dirname(HERE)), "shared")]
import atelier  # noqa: E402, F401  (this car's room, loaded before lights.py asks for one)
import lights  # noqa: E402
from build import LAMPS  # noqa: E402

lights.CARS["m2"] = LAMPS
lights.VIEWS = {
    "lights-front34": ("on", (-5.0, 4.2, 1.05), (1.65, -.05, .60), 60),
    "lights-front": ("on", (-7.8, .55, .95), (1.0, 0, .64), 92),
    "lights-headlight": ("on", (-1.35, 1.80, .92), (.40, .58, .64), 58),
    "lights-rear34": ("on", (9.3, 4.4, 1.35), (2.8, 0, .68), 65),
    "lights-brake34": ("brake", (9.3, 4.4, 1.35), (2.8, 0, .68), 65),
    "lights-rear": ("on", (11.5, .5, 1.14), (4.1, 0, .70), 92),
    "lights-brake": ("brake", (11.5, .5, 1.14), (4.1, 0, .70), 92),
}

if __name__ == "__main__":
    lights.render("m2", *sys.argv[sys.argv.index("--") + 1:])
