"""Emblems and lettering of the M2, drawn from close-ups: the roundel, the M stripes and the model name, number plates."""
import math

import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403


def arc(r, a0, a1, n=24):
    return [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(a0, a1, n)]


def roundel(name, lay, r, col="Trim", t=.0026):
    """BMW roundel: polished rim, black ring with letters, quartered blue and white. lay(u, v, h)."""
    circle = lambda q, h: [lay(q * r * a, q * r * b, h) for a, b in ring(72, 1)]
    parts = [loft(f"{name}_rim", [circle(q, h * t) for q, h in ((1, -.6), (1, .75), (.985, 1), (.955, 1), (.94, .8))], "chrome", col, True, angle=50)]
    at = lambda h: lambda u, v: lay(u, v, h * t)
    parts.append(sheet(f"{name}_ring", [(a * .945 * r, b * .945 * r) for a, b in ring(72, 1)], [[(a * .60 * r, b * .60 * r) for a, b in ring(72, 1)]], at(.82), "trim", col, r * .12))
    parts.append(loft(f"{name}_inner", [circle(q, h * t) for q, h in ((.62, .82), (.62, 1), (.60, 1.06), (.58, 1), (.575, .86))], "chrome", col, True, angle=50))
    for i in range(4):
        q = [(0, 0)] + arc(.585 * r, math.pi / 2 * i, math.pi / 2 * (i + 1))
        parts.append(sheet(f"{name}_field{i + 1}", q, [], at(.88), "badge_blue" if i % 2 else "badge_white", col, r * .10))
    strokes = {"B": [[(-.5, -1), (-.5, 1), (.25, 1), (.5, .75), (.5, .3), (.25, .05), (-.5, .05)], [(.25, .05), (.55, -.25), (.55, -.75), (.28, -1), (-.5, -1)]],
               "M": [[(-.72, -1), (-.58, 1), (0, -.6), (.58, 1), (.72, -1)]], "W": [[(-.9, 1), (-.45, -1), (0, .7), (.45, -1), (.9, 1)]]}
    for ch, a in (("B", math.radians(138)), ("M", math.radians(90)), ("W", math.radians(42))):
        c, up = Vector((math.cos(a), math.sin(a))) * .775 * r, Vector((math.cos(a), math.sin(a)))
        side = Vector((up.y, -up.x))
        lt = lambda u, v, c=c, up=up, side=side: lay(*(c + side * u + up * v), t * .90)
        parts.append(ribbons(f"{name}_letter_{ch}", [[(x * .115 * r, y * .115 * r) for x, y in st] for st in strokes[ch]], lt, .042 * r, "badge_white", col, .02 * r))
    return parts


M_FORM = [(0, 0), (.02, 1), (.42, 1), (.56, .52), (.70, 1), (1.12, 1), (1.10, 0), (.82, 0), (.82, .62), (.64, 0), (.46, 0), (.28, .62), (.28, 0)]
TWO = [(0, 1), (.82, 1), (.94, .88), (.94, .52), (.84, .42), (.30, .42), (.27, .38), (.27, .26), (.94, .26), (.94, 0), (.02, 0), (0, .06), (0, .54), (.10, .66), (.64, .66), (.67, .69), (.67, .74), (0, .74)]


def model_badge(name, lay, h, col="Trim", t=.0024, letter="trim", edge="chrome"):
    """Three slanted stripes, then M2 in gloss black with a bright border, as on the standard car. lay(u, v, h); u to the reader's right."""
    k, lean, parts = h, .30, []
    word = 1.02 + .20 + 1.12 + .16 + .94
    u0 = -word / 2 - lean / 2
    put = lambda poly, x: [((u0 + x + a + lean * b) * k, (b - .5) * k) for a, b in poly]
    for i, m in enumerate(("m_light", "m_blue", "m_red")):
        q = put([(0, 0), (.31, 0), (.31, 1), (0, 1)], .34 * i)
        parts += plaque(f"{name}_stripe{i + 1}", q, [], lay, t * .8, m, col, h * .4)
    for nm, form, x in (("m", M_FORM, 1.22), ("2", TWO, 2.50)):
        q = put(form, x)
        parts += plaque(f"{name}_{nm}_edge", outset(q, .035 * k), [], lay, t * .75, edge, col, h * .3)
        parts += plaque(f"{name}_{nm}", outset(q, -.025 * k), [], lay, t, letter, col, h * .3)
    return parts


def number_plate(name, lay, word="M2  G87"):
    """Display plate in the European size, with the name of the car. lay(u, v, h)."""
    poly = rounded([(-.260, -.055), (.260, -.055), (.260, .055), (-.260, .055)], .010, 5)
    plaque(f"plate_{name}", poly, [], lay, .0022, "plate", "Trim", .03)
    loft(f"plate_edge_{name}", [[lay(u, v, h) for u, v in outset(poly, g)] for g, h in ((-.0055, .0022), (-.0050, .0030), (-.0035, .0030), (-.0030, .0022))], "plate_text", "Trim", True)
    loft(f"plate_holder_{name}", [[lay(u, v, h) for u, v in outset(poly, g)] for g, h in ((.004, -.012), (.004, .0008), (.002, .0016), (-.001, .0016))], "black_satin", "Trim", True)
    lettering(f"plate_name_{name}", word, lambda u, v: lay(u, v - .0375, .0025), .075, .042, .0105, "plate_text", "Trim", .32)
