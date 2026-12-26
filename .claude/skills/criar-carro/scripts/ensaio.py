"""Tries the whole tool on an invented car, in a temporary folder. Nothing is written in the repository.

python .claude/skills/criar-carro/scripts/ensaio.py          one or two minutes, needs Blender

The car is the plain body of the template. Its "photographs" are points of that body seen by five invented cameras, so the
right answers are known. It also checks that the tool refuses what it must refuse."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
TMP = tempfile.mkdtemp(prefix="ensaio-carro-")
ENV = {**os.environ, "ALTIVA_REPO": TMP, "ALTIVA_REFS": os.path.join(TMP, "refs"), "PYTHONIOENCODING": "utf-8"}
CAR = os.path.join(TMP, "cars", "ensaio")
FAILED = []
POINTS = '''
import json, sys
import numpy as np
sys.path.insert(0, sys.argv[-1] + "/code")
import surface
L, m = surface.L, surface.CAR["m"]
v = np.asarray(surface.mesh_data()[0])
def look(p, t):
    f = np.array(t, float) - p; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r)
    return np.array([r, -np.cross(r, f), f])
cams = {"frente": ([-9, .3, 1.5], [0, 0, .6]), "tras": ([L + 9, -.3, 1.5], [L, 0, .6]), "lado": ([L / 2, 12, 1.4], [L / 2, 0, .6]), "f34": ([-6, 5, 1.6], [1.5, 0, .6]), "t34": ([L + 6, 5, 1.6], [L - 1.5, 0, .6])}
want = [(x * L, y, z) for x in (.06, .25, .45, .65, .94) for y, z in ((.78, .45), (.6, .85), (.45, 1.1))]
P = {f"p{i}": v[np.argmin(np.linalg.norm(v - w, axis=1))] for i, w in enumerate(want)}
hubs = {"cuboF": [surface.FRONT_AXLE, m["viaFrente"] / 2, .32], "cuboT": [surface.REAR_AXLE, m["viaTras"] / 2, .33]}
marks, f, rng = [], 2600, np.random.default_rng(1)
for c, (p, t) in cams.items():
    R = look(np.array(p, float), t)
    for n, q in {**P, **hubs}.items():
        for s in (1, -1):
            w = R @ (np.array(q) * [1, s, 1] - p)
            marks.append([c, n, s, *(np.array([f * w[0] / w[2] + 800, f * w[1] / w[2] + 533.5]) + rng.normal(0, .5, 2)).tolist()])
json.dump({"size": [1600, 1067], "crops": {c: [c, 0, 0, 1, 1600, 1067] for c in cams}, "start": {c: [[k + .3 for k in p], t, 2500] for c, (p, t) in cams.items()},
           "known": hubs, "guess": {n: (q + rng.normal(0, .03, 3)).tolist() for n, q in P.items()}, "fixed": {}, "marks": marks}, open(sys.argv[-1] + "/medidas/pontos.json", "w"))
'''


def run(*a, ok=True, says=""):
    p = subprocess.run([sys.executable, os.path.join(HERE, "carro.py"), *a], env=ENV, capture_output=True, text=True, encoding="utf-8")
    text = p.stdout + p.stderr
    good = (p.returncode == 0) == ok and says in text and "Traceback" not in text
    print("OK   " if good else "FALHA", " ".join(a), "" if good else "\n" + text[-2500:])
    if not good:
        FAILED.append(a)
    return text


def change(name, **values):
    path = os.path.join(CAR, name)
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    for k, v in values.items():
        d[k] = {**d[k], **v} if isinstance(v, dict) else v
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f)


def put(name, text):
    with open(os.path.join(CAR, name), "w", encoding="utf-8") as f:
        f.write(text)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    shutil.copytree(os.path.join(ROOT, "cars", "shared"), os.path.join(TMP, "cars", "shared"), ignore=shutil.ignore_patterns("__pycache__"))
    run("novo", "Mau Nome", ok=False)
    run("novo", "ensaio")
    run("novo", "ensaio", ok=False, says="já existe")
    run("avancar", "ensaio", ok=False, says="decide o utilizador")
    run("verificar", "ensaio", ok=False, says="versao")
    change("carro.json", nome="Carro de ensaio", marca="Ensaio", modelo="Um", versao="base", ano=2020, carrocaria="coupé", cor="cinzento", interior="preto")
    run("aprovar", "ensaio", "sim", ok=False, says="Falta uma verificação")
    run("verificar", "ensaio")
    run("aprovar", "ensaio", ok=False, says="palavras")
    run("aprovar", "ensaio", "sim, é esse")
    run("verificar", "ensaio", ok=False, says="fontes")
    change("carro.json", medidas=dict(comprimento=4300, largura=1800, altura=1300, eixos=2550, viaFrente=1540, viaTras=1550), pneus=dict(frente="225/45 R17", tras="245/40 R17"))
    put("FONTES.md", "\n".join(f"| {k} | 1 | https://example.com |" for k in ("Comprimento", "Largura", "Altura", "Distância entre eixos", "Via da frente", "Via de trás", "Pneus")))
    for k in ("frente", "tras", "lado", "tres-quartos-frente", "tres-quartos-tras", "cima", "interior"):
        open(os.path.join(TMP, "refs", "ensaio", "fotos", k + "-1.jpg"), "w").close()
    put("foto.jpg", "x")
    run("verificar", "ensaio", ok=False, says="fotografias fora")
    os.remove(os.path.join(CAR, "foto.jpg"))
    run("verificar", "ensaio")
    run("aprovar", "ensaio", "sim", ok=False, says="não precisa de aprovação")
    run("avancar", "ensaio")
    put("pontos.py", POINTS)
    sys.path.insert(0, HERE)
    import carro
    subprocess.run([carro.BLENDER, "-b", "--factory-startup", "-P", os.path.join(CAR, "pontos.py"), "--", CAR.replace("\\", "/")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    os.remove(os.path.join(CAR, "pontos.py"))
    change("carro.json", pele=[f"p{i}" for i in range(15)])
    run("medir", "ensaio", says="CAMERA lado")
    run("verificar", "ensaio")
    run("avancar", "ensaio")
    run("construir", "ensaio", says="Construído (surface)")
    run("verificar", "ensaio", ok=False, says="surface.py")  # the plain body is not the body of a car
    path = os.path.join(CAR, "code", "surface.py")
    with open(path, encoding="utf-8") as f:
        text = f.read().replace("# POR FAZER superficie", "# Ensaio")
    put("code/surface.py", text)
    run("verificar", "ensaio", ok=False, says="construido")  # the file is older than the code
    run("construir", "ensaio")
    run("verificar", "ensaio", ok=False, says="sizes")  # its nose and tail are 10 mm short
    change("carro.json", aceites=dict(sizes="corpo de ensaio"))
    run("verificar", "ensaio", says="corpo de ensaio")
    run("avancar", "ensaio", ok=False, says="decide o utilizador")
    run("aprovar", "ensaio", "está bom, avança", says="paineis")
    run("construir", "ensaio", says="Construído (exterior)")
    run("verificar", "ensaio", ok=False, says="por fazer")
    put("code/surface.py", text + "\n")
    run("verificar", "ensaio", ok=False, says="a superfície mudou")
    run("estado", says="ensaio: paineis")
    run("estado", "honda-nsx-r", ok=False, says="não se mexem")
    print(f"\n{len(FAILED)} falhas")
    if not FAILED:
        shutil.rmtree(TMP, ignore_errors=True)
    else:
        print("Ficou tudo em", TMP)
    sys.exit(bool(FAILED))


main()
