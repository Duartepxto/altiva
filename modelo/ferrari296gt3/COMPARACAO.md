# Comparação: o nosso Ferrari 296 GT3 ao lado do real

O que foi medido, onde fomos buscar cada coisa e o que ainda é diferente. As fotografias desta página foram vistas só no navegador: aqui ficam as ligações, não as imagens.

**[Estudo com fotografias reais ao lado do modelo](../estudo/ferrari296gt3/README.md)**: cinco vistas, da mesma câmara, com licença livre. Desvio médio entre 0,5 e 1,7 cm.

## Como foi feito
1. **Versão exata.** Ferrari 296 GT3 de competição, com a pintura vermelha e preta da apresentação de 2022, sem patrocínios de equipa. Não é o 296 GTB de estrada nem o 296 Challenge.
2. **Forma.** Calculámos a posição da câmara em doze fotografias. O erro médio de cada uma fica entre 1 e 4 milésimos da largura da imagem.
3. **Peça a peça.** Cada zona foi vista por cima da fotografia, da mesma câmara, e corrigida.
4. **Verificações por programa.** Medidas, peças vazias, aberturas que deixem ver através do carro, texturas dentro do ficheiro e exportação para a Web.

## Medidas

| Medida | Oficial | Modelo | Diferença |
| --- | --- | --- | --- |
| Distância entre eixos | 2660 mm | 2660 mm | 0 |
| Via da frente | 1726 mm | 1726 mm | 0 |
| Via de trás | 1710 mm | 1710 mm | 0 |
| Largura, sem espelhos | 2050 mm | 2060 mm | +10 mm |
| Pneus da frente, diâmetro | 680 mm | 680 mm | 0 |
| Pneus de trás, diâmetro | 710 mm | 710 mm | 0 |
| Comprimento | Não encontrado | 4766 mm | Medido nas fotografias |
| Altura, sem antenas | Não encontrado | 1173 mm | Medida nas fotografias |

## Pontos medidos
Marcámos 24 pontos em várias fotografias e calculámos onde estão no carro. Metade fica a menos de 9 mm do modelo e o pior a 40 mm. Aqui estão os principais, incluindo todos os que passam de 20 mm.

| Ponto | Distância ao modelo |
| --- | --- |
| Ponta da asa | menos de 1 mm |
| Ponta do farol | menos de 1 mm |
| Canto do farolim | menos de 1 mm |
| Escudo no guarda-lamas | 2 mm |
| Canto de cima do difusor | 2 mm |
| Bocal do combustível | 3 mm |
| Entrada de ar do capô | 6 mm |
| Canto de cima do para-brisas | 6 mm |
| Emblema do nariz | 11 mm |
| Espelho | 18 mm |
| Fecho do capô | 21 mm |
| Canto de dentro do farol | 25 mm |
| Cava da roda da frente | 32 mm |
| Centro da roda de trás | 34 mm. A via segue o valor oficial, não a fotografia |
| Ponteira do escape | 39 mm |
| Cava da roda de trás | 40 mm, o maior desvio |

## Vistas sobrepostas

| Vista | Fotografia | O que se vê |
| --- | --- | --- |
| Lado direito | L4 | Contorno, vidro, porta, rodas, asa e riscas coincidem |
| Frente a três quartos, de cima | L1 | Capô, louvres, faróis, vidro, saias e lâmina coincidem |
| Traseira a três quartos, de cima | L3 | Tampa do motor, asa, farolins, difusor e riscas coincidem |
| Frente a direito | P3 | Grelha, faróis, aletas, capô e lâmina coincidem |
| Frente, de longe | L2 | Coincide, com 2 a 3 cm de diferença nos fechos dos guarda-lamas |
| Lugar do condutor | F8 | Volante, ecrã, consola, gaiola e saídas de ar coincidem |

As ligações de cada fotografia estão em [medidas/refs.json](medidas/refs.json).

## O que a comparação corrigiu

| Peça | Antes | Agora |
| --- | --- | --- |
| Lâmina da frente | 2160 mm de largura | 2045 mm, como na fotografia de frente |
| Riscas de trás | Pares trocados | Traçadas de novo, uma a uma |
| Louvres dos guarda-lamas | Alturas estimadas | Quatro lâminas medidas em duas fotografias |
| Pentes do capô | Barras direitas | Com o degrau junto ao vidro |
| Grelhas da tampa do motor | Quase fechadas | Abertas para trás, com quatro lâminas |
| Emblema do nariz | Tapado pela pintura | À vista |
| Vias | 1716 e 1712 mm | 1726 e 1710 mm |
| Canto atrás das rodas de trás | Enrolado para dentro | Aresta vertical, com a ranhura preta funda |
| Suportes da asa | Lâmina cheia | Gancho fino |
| Cava da roda de trás, em baixo | Até 3 cm chegada à frente | Como na fotografia de lado |

## O que ainda é diferente
- **Cava da roda de trás e ponteira do escape:** até 4 cm num ponto.
- **Pintura:** no atelier de luz quente o vermelho fica mais alaranjado do que nas fotografias de estúdio.
- **Tecidos e cintos:** forma e cores certas, mas sem rugas nem marcas de uso.
- **O resto** está em [PENDENTES.md](PENDENTES.md).

## Fontes

| Fonte | Para quê |
| --- | --- |
| [Ficha técnica, newsauto.it](https://www.newsauto.it/scheda-tecnica/ferrari/ferrari-296-gt3-caratteristiche-tecniche/) | Medidas, rodas, pneus e travões |
| [Ferrari, 296 GT3](https://www.ferrari.com/en-EN/competizioni-gt/296-gt3) | Interior, volante, ecrã e segurança |
| [evo, apresentação do 296 GT3](https://www.evo.co.uk/ferrari/296-gtb/205049/ferrari-296-gt3-revealed-pictures) | Forma e pintura |
| [duPont Registry](https://www.dupontregistry.com/car/ferrari/296--gt3/2023/F171GT35016/572761) | Frente, traseira e vista de cima |
| [racecarsdirect 144876](https://racecarsdirect.com/Advert/Details/144876/new-ferrari-296-gt3) e [154477](https://racecarsdirect.com/Advert/Details/154477/ferrari-296-gt3) | Interior e pormenores |
| [Wikimedia Commons, Ferrari 296 GT3](https://commons.wikimedia.org/wiki/Category:Ferrari_296_GT3) | Traseira e frente |

## Repetir as verificações
```
blender -b modelo/ferrari296gt3/ferrari296gt3.blend -P modelo/ferrari296gt3/check.py
blender -b modelo/ferrari296gt3/ferrari296gt3.blend -P modelo/ferrari296gt3/medidas/distancias.py
```
