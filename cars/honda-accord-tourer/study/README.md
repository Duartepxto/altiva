# Estudo: o nosso Accord Tourer ao lado do real

O que foi medido, onde fomos buscar cada coisa e o que ainda é diferente. As fotografias foram vistas só no navegador: aqui ficam as ligações, não as imagens.

## Como foi feito
1. **Versão exata.** Accord Tourer europeu, facelift, 2.2 i-DTEC Executive, manual, volante à esquerda, preto com pele bege.
2. **Forma.** A silhueta do modelo foi posta por cima da vista lateral do catálogo, com a mesma escala e a mesma distância.
3. **Peça a peça.** Cada peça foi comparada com fotografias de perto de um carro de 2015 e corrigida até as formas baterem certo.
4. **Verificações por programa.** Medidas, peças vazias, aberturas que deixem ver através do carro, peças do interior a sair da chapa e texturas dentro do ficheiro.

## Medidas

| Medida | Oficial | Modelo | Diferença |
| --- | --- | --- | --- |
| Comprimento | 4750 mm | 4758 mm | +8 mm |
| Largura | 1840 mm | 1838 mm | −2 mm |
| Altura, com barras | 1470 mm | 1461 mm | −9 mm |
| Distância entre eixos | 2705 mm | 2705 mm | 0 |
| Pneus | 225/50 R17 | 225/50 R17 | 0 |

## Perfil

Diferença de altura entre a silhueta do catálogo e a do modelo, em 24 pontos ao longo do carro.

| Zona | Diferença |
| --- | --- |
| Metade dos pontos | até 7 mm |
| Capô | até 23 mm |
| Base do para-brisas | 23 a 30 mm, o modelo está mais alto |
| Frente do tejadilho | até 24 mm, o modelo está mais baixo |
| Tejadilho, a meio e atrás | até 16 mm |
| Ponta da traseira | 53 mm num ponto, onde a linha cai quase a pique |

**Como ler os números.** A imagem do catálogo tem uma definição de cerca de 4 mm por ponto e as alturas foram alinhadas pela mediana. Mostram se as proporções batem certo; não são medições de oficina.

## O que o estudo corrigiu

| Peça | Antes | Agora |
| --- | --- | --- |
| Faróis | Interior genérico | Projetor de xénon, máscara acetinada, guia de luz e janelas, como no catálogo |
| Maçanetas | Barra direita | Lâmina cromada com ponta, tampa separada atrás e canhão no lado do condutor |
| Pneus | Lisos | Quatro sulcos, blocos nos ombros e inscrições com a medida |
| Escovas e base do vidro | Tubos finos | Escovas planas, braços, banda preta e pontos |
| Barras do tejadilho | Finas e altas | Mais grossas, mais baixas e com junta |
| Consola do teto | Forma geral | Duas luzes com botão, porta-óculos, microfone e botões do teto |
| Bagageira | Caixa lisa | Piso em três partes, puxador, quatro argolas, laterais sobre as rodas, luz e soleira com duas chapas |
| Banco traseiro | Encostos altos, cintos soltos | Encostos baixos, laterais estofadas e cintos com fivela |
| Mostradores | Marcas vermelhas, copiadas do ES GT inglês | Fundo azul e marcas brancas, como no catálogo de 2014. Só a zona das rotações altas e os ponteiros são vermelhos |
| Manete das mudanças | Ponteira prateada grande, do ES GT | Punho preto e fino, anel prateado em baixo e tampa com o esquema |
| Para-brisas | Sem borda preta nos lados | Borda preta e pontos, também à volta do espelho |
| Altifalantes pequenos | Triângulo demasiado grande | Peça mais pequena, com o altifalante em baixo |
| Portas | Puxador só à frente | Puxador inteiro também atrás e painel escavado por trás dele |

## O que ainda é diferente
- **Manete:** foi feita pela fotografia do catálogo, que mostra um 2.2 i-DTEC Luxury. Falta confirmar no Executive.
- **Pala do teto, tapetes e bolsas:** forma geral, sem etiquetas.
- **Cores do interior:** o carro das fotografias de perto é preto por dentro. O bege foi acertado a olho por outros anúncios.
- **Equipamento do Executive:** o que falta confirmar no carro verdadeiro está em [PENDENTES.md](../PENDENTES.md).

## Fontes

| Fonte | Para quê |
| --- | --- |
| [Catálogo Honda Accord 2014, Espanha](https://autocatalogarchive.com/wp-content/uploads/2016/09/Honda-Accord-2014-ES.pdf) | Medidas, perfil, faróis, jantes, mostradores, manete e equipamento |
| [Catálogo Honda Accord 2013, Polónia](http://api-site.honda.pl/upload/second_hand_catalogues/1_2013_accord.pdf) | Versões e interior |
| [Dossiê de imprensa da Honda](https://hondanews.eu/gb/en/cars/media/pressreleases/3540/honda-accord-press-kit) | Alterações do facelift |
| [Accord 2.2 i-DTEC ES GT Tourer de 2015, Cars Stop](https://www.carsstop.co.uk/used/honda-accord-22-i-dtec-es-gt-tourer-euro-5-5dr-in-rochdale-lancashire/107349) | 80 fotografias de perto, por fora e por dentro |
| [Accord Tourer Executive preto, Setúbal](https://encontracarros.pt/anuncio/honda-accord-tourer-2-2-i-dtec-executive-preto-usado-setubal-sl4gdo) | A versão portuguesa |

## Repetir as verificações
```
blender -b cars/honda-accord-tourer/accord.blend -P cars/honda-accord-tourer/code/check.py
```
