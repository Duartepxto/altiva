# Painéis, rodas, luzes, materiais e interior

`from frame import *` traz as ferramentas de `kit.py` e os sítios na carroçaria (`on_front`, `on_rear`, `on_top`, `on_side`, `both`, `Slant`). Ler a descrição de cada função antes de escrever uma nova. Os carros feitos são os melhores exemplos: o S2000 CR usa as mesmas ferramentas.

## Painéis e aberturas (`body.py`, `details.py`)
- Cavas das rodas primeiro, com `arches(b)`; os painéis acabam assim no sítio certo.
- `b.cut(contorno, eixo, de, até, nome, material, coleção, both=True, gap=.002)` tira a peça e deixa a folga. Onde a chapa vira em dois sentidos (faróis), usar `Slant`.
- `BADCUT` ou `BADPANEL` no registo: o contorno passa em cima de uma aresta da superfície. Desviar um milímetro, ou dividir.
- Por trás de cada folga, uma tira preta. Atrás de cada abertura, `recess()` ou uma conduta fechada.
- Grelhas modeladas: `honeycomb()`, `bars()`. Nunca uma textura.
- Contornos grandes e curvos enchem-se com `sheet()` ou `patch()`, não com uma face só.

## Rodas
- Pneus com o nome `tyre_FL`, `tyre_FR`, `tyre_RL`, `tyre_RR`; `corners()` dá centro, raio e largura a partir das medidas oficiais.
- Tudo o que roda fica debaixo de `wheel_FL` (e as outras três); as peças que não rodam têm nomes que começam por `caliper`, `brake_pad`, `brake_shield`, `brake_duct` ou `upright`, porque os filmes do site as deixam paradas.
- Folga entre o pneu e a carroçaria medida na fotografia: a carroçaria mexe-se nos filmes.
- Atrás da roda há cubo, braços, mola e parede fechada.

## Luzes
- Fundo espelhado, projetor, guias e lente com relevo por dentro. Vermelho liso parece plástico pintado.
- `luzes` em `carro.json` diz que peças acendem, no formato de `CARS` em `cars/shared/lights.py`.

## Materiais (`finish.py`)
- `base_materials(cor, ...)` dá o ponto de partida; texturas com `put()`. Preto diferente para plástico, pele, alcantara e borracha.
- Cores no fim, com a fotografia ao lado. Verniz com muito pouca ondulação.
- `Principled BSDF` simples e texturas guardadas no ficheiro, para sair bem para a Web.
- Uma peça e um material por cada coisa que se possa personalizar.

## Interior (`interior.py`)
- Tudo na coleção `Interior`.
- Primeiro alcatifa, forros, pilares e tejadilho, até nada ficar aberto; depois tablier, consola, bancos, portas, volante e cintos.
- `olhos` em `carro.json` é onde estão os olhos do condutor em metros. Volante à direita: `volanteDireita: true`.
- `poking` diz que peças furam a chapa; `leaks` diz em que direções se vê a rua.
