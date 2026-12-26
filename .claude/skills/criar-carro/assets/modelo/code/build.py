"""Builds the car: blender -b --factory-startup -P build.py -- <out.blend> [surface | exterior] [emblems]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "shared", "base")]
import frame  # noqa: E402
from body import body  # noqa: E402
from details import lamps, openings, wheels  # noqa: E402
from finish import materials  # noqa: E402
from interior import interior  # noqa: E402

frame.build(materials, body, (openings, wheels, lamps), (interior,))
