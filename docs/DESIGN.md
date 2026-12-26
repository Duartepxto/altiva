# Design

## Sensação
Claro, preciso, arrumado. O carro é o protagonista e a interface não compete com ele.

A primeira versão seguiu de perto o site da Porsche, para ter uma boa base. O estilo ficou, claro e com cantos redondos, mas a disposição das páginas passou a ser nossa. O logótipo, as fotografias, os textos e o tipo de letra deles nunca entraram.

## Regras visuais
- Fundo branco e texto quase preto. Cada carro tem um tom claro que combina com a pintura dele (`tom` em `data/carros.json`) e que o acompanha em todas as páginas.
- Blocos grandes com cantos de 24 px. Botões com cantos de 12 px: preto para o principal, cinzento ou branco para os outros.
- Tudo deitado: cartões, filas e escolhas são horizontais.
- Um só tipo de letra, estreito e sem serifa, com licença livre.
- Carros recortados, sempre com o mesmo tamanho e a mesma luz, para se compararem.

## Páginas
- **Topo:** marca à esquerda, "Carros" e "Configurador" à direita.
- **Entrada:** um carro de cada vez, em ecrã inteiro e no seu tom, com todos os outros numa fila por baixo. Depois, as marcas em filas, com o emblema em grande, e as cores do GT3 RS, que abrem o configurador já com essa cor.
- **Lista:** filtros todos à vista em cima e um cartão largo por carro. Comparação de até três.
- **Apresentação:** abre com o carro de perfil, em grande, à frente do nome e do emblema da marca em relevo na parede. As três camadas mexem-se um pouco com o rato, para dar profundidade, e o nome vê-se através dos vidros. Por baixo, os números. Depois, o que o distingue, uma imagem larga com movimento, imagens de perto, dados técnicos e dois outros carros.
- **Configurador:** cabe tudo num ecrã, sem descer a página. O carro ocupa a largura toda. Em baixo, uma faixa com quatro partes do carro (Pintura, Rodas, Exterior e Interior), as escolhas de cada uma e o preço. "Seguinte" leva de parte em parte e o resumo abre ao lado.
- **Ver o carro no configurador:** "Por fora", "Pormenores" e "Por dentro" em cima. O mostrador redondo diz onde está a câmara e serve para a mover. Carregar no carro, ao centro, volta à vista inicial. A roda do rato aproxima, até 2,6 vezes. Mudar a cor nunca muda a vista.

## Imagens
- Tudo o que se vê dos carros são renders nossos. O configurador usa um estúdio claro, e as páginas de apresentação usam o ateliê escuro.
- É sempre a câmara que anda à volta do carro. O carro, a sala e as luzes ficam parados.
- No configurador, só o exterior tem volta completa. O interior e os detalhes são imagens paradas.

## Telemóvel
Não há versão para telemóvel. Em janelas estreitas aparece um aviso.

## Qualidade mínima
- A primeira imagem aparece logo e a volta completa vai carregando, com o progresso à vista.
- Tudo funciona com o teclado e respeita `prefers-reduced-motion`.
