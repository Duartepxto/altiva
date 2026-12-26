"""Numbers of the car that is being built, from its carro.json. Lengths in the file are in millimetres, here in metres."""
import json
import os


def load(folder=None):
    """folder: cars/<car>. Without it, the car whose surface.py is on sys.path."""
    if not folder:
        import surface
        folder = os.path.dirname(os.path.dirname(os.path.abspath(surface.__file__)))
    with open(os.path.join(folder, "carro.json"), encoding="utf-8") as f:
        d = json.load(f)
    m = {k: v / 1000 for k, v in d["medidas"].items() if v is not None}
    eye = d.get("olhos") or [m["comprimento"] * .56, (.37 if d.get("volanteDireita") else -.37), m["altura"] * .82]
    return {**d, "m": m, "eye": eye, "folder": folder}
