# Registo de versões

O que mudou em cada versão, da mais recente para a mais antiga. O site e cada carro têm a sua própria numeração. As versões do site são provisórias: o site não está acabado.

## [Site 0.8.2: arrastar os carros no telemóvel](https://github.com/Duartepxto/altiva/releases/tag/site-v0.8.2)

01-01-2027

- Na primeira página do telemóvel, o carro arrasta-se com o dedo até ao seu lugar, para os lados ou a descer a página. Largado a meio, acaba o caminho sozinho.
- Os carros pequenos de baixo deram lugar aos logótipos, pela ordem dos carros e sem cor até chegar a vez de cada um.

## [Site 0.8.1: os carros chegam também no telemóvel](https://github.com/Duartepxto/altiva/releases/tag/site-v0.8.1)

01-01-2027

- Na primeira página do telemóvel, a descer, cada carro sai pela frente e o seguinte chega por trás e trava, como no computador. Antes passavam de lado com o dedo.
- Há um ficheiro do Blender só para ver a chegada e o vídeo do GT3 RS, e a contagem final das horas está em `docs/HORAS.md`.

## [Site 0.8: configurador para todos e versão para telemóvel](https://github.com/Duartepxto/altiva/releases/tag/site-v0.8)

01-01-2027

- Os sete carros têm configurador, com cores reais de cada modelo e volta completa em 144 posições.
- Além da cor, mudam-se as jantes no GT3 RS, no Ferrari e no M2 M Performance, as pinças no GT3 RS e os bancos no GT3 RS, no M2 M Performance, no NSX-R e no Accord. Os bancos Sports Seats Plus do GT3 RS foram modelados por nós.
- O configurador mostra cada escolha de longe e de perto ao mesmo tempo. O que não se muda aparece no resumo como "De série".
- O site abre no telemóvel, numa versão mais simples: os carros passam com o dedo, o vídeo tem um ecrã próprio e as fotografias estão todas à vista. O túnel de vento e a volta a 360° da página do carro ficam só no computador.
- Os preços são fictícios.

## [Site 0.7: os sete carros completos](https://github.com/Duartepxto/altiva/releases/tag/site-v0.7)

29-12-2026

- As páginas do Ferrari 296 GT3, M2 CS, M2 M Performance, NSX-R, S2000 CR e Accord Tourer têm tudo o que a do GT3 RS tem: vídeo, entrada, arranque, nove fotografias, interior e túnel de vento, em qualidade final.
- Cada carro tem o seu vídeo, com ordem e luzes próprias.
- O túnel de vento vai até à velocidade máxima do carro. O Ferrari, o M2 M Performance, o NSX-R e o S2000 não têm um número oficial confirmado, por isso param nos 250 km/h.
- A comparação de carros saiu da lista.
- Só o GT3 RS tem configurador.

## [Site 0.6: na internet, com túnel de vento](https://github.com/Duartepxto/altiva/releases/tag/site-v0.6)

27-12-2026

- O site está na internet: https://duartepxto.github.io/altiva/
- Túnel de vento na página do GT3 RS: o fumo contorna o carro, por cima e por baixo, e a velocidade do ar escolhe-se até 296 km/h. É uma aproximação visual, sem valores de aerodinâmica.
- As medidas do GT3 RS passaram para a ficha, e a secção do carro seguinte saiu de todas as páginas.
- Vídeo do GT3 RS, interior com o ecrã corrigido e fumo do arranque refeito.
- Os outros seis carros ainda têm fotografias e interiores de ensaio, e não têm vídeo nem túnel.

## [Site 0.5: dados verificados e desenho técnico](https://github.com/Duartepxto/altiva/releases/tag/site-v0.5)

26-12-2026

- Os números e os textos dos carros foram verificados. As fontes, e o que ficou por confirmar, estão em `docs/DADOS.md`.
- As medidas passaram para uma folha azul de desenho técnico, com o carro em linhas, de lado, de frente, de trás e de cima. Tem também a largura entre rodas, os pneus, a distância ao chão, a viragem e a bagageira, quando há fonte.
- O fumo dos pneus foi refeito: rola junto ao chão e fica para trás.
- Na entrada, o preto passa de um nome para o outro e mostra quanto falta para o carro seguinte.
- Ferramentas novas para os vídeos: o carro chega a travar, a montagem é feita com as luzes e o vídeo acaba com o carro inteiro parado. Ao travar, a carroçaria já não desce para dentro dos pneus.
- O interior foi preparado para se poder olhar mais para trás, com espelhos que mostram o que está atrás.

**O que falta:**

- Faltam o vídeo com cortes, as nove fotografias e o interior visto do banco do condutor de cada carro, que ainda estão a ser renderizados. Por isso falham 7 dos 64 testes, um por carro.
- Os vídeos da chegada que estão nesta versão são os anteriores: a correção da travagem está na ferramenta, mas ainda não nas imagens.
- A volta do Accord na entrada está incompleta.
- Só o Porsche 911 GT3 RS tem configurador. O preço dele é inventado.
- O site não está publicado na internet e só foi feito para computador; no telemóvel aparece um aviso.

## [Site 0.4: página de stand e nome Altiva](https://github.com/Duartepxto/altiva/releases/tag/site-v0.4)

26-12-2026

- O projeto passou a chamar-se Altiva.
- Na entrada, os carros chegam devagar, param e saem para a frente, também ao subir a página.
- A página de cada carro passou a ser a de um stand: lugar para o vídeo e para nove fotografias, ficha com o preço, interior visto do banco do condutor e medidas no desenho.
- Uma barra no topo mantém à mão o nome, o preço e os botões. Pode marcar-se uma visita, que fica guardada só no navegador.
- O arranque e a chegada foram renderizados outra vez, com uma saída diferente para cada carro.
- O M2 normal saiu do site, que ficou com sete carros. O modelo continua no repositório.
- Página de direitos nova, em `LICENSE.md`.

**O que falta:**

- Os vídeos com cortes, as fotografias e os interiores ainda não estão nesta versão. As páginas estão prontas para eles, mas os testes que os procuram falham.
- A volta do Accord na entrada está incompleta.
- Só o Porsche 911 GT3 RS tem configurador. O preço dele é inventado.
- O site não está publicado na internet e só foi feito para computador; no telemóvel aparece um aviso.

## [Site 0.3: carros que arrancam ao descer a página](https://github.com/Duartepxto/altiva/releases/tag/site-v0.3)

26-12-2026

- Ao descer a página de um carro, ele arranca: as rodas rodam e os pneus deitam fumo, feito com uma simulação.
- Na entrada, o carro roda ao abrir e cada marca tem um ecrã com os carros a passar.
- Páginas a toda a largura, com o nome do carro atrás dele.
- Logótipos originais das marcas, na entrada e nos filtros da lista.
- Página nova para escolher o carro a configurar, e configurador com menos cartões.

**O que falta:**

- As imagens do arranque ainda não são as finais.
- Só o Porsche 911 GT3 RS tem configurador. O preço dele é inventado.
- O site não está publicado na internet e só foi feito para computador; no telemóvel aparece um aviso.

## [Site 0.2: aspeto claro e quatro cores](https://github.com/Duartepxto/altiva/releases/tag/site-v0.2)

26-12-2026

- Aspeto novo, claro e com disposição própria: um carro de cada vez na entrada e linhas largas na lista.
- A página de cada carro abre com ele de perfil, à frente do emblema da marca.
- O configurador do GT3 RS cabe num só ecrã e tem quatro cores de pintura, resumo com preço e zoom.
- Mudar a cor deixou de mudar a vista.

**O que falta:**

- As imagens ainda não têm tamanho para um zoom nítido.
- Só o Porsche 911 GT3 RS tem configurador. O preço dele é inventado.
- O site não está publicado na internet e só foi feito para computador; no telemóvel aparece um aviso.

## [Site 0.1: lista, página de cada carro e configurador](https://github.com/Duartepxto/altiva/releases/tag/site-v0.1)

25-12-2026

- Primeira versão do site feita com imagens dos nossos carros. Substitui a ideia de uma garagem toda em 3D, que ficou no ramo `feat/site-garage`.
- Entrada com os carros por marca e lista com os oito carros, filtros e comparação.
- Uma página de apresentação para cada carro.
- Configurador do Porsche 911 GT3 RS, com a volta completa por fora, imagens de pormenor e do interior, e resumo.

**O que falta:**

- Só o GT3 RS tem configurador, e com uma só cor.
- O site não está publicado na internet e só foi feito para computador; no telemóvel aparece um aviso.

## [BMW M2 com peças M Performance 1.0](https://github.com/Duartepxto/altiva/releases/tag/m2-mperformance-v1.0)

25-12-2026

- Primeira versão, feita a partir do nosso M2, em Alpine White. Ver a [página do carro](cars/bmw-m2/M2-MPERFORMANCE.md).

## [BMW M2 (G87) 1.1](https://github.com/Duartepxto/altiva/releases/tag/m2-v1.1)

25-12-2026

- Corrigidos os reflexos tremidos da pintura.

## [BMW M2 CS (G87) 1.1](https://github.com/Duartepxto/altiva/releases/tag/m2-cs-v1.1)

25-12-2026

- Corrigidos os reflexos tremidos da pintura.

## [Ferrari 296 GT3 (2022) 1.1](https://github.com/Duartepxto/altiva/releases/tag/ferrari296gt3-v1.1)

25-12-2026

- [Estudo](cars/ferrari-296-gt3/study/README.md) ao lado de fotografias reais, com correções na traseira, nos suportes da asa e no interior.

## [Ferrari 296 GT3 (2022) 1.0](https://github.com/Duartepxto/altiva/releases/tag/ferrari296gt3-v1.0)

25-12-2026

- Primeira versão do carro de corrida, com a pintura vermelha e preta da apresentação de 2022, sem patrocínios.
- Exterior, interior de corrida com gaiola, e luzes que ligam e desligam.
- Imagens, comparação com o carro real e lista de peças que se podem trocar.

**O que falta:**

- Não encontrámos o comprimento e a altura oficiais: foram medidos em fotografias.
- A largura tem 10 mm a mais do que a oficial.
- Portas, capô e tampa do motor não abrem, e o motor não está modelado.
- O estudo ao lado de fotografias reais, e as correções que trouxe, entraram depois no `main`, sem versão nova.

## [BMW M2 CS (G87) 1.0](https://github.com/Duartepxto/altiva/releases/tag/m2-cs-v1.0)

25-12-2026

- Feito a partir do nosso M2, com as peças próprias do CS. Pintura Velvet Blue e jantes Gold Bronze mate.
- Tampa da mala em bico de pato; tejadilho, difusor e espelhos em carbono; grelha aberta e lábio preto mate.
- Por dentro: baquets em carbono, consola em carbono e placas iluminadas nas portas.
- 41 imagens, luzes que ligam e desligam e comparação com o carro real.

**O que falta:**

- O comprimento tem 8 mm a menos do que a ficha da BMW.
- A cor foi acertada a olho por fotografias.
- Há uma ondulação nos reflexos da tampa da mala. Esta e outras falhas da pintura foram corrigidas depois, já no `main`, sem versão nova.

## [BMW M2 (G87) 1.0](https://github.com/Duartepxto/altiva/releases/tag/m2-v1.0)

25-12-2026

- M2 de série, com tração traseira, caixa automática e sem opções, em Sao Paulo Yellow.
- Exterior, interior e luzes que ligam e desligam.
- Imagens, comparação com o carro real e lista de peças que se podem trocar.
- Comprimento, largura e altura ficam a 2 ou 3 mm da ficha da BMW.

**O que falta:**

- A cor foi acertada a olho por fotografias.
- O interior foi comparado a olho e pode ter desvios de um ou dois centímetros.
- Portas, capô e mala não abrem, e o motor não está modelado.
- As falhas nos reflexos da pintura foram corrigidas depois, já no `main`, sem versão nova.

## [Porsche 911 GT3 RS (992) 1.0](https://github.com/Duartepxto/altiva/releases/tag/gt3rs-v1.0)

25-12-2026

- Modelo por fora e por dentro, com luzes que ligam e desligam.
- Estudo ao lado de quatro fotografias reais: desvio médio entre 1,3 e 2,2 cm nas peças marcadas. Corrigiu os suportes da asa, que estavam uns 8 cm demasiado juntos.
- Volante refeito e pintura azul nova, que muda de tom com a luz.
- Todas as imagens no mesmo estúdio.

**O que falta:**

- Os refletores de trás e os puxadores das portas estão 2 a 3 cm fora do sítio.
- O interior dos faróis e farolins, os pedais e o teto são aproximados.
- O azul foi acertado a olho.

## [Honda NSX-R (NA2, 2002) 1.1](https://github.com/Duartepxto/altiva/releases/tag/nsx-v1.1)

25-12-2026

- Nenhuma forma mudou: só materiais e lentes, acertados a olho por fotografias.
- Vermelho mais fundo e verniz com uma ondulação muito leve.
- Pele, bancos e tapete com tons mais fundos.
- Faróis com refletor espelhado e farolins com relevo na lente.
- Todas as imagens refeitas.

**O que falta:**

- Nas fotografias, o tejadilho parece uns 20 mm mais baixo do que a medida oficial, que foi a que usámos.
- Não confirmámos qual dos projetores do farol é o dos médios.
- Capô, portas e tampas não abrem.

## [Honda S2000 CR (2008) 1.1](https://github.com/Duartepxto/altiva/releases/tag/s2000-v1.1)

25-12-2026

- É a primeira versão com etiqueta. A 1.0 ficou só no histórico.
- Versão americana, em preto, com o tejadilho rígido e a asa do CR, por fora e por dentro, e com luzes que ligam e desligam.
- Da 1.0 para a 1.1 nenhuma forma mudou: preto mais fundo, farolins e faróis com mais profundidade, mostradores com cores mais fortes e tecidos mais escuros.
- Todas as imagens refeitas e comparação com o carro real.

**O que falta:**

- Os cantos da frente podem ter 1 a 2 cm a mais de cada lado.
- Os pneus de trás são 8 mm mais estreitos do que os reais.
- O motor e a bagageira por dentro não estão modelados. Capô, portas e mala não abrem.

## [Honda NSX-R (NA2, 2002) 1.0](https://github.com/Duartepxto/altiva/releases/tag/nsx-v1.0)

25-12-2026

- Primeira versão, em vermelho, com volante à direita: por fora, por dentro e a parte do motor que se vê pelo vidro.
- Comprimento, largura e altura ficam a 6 mm ou menos das medidas oficiais.
- Imagens, luzes que ligam e desligam e estudo do que foi medido.

**O que falta:**

- O vermelho puxava para o laranja. Foi corrigido na versão 1.1.
- Não confirmámos qual dos projetores do farol é o dos médios.
- Capô, portas e tampas não abrem.

## [Honda Accord Tourer (2014) 1.4](https://github.com/Duartepxto/altiva/releases/tag/accord-v1.4)

25-12-2026

- Por fora: faróis refeitos pelo catálogo, farolins com mais profundidade, maçanetas, pneus, escovas e barras do tejadilho.
- Mostradores azuis e manete como no catálogo de 2014.
- Por dentro: consola do teto, bagageira, bancos de trás, cintos e botões dos vidros.
- Médios, luzes de trás e travão que ligam e desligam.
- Estudo e imagens novas.

**O que falta:**

- Falta confirmar vários pormenores num carro Executive. As fotografias de perto são de um ES GT inglês.
- A altura até às barras é de 1461 mm; a oficial é de 1470 mm.

## [Honda Accord Tourer (2014) 1.3](https://github.com/Duartepxto/altiva/releases/tag/accord-v1.3)

24-12-2026

- Traseira mais larga em cima, medida em fotografias: vidro, portão e farolins.
- Tejadilho mais alto atrás e aileron novo. A altura passou de 1448 para 1467 mm (oficial: 1470 mm).
- Escova de trás no lado certo para um carro com volante à esquerda.
- Aro da grelha mais largo e reflexos mais limpos.

**O que falta:**

- Falta confirmar vários pormenores num carro Executive.
- A consola do teto e a bagageira têm só a forma geral.

## [Honda Accord Tourer (2014) 1.2](https://github.com/Duartepxto/altiva/releases/tag/accord-v1.2)

24-12-2026

- Carroçaria refeita a partir de fotografias de perto: arcos das rodas, vincos, faróis, farolins, grelha, espelhos, barras e jantes.
- Símbolos da Honda redesenhados.
- Interior refeito peça a peça: ecrã, mostradores, rádio, volante, consola, portas, cintos e encostos.

**O que falta:**

- A altura até às barras é de 1448 mm; a oficial é de 1470 mm.
- Falta confirmar vários pormenores num carro Executive.

## [Honda Accord Tourer (2014) 1.1](https://github.com/Duartepxto/altiva/releases/tag/accord-v1.1)

24-12-2026

- Primeira versão com etiqueta: exterior preto e interior bege com caixa manual.
- Imagens de estúdio, com a traseira e o interior.

**O que falta:**

- O rádio, a climatização, a bagageira e os bancos de trás são aproximados.
- O interior dos faróis e farolins é aproximado.
- A altura até às barras é de 1449 mm; a oficial é de 1470 mm.
