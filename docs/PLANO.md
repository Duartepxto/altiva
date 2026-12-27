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
- [x] Lista com os carros, filtros e comparação
- [x] Página de apresentação de cada carro
- [x] Configurador do GT3 RS, com a volta completa
- [x] Aspeto claro, com disposição própria
- [x] Abertura com o nome atrás do carro, arranque ao descer a página e logótipos originais
- [x] Entrada em que o carro roda ao abrir
- [x] Fundos claros, com a cor de cada carro só no nome
- [ ] Vídeo de cada carro, montado com cortes e luzes (página pronta, a renderizar)
- [ ] Interior visto do banco do condutor, com luz do dia (página pronta, a renderizar)
- [ ] Nove fotografias por carro, no salão claro (página pronta, a renderizar)
- [x] Ficha com o preço, barra sempre à mão e marcação de visita
- [x] Medidas no desenho do carro
- [x] Páginas em ecrã inteiro, com movimento ao descer
- [x] Zoom no configurador
- [ ] Imagens maiores, para o zoom ficar nítido (com o ambiente novo)
- [ ] Escolher o ambiente dos carros
- [ ] Escolher que imagens vão em cada sítio
- [ ] Ver e corrigir com o dono do projeto
- [ ] Configurador dos outros sete carros
- [x] Quatro cores de pintura no GT3 RS, com preço e resumo
- [ ] Mais quatro cores: amarelo, cinzento, verde e azul-noite
- [ ] Interior visto com cada cor de pintura
- [ ] Volta com 144 posições (a renderizar)
- [ ] Câmara a subir e a descer (nos últimos renders)
- [ ] Site publicado

Só para computador. No telemóvel aparece um aviso.

**Feito quando:** uma pessoa entra, escolhe um carro no catálogo, vê-o de todos os lados e muda a cor.

## Fase 4: personalização e encomenda
- [ ] Escolher o que se muda em cada carro: cores, linhas, um ou dois bancos
- [ ] Preços e regras, com testes
- [ ] Guardar, partilhar e encomendar, com pagamento de teste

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
- [ ] Página dos outros seis carros como a do GT3 RS: vídeo, entrada, interior e fotografias em qualidade final. As fotografias e os interiores que lá estão são ensaios mais pequenos, e a secção do vídeo só aparece quando o carro o tiver.
- [ ] Túnel de vento nos outros seis carros.
- [x] Site em ficheiros simples, para o GitHub Pages: `npm run pages`, em `site/`. O resultado vai para o ramo `gh-pages`, que é o que está em https://duartepxto.github.io/altiva/
- [ ] O som de cada carro na página dele (motor a trabalhar, arranque). Falta decidir como: só com um botão, nunca a tocar sozinho, e com gravações de licença livre ou nossas, registadas em `CREDITS.md`.
- [x] Trocar "Garagem 3D" por "Altiva" no ecrã do tablier, tirar o cinto do passageiro de dentro da guia e renderizar o interior outra vez.
- [ ] Quando o vídeo do GT3 RS acabar de renderizar: um ficheiro do Blender à parte, só para ver, com a chegada e o vídeo já animados (câmara, luzes e carro). O modelo original não muda.
- [x] Fumo do arranque mais real: nasce no pneu, espalha-se junto ao chão e desfaz-se, com o nome legível.
- [ ] No fim: fechar a contagem em `docs/HORAS.md` e pôr no README e no site uma nota curta com as horas de renderização, o número de imagens e o tempo do projeto.
