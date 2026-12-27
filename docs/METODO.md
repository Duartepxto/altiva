# Como fazemos um carro

Guia para modelar um carro de raiz, por código, no Blender. Nasceu do GT3 RS e serve para os próximos.

## Fazer um carro novo
No Claude Code, dentro deste repositório: `/criar-carro Mazda MX-5 ND 2019`. A ferramenta segue este guia passo a passo e pára duas vezes para aprovação: quando a carroçaria está certa e quando o carro está pronto. Pode-se fechar a conversa a meio: `/criar-carro` com o mesmo nome continua onde ficou.

| Etapa | O que fica feito |
|---|---|
| `carro` | Versão, ano, carroçaria, cor e interior confirmados |
| `referencias` | Medidas oficiais com fonte e fotografias de todos os lados |
| `camaras` | Posição de cada fotografia calculada |
| `superficie` | Carroçaria sem detalhes. **Aprovação** |
| `paineis` | Painéis, vidros e aberturas |
| `rodas` | Rodas, luzes, materiais e cor |
| `interior` | Interior completo |
| `final` | Imagens, comparação com fotografias novas e pendentes. **Aprovação** |

Uma etapa só fecha com as verificações sem falhas: até 5 mm das medidas oficiais, em média até 10 mm dos pontos medidos nas fotografias, até 2 cm nas fotografias novas, sem buracos nem cortes falhados. As fotografias ficam fora do repositório, em `Altiva/referencias` na pasta pessoal.

A ferramenta está em `.claude/skills/criar-carro` e as peças comuns dos carros novos em `cars/shared/base`. Os carros já feitos têm as suas próprias cópias e não dependem delas. Depois de mexer nas peças comuns, `python .claude/skills/criar-carro/scripts/ensaio.py` experimenta tudo num carro inventado, fora do repositório.

## Ordem de trabalho
1. **Confirmar o carro exato**: marca, modelo, versão, ano, carroçaria, caixa, cor e interior. Um carro parecido não serve (chegámos a fazer um GT3 em vez de um GT3 RS).
2. **Juntar referências**: medidas oficiais (comprimento, largura, altura, distância entre eixos, vias, pneus) e fotos de frente, lado, trás, três quartos, de cima e do interior. As fotos vêem-se no navegador e **não entram no repositório** (exceto as do estudo, com licença livre).
3. **Medir nas fotos**: marcar os mesmos pontos em várias fotos e resolver as câmaras (`cars/shared/tools/solve_cameras.py`).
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
- **Triangular vale mais do que estimar.** O mesmo canto marcado em duas ou três fotos dá a posição real com erro de milímetros (`cars/shared/tools/triangulate.py`). Foi assim que se viu que a traseira estava 7 cm fora.
- **A superfície não pode dobrar sobre si.** Uma dobra de 3 mm chega para um corte falhar e abrir um rasgo. Espalhar os pontos (`unfold`) antes de alisar (`bumper`).
- **Atrás das rodas há mecânica**: cubos, braços, molas e uma parede fechada. Sem isso vê-se através do carro.
- **Repetir o teste só depois de confirmar que a construção acabou bem**, para não avaliar a versão anterior.
- **Letreiros e emblemas decalcam-se** de uma imagem direita, não se escrevem com uma fonte parecida. Os contornos ficam em `code/marks.json`.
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
| `code/surface.py` | Superfície da carroçaria |
| `code/kit.py` | Cortes, tubos, grelhas, recessos, letras |
| `code/looks.py` | Materiais e texturas |
| `code/build.py` | Constrói o carro completo |
| `code/studio.py` | Estúdio e câmaras |
| `code/scenes.py` | Cenários finais: ateliê, praia e pista |
| `cars/shared/tools/solve_cameras.py` | Descobre as câmaras das fotos |
| `cars/shared/tools/measure.py` | Passa pontos da foto para o carro |
| `cars/shared/tools/triangulate.py` | Posição real de um ponto visto em várias fotos |
| `cars/shared/tools/holes.py` | Procura sítios onde se vê através do carro, em 14 direções (cerca de 15 s) |
| `cars/shared/tools/study.py` e `cars/shared/tools/study_sheet.py` | Estudo lado a lado com fotografias, com desvios em centímetros |
| `cars/shared/tools/compare.py` e `cars/shared/tools/overlay.py` | Sobrepõem o modelo às fotos |

Construir: `blender -b --factory-startup -P cars/porsche-911-gt3-rs/code/build.py -- saida.blend`. Acrescentar `exterior` no fim salta o interior e poupa tempo.

Imagens finais: `blender -b cars/porsche-911-gt3-rs/gt3rs.blend -P cars/porsche-911-gt3-rs/code/scenes.py -- atelier front34 saida.png 160 1920 1080`.

## Verificações antes de enviar
- Sobreposição com as fotos em pelo menos quatro ângulos.
- Medidas finais iguais às oficiais.
- Nenhum objeto vazio e nenhum corte falhado (`BADCUT`, `EMPTY`).
- `cars/shared/tools/holes.py` sem buracos por explicar (a asa, os limpa-vidros e o canal de ar atrás da roda da frente são abertos no carro real).
- Texturas guardadas no ficheiro e exportação para glTF a funcionar.
- O que não foi confirmado em fotos fica escrito em `PENDENTES.md`.
