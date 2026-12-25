"""Pictures with the lights on, in the atelier at night, through the shared cars/shared/lights.py.

blender -b ferrari296gt3.blend -P cars/ferrari-296-gt3/code/night.py -- <out dir> <view,view|all> [samples] [width] [height]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(os.path.dirname(HERE)), "shared")]
import atelier  # noqa: E402, F401  (this car's room, loaded before lights.py asks for one)
import lights  # noqa: E402
from build import LAMPS  # noqa: E402

lights.CARS["ferrari296gt3"] = LAMPS
day = atelier.atelier


def dusk():
    """The ring above the car would be mirrored in the windscreen; the black tail needs more light around it."""
    day()
    for o in atelier.bpy.data.objects:
        if o.name.startswith("Atelier_ring"):
            o.visible_glossy = o.visible_transmission = False
        if o.name in ("Tail", "Tail_low", "Rim", "Side"):
            o.data.energy *= 2.2


atelier.atelier = dusk
lights.VIEWS = {
    "lights-front34": ("on", (-6.2, 4.3, 1.10), (.75, -.05, .56), 60),
    "lights-front": ("on", (-8.8, .55, .95), (.2, 0, .58), 92),
    "lights-headlight": ("on", (-2.15, 1.60, .92), (-.40, .60, .60), 54),
    "lights-rear34": ("on", (8.6, 4.4, 1.35), (1.75, 0, .64), 62),
    "lights-brake34": ("brake", (8.6, 4.4, 1.35), (1.75, 0, .64), 62),
    "lights-rear": ("on", (10.6, .5, 1.10), (3.0, 0, .66), 94),
    "lights-brake": ("brake", (10.6, .5, 1.10), (3.0, 0, .66), 94),
}

if __name__ == "__main__":
    lights.render("ferrari296gt3", *sys.argv[sys.argv.index("--") + 1:])
