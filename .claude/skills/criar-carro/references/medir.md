# Referências, medidas e câmaras

## Medidas oficiais
- Primeiro a marca (catálogo, comunicado, ficha técnica), depois uma revista ou base de dados séria. Duas fontes que discordam: usar a da marca e escrever a dúvida em `PENDENTES.md`.
- Da mesma versão, ano e mercado. Largura **sem espelhos**.
- `carro.json`: milímetros. `subir` serve quando o carro fotografado está mais baixo do que a altura oficial: modela-se como está na fotografia e sobe-se no fim esses milímetros.
- Cada medida leva uma linha com ligação em `FONTES.md`.

## Fotografias
- Nomes que começam pela vista: `frente-1.jpg`, `tras-1.jpg`, `lado-1.jpg`, `tres-quartos-frente-1.jpg`, `tres-quartos-tras-1.jpg`, `cima-1.jpg`, `interior-1.jpg`.
- Todas da mesma versão. Escrever em `FONTES.md` o que o carro fotografado tem de diferente (pneus, jantes, molas).
- De longe e com pouca deformação são as melhores para medir. Guardar três ou mais que **não** se usam para modelar: servem para a comparação final.
- Descarregar só com autorização. Sem isso, marcar os pontos no navegador.

## Marcar pontos: `medidas/pontos.json`
O formato está no início de `cars/shared/tools/solve_cameras.py`. O essencial:
- **Origem:** x = 0 na ponta da frente do carro e cresce para trás, y para a direita, z para cima a partir do chão. O eixo da frente está em `FRONT_AXLE`. Se as marcas usarem outra origem, a verificação `fit` falha em tudo.
- `size` é o tamanho das fotografias; `crops` diz que parte da fotografia se está a ver; `start` é um palpite de onde estava a câmara.
- `known`: os cubos das rodas, a partir da distância entre eixos e das vias. É o que dá a escala.
- `guess`: os outros pontos, sempre do lado direito (y > 0). `fixed`: valores de que há certeza, com um peso, ou um peso por eixo.
- `marks`: `[recorte, ponto, lado, x, y, peso]`.
- Cantos nítidos: faróis, juntas de painéis, puxadores, símbolos, pontas da asa. Não usar arestas redondas: mudam com o ângulo.
- **O mesmo ponto dos dois lados do carro** em frente, trás e três quartos. Sem isso as alturas ficam erradas vários centímetros.

`carro.py medir <slug>` resolve. As linhas `CHECK` dizem que marcas não batem certo: rever essas, e só depois mexer no resto. Erro médio até 4 pontos de imagem por fotografia; bom é abaixo de 2.

`pele` em `carro.json` lista 12 ou mais pontos que estão na chapa, espalhados por todo o carro. A superfície é medida contra eles.

## Mais pontos depois
- `triangulate.py`: a posição de um canto visto em duas ou três fotografias. Vale mais do que estimar.
- `measure.py`: passa um contorno da fotografia para a superfície do carro.
