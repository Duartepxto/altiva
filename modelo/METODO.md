# Como fazemos um carro

Guia para modelar um carro de raiz, por código, no Blender. Nasceu do GT3 RS e serve para os próximos.

## Ordem de trabalho
1. **Confirmar o carro exato**: marca, modelo, versão, ano, carroçaria, caixa, cor e interior. Um carro parecido não serve (chegámos a fazer um GT3 em vez de um GT3 RS).
2. **Juntar referências**: medidas oficiais (comprimento, largura, altura, distância entre eixos, vias, pneus) e fotos de frente, lado, trás, três quartos, de cima e do interior. As fotos vêem-se no navegador e **não entram no repositório** (exceto as do estudo, com licença livre).
3. **Medir nas fotos**: marcar os mesmos pontos em várias fotos e resolver as câmaras (`tools/solve_cameras.py`).
4. **Superfície exterior**: linhas de carácter em `surface.py`, comparadas com as fotos ainda sem detalhes.
5. **Painéis**: portas, capot, vidros e óticas cortados na superfície, com folgas reais.
6. **Aberturas**: cada abertura leva paredes, fundo e grelha.
7. **Rodas, luzes e detalhes**.
8. **Materiais e texturas**.
9. **Interior**.
10. **Verificar**, atualizar as imagens e enviar para o GitHub.

## Regras aprendidas
- **O perfil engana.** De lado, os guarda-lamas escondem o capot. A altura do capot mede-se na foto de frente e nas de três quartos.
- **Marcar o mesmo ponto dos dois lados do carro** (pontas da asa, espelhos). É o que fixa a distância da câmara; sem isso as alturas ficam erradas vários centímetros.
- **Nada de grelhas em textura**: usar `honeycomb()`, que modela a malha.
- **Nenhum buraco**: atrás de cada abertura há sempre `recess()` ou uma conduta fechada.
- **Cortar primeiro as cavas das rodas**, para os painéis acabarem no sítio certo.
- **Triangular vale mais do que estimar.** O mesmo canto marcado em duas ou três fotos dá a posição real com erro de milímetros (`tools/triangulate.py`). Foi assim que se viu que a traseira estava 7 cm fora.
- **A superfície não pode dobrar sobre si.** Uma dobra de 3 mm chega para um corte falhar e abrir um rasgo. Espalhar os pontos (`unfold`) antes de alisar (`bumper`).
- **Atrás das rodas há mecânica**: cubos, braços, molas e uma parede fechada. Sem isso vê-se através do carro.
- **Repetir o teste só depois de confirmar que a construção acabou bem**, para não avaliar a versão anterior.
- **Letreiros e emblemas decalcam-se** de uma imagem direita, não se escrevem com uma fonte parecida. Os contornos ficam em `scripts/marks.json`.
- **Peças personalizáveis separadas**: um objeto e um material por peça (jantes, pinças, bancos, pespontos, cintos, frisos).
- **Comparar no fim com fotografias novas**, que não serviram para modelar. Foi assim que se viu que os suportes da asa estavam 8 cm demasiado juntos.
- **Num estudo, marcar as pontas das peças** e não só o centro. Só com centros, a câmara de trás ficou perto demais.
- **Pintura que muda com a luz:** base azul não metálica, reflexo com cor (`Specular Tint` dourado-esverdeado, IOR 2,05) e verniz por cima. Exporta para a Web.
- Pretos diferentes para plástico, couro, alcantara e borracha. Um preto único parece um painel sem textura.
- **Verniz:** uma ondulação muito fraca só no verniz (`orange_peel`) tira o ar de espelho de computador. Forte de mais parte os reflexos: confirmar sempre num grande plano.
- **Lentes:** prismas ou estrias moldados por dentro e fundo espelhado. Vermelho ou laranja liso parece plástico pintado.
- **Cores no fim, com a foto ao lado:** pretos do interior e luzes do painel ficam quase sempre claros de mais à primeira.
- **Medir também de frente.** Uma lâmina pode bater certo em três fotografias de cima e estar 5 cm larga de cada lado. Foi uma fotografia tirada de frente que o mostrou no 296 GT3.
- **Juntas por trás das folgas:** uma tira preta por baixo de cada folga entre painéis tapa a luz que passaria através do carro.
- **Reflexos no para-brisas:** o anel de luz do ateliê tem de ficar invisível para `visible_glossy` e `visible_transmission`, porque o vidro tem duas faces.
- Texturas geradas por código, repetíveis e guardadas dentro do ficheiro, com `Principled BSDF` simples para exportar bem para a Web.

## Ferramentas
| Ficheiro | Para que serve |
|---|---|
| `scripts/surface.py` | Superfície da carroçaria |
| `scripts/kit.py` | Cortes, tubos, grelhas, recessos, letras |
| `scripts/looks.py` | Materiais e texturas |
| `scripts/build.py` | Constrói o carro completo |
| `scripts/studio.py` | Estúdio e câmaras |
| `scripts/scenes.py` | Cenários finais: ateliê, praia e pista |
| `tools/solve_cameras.py` | Descobre as câmaras das fotos |
| `tools/measure.py` | Passa pontos da foto para o carro |
| `tools/triangulate.py` | Posição real de um ponto visto em várias fotos |
| `tools/holes.py` | Procura sítios onde se vê através do carro, em 14 direções (cerca de 15 s) |
| `tools/study.py` e `tools/study_sheet.py` | Estudo lado a lado com fotografias, com desvios em centímetros |
| `tools/compare.py` e `tools/overlay.py` | Sobrepõem o modelo às fotos |

Construir: `blender -b --factory-startup -P modelo/scripts/build.py -- saida.blend`. Acrescentar `exterior` no fim salta o interior e poupa tempo.

Imagens finais: `blender -b modelo/gt3rs.blend -P modelo/scripts/scenes.py -- atelier front34 saida.png 160 1920 1080`.

## Verificações antes de enviar
- Sobreposição com as fotos em pelo menos quatro ângulos.
- Medidas finais iguais às oficiais.
- Nenhum objeto vazio e nenhum corte falhado (`BADCUT`, `EMPTY`).
- `tools/holes.py` sem buracos por explicar (a asa, os limpa-vidros e o canal de ar atrás da roda da frente são abertos no carro real).
- Texturas guardadas no ficheiro e exportação para glTF a funcionar.
- O que não foi confirmado em fotos fica escrito em `PENDENTES.md`.
