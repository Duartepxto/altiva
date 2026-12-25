# Estudo: o nosso NSX-R ao lado do real

O que foi medido, onde fomos buscar cada coisa e o que ainda é diferente. As fotografias foram vistas só no navegador: aqui ficam as ligações, não as imagens.

## Como foi feito
1. **Versão exata.** Honda NSX-R, código LA-NA2, 2002, mercado japonês, volante à direita, 6 velocidades, New Formula Red. Nada dos NSX de faróis escamoteáveis nem do NSX híbrido.
2. **Forma.** Calculámos a posição da câmara em nove fotografias do mesmo carro, a partir de pontos conhecidos. O erro mediano é de 1,4 píxeis em 1500. O modelo foi visto dessas mesmas câmaras, por cima das fotografias.
3. **Peça a peça.** Os contornos dos painéis, vidros, faróis, entradas de ar e asa foram traçados nas fotografias e projetados na superfície. Cada peça foi depois comparada de perto, por fora e por dentro.
4. **Verificações por programa.** Medidas, peças vazias, aberturas que deixem ver através do carro e texturas dentro do ficheiro.

## Medidas

| Medida | Oficial | Modelo | Diferença |
| --- | --- | --- | --- |
| Comprimento | 4430 mm | 4424 mm | −6 mm |
| Largura | 1810 mm | 1806 mm | −4 mm |
| Altura | 1160 mm | 1159 mm | −1 mm |
| Distância entre eixos | 2530 mm | 2530 mm | 0 |
| Via da frente | 1510 mm | 1510 mm | 0 |
| Via de trás | 1540 mm | 1540 mm | 0 |
| Pneus da frente | 215/40 R17 | 215/40 R17 | 0 |
| Pneus de trás | 255/40 R17 | 255/40 R17 | 0 |

A chapa de exposição, à frente, não conta para o comprimento.

## O que o estudo corrigiu

| Peça | Antes | Agora |
| --- | --- | --- |
| Capô | Vale arredondado entre o centro e os guarda-lamas | Vinco vivo, do para-brisas ao canto do farol, que continua para o nariz |
| Nariz | Curva suave por cima da matrícula | Aresta marcada de um canto ao outro |
| Entradas de ar da frente | Aberturas direitas e demasiado grandes | Mais baixas, com a prateleira vermelha inclinada por baixo |
| Janela da porta | Moldura preta larga à volta do vidro | O vidro vai até à borracha fina junto ao pilar. A faixa escura que se vê de lado é o forro, por trás do vidro |
| Tampa da mala | A borda descia a meio, com falhas pretas | Borda direita, à altura do topo dos farolins |
| Luz de travão | Barra toda acesa | Duas lâmpadas redondas por lado e a fila de LED da asa |
| Mostradores | Números quase brancos | Laranja, ponteiros amarelos e aros vermelhos |
| Símbolo Honda das jantes | Barra do H demasiado alta | Barra a meio |
| Motor | Tapado por uma chapa escura, por engano | Vê-se pela rede e pelo vidro de trás, como no real |
| Bancos | Nome RECARO ao contrário | Nome direito, concha de carbono e aramida, furos dos cintos |

## Versão 1.1: materiais e lentes
Nenhuma forma mudou. Tudo foi acertado a olho pelas mesmas fotografias.

| Peça | Antes | Agora |
| --- | --- | --- |
| Vermelho | Puxava para o laranja | Mais fundo, com um pouco de carmim |
| Verniz | Reflexos de espelho perfeito | Ondulação muito leve, como numa pintura a sério |
| Pele, bancos e tapete | Cinzentos e claros | Pretos e vermelho mais fundos, pele com vincos suaves |
| Faróis | Projetores azulados, refletor baço | Projetores neutros, refletor espelhado e pisca com profundidade |
| Farolins | Lente lisa | Estrias e pequenos prismas moldados na lente |

## O que ainda é diferente
- **Altura do tejadilho:** mantivemos a medida oficial. Nas fotografias o carro parece uns 20 mm mais baixo.
- **Pneus:** o carro das fotografias usa pneus mais recentes. Os nossos têm as inscrições do modelo de origem e um piso simplificado.
- **Reflexos:** as fotografias foram tiradas num estúdio branco. Na nossa galeria escura os vincos veem-se de outra maneira.
- **Costuras e pele:** forma e posição certas, mas sem rugas de uso.
- **O resto** está em [PENDENTES.md](../PENDENTES.md).

## Fontes

| Fonte | Para quê |
| --- | --- |
| [Honda, dossiê do NSX-R, maio de 2002](https://www.honda.co.jp/factbook/auto/nsx-r/200205/) | Medidas, materiais e equipamento |
| [Honda, comunicado em japonês](https://global.honda/jp/news/2002/4020523-nsx.html) | Versão, pesos e pneus |
| [Honda, comunicado em inglês](https://global.honda/en/newsroom/news/2002/4020523-nsx-eng.html) | Aerodinâmica e lista de alterações |
| [NSX-R vermelho, PistonHeads](https://www.pistonheads.com/buy/listing/19045821) | 44 fotografias de perto, por fora e por dentro |

## Repetir as verificações
```
blender -b cars/honda-nsx-r/nsx.blend -P cars/honda-nsx-r/code/check.py
```
