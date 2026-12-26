# Registo de versões

O que mudou em cada versão, da mais recente para a mais antiga. O site e cada carro têm a sua própria numeração. As versões do site são provisórias: o site não está acabado.

## Ainda sem versão

Já está no `main`, mas não tem etiqueta própria.

- **BMW M2 com peças M Performance:** modelo 1.0, feito a partir do M2, em Alpine White. Ver a [página do carro](cars/bmw-m2/M2-MPERFORMANCE.md).
- **BMW M2 e M2 CS:** corrigidos os reflexos tremidos da pintura.
- **Ferrari 296 GT3:** [estudo](cars/ferrari-296-gt3/study/README.md) ao lado de fotografias reais, com correções na traseira, nos suportes da asa e no interior.
- **Repositório:** uma pasta por carro, ferramentas partilhadas e versões antigas no arquivo.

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
