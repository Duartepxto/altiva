"""Keeps a new car on its steps: what is done, what is checked, what the user approved.

python .claude/skills/criar-carro/scripts/carro.py <command> [car] [...]

  novo <slug>               makes cars/<slug> from the template and the folder for the photographs, outside the repository
  estado [slug]             where the car stands and what comes next; without a slug, all cars being made
  medir <slug>              finds the cameras of the photographs from medidas/pontos.json
  construir <slug>          builds as much of the car as the step needs
  imagens <slug> <views>    quick pictures in the test hall; "atelier" as the third word: final pictures
  comparar <slug>           measures the model against new photographs: medidas/estudo.json says which and where the parts are
  verificar <slug>          runs every check of the step and writes down the result
  avancar <slug>            goes to the next step; only after a good check of the files as they are now
  aprovar <slug> "<words>"  same, for the steps where the user decides: their own words, never yours
  pendente <slug> "<text>"  adds a line to PENDENTES.md

The state is in cars/<slug>/estado.json, so that any conversation can pick the car up. Cars made before this tool have no
such file and are never touched."""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
ROOT = os.environ.get("ALTIVA_REPO") or os.path.abspath(os.path.join(SKILL, "..", "..", ".."))
CARS = os.path.join(ROOT, "cars")
BASE, TOOLS = os.path.join(CARS, "shared", "base"), os.path.join(CARS, "shared", "tools")
REFS = os.environ.get("ALTIVA_REFS") or os.path.join(os.path.expanduser("~"), "Altiva", "referencias")
BLENDER = os.environ.get("BLENDER") or shutil.which("blender") or r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"

STEPS = [  # name, what it is, what check.py runs, how much is built, does the user decide
    ("carro", "Confirmar a versão exata", None, None, True),
    ("referencias", "Medidas oficiais e fotografias", None, None, False),
    ("camaras", "Encontrar as câmaras das fotografias", None, None, False),
    ("superficie", "Superfície da carroçaria", "surface", "surface", True),
    ("paineis", "Painéis e aberturas", "panels", "exterior", False),
    ("rodas", "Rodas, luzes e materiais", "wheels", "exterior", False),
    ("interior", "Interior", "cabin", None, False),
    ("final", "Imagens, comparação e o que falta confirmar", "final", None, True),
]
NAMES = [s[0] for s in STEPS]
PHOTOS = ("frente", "tras", "lado", "tres-quartos-frente", "tres-quartos-tras", "cima", "interior")
SOLVED, SEEN_OFF = 4., 2.  # pixels per camera, centimetres per photograph


def stop(text):
    raise SystemExit(text)


def folder(slug):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug or ""):
        stop("O nome da pasta leva só letras minúsculas, números e hífenes, por exemplo mazda-mx-5-nd.")
    return os.path.join(CARS, slug)


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write(path, d):
    with open(path + ".part", "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(path + ".part", path)


def state(slug):
    path = os.path.join(folder(slug), "estado.json")
    if not os.path.exists(path):
        stop(f"{slug} não está a ser feito com esta ferramenta. Os carros já acabados não se mexem.")
    return read(path)


def keep(slug, s):
    write(os.path.join(folder(slug), "estado.json"), s)


def now():
    return datetime.datetime.now().isoformat(timespec="minutes")


def files(slug, only=None):
    d, out = folder(slug), []
    for sub in ("code", "medidas", "."):
        at = os.path.join(d, sub)
        for f in sorted(os.listdir(at)) if os.path.isdir(at) else ():
            if f.endswith((".py", ".json")) and f != "estado.json" and (not only or f == only):
                out.append(os.path.join(at, f))
    return out


def common():
    """The common parts that shape a car; a change there also means building again."""
    return [os.path.join(BASE, f) for f in ("form.py", "frame.py", "kit.py", "looks.py", "spec.py")]


def mark(slug, only=None):
    """Changes as soon as the car changes: a check is only good for the files it saw."""
    h = hashlib.sha256()
    for f in files(slug, only) + ([] if only else common()):
        with open(f, "rb") as x:
            h.update(os.path.basename(f).encode() + x.read().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]


def built(slug):
    """The same for the Blender file: accepted findings, measured points and comparisons do not change it."""
    h = hashlib.sha256()
    for f in files(slug) + common():
        if f.endswith(".py"):
            with open(f, "rb") as x:
                h.update(os.path.basename(f).encode() + x.read().replace(b"\r\n", b"\n"))
    car = read(os.path.join(folder(slug), "carro.json"))
    h.update(json.dumps({k: v for k, v in car.items() if k not in ("aceites", "pele", "vistas")}, sort_keys=True).encode())
    return h.hexdigest()[:16]


def out_dir(slug):
    d = os.path.join(REFS, slug, "saidas")
    os.makedirs(d, exist_ok=True)
    return d


def blender(args, log):
    if not os.path.exists(BLENDER):
        stop(f"Não encontrei o Blender em {BLENDER}. Definir a variável BLENDER com o caminho.")
    with open(log, "w", encoding="utf-8") as f:
        code = subprocess.run([BLENDER, "-b", *args], stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL).returncode
    with open(log, encoding="utf-8", errors="replace") as f:
        text = f.read()
    return code == 0 and "Traceback" not in text, text


# ---------------------------------------------------------------- commands
def novo(slug):
    d = folder(slug)
    if os.path.exists(d):
        stop(f"cars/{slug} já existe. Para continuar um carro: carro.py estado {slug}")
    shutil.copytree(os.path.join(SKILL, "assets", "modelo"), d, ignore=shutil.ignore_patterns("__pycache__"))
    car = read(os.path.join(d, "carro.json"))
    car["slug"] = slug
    write(os.path.join(d, "carro.json"), car)
    os.makedirs(os.path.join(REFS, slug, "fotos"), exist_ok=True)
    keep(slug, {"slug": slug, "etapa": "carro", "comecado": now(), "etapas": {}})
    print(f"Criado cars/{slug}. Fotografias em {os.path.join(REFS, slug, 'fotos')} (fora do repositório).")
    estado(slug)


def estado(slug=None):
    if not slug:
        found = [c for c in sorted(os.listdir(CARS)) if os.path.exists(os.path.join(CARS, c, "estado.json"))]
        for c in found:
            s = state(c)
            print(f"{c}: {s['etapa']}")
        if not found:
            print("Nenhum carro a ser feito.")
        return
    s, here = state(slug), None
    for name, text, *_, asks in STEPS:
        e = s["etapas"].get(name, {})
        here = here or (name if name == s["etapa"] else None)
        sign = "feito " if e.get("fechada") else "AGORA " if name == s["etapa"] else "      "
        print(f"{sign} {name:12} {text}" + (" [o utilizador decide]" if asks else "") + (f' "{e["palavras"]}"' if e.get("palavras") else ""))
    if s["etapa"] == "pronto":
        print("Carro pronto.")
        return
    e = s["etapas"].get(s["etapa"], {})
    if not e.get("verificado"):
        print("A seguir: fazer o trabalho desta etapa e correr verificar.")
    elif e["codigo"] != mark(slug):
        print("O carro mudou depois da última verificação: correr verificar outra vez.")
    elif not e["ok"]:
        print("Por resolver:", ", ".join(k for k, v in e["resultado"].items() if not v["ok"]))
    else:
        print("Verificado. A seguir:", "mostrar ao utilizador, esperar pela resposta e correr aprovar." if STEPS[NAMES.index(s["etapa"])][4] else "avancar.")


def medir(slug):
    state(slug)
    d = os.path.join(folder(slug), "medidas")
    ok, text = blender(["--factory-startup", "-P", os.path.join(TOOLS, "solve_cameras.py"), "--", os.path.join(d, "pontos.json"), os.path.join(d, "cameras.json")], os.path.join(out_dir(slug), "camaras.log"))
    print("\n".join(line for line in text.splitlines() if line.startswith(("CAMERA", "CHECK", "POINT")) or "Error" in line))
    if not ok:
        stop("As câmaras não se resolveram: ver o erro.")


def blend(slug):
    return os.path.join(folder(slug), f"{slug}.blend")


def construir(slug, much=None):
    s = state(slug)
    if s["etapa"] not in NAMES[3:]:
        stop(f"Na etapa {s['etapa']} ainda não se constrói nada.")
    much = much or STEPS[NAMES.index(s["etapa"])][3]
    car = read(os.path.join(folder(slug), "carro.json"))
    log = os.path.join(out_dir(slug), "construir.log")
    if os.path.exists(blend(slug)):
        os.remove(blend(slug))  # a failed build must not leave the last one behind to be checked
    ok, text = blender(["--factory-startup", "-P", os.path.join(folder(slug), "code", "build.py"), "--", blend(slug), *([much] if much and much != "tudo" else []), *(["emblems"] if car.get("emblemas") else [])], log)
    bad = [line for line in text.splitlines() if re.match(r"BADCUT|BADPANEL|BADSPLIT", line) or re.search(r"EMPTY \[.+\]", line)]
    done = ok and os.path.exists(blend(slug))
    write(os.path.join(out_dir(slug), "construir.json"), {"ok": done, "falhas": bad, "codigo": built(slug), "parte": much or "tudo"})
    print("\n".join(bad) if done else text[-1800:])
    print(("Construído" if done else "NÃO CONSTRUÍDO") + f" ({much or 'tudo'}). Registo: {log}")
    if not done:
        sys.exit(1)


def imagens(slug, views, kind="ensaio"):
    state(slug)
    if not os.path.exists(blend(slug)):
        stop("Primeiro construir.")
    if kind == "atelier":
        out = os.path.join(folder(slug), "images")
        args = ["-P", os.path.join(BASE, "atelier.py"), "--", out, views, "160", "1920", "1080"]
    else:
        out = os.path.join(out_dir(slug), "ensaio")
        args = ["-P", os.path.join(BASE, "render.py"), "--", folder(slug), out, views, "1280", "720", "64"]
    os.makedirs(out, exist_ok=True)
    ok, text = blender([blend(slug), *args], os.path.join(out_dir(slug), "imagens.log"))
    if not ok:
        stop(text[-1500:])
    print("Imagens em", out)


def comparar(slug):
    state(slug)
    d, out = os.path.join(folder(slug), "medidas"), os.path.join(out_dir(slug), "estudo")
    marks = read(os.path.join(d, "estudo.json"))
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    ok, text = blender([blend(slug), "-P", os.path.join(TOOLS, "study.py"), "--", os.path.join(d, "estudo.json"), out, "48"], os.path.join(out_dir(slug), "estudo.log"))
    if not ok:
        stop(text[-1500:])
    got = {k: read(os.path.join(out, k + ".json")) for k in marks}
    write(os.path.join(d, "comparacao.json"), got)
    for k, v in got.items():
        print(f"{k}: {v['mean_cm']} cm em média;", ", ".join(f"{n} {q[-1]}" for n, q in sorted(v["off"].items(), key=lambda q: -q[1][-1])[:4]))
    print("Imagens em", out)


# ---------------------------------------------------------------- checks
def text_of(slug, name):
    path = os.path.join(folder(slug), name)
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()


def pictures_inside(slug):
    """Photographs never enter the repository. Renders live in images, and study has only free ones with credit."""
    found = []
    for at, dirs, names in os.walk(folder(slug)):
        dirs[:] = [x for x in dirs if x not in ("images", "study", "__pycache__")]
        found += [os.path.relpath(os.path.join(at, n), folder(slug)) for n in names if n.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".avif", ".heic", ".gif", ".tif", ".tiff", ".bmp", ".pdf"))]
    return found


def check_carro(slug, car):
    need = ("nome", "marca", "modelo", "versao", "ano", "carrocaria", "cor", "interior")
    yield "versao", [k for k in need if not car.get(k)], "Preencher carro.json. O que não estiver certo pergunta-se ao utilizador, não se inventa."


def check_referencias(slug, car):
    m = car["medidas"]
    yield "medidas", [k for k in ("comprimento", "largura", "altura", "eixos", "viaFrente", "viaTras") if not m.get(k)] + [f"pneus {k}" for k in ("frente", "tras") if not re.fullmatch(r"\d{3}/\d{2} ?Z?R\d{2}", car["pneus"].get(k, ""))], "Medidas oficiais em milímetros e pneus como 225/45 R17."
    odd = [k for k, lo, hi in (("comprimento", 2500, 6000), ("largura", 1400, 2300), ("altura", 900, 2200), ("eixos", 1700, 3800), ("viaFrente", 1200, 2000), ("viaTras", 1200, 2000)) if m.get(k) and not lo <= m[k] <= hi]
    yield "unidades", odd, "Valor fora do normal: as medidas são em milímetros, e a largura é sem espelhos."
    src = text_of(slug, "FONTES.md")
    rows = {k: [line for line in src.splitlines() if line.lower().startswith("|") and word in line.lower() and "http" in line] for k, word in (("comprimento", "comprimento"), ("largura", "largura"), ("altura", "altura"), ("eixos", "eixos"), ("viaFrente", "via da frente"), ("viaTras", "via de trás"), ("pneus", "pneus"))}
    yield "fontes", [k for k, v in rows.items() if not v], "Cada medida tem uma linha com ligação em FONTES.md."
    at = os.path.join(REFS, slug, "fotos")
    names = [n.lower() for n in os.listdir(at)] if os.path.isdir(at) else []
    yield "fotografias", [p for p in PHOTOS if not any(n.startswith(p) for n in names)], f"Falta pelo menos uma fotografia destas vistas em {at}. O nome começa pela vista: lado-1.jpg."


def check_camaras(slug, car):
    d = os.path.join(folder(slug), "medidas")
    path = os.path.join(d, "cameras.json")
    if not os.path.exists(path) or os.path.getmtime(path) < os.path.getmtime(os.path.join(d, "pontos.json")):
        yield "camaras", ["cameras.json"], "Correr medir depois de marcar os pontos."
        return
    c = read(path)
    yield "camaras", [] if len(c["cameras"]) >= 4 else [f"{len(c['cameras'])} câmaras"], "São precisas pelo menos quatro: frente, trás, lado e três quartos."
    yield "erro", [f"{k}: {v:.1f} px" for k, v in c["errors"].items() if v > SOLVED], f"Erro médio acima de {SOLVED:.0f} pontos de imagem: rever as marcas dessa fotografia (linhas CHECK)."
    skin = car.get("pele", [])
    yield "pele", ([] if len(skin) >= 12 else [f"{len(skin)} pontos"]) + [n for n in skin if n not in c["points"]], "Pôr em carro.json (pele) pelo menos 12 pontos que estão na chapa e em medidas/pontos.json."
    raw = read(os.path.join(d, "pontos.json"))
    sides = {}
    for crop, name, side, *_ in raw["marks"]:
        sides.setdefault(raw["crops"][crop][0], {}).setdefault(name, set()).add(side)
    good = [k for k, v in sides.items() if any({1, -1} <= s for s in v.values())]
    yield "dois lados", [] if len(good) >= 3 else [f"só em {len(good)} fotografias"], "Em três fotografias ou mais, marcar o mesmo ponto dos dois lados do carro: é o que fixa a distância da câmara."


def todo(slug, step):
    """The template says POR FAZER <step> wherever a step has work to do."""
    left, upto = [], NAMES[:NAMES.index(step) + 1]
    for f in files(slug):
        if f.endswith(".py"):
            with open(f, encoding="utf-8") as x:
                left += [f"{os.path.basename(f)}:{i}" for i, line in enumerate(x, 1) if (m := re.search(r"POR FAZER (\w+)", line)) and m[1] in upto]
    return left


def check_built(slug, step):
    note = os.path.join(out_dir(slug), "construir.json")
    b = read(note) if os.path.exists(note) else {}
    want = STEPS[NAMES.index(step)][3] or "tudo"
    fresh = b.get("ok") and b.get("codigo") == built(slug) and b.get("parte") == want and os.path.exists(blend(slug))
    yield "construido", [] if fresh else [f"construir {slug} ({want})"], "O ficheiro não corresponde ao código de agora: construir e verificar outra vez."
    yield "por fazer", todo(slug, step), "Partes do modelo inicial que ainda não são deste carro."
    if not fresh:
        return
    yield "cortes", b["falhas"], "Cortes falhados: afastar o contorno de arestas da superfície, ou dividir o corte."
    path = os.path.join(out_dir(slug), "verificar.json")
    if os.path.exists(path):
        os.remove(path)
    extra = [os.path.join(out_dir(slug), f"{slug}.glb")] if step == "final" else []
    blender([blend(slug), "-P", os.path.join(BASE, "check.py"), "--", folder(slug), STEPS[NAMES.index(step)][2], path, *extra], os.path.join(out_dir(slug), "verificar.log"))
    if not os.path.exists(path):
        yield "check.py", ["não acabou"], "Ver verificar.log."
        return
    for k, v in read(path).items():
        yield k, [] if v["ok"] else [json.dumps(v["found"], ensure_ascii=False)], v["advice"], v.get("accepted")
    if step in ("rodas", "interior", "final"):
        ok, text = blender([blend(slug), "-P", os.path.join(TOOLS, "holes.py")], os.path.join(out_dir(slug), "buracos.log"))
        known = read(os.path.join(folder(slug), "carro.json")).get("aceites", {}).get("buracos")
        holes = [line for line in text.splitlines() if line.startswith("HOLE")]
        yield "buracos", ([] if known else holes) if ok else ["holes.py falhou"], "Vê-se através do carro: fechar, ou escrever em carro.json (aceites, buracos) porque é aberto no carro real.", known if holes else None


def check_final(slug, car):
    pics = [f for f in os.listdir(os.path.join(folder(slug), "images")) if f.endswith(".jpg")] if os.path.isdir(os.path.join(folder(slug), "images")) else []
    need = ("atelier-front34", "atelier-front", "atelier-side", "atelier-rear34", "atelier-rear", "interior-cockpit")
    yield "imagens", [n for n in need if n + ".jpg" not in pics], "Imagens finais: carro.py imagens <carro> all atelier."
    old = [n for n in pics if os.path.exists(blend(slug)) and n.startswith(("atelier", "interior", "detail")) and os.path.getmtime(os.path.join(folder(slug), "images", n)) < os.path.getmtime(blend(slug)) - 1]
    yield "imagens de agora", old, "Estas imagens são de uma versão anterior do carro."
    path = os.path.join(folder(slug), "medidas", "comparacao.json")
    c = read(path) if os.path.exists(path) else {}
    yield "comparacao", ([] if len(c) >= 3 else [f"{len(c)} fotografias"]) + [f"{k}: {v['mean_cm']} cm" for k, v in c.items() if v["mean_cm"] > SEEN_OFF], f"Comparar com pelo menos três fotografias que não serviram para modelar, até {SEEN_OFF:.0f} cm de desvio médio (study.py)."
    late = c and os.path.exists(blend(slug)) and os.path.getmtime(path) < os.path.getmtime(blend(slug)) - 1
    yield "comparacao de agora", ["comparar outra vez"] if late else [], "O carro foi construído de novo depois da comparação."
    used = {v[0] for v in read(os.path.join(folder(slug), "medidas", "pontos.json"))["crops"].values()}
    yield "fotografias novas", [k for k in c if k in used], "Estas fotografias já serviram para modelar: usar outras."
    yield "documentos", [n for n in ("README.md", "PENDENTES.md", "FONTES.md") if len(text_of(slug, n)) < 200 or "POR FAZER" in text_of(slug, n)], "Escrever estes ficheiros."


def verificar(slug):
    s = state(slug)
    step = s["etapa"]
    if step == "pronto":
        stop("O carro está pronto.")
    car, result = read(os.path.join(folder(slug), "carro.json")), {}

    def run(rows):
        for name, bad, advice, *why in rows:
            why = why[0] if why else None
            result[name] = {"ok": not bad, "encontrado": bad, **({"fazer": advice} if bad else {}), **({"aceite": why} if why else {})}
            print("OK    " if not bad else "FALHA ", name, *(["(aceite:", why + ")"] if why else []), *([str(b)[:600] for b in bad[:6]] + ["->", advice] if bad else []))
    run([("fotografias fora", pictures_inside(slug), "As fotografias não entram no repositório: tirar daqui.")])
    if step in ("carro", "referencias", "camaras"):
        for name in NAMES[:NAMES.index(step) + 1]:
            run(globals()["check_" + name](slug, car))
    else:
        run(check_built(slug, step))
        if step == "final":
            run(check_final(slug, car))
    first = s["etapas"].get("superficie", {})
    if first.get("superficie") and first["superficie"] != mark(slug, "surface.py"):
        print("AVISO  a superfície mudou desde que o utilizador a aprovou: dizer-lhe e mostrar o que mudou.")
    ok = all(v["ok"] for v in result.values())
    e = s["etapas"].setdefault(step, {})
    e.update({"verificado": now(), "codigo": mark(slug), "ok": ok, "resultado": result})
    keep(slug, s)
    print(f"\n{'Tudo certo' if ok else 'Há falhas'} na etapa {step}.")
    sys.exit(0 if ok else 1)


def close(slug, words=None):
    s = state(slug)
    step = s["etapa"]
    if step == "pronto":
        stop("O carro já está pronto.")
    asks, e = STEPS[NAMES.index(step)][4], s["etapas"].get(step, {})
    if asks and not words:
        stop("Nesta etapa decide o utilizador. Mostrar, esperar pela resposta e usar aprovar com as palavras dele.")
    if words and not asks:
        stop("Esta etapa não precisa de aprovação: usar avancar.")
    if not e.get("ok") or e.get("codigo") != mark(slug):
        stop("Falta uma verificação sem falhas do carro tal como está agora.")
    e["fechada"] = now()
    if words:
        e["palavras"] = words
    if step == "superficie":
        e["superficie"] = mark(slug, "surface.py")
    s["etapa"] = NAMES[NAMES.index(step) + 1] if step != NAMES[-1] else "pronto"
    keep(slug, s)
    estado(slug)


def aprovar(slug, words=""):
    if len(words.strip()) < 2:
        stop("Escrever as palavras do utilizador.")
    close(slug, words.strip())


def pendente(slug, text):
    state(slug)
    with open(os.path.join(folder(slug), "PENDENTES.md"), "a", encoding="utf-8", newline="\n") as f:
        f.write(f"- {text.strip()}\n")
    print("Escrito em PENDENTES.md.")


COMMANDS = {"novo": novo, "estado": estado, "medir": medir, "construir": construir, "imagens": imagens, "comparar": comparar, "verificar": verificar, "avancar": close, "aprovar": aprovar, "pendente": pendente}
if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        stop(__doc__)
    if sys.argv[1] == "avancar":
        sys.argv = sys.argv[:3]  # words only count with aprovar
    try:
        COMMANDS[sys.argv[1]](*sys.argv[2:])
    except TypeError as e:
        if "positional argument" not in str(e):
            raise
        stop(__doc__)
