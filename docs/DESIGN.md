# Design

## Sensação
Cor forte, preciso, arrumado. O carro é o protagonista e a interface não compete com ele.

## Regras visuais
- Uma cor forte por carro (`tom` em `data/carros.json`), próxima da pintura dele, que enche a página dele de cima a baixo.
- As imagens vão de um lado ao outro da janela. Cartões, só na lista de carros e nas amostras de cor.
- Um só tipo de letra, Archivo, com licença livre: estreito e pesado nos títulos, normal no texto. Os nomes atrás dos carros usam o mesmo, lisos, brancos e parados.
- Quatro tamanhos de texto: enorme, grande, médio e normal (`--xl`, `--l`, `--m` e 1rem).
- Logótipos das marcas sempre os originais e nas cores deles.
- Símbolos de traço fino para uso, tração, motor e caixa, sempre com o nome ao lado.

## Páginas
- **Topo:** transparente por cima da primeira imagem. Esconde-se ao descer e volta, em branco, ao subir.
- **Entrada:** os oito carros lado a lado, de frente. O que se aponta abre: num só movimento roda até ficar meio de lado, sobe e cresce, e o nome escreve-se letra por letra. Depois, um ecrã por marca: o logótipo na parede e os carros a passar à frente dele, um de cada vez. A cor do fundo muda com o carro.
- **Lista:** filtros com logótipos e símbolos, um cartão largo por carro e comparação de até três.
- **Apresentação:** o nome do carro em letras lisas enormes, parado atrás dele. Ao descer a página, o carro arranca: as rodas motrizes patinam, sai fumo e ele vai-se embora, com o nome a ficar. Depois, sempre com a página a comandar o movimento: a lista dos destaques com a imagem ao lado, uma viagem por imagens suspensas a várias distâncias, os dados técnicos, a câmara à volta do carro, a escolha da cor com o preço e o carro seguinte.
- **Barra de deslocamento:** só a pega, sem fundo, na cor do que está ao lado.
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
