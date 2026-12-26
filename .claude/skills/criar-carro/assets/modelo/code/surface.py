"""Body surface, from character lines measured in photographs.

Units are metres. x runs from the nose (0) to the tail (L), y is the half width, z is up. The maths is in
cars/shared/base/form.py; only the numbers of this car live here."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "..", "shared", "base"))
import spec  # noqa: E402
from form import Form  # noqa: E402

CAR = spec.load(os.path.dirname(HERE))
L, W, H = CAR["m"]["comprimento"], CAR["m"]["largura"] / 2, CAR["m"]["altura"]

# POR FAZER superficie: medir nas fotografias. Estes valores são um corpo neutro, só para o ficheiro abrir.
FRONT_AXLE = round((L - CAR["m"]["eixos"]) * .47, 3)
REAR_AXLE = FRONT_AXLE + CAR["m"]["eixos"]
ARCH_F, ARCH_R = (FRONT_AXLE, .33, .37), (REAR_AXLE, .33, .37)  # centre x, z and radius of the wheel openings


def scaled(*rows):
    """The neutral body is written in shares of the size of the car. The real lines are written in metres."""
    return [(x * L, y * W, z * H) for x, y, z in rows]


# From the bottom centre to the top centre. Nose and tail are upright here; NOSE and TAIL slide them back by height.
LINES = [
    scaled((0, 0, .28), (.01, 0, .17), (.05, 0, .125), (.5, 0, .12), (.88, 0, .14), (.97, 0, .20), (1, 0, .27)),  # floor, centre
    scaled((0, .10, .28), (.01, .30, .17), (.05, .62, .125), (.2, .80, .12), (.5, .80, .12), (.86, .72, .14), (.97, .48, .21), (1, .10, .28)),  # floor, edge
    scaled((0, .16, .31), (.01, .42, .21), (.05, .76, .15), (.2, .955, .14), (.5, .93, .135), (.8, .955, .15), (.94, .82, .20), (.985, .55, .25), (1, .16, .31)),  # sill
    scaled((0, .19, .37), (.01, .48, .34), (.05, .84, .32), (.2, .995, .31), (.5, .965, .30), (.8, .995, .31), (.94, .89, .33), (.985, .62, .35), (1, .19, .37)),  # lower side
    scaled((0, .19, .42), (.01, .48, .44), (.05, .84, .46), (.2, 1, .47), (.5, .975, .46), (.8, 1, .48), (.94, .90, .49), (.985, .62, .48), (1, .19, .44)),  # widest point
    scaled((0, .16, .45), (.01, .42, .48), (.05, .76, .53), (.2, .945, .60), (.5, .945, .62), (.8, .955, .65), (.94, .85, .65), (.985, .56, .62), (1, .16, .50)),  # shoulder
    scaled((0, .11, .47), (.01, .30, .51), (.05, .60, .58), (.2, .80, .665), (.32, .83, .69), (.5, .83, .72), (.78, .82, .74), (.94, .70, .73), (.985, .44, .69), (1, .11, .54)),  # base of the side glass
    scaled((0, .06, .48), (.01, .17, .52), (.05, .34, .60), (.2, .47, .69), (.32, .60, .72), (.42, .64, .885), (.55, .63, .945), (.70, .63, .90), (.80, .60, .78), (.94, .46, .75), (.985, .28, .71), (1, .06, .56)),  # top of the side glass
    scaled((0, 0, .485), (.01, 0, .525), (.05, 0, .605), (.2, 0, .70), (.32, 0, .745), (.42, 0, .945), (.52, 0, 1), (.62, 0, .985), (.74, 0, .89), (.83, 0, .79), (.94, 0, .76), (.985, 0, .72), (1, 0, .57)),  # top, centre
]
# How far the profile lies behind the foremost and rearmost point at each height: (height, distance)
NOSE = [(0, .06), (.20, .04), (.34, .01), (.42, 0), (.55, .03), (.70, .09), (1.6, .10)]
TAIL = [(0, .10), (.22, .07), (.38, .01), (.46, 0), (.62, .01), (.78, .05), (.95, .09), (1.6, .10)]


def details(v, f):
    """Pressed creases, moved along the normal: see crest() and normals() in form.py."""
    return v


FORM = Form(LINES, L, NOSE, TAIL, details=details)
mesh_data = FORM.mesh_data
