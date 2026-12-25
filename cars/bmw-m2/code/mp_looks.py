"""Materials of the M2 with M Performance parts: Alpine White, black film, carbon, titanium, Frozen Gold Bronze wheels."""
from cs_looks import fabrics, repaint
from kit import *  # noqa: F403
from looks import TILE, put, socket, suede

ALPINE_WHITE = (.780, .800, .815)
FROZEN_GOLD = (.540, .395, .225)  # Frozen Gold Bronze, read on photo P90484606


def materials():
    repaint("paint", ALPINE_WHITE, .30, 0, 1)
    repaint("wheel", FROZEN_GOLD, .42, .85, 0)
    fabrics()
    material("film", (.0105, .0110, .0125), .36)  # satin black stripes
    material("titanium", (.330, .315, .300), .30, 1)
    material("titanium_dark", (.060, .057, .055), .36, .9)
    material("panel_satin", (.050, .051, .054), .42, .5)
    material("strap_red", (.62, .012, .012), .55)
    for m, c in (("alcantara_dim", (.030, .031, .034)), ("alcantara_grey", (.060, .063, .069)), ("alcantara_light", (.110, .113, .120))):  # bands of the armrest
        material(m, c, .92)
        n, colour = suede(c)
        put(m, colour, n, .5)
        socket(m, Sheen_Weight=.16, Sheen_Roughness=.4)
        TILE[m] = .022
    material("leather_light", (.10, .42, .72), .42)
    material("tag_silver", (.50, .51, .52), .38, .15)
