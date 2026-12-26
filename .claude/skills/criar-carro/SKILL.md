---
name: criar-carro
description: Creates a new car for Altiva in Blender, from its name to the finished model, following the project's method with checks at every step and two stops for the user's approval. Use it whenever the user asks for a new car model ("/criar-carro Mazda MX-5 ND 2019", "faz o próximo carro", "quero o Supra"), wants to continue a car that was started, or asks where a car in progress stands. Do not use it to change the cars that are already finished.
argument-hint: <marca modelo versão ano>
---

# Criar um carro

Takes one exact production car and models it from scratch, by code, in Blender. Talk to the user in European Portuguese, in plain words. Code and commits are in English.

The steps live in a small program, so that nothing is skipped and any conversation can pick the car up:

```
python .claude/skills/criar-carro/scripts/carro.py estado [carro]
```

**Start every time with `estado`.** If the car exists, go on from the step it names. If it does not, `carro.py novo <slug>` makes `cars/<slug>`. If the user named no car, ask which one.

## What must hold

- **One exact car.** Factory standard, one version, one year, one body. Photographs of a similar version mislead: a GT3 is not a GT3 RS.
- **Ours from scratch.** No downloaded models, textures or scans.
- **Photographs stay outside the repository**, in `~/Altiva/referencias/<slug>/fotos` (or `ALTIVA_REFS`). Only numbers read from them go in, under `cars/<slug>/medidas`. Exception: studies with free-licence photos, credited, plates blurred.
- **Ask before downloading.** Look at photographs in the browser; saving files needs the user's yes, with source and number of files.
- **Say what is not known.** What no source confirms goes to `PENDENTES.md` (`carro.py pendente`). Never invent a size.
- **Emblems are off by default.** Parts called `badge_*`, `name_*`, `logo_*`, `crest_*` or `emblem_*` are made only under `if frame.EMBLEMS:`. The user turns them on: `"emblemas": true` in `carro.json`.
- **Finished cars are not touched**, nor the copies of the tools in their `code`. Fix shared parts in `cars/shared/base`, and rerun the trial afterwards (`scripts/ensaio.py`).
- **Only the user approves.** `aprovar` takes the words they wrote, not a summary and not your guess. Until they answer, stop: do not begin the next step "meanwhile".

## The steps

Each step: do the work, `construir` (from the body on), look at pictures, `verificar`, fix, `verificar` again, then `avancar` or `aprovar`. Commit and push after each step.

| Step | What to do | Read first |
| --- | --- | --- |
| `carro` | Fill `carro.json`: brand, model, version, year, body, colour, cabin. If the request leaves any of it open, ask in one message with a suggestion. If it says everything, `aprovar` with those words | |
| `referencias` | Official sizes and tyres, one source per size in `FONTES.md`; photographs of every side and the cabin of the same version | [medir.md](references/medir.md) |
| `camaras` | Mark the same points in several photographs in `medidas/pontos.json`, then `medir` | [medir.md](references/medir.md) |
| `superficie` | Character lines in `code/surface.py` until the bare body sits on the photographs. **STOP: the user approves the shape** | [superficie.md](references/superficie.md) |
| `paineis` | Glass, doors, lids, bumpers, lamps cut with real gaps; every opening with walls, floor and modelled mesh | [pecas.md](references/pecas.md) |
| `rodas` | Wheels, tyres, brakes, lamps, materials, colour | [pecas.md](references/pecas.md) |
| `interior` | Lining first, then dashboard, seats, doors, controls | [pecas.md](references/pecas.md) |
| `final` | Final pictures, comparison with new photographs, `README.md`, `PENDENTES.md`. **STOP: the user approves the car** | [entrega.md](references/entrega.md) |

`POR FAZER <step>` in the template marks what is not yet this car. Remove a mark only when the real part is there.

## The two stops

1. **Body.** Send the user six pictures of the bare body (`carro.py imagens <slug> front34,rear34,side,front,rear,top`) and the outline of the model over at least four photographs. Say in two or three lines how far it is from the official sizes and from the photographs, and what you are not sure about. Then ask if the shape is right.
2. **Finished car.** Send the final pictures and the comparison, and list what is not confirmed. Then ask if the car is approved.

If they want changes, make them, check again and show again. If the body changes after it was approved, `verificar` says so: tell the user and show what changed.

## Checks

`verificar` fails when something is wrong and says what to do. The limits: 5 mm from each official size, 10 mm on average and 20 mm at worst from the points measured in photographs, 2 cm on average from the new photographs, no failed cuts, no holes, no folds, no empty parts, nothing of the cabin through the body, textures packed, glTF export working.

A finding can be accepted when the real car is like that (an open air channel, an aerial), with the reason in `carro.json`: `"aceites": {"buracos": "o canal atrás da roda é aberto no carro real"}`. Never accept one just to go on: it reaches the user in `PENDENTES.md`.

Checks see geometry, not likeness. Look at the pictures yourself at every step, next to the photographs.

## Practical

- Trials: 64 samples at 1280 × 720 are enough. `DRAFT=1` before `construir` makes the body coarser and faster; build without it before `verificar`.
- Long renders go in the background. Do not run several heavy ones at once: there is one graphics card.
- Never close Blender windows of the user. Stop only what you started.
- When something fails twice in the same way, read [problemas.md](references/problemas.md).
