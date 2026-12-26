"""Colours and materials of this car. The common ones, and the textures made by code, are in cars/shared/base/looks.py."""
from looks import base_materials

PAINT = (.30, .30, .31)  # POR FAZER rodas: a cor de carro.json, acertada com a fotografia ao lado


def materials():
    base_materials(PAINT, 0.)
