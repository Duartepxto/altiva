# Estudo: o nosso GT3 RS ao lado do real

Quatro fotografias de GT3 RS reais (992) ao lado do nosso modelo, visto do mesmo ponto e com cores parecidas.

## Como foi feito
1. Marcámos em cada fotografia peças fáceis de identificar: centros das rodas, asa, refletores, escapes, puxadores.
2. Um programa calculou de onde foi tirada a fotografia e pôs a câmara do Blender nesse sítio.
3. Medimos a distância que sobra entre cada peça da fotografia e a do modelo.

**Como ler os números.** A câmara é calculada com as mesmas peças que depois se medem, por isso parte de um erro pode ficar escondida. As marcas foram postas à mão e também têm erro. Os valores mostram se as proporções batem certo, não são medições de oficina.

## Resultado

| Vista | Peças marcadas | Desvio médio | Maior desvio |
|---|---|---|---|
| Frente | 8 | 1,5 cm | 3,3 cm (puxador da porta) |
| Traseira | 9 | 2,0 cm | 2,7 cm (escape) |
| Perfil | 7 | 1,3 cm | 2,5 cm (puxador da porta) |
| De trás | 7 | 2,2 cm | 3,4 cm (refletor) |

| Medida | Real | Modelo | Diferença |
|---|---|---|---|
| Comprimento | 4572 mm | 4581 mm | +9 mm |
| Largura sem espelhos | 1900 mm | 1894 mm | −6 mm |
| Largura com espelhos | 2027 mm | 2032 mm | +5 mm |
| Altura | 1322 mm | 1331 mm | +9 mm |
| Distância entre eixos | 2457 mm | 2457 mm | 0 |

Medidas reais: [Porsche](https://configurator.porsche.cn/en-WW/model-start/911/992850/technical-data) (comprimento, altura e 2027 mm, que assumimos ser com espelhos), [auto-data.net](https://www.auto-data.net/en/porsche-911-992-gt3-rs-4.0-525hp-pdk-46354) (1900 mm) e [CarExpert](https://www.carexpert.com.au/porsche/911/gt3-rs/exterior-and-dimensions) (entre eixos).

## Frente
![Frente](frente.jpg)

## Traseira
![Traseira](traseira.jpg)

## Perfil
![Perfil](perfil.jpg)

## De trás
![De trás](atras.jpg)

## O que o estudo corrigiu
Os dois suportes da asa estavam cerca de 8 cm demasiado juntos. Nas fotografias estão a perto de 60 cm um do outro, e agora no modelo também.

## O que ainda é diferente
- **Refletores traseiros:** os nossos estão cerca de 3 cm mais para fora e são mais finos e pontiagudos.
- **Puxadores das portas:** 2 a 3 cm fora do sítio.
- **Lâmina da frente e saias laterais:** de perfil, as nossas aparecem um pouco mais avançadas e mais baixas. Pode ser em parte erro da câmara.
- **Espelhos:** ligeiramente mais baixos na vista de frente.
- **Jantes:** o desenho dos raios não é o mesmo dos carros fotografados.
- **Extras dos carros fotografados:** capot e tejadilho em carbono, letras na asa e cores dos autocolantes variam de carro para carro e não foram copiados.
- **Luz:** as fotografias são na rua e o modelo está num estúdio neutro. Os reflexos não são comparáveis.

## O azul
A cor procura imitar o [Stable Blue da Peelclear](https://peelclear.com/colors/stable-blue/), a película criada para o GT3 RS do Stable Ronaldo: azul-céu que passa a dourado-esverdeado onde a luz bate. Foi acertada a olho a partir do vídeo da amostra. Não há código de cor publicado que tenhamos encontrado.

| Traseira | Grande plano |
|---|---|
| ![Pintura no estúdio](../images/atelier-rear34.jpg) | ![Pintura de perto](../images/atelier-paint.jpg) |

## Fotografias
Todas do Wikimedia Commons. Alterações nossas: redimensionadas, matrículas desfocadas, e linhas do modelo e metade da imagem do modelo postas por cima.

| Vista | Fotografia | Autor | Licença |
|---|---|---|---|
| Frente | [Porsche 992 GT3 RS DSC 9055](https://commons.wikimedia.org/wiki/File:Porsche_992_GT3_RS_DSC_9055.jpg) | Alexander Migl | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| Traseira | [Porsche 911 GT3 RS (2022) 1X7A7164](https://commons.wikimedia.org/wiki/File:Porsche_911_GT3_RS_%282022%29_1X7A7164.jpg) | Alexander-93 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| Perfil | [Black Porsche 992 GT3 RS in Los Gatos](https://commons.wikimedia.org/wiki/File:Black_Porsche_992_GT3_RS_in_Los_Gatos_dllu.jpg) | Daniel Lu (dllu) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| De trás | [992 GT3 RS H](https://commons.wikimedia.org/wiki/File:992_GT3_RS_H.jpg) | Sokrates 399 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |

As folhas `frente.jpg`, `traseira.jpg` e `perfil.jpg` ficam também em CC BY-SA 4.0.

## Repetir
```
blender -b cars/porsche-911-gt3-rs/gt3rs.blend -P cars/shared/tools/study.py -- cars/porsche-911-gt3-rs/study/marcas.json <pasta> 128
python cars/shared/tools/study_sheet.py cars/porsche-911-gt3-rs/study/marcas.json <fotos> <pasta> cars/porsche-911-gt3-rs/study
```
As fotografias originais não estão no repositório: descarregam-se das ligações acima com 1280 px de largura e o nome da vista (`frente.png`).
