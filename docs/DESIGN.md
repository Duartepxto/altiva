# Design

## Sensação
Claro, preciso, arrumado. O carro é o protagonista e a interface não compete com ele.

## Regras visuais
- Uma cor clara por carro (`tom` em `data/carros.json`), que enche a página dele de cima a baixo.
- As imagens vão de um lado ao outro da janela. Cartões, só na lista de carros e nas amostras de cor.
- Um só tipo de letra, Archivo, com licença livre: estreito e pesado nos títulos, normal no texto. As letras 3D atrás dos carros usam o mesmo.
- Quatro tamanhos de texto: enorme, grande, médio e normal (`--xl`, `--l`, `--m` e 1rem).
- Logótipos das marcas sempre os originais e nas cores deles.
- Símbolos de traço fino para uso, tração, motor e caixa, sempre com o nome ao lado.

## Páginas
- **Topo:** transparente por cima da primeira imagem. Esconde-se ao descer e volta, em branco, ao subir.
- **Entrada:** os oito carros lado a lado, de frente. O que se aponta abre e mostra-se inteiro. Depois, um ecrã por marca: o logótipo na parede e os carros estacionados à frente dele.
- **Lista:** filtros com logótipos e símbolos, um cartão largo por carro e comparação de até três.
- **Apresentação:** o nome do carro em letras 3D, em pé no chão atrás dele. As letras rodam com o rato e ao descer a página, e o carro avança. Depois, sempre com a página a comandar o movimento: uma frase que se vai preenchendo, os destaques em ecrã inteiro, a câmara à volta do carro, uma fita de imagens que anda de lado, a escolha da cor com o preço, os dados técnicos e o carro seguinte.
- **Escolher o que configurar:** o que já tem configurador em grande, os outros em baixo.
- **Configurador:** cabe tudo num ecrã, sem descer a página. Em baixo, quatro partes do carro (Pintura, Rodas, Exterior e Interior), as escolhas de cada uma e o preço. Só as cores têm amostras; o resto é texto e o carro mostra-o ao carregar. O resumo abre ao lado.
- **Ver o carro no configurador:** "Por fora", "Pormenores" e "Por dentro" em cima. O mostrador redondo diz onde está a câmara e serve para a mover. Carregar no carro, ao centro, volta à vista inicial. A roda do rato aproxima até 1,8 vezes, o limite das imagens de hoje. Mudar a cor nunca muda a vista.

## Imagens
- Tudo o que se vê dos carros são renders nossos. O configurador usa um estúdio claro, e as páginas de apresentação usam o ateliê escuro.
- É sempre a câmara que anda à volta do carro. O carro, a sala e as luzes ficam parados.
- No configurador, só o exterior tem volta completa. O interior e os detalhes são imagens paradas.

## Telemóvel
Não há versão para telemóvel. Em janelas estreitas aparece um aviso.

## Qualidade mínima
- A primeira imagem aparece logo e a volta completa vai carregando, com o progresso à vista.
- Tudo funciona com o teclado e respeita `prefers-reduced-motion`.
