# Estudo: o nosso Ferrari 296 GT3 ao lado do real

Cinco fotografias de 296 GT3 verdadeiros ao lado do nosso modelo, visto do mesmo ponto e com cores parecidas.

**A pintura não é para comparar.** Os carros fotografados correm por equipas e têm patrocínios. O nosso tem a pintura da apresentação de 2022, sem equipa. Aqui escondemos as nossas riscas e letras e comparamos **só a forma**.

## Como foi feito
1. Confirmámos que cada carro é um 296 GT3 de corrida, e não o 296 Challenge nem o 296 GTB de estrada: louvres nos guarda-lamas, asa pendurada por cima, aletas na frente e interior de competição. Deixámos de fora a versão Evo.
2. Marcámos em cada fotografia peças fáceis de identificar: centros das rodas, espelhos, fechos, escapes, luz de chuva.
3. Um programa calculou de onde foi tirada a fotografia e pôs a câmara do Blender nesse sítio.
4. Medimos a distância que sobra entre cada peça da fotografia e a do modelo.

**Como ler os números.** A câmara é calculada com as mesmas peças que depois se medem, por isso parte de um erro pode ficar escondida. As marcas foram postas à mão e também têm erro. Os valores mostram se as proporções batem certo, não são medições de oficina.

## Resultado

| Vista | Peças marcadas | Desvio médio | Maior desvio |
|---|---|---|---|
| Frente a três quartos | 10 | 1,7 cm | 3,8 cm (placa lateral da lâmina) |
| Frente a direito | 9 | 1,0 cm | 1,8 cm (fecho do guarda-lamas) |
| Traseira a três quartos | 10 | 1,5 cm | 2,7 cm (tampa do combustível) |
| Perfil | 12 | 1,6 cm | 3,6 cm (base do suporte da asa) |
| De trás | 8 | 0,5 cm | 0,8 cm (fecho da tampa do motor) |

A fotografia da traseira a três quartos também serviu para modelar o carro. As outras quatro não, por isso são o teste mais justo.

## Frente a três quartos
![Frente a três quartos](frente.jpg)

## Frente a direito
![Frente a direito](direito.jpg)

## Traseira a três quartos
![Traseira a três quartos](traseira.jpg)

## Perfil
![Perfil](perfil.jpg)

## De trás
![De trás](atras.jpg)

## O que o estudo corrigiu

| Peça | Antes | Agora |
|---|---|---|
| Canto atrás das rodas de trás | A pele enrolava para dentro, com cerca de 90 cm de meia largura na ponta | Aresta vertical e direita, com 94 a 97 cm, e a ranhura preta funda ao lado |
| Suportes da asa | Desenhados como uma lâmina cheia, por erro no preenchimento da face | Gancho fino, como no carro |
| Placas das pontas da asa | Contorno com cantos | Curva contínua |
| Cava da roda de trás | Até 3 cm chegada à frente, na metade de baixo | No sítio lido na fotografia de lado |
| Divisória atrás dos bancos | Furava a pele junto ao vidro, 9 cm | Dentro do carro |
| Rede da janela do condutor | Uma ponta saía 3 cm | Dentro do carro |

Duas verificações novas em `check.py` apanham estes erros de programa se voltarem a aparecer.

## O que ainda é diferente
- **Placas das pontas da asa e aletas da frente:** as dos carros de corrida fotografados são mais pequenas. As nossas seguem as fotografias oficiais da apresentação, que é a versão que modelámos.
- **Asa:** de perfil, a do carro fotografado está um pouco mais alta e os suportes são mais compridos.
- **Largura atrás:** visto de trás, o nosso é cerca de 2 cm mais estreito de cada lado, junto às arestas.
- **Difusor:** o carro da vista de trás não tem as placas verticais de fora. O da traseira a três quartos tem, e o nosso também, mas mais para dentro.
- **Louvres dos guarda-lamas:** nos carros fotografados as lâminas estão mais levantadas.
- **Antenas e limpa-vidros:** o lugar e o tamanho mudam de equipa para equipa.
- **Vidros:** o nosso estúdio é muito claro e reflete-se neles. Nas fotografias parecem mais escuros.
- **Luz:** as fotografias são de salões e de pista. Os reflexos não são comparáveis.

## Fotografias
Todas do Wikimedia Commons. Alterações nossas: redimensionadas, caras de quem passa desfocadas, e linhas do modelo e metade da imagem do modelo postas por cima. Nenhuma tem matrícula: a placa branca que se vê é da AutoBild.

| Vista | Fotografia | Autor | Licença |
|---|---|---|---|
| Frente a três quartos | [Ferrari 296 GT3 GIMS 2024 1X7A2375](https://commons.wikimedia.org/wiki/File:Ferrari_296_GT3_GIMS_2024_1X7A2375.jpg) | Alexander-93 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| Frente a direito | [DTM, Oschersleben STP 2749](https://commons.wikimedia.org/wiki/File:2025-04-25_Motorsport,_DTM,_Oschersleben_STP_2749.jpg) | Steffen Prößdorf | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| Traseira a três quartos | [Classic Gallery, GIMS 2024 (GIMS0167)](https://commons.wikimedia.org/wiki/File:Classic_Gallery,_GIMS_2024,_Le_Grand-Saconnex_%28GIMS0167%29.jpg) | Matti Blume | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| Perfil | [Italian GT Sprint 2025 Mugello Nr. 51](https://commons.wikimedia.org/wiki/File:Italian_GT_Sprint_2025_Mugello_Nr._51_Ferrari,_Raghunathan.jpg) | Lukas Raich | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| De trás | [Ferrari 296 GT3, DTM (55052860867)](https://commons.wikimedia.org/wiki/File:Ferrari_296_GT3,_DTM_%2855052860867%29.jpg) | Thomas Vogt | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |

As folhas `frente.jpg`, `direito.jpg`, `traseira.jpg` e `perfil.jpg` ficam também em CC BY-SA 4.0.

## Repetir
```
blender -b cars/ferrari-296-gt3/ferrari296gt3.blend -P cars/shared/tools/study.py -- cars/ferrari-296-gt3/study/marcas.json <pasta> 160
python cars/shared/tools/study_sheet.py cars/ferrari-296-gt3/study/marcas.json <fotos> <pasta> cars/ferrari-296-gt3/study
```
As fotografias originais não estão no repositório: descarregam-se das ligações acima com 1280 px de largura e o nome da vista (`frente.png`).
