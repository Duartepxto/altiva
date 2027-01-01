# Design

## Sensação
Claro, preciso, arrumado. O carro é o protagonista e a interface não compete com ele.

## Regras visuais
- Fundos claros e neutros em todo o site. A cor de cada carro (`tom` em `data/carros.json`) aparece só no nome dele, na barra de deslocamento e, muito suave, na faixa aberta da entrada.
- As imagens vão de um lado ao outro da janela. Cartões, só na lista de carros e nas amostras de cor.
- Um só tipo de letra, Archivo, com licença livre: estreito e pesado nos títulos, normal no texto. Os nomes atrás dos carros usam o mesmo, lisos, na cor do carro e parados.
- Quatro tamanhos de texto: enorme, grande, médio e normal (`--xl`, `--l`, `--m` e 1rem).
- Logótipos das marcas sempre os originais e nas cores deles.
- Símbolos de traço fino para uso, tração, motor e caixa, sempre com o nome ao lado.

## Páginas
- **Topo:** transparente por cima da primeira imagem. Esconde-se ao descer e volta, em branco, ao subir.
- **Entrada:** os sete carros do site lado a lado, de frente. O que se aponta abre: num só movimento roda até ficar meio de lado, sobe e cresce, e o nome escreve-se letra por letra. Depois, um ecrã por marca: o logótipo na parede e um carro que chega devagar, trava e pára à frente dele. Ao descer a página, esse arranca com calma e chega o seguinte. O filme corre sempre à velocidade de um carro verdadeiro, seja qual for o scroll.
- **Lista:** filtros com logótipos e símbolos, um cartão largo por carro.
- **Apresentação:** o nome do carro em letras lisas enormes, parado atrás dele. Ao descer a página, o carro arranca: as rodas motrizes patinam, sai fumo, a traseira baixa e ele vai-se embora, até só se ver a ponta de trás. Quando o carro começa a andar, a página começa a descer com ele, devagar e depois à velocidade normal. Cada carro arranca à sua maneira, e o Ferrari e o Porsche são os mais rápidos. A seguir vem:
  1. um vídeo de uns 10 segundos montado como os edits das redes sociais: cortes ao ritmo, sinais de luzes, clarões e uma barra de luz a correr pelo carro. Cada carro tem a sua montagem, com os mesmos truques. Nunca há mais de três clarões por segundo, começa sozinho e tem botão para parar. A página fica presa nele durante quase um ecrã de scroll e depois segue, sem esperar pelo fim;
  2. nove fotografias, como num stand: uma a encher a página, as outras pequenas em baixo. As que mostram o que distingue o carro dizem o que é. Carregar abre-as em ecrã inteiro, e carregar outra vez aproxima;
  3. a ficha: texto curto, preço e o que se pergunta primeiro (motor, caixa, lugares, cor). Só o GT3 RS tem preço; os outros dizem "Preço sob consulta";
  4. o interior visto do banco do condutor, com luz do dia. Arrasta-se para olhar e dois cliques aproximam;
  5. o túnel de vento: o carro de lado e linhas de fumo que lhe passam por cima, pela asa e por trás, sem princípio nem fim. Um botão deslizante muda a velocidade até à máxima do carro. A página diz que é uma aproximação visual. Para já só no GT3 RS, que tem as medidas na ficha; os outros mostram-nas ainda numa folha azul de desenho técnico;
  6. a volta completa, com as cores em bolinhas (só no GT3 RS).
- **Barra do carro:** das fotografias até ao fim, o nome, o preço, "Configurar" e "Marcar visita" ficam no topo. Não aparece durante o vídeo.
- **Marcar visita:** escolhe-se dia e hora, sem pedir dados. Fica guardada só no navegador, e a janela diz que ninguém a recebe.
- **Barra de deslocamento:** só a pega, sem fundo, na cor do que está ao lado.
- **Escolher o que configurar:** os sete carros em grande, uns por baixo dos outros.
- **Configurador:** cabe tudo num ecrã, sem descer a página. Em baixo, as partes do carro que se podem mudar (Pintura, Rodas e Interior), as escolhas de cada uma e o preço. As cores têm amostras; as jantes, as pinças e os bancos têm uma fotografia pequena. O que não se pode mudar só aparece no resumo.
- **Ver o carro no configurador:** "Por fora", "Pormenores" e "Por dentro" em cima. O mostrador redondo diz onde está a câmara e serve para a mover. Carregar no carro, ao centro, volta à vista inicial. A roda do rato aproxima até 1,8 vezes, o limite das imagens de hoje. Mudar a cor nunca muda a vista. Uma janela pequena mostra a outra distância: com a roda no ecrã vê-se nela o carro inteiro, já com a escolha feita, e carregar troca as duas.

## Imagens
- Tudo o que se vê dos carros são renders nossos. O configurador usa um estúdio claro, e as fotografias e o interior de cada página usam o mesmo salão, de dia. Só o vídeo tem noite.
- É sempre a câmara que anda à volta do carro. O carro, a sala e as luzes ficam parados.
- No configurador, só o exterior tem volta completa. O interior e os detalhes são imagens paradas.

## Telemóvel
Até 959 px de largura o site é o mesmo, mais simples e numa só coluna:
- **Início:** os sete carros seguem-se na mesma estrada. Arrasta-se o carro com o dedo, ou desce-se a página, e o seguinte vem até ao seu lugar; largado a meio, vai sozinho para o mais próximo. Em baixo estão os logótipos pela ordem dos carros, sem cor até chegar a vez de cada um. A seguir, o vídeo do GT3 RS e as suas cores (`Arrivals.tsx`). O filme `arrasto.mp4` tem as imagens à mesma distância umas das outras na estrada, e não no tempo (`lib/reel.ts`). O iPhone não mostra vídeo transparente, por isso o filme traz o recorte por baixo do carro e a página junta os dois (`lib/stacked.ts`).
- **Página do carro:** entrada, arranque, as nove fotografias todas à vista, o vídeo num ecrã preto com a luz do filme à volta, ficha e interior. O preço e "Configurar" ficam em baixo.
- **Configurador:** o carro em cima e todas as escolhas em baixo, sem ter de as procurar.
- **O que não tem:** o túnel de vento, a volta a 360° e o ecrã com os carros lado a lado.

Um telemóvel recebe metade das imagens de cada volta e um vídeo de cerca de 5 MB em vez do grande (`narrow()` em `useTurn.ts` e `video-p.mp4`).

## Qualidade mínima
- A primeira imagem aparece logo e a volta completa vai carregando, com o progresso à vista.
- Tudo funciona com o teclado e respeita `prefers-reduced-motion`.
