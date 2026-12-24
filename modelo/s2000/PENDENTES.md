# Honda S2000 CR (2008): nota de passagem

Estado em 24/12/2026: **em pausa**, à espera de o Accord e o GT3 RS ficarem prontos. Ainda **não há modelo**: só pesquisa, medições e câmaras. Nenhum código do carro foi escrito e nada foi corrido no Blender.

## O que está feito
- Características do CR confirmadas nas fichas da Honda (ligações em baixo).
- Oito fotografias medidas e as suas câmaras resolvidas, com erro médio de 1,5 px (cerca de 4 mm). Está tudo em `medidas/`, só com números e ligações, sem fotografias.

| Ficheiro em `medidas/` | Para que serve |
|---|---|
| `points.py`, `points.json` | marcas lidas nas fotografias (`points.py 80`) |
| `solve.py`, `cams.json` | resolve as câmaras (`solve.py points.json cams.json`, cerca de 4 s) |
| `points_solved.txt` | pontos em 3D, com x a partir do eixo da frente (somar 0,801 para medir desde o nariz) |
| `measure.py` | mede um ponto num plano ou por triangulação, com x desde o nariz |
| `project.py` | projeta pontos do modelo numa fotografia |
| `overlay.html` | mostra a fotografia (a partir do site) com linhas do modelo por cima. Servir a pasta com `python -m http.server` |

Os scripts precisam do numpy: usar o Python que vem com o Blender.

## Medidas a respeitar
Comprimento 4120 mm, largura 1750, altura 1270, distância entre eixos 2400, vias 1470 e 1509. Pneus 215/45R17 e 255/40R17. O nariz está em x = 0 e o eixo da frente em 0,801.
O carro medido tem 1258 mm de altura, 12 mm a menos que o oficial. Manter a carroçaria nas medidas lidas e subir tudo 12 mm em relação ao chão.

| Zona | Medidas lidas (metros, x desde o nariz) |
|---|---|
| Perfil ao centro (x, z) | .007 .453; .036 .513; .095 .55; .231 .623; .434 .696; .636 .752; .804 .787; 1.104 .821; 1.404 .851; 1.54 .86; 1.772 1.02; 1.972 1.19; 2.073 1.222; 2.403 1.258; 2.847 1.224; 3.060 1.136; 3.224 1.052; 3.372 .964; 3.408 .926; 3.569 .929; 3.98 .87; 4.02 .785; 4.112 .562; 4.12 .512; 4.104 .379; 4.031 .222 |
| Planta da frente a z .45 (x, y) | .007 0; .023 .407; .074 .515; .465 .854 (os valores entre estes foram estimados) |
| Secção do tejadilho em x 2.65 (y, z) | .74 .885; .68 .99; .629 1.08; .573 1.155; .51 1.21; .39 1.243; 0 1.257 |
| Cavas das rodas | frente: centro (.81, .297), raio .353; trás: centro (3.20, .289), raio .341. **Por confirmar** com a altura de série |
| Boca da frente | canto de cima (.074, ±.515, .405), em baixo z .187 ao centro |

## Por fazer
Tudo o resto: superfície, painéis, luzes, jantes, interior, renders, comparação (`COMPARACAO.md`), exportação e README.

## Por confirmar
| Ponto | Situação |
|---|---|
| Altura de série e folga das rodas de trás | O carro medido parece rebaixado e tem jantes que não são de origem. Comparar com as vistas laterais do carro da RM Sotheby's |
| Largura | O limite de 1750 mm entrou nas contas como condição, não foi medido à parte |
| Câmara da vista dianteira direita (G) | A fotografia está recortada e a margem de 80 px é uma suposição. É a menos fiável |
| Ar condicionado e rádio | Eram opcionais em conjunto. Decidido modelar com os dois, como no carro da RM Sotheby's |
| Autocolantes "CR" | Aparecem no carro da RM Sotheby's e não no outro |

## Ao retomar
- Copiar os `.py` de `modelo/accord/` como ponto de partida, já com as correções finais do Accord.
- Exigência extra: realismo máximo. Comparar os próprios renders com fotografias, peça a peça: forma dos bancos e encostos, cintos presos e passados como no carro, vidro com aspeto e cor de vidro, forro e pilares fechados sem se ver a chapa exterior por dentro, texturas e costuras à escala certa.
- Renders finais na cena de atelier do GT3 RS (`modelo/scripts/scenes.py` em `origin/feat/gt3rs-model`), incluindo as vistas de trás e o habitáculo.

## Fontes
- Honda: [especificações](https://hondanews.com/en-US/releases/release-5dbe902175c45502744cfd004c34be73-2008-honda-s2000-specifications-and-features), [chassis](https://hondanews.com/en-US/releases/release-ab0437e144cd5d07298e97004c34be70-2008-honda-s2000-chassis), [interior](https://hondanews.com/en-US/releases/release-48fde2cd981e8e8c6dc4ff004c34be72-2008-honda-s2000-interior), [apresentação do CR](https://global.honda/en/newsroom/worldnews/2007/4070404S2000CR.html)
- [CR de origem na RM Sotheby's](https://rmsothebys.com/auctions/fl22/lots/r0223-2008-honda-s2000-cr): referência para jantes, grelha, escapes, altura e interior
- As oito fotografias medidas são da AutoHunter; as ligações estão em `medidas/overlay.html`
