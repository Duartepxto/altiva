# Configurador

Os sete carros têm configurador, em `/configurar/<carro>`. As opções de cada um estão em `data/carros.json`. O preço é a base do carro (`precoBase`) mais o `preco` de cada opção, em cêntimos. São todos fictícios.

## O que se pode mudar

Cada carro só tem as cores e o equipamento que o carro real teve, ou o mais perto disso que encontrámos. O que não se pode mudar aparece no resumo como equipamento de série.

| Carro | Pintura | Rodas | Interior |
|---|---|---|---|
| Porsche 911 GT3 RS | Azul, Branco, Preto, Guards Red, Racing Yellow, Python Green, GT Silver | Jantes: cinzento-escuro, preto, prata, Indigo. Pinças: amarelas, vermelhas, pretas | Baquets em carbono ou Sports Seats Plus. Pormenores em azul, prata ou vermelho |
| Ferrari 296 GT3 | Vermelho, Amarelo, Branco, Azul | Cinzento, preto, dourado | Só um |
| Honda S2000 CR | Berlina Black, Apex Blue Pearl, Grand Prix White, Rio Yellow Pearl | Só umas | Só um |
| BMW M2 CS | Velvet Blue, Black Sapphire, Brooklyn Grey, Portimao Blue | Só umas | Só um |
| Honda NSX-R | New Formula Red, Championship White, Berlina Black, Silverstone, Indy Yellow Pearl, Monte Carlo Blue, Midnight Pearl | Só umas | Recaro preto ou vermelho |
| BMW M2 M Performance | Alpine White, Black Sapphire, Brooklyn Grey, Zandvoort Blue, Toronto Red | M Performance douradas, ou as do M2 em Jet Black ou prata | Bancos desportivos em preto ou cognac, ou baquets M Carbon |
| Honda Accord Tourer | Crystal Black, White Orchid, Alabaster Silver, Graphite Luster, Carnelian Red, Cobalt Blue | Só umas | Pele bege ou preta |

### Fontes
- GT3 RS: [configurador da Porsche](https://configurator.porsche.com/en-WW/mode/model/992850). As cores são as do [911 GT3 da mesma geração](https://news.dupontregistry.com/porsche/911/2023-porsche-992-911-gt3-color-options). O azul é uma escolha nossa.
- 296 GT3: não há lista oficial. Cada equipa pinta o seu carro, por isso as cores e as jantes são escolhas nossas.
- S2000 CR: [comunicado da Honda](https://hondanews.com/en-US/releases/release-48fde2cd981e8e8c6dc4ff004c34be72-2008-honda-s2000-interior). O interior é igual em todas as cores.
- M2 CS: [comunicado da BMW](https://www.press.bmwgroup.com/global/article/detail/T0450299EN/the-new-bmw-m2-cs). Só se vende com estas jantes e estes bancos.
- NSX-R: [comunicado da Honda](https://global.honda/en/newsroom/news/2002/4020523-nsx-eng.html) e [catálogo da Gazoo](https://gazoo.com/catalog/maker/HONDA/NSX/199009/2003621/).
- M2 M Performance: [comunicado da BMW](https://www.press.bmwgroup.com/global/article/detail/T0442878EN/the-new-bmw-m2) e [cores de 2024](https://www.bmwblog.com/2024/05/02/new-colors-for-bmw-m2).
- Accord: [brochura inglesa de 2013](https://cache3.pakwheels.com/system/brochures/976/original/Honda-Accord-2013-UK.pdf). O vermelho e o azul eram por encomenda.

Os bancos Sports Seats Plus do GT3 RS foram modelados por nós (`cars/porsche-911-gt3-rs/code/sport_seats.py`). Os baquets M Carbon e as jantes do M2 vêm dos nossos outros dois BMW.

## Como as imagens se juntam

Fazer uma volta inteira ao carro para cada combinação daria centenas de voltas. Por isso cada carro tem uma volta por cor, e as rodas e o interior são camadas: só se faz a parte da imagem onde aparecem, e o site põe-nas por cima da cor escolhida. Por dentro é ao contrário: a imagem inteira é o interior, e a camada é a pintura que se vê de lá.

- `cars/shared/tools/choices.py` diz como o modelo muda em cada opção.
- `cars/shared/tools/options.py` faz as imagens e as máscaras. O ficheiro do Blender nunca é alterado.
- `cars/shared/tools/pictures.py` com `config=<pasta>` corta as camadas, leva-as para o site e escreve o lugar de cada uma em `data/camadas.json`.
- `site/lib/layers.ts` escolhe as imagens para o carro que está no ecrã.

Para juntar uma opção: escrevê-la em `choices.py` e em `data/carros.json` com o mesmo nome, e correr as duas ferramentas. Só se faz o que falta. Os testes confirmam que não falta nenhuma imagem e que cada opção muda mesmo o que se vê.

## Regras para a encomenda

O catálogo com as regras, para a fase 4, está em `data/catalogo.json`.

- Cada grupo tem `selecao`: `uma` (obrigatória) ou `varias`.
- `requer`: só disponível se a outra opção estiver escolhida.
- `exclui`: não pode coexistir.
- Se uma mudança invalidar outra opção, avisar e pedir confirmação antes de a retirar.
- Preço = base do modelo + soma das opções (o que um pacote inclui não se paga duas vezes).
- O servidor recalcula o preço e valida as regras antes de aceitar uma encomenda.

## Guardar
Para já, a configuração fica guardada só no navegador de quem a fez.

## Partilha
Cada configuração guardada tem um código curto (`/c/AB12CD`).
