# Altiva

Um stand de luxo online com carros modelados por nós de raiz em 3D, que se veem de todos os lados.

Projeto de portfólio: a loja e os preços são fictícios e não há pagamentos a sério. Sem qualquer ligação às marcas dos carros.

**[Abrir o site](https://duartepxto.github.io/altiva/)** (melhor no computador; também há versão para telemóvel)

| Parte | Estado |
| --- | --- |
| Carros 3D | Seis carros, oito versões, por fora, por dentro e com luzes |
| Site | Entrada, lista de carros, página de cada carro e configurador, completos para os sete carros. Tem uma versão mais simples para telemóvel |

## O site

![Entrada do site](docs/site/entrada.jpg)

Escolhes o carro numa lista com filtros, e cada um tem a sua página: o carro arranca, a fumegar, quando desces, e a seguir vêm um vídeo, as fotografias, a ficha com o preço e as medidas, o interior visto do banco do condutor e um túnel de vento, onde escolhes a velocidade do ar. Podes marcar uma visita, que fica guardada só no teu computador. No configurador andas à volta do carro com a qualidade dos renders, mudas a cor e, conforme o carro, as jantes, as pinças e os bancos, vês tudo de longe e de perto, e tens o preço e o resumo. O que se pode mudar em cada carro está em [docs/CONFIGURADOR.md](docs/CONFIGURADOR.md).

| | |
| --- | --- |
| ![Configurador do GT3 RS](docs/site/configurador.jpg) | ![Lista de carros](docs/site/catalogo.jpg) |
| ![Página de apresentação](docs/site/carro.jpg) | ![Interior no configurador](docs/site/interior.jpg) |
| ![Os carros por marca](docs/site/marcas.jpg) | ![Túnel de vento do GT3 RS](docs/site/tunel.jpg) |

No telemóvel:

![Entrada, página do carro e configurador no telemóvel](docs/site/telemovel.jpg)

Ver no teu computador: `npm install` e `npm run dev` dentro da pasta [site](site), e abrir `http://localhost:3000`.

## Os carros

| | |
| --- | --- |
| [![Porsche 911 GT3 RS](cars/porsche-911-gt3-rs/images/atelier-front34.jpg)](cars/porsche-911-gt3-rs/README.md) **[Porsche 911 GT3 RS](cars/porsche-911-gt3-rs/README.md)** · 992 | [![Ferrari 296 GT3](cars/ferrari-296-gt3/images/atelier-front34.jpg)](cars/ferrari-296-gt3/README.md) **[Ferrari 296 GT3](cars/ferrari-296-gt3/README.md)** · 2022, corrida |
| [![BMW M2 CS](cars/bmw-m2/images/m2-cs/atelier-front34.jpg)](cars/bmw-m2/M2-CS.md) **[BMW M2 CS](cars/bmw-m2/M2-CS.md)** · G87, 2025 | [![BMW M2 M Performance](cars/bmw-m2/images/m2-mperformance/atelier-front34.jpg)](cars/bmw-m2/M2-MPERFORMANCE.md) **[BMW M2 M Performance](cars/bmw-m2/M2-MPERFORMANCE.md)** · G87, com as peças oficiais |
| [![BMW M2](cars/bmw-m2/images/m2/atelier-front34.jpg)](cars/bmw-m2/README.md) **[BMW M2](cars/bmw-m2/README.md)** · G87 | [![Honda NSX-R](cars/honda-nsx-r/images/atelier-front34.jpg)](cars/honda-nsx-r/README.md) **[Honda NSX-R](cars/honda-nsx-r/README.md)** · NA2, 2002 |
| [![Honda S2000 CR](cars/honda-s2000-cr/images/atelier-front34.jpg)](cars/honda-s2000-cr/README.md) **[Honda S2000 CR](cars/honda-s2000-cr/README.md)** · 2008 | [![Honda Accord Tourer](cars/honda-accord-tourer/images/atelier-front34.jpg)](cars/honda-accord-tourer/README.md) **[Honda Accord Tourer](cars/honda-accord-tourer/README.md)** · 2014 |

Cada página tem todas as imagens do carro, o ficheiro do Blender, a comparação com o real e o que falta confirmar.

## Quanto demorou

De 24 de dezembro de 2026 a 1 de janeiro de 2027: pelo menos 51 horas a renderizar, mais de 29 mil imagens e cerca de 27 horas de trabalho com o Claude. Como se contou está em [docs/HORAS.md](docs/HORAS.md).

## O que vem a seguir

1. **Encomenda de teste** no configurador, sem pagamentos a sério.
2. **Som de cada carro**, só com um botão.
3. **Venda dos modelos 3D** em lojas da especialidade, a começar pelo GT3 RS.
4. **Mais tarde:** mais carros: Nissan Skyline R34, Mazda MX-5, Toyota Supra, Ferrari F40, Aston Martin DB11 e um Lamborghini.

O pormenor de cada passo está no [plano](docs/PLANO.md).

## Onde está cada coisa

| Pasta | O que tem |
| --- | --- |
| [site](site) | O site do stand |
| [cars](cars) | Uma pasta por carro |
| [cars/shared](cars/shared) | Luzes e ferramentas usadas por todos os carros, e peças comuns para os carros novos |
| [.claude/skills/criar-carro](.claude/skills/criar-carro/SKILL.md) | A ferramenta que faz um carro novo, passo a passo |
| [docs](docs) | Produto, design, plano e método |
| [data](data) | Carros e cores do site, e catálogo do configurador |
| [archive](archive) | Versões antigas, só para consulta |

Dentro de cada carro: `README.md` é a página, o `.blend` é o modelo, `code` constrói-o, `images` tem as imagens e `study` a comparação com fotografias, quando existe.

## Documentos

- [Produto](docs/PRODUTO.md), [design](docs/DESIGN.md), [configurador](docs/CONFIGURADOR.md) e [arquitetura](docs/ARQUITETURA.md) do site
- [Como fazemos um carro](docs/METODO.md), [como funcionam as luzes](docs/LUZES.md) e [modelos para a Web](docs/MODELO-3D.md)
- [Regras do projeto](CLAUDE.md), [créditos](CREDITS.md) e [direitos](LICENSE.md)

## Direitos

Os modelos, as imagens, os vídeos e o código são nossos e não podem ser copiados, usados nem vendidos sem autorização escrita. Os nomes e logótipos dos carros pertencem às marcas. Ver [LICENSE.md](LICENSE.md).
