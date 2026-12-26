"""Panels: everything that is cut out of the body surface, with its gaps."""
from frame import *  # noqa: F403


def body():
    b = Body()
    arches(b)  # first: the panels then end where they should
    # POR FAZER paineis: vidros, portas, capô, mala, para-choques e óticas, com folgas reais. Exemplo:
    # b.cut(rounded(DOOR, .02), "y", .3, 1.3, "door", "paint", "Body", both=True, gap=.002)
    b.finish()
