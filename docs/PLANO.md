# Plano

A ordem é esta. Uma fase só começa quando a anterior estiver feita.

## Fase 1: carros
- [x] GT3 RS, Accord Tourer, NSX-R, S2000 CR
- [x] M2, M2 CS, M2 com peças M Performance e 296 GT3

**Feito quando:** os três estão no `main` com as imagens finais.

## Fase 2: arrumar o repositório
- [x] Uma pasta por carro, todas com a mesma forma
- [x] README com os carros e o que vem a seguir
- [x] Versões antigas no arquivo

**Feito quando:** qualquer pessoa encontra um carro em dois cliques e nenhuma ligação está partida.

## Fase 3: site do stand
Um site clássico, feito de imagens dos nossos carros: entrada, lista, apresentação de cada carro e configurador. A câmara anda à volta do carro com a qualidade dos renders, porque cada posição é um render. A primeira ideia, uma garagem toda em 3D, ficou guardada no ramo `feat/site-garage`.

- [x] Entrada com todos os carros
- [x] Lista com os carros e filtros
- [x] Página de apresentação de cada carro
- [x] Configurador do GT3 RS, com a volta completa
- [x] Aspeto claro, com disposição própria
- [x] Abertura com o nome atrás do carro, arranque ao descer a página e logótipos originais
- [x] Entrada em que o carro roda ao abrir
- [x] Fundos claros, com a cor de cada carro só no nome
- [x] Vídeo de cada carro, montado com cortes e luzes
- [x] Interior visto do banco do condutor, com luz do dia
- [x] Nove fotografias por carro, no salão claro
- [x] Ficha com o preço, barra sempre à mão e marcação de visita
- [x] Medidas no desenho do carro
- [x] Páginas em ecrã inteiro, com movimento ao descer
- [x] Zoom no configurador
- [ ] Imagens maiores, para o zoom ficar nítido (com o ambiente novo)
- [ ] Escolher o ambiente dos carros
- [ ] Escolher que imagens vão em cada sítio
- [ ] Ver e corrigir com o dono do projeto
- [x] Configurador dos outros seis carros
- [x] Cores de pintura, com preço e resumo: entre quatro e sete por carro
- [x] Jantes, pinças e bancos nos carros em que faz sentido
- [x] Interior visto com cada cor de pintura
- [x] Volta com 144 posições
- [ ] Câmara a subir e a descer (nos últimos renders)
- [x] Site publicado
- [x] Versão para telemóvel

Há uma versão mais simples para telemóvel, descrita em [DESIGN.md](DESIGN.md).

**Feito quando:** uma pessoa entra, escolhe um carro no catálogo, vê-o de todos os lados e muda a cor.

## Fase 4: personalização e encomenda
- [x] Escolher o que se muda em cada carro: cores, jantes, pinças e bancos, descrito em [CONFIGURADOR.md](CONFIGURADOR.md)
- [x] Preços e regras, com testes
- [x] Guardar e partilhar a configuração
- [ ] Encomendar, com pagamento de teste

**Feito quando:** um estranho configura um carro e encomenda-o sem ajuda, e o preço está sempre certo.

## Fase 5: README do site
- [ ] Ligação para o site, imagens da aplicação e como foi feita

## Fase 6: vender os modelos 3D
- [ ] Ver as regras de cada loja, incluindo o uso de marcas e emblemas reais
- [ ] Preparar o GT3 RS com os requisitos da loja
- [ ] Publicar o GT3 RS e, se correr bem, os outros

## Mais tarde
- Nissan Skyline R34, Mazda MX-5, Toyota Supra, Ferrari F40, Aston Martin DB11, Lamborghini
- [x] Túnel de vento na página do GT3 RS, no lugar da folha de desenho técnico: a imagem sai do Blender (`tunnel.py`), o caminho do ar é calculado à volta do corte do carro (`airflow.py`) e a página desenha o fumo ao vivo, em milhares de baforadas pequenas que seguem esse caminho, a imitar as fotografias do túnel da Porsche. Uma das correntes passa por baixo do carro. O modelo nunca vai para o browser. A página diz que é uma aproximação visual, sem valores reais de aerodinâmica.
- [x] Página dos outros seis carros como a do GT3 RS: vídeo, entrada, interior e fotografias em qualidade final.
- [x] Túnel de vento nos outros seis carros. Vai até à velocidade máxima do carro; sem um número confirmado, para nos 250 km/h.
- [x] Site em ficheiros simples, para o GitHub Pages: `npm run pages`, em `site/`. O resultado vai para o ramo `gh-pages`, que é o que está em https://duartepxto.github.io/altiva/
- [ ] O som de cada carro na página dele (motor a trabalhar, arranque). Falta decidir como: só com um botão, nunca a tocar sozinho, e com gravações de licença livre ou nossas, registadas em `CREDITS.md`.
- [x] Trocar "Garagem 3D" por "Altiva" no ecrã do tablier, tirar o cinto do passageiro de dentro da guia e renderizar o interior outra vez.
- [x] Um ficheiro do Blender à parte, só para ver, com a chegada e o vídeo do GT3 RS já animados (câmara, luzes e carro): `cars/porsche-911-gt3-rs/gt3rs-video.blend`, feito por `watch.py`. O modelo original não muda.
- [x] Fumo do arranque mais real: nasce no pneu, espalha-se junto ao chão e desfaz-se, com o nome legível.
- [x] No fim: fechar a contagem em `docs/HORAS.md` e pôr no README e no site uma nota curta com as horas de renderização, o número de imagens e o tempo do projeto.
