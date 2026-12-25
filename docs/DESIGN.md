# Design

## Sensação
Silencioso, preciso, caro. O carro é o protagonista; a interface quase desaparece.

## Regras visuais
- Fundo quase preto, texto marfim, um só tom de destaque (champanhe).
- Muito espaço vazio. Poucas palavras. Sem caixas nem sombras desnecessárias.
- Uma letra de título com carácter e uma sem serifa neutra, ambas com licença livre.
- O carro ocupa quase todo o ecrã; as escolhas ficam numa coluna à direita.
- Movimento lento e suave. Respeitar `prefers-reduced-motion`.

## Organização do site
O site segue a organização do site da Porsche; o aspeto é nosso.

- **Topo:** menu à esquerda, marca ao centro, configurador à direita.
- **Entrada:** um carro grande, depois as marcas e um convite para o configurador.
- **Lista:** filtros à esquerda, carros por marca à direita, comparação de até três.
- **Apresentação:** imagem grande, barra que fica no topo, números, destaques, imagens, dados técnicos e outros carros.

## Configurador
A organização segue a lógica do configurador da Porsche; o aspeto é nosso, sem imagens, textos ou logótipos deles.

- À esquerda, o carro fica sempre à vista, com as miniaturas das vistas por baixo.
- À direita, as escolhas por categorias, que abrem uma de cada vez. Abrir uma categoria mostra essa parte do carro.
- No fim, o resumo com tudo o que se escolheu e um "Alterar" em cada linha, que volta à categoria.

## Imagens
- Tudo o que se vê dos carros são renders nossos, no mesmo ateliê e com a mesma luz.
- A entrada roda o carro com a roda do rato. Na lista, cada carro roda um pouco debaixo do rato.
- Na página do carro, só o exterior roda. O interior e os detalhes são imagens paradas.
- O carro roda a uma altura fixa.

## Telemóvel
Não há versão para telemóvel. Em janelas estreitas aparece um aviso.

## Qualidade mínima
- A primeira imagem aparece logo e a volta completa vai carregando, com o progresso à vista.
- Parado, o carro está sempre nítido.
- Tudo funciona com o teclado e respeita `prefers-reduced-motion`.
