# Arquitetura

## Stack
- Next.js (App Router), React, TypeScript
- Imagens feitas no Blender, desenhadas num canvas. Não há 3D ao vivo
- CSS simples, num só ficheiro. A interface é pequena e não precisa de mais
- Prisma e MySQL, Better Auth
- Stripe (teste), Vercel

É próxima da stack da LoveReality, para o esforço ir para os carros e para o produto.

## Pastas
O site está em `site/`. Os carros vêm de `data/carros.json`. As fontes dos dados estão em [DADOS.md](DADOS.md). Todos os carros têm página de apresentação. Um carro só tem configurador quando tem lá `volta`, `vistas`, `detalhes`, `interior`, `categorias` e `precoBase`.

    site/app/            páginas: entrada, `carros` (lista e apresentação) e `configurar`
    site/components/     menu, entrada, lista, configurador e a volta (useTurn)
    site/lib/            carros, escolhas, preços e contas da volta, com testes
    site/public/carros/  imagens de cada carro

Ficam para a fase 4: `lib/catalog` (regras e preços), `lib/server` (encomendas e Stripe) e `prisma`.

## Princípio
A configuração é só uma lista de ids de opções. As imagens, o preço e o resumo derivam dela.

## Dados
User, Model, OptionGroup, Option, OptionRule, Configuration (código, ids, total),
Order (cópia dos preços no momento da compra, estado), OrderEvent.

## Imagens de um carro
O carro, a sala e as luzes ficam parados e é a câmara que anda à volta, em até 144 posições. O GT3 RS usa todas. Assim a cena só se prepara uma vez. As ferramentas estão em `cars/shared/tools`.

As opções de cada carro estão em `data/carros.json`. Ver [CONFIGURADOR.md](CONFIGURADOR.md).

1. Configurador: `blender -b <carro>.blend -P options.py -- <script do ateliê> <pasta>/<carro> car=<carro> stage=near`, os pormenores e o interior em todas as opções; e outra vez com `stage=turn`, a volta. O `<script do ateliê>` é o `code/atelier.py` do carro; no GT3 RS, o `code/scenes.py`
2. Uma volta só, noutra sala ou com outra câmara: `blender -b <carro>.blend -P turntable.py -- <script do ateliê> <pasta> <passos> <amostras> <largura> <altura>`
3. Carro recortado, para todos os carros: o passo 2 com `0,22,36,108 room=cutout card`. Para o carro a rodar na entrada: `576 40 1440 810 88:145 room=cutout card`, noutra pasta
4. Entrada, o carro a rodar enquanto abre: o passo 2 sem `room`, com `864 128 1600 900 132:217 room=cutout card`
5. Perfil da página de apresentação: o passo 2 com `144 160 3200 1280 0 room=cutout profile`
6. Filmes: `blender -b <carro>.blend -P film.py -- <script do ateliê> <pasta>/<tipo> <tipo>`. Os tipos são `drive` (o arranque, 160 imagens, com um estilo por carro), `park` (o carro que chega, trava e pára nas marcas, a 60 imagens por segundo) e `clip` (o vídeo montado com cortes, também a 60; a montagem de cada carro está em `CUTS`, no `edit.py`)
7. Vistas: `blender -b <carro>.blend -P views.py -- <script do ateliê> <pasta> inside`, o que o condutor vê, com luz do dia; e outra vez com `photos:<vista>,<vista>`, as fotografias. O `cabin.py` põe os espelhos a mostrar o que está atrás e dá pelo à alcantara. A parte da volta que o interior mostra está em `SEEN`, no `views.py` e no `site/lib/cars.ts`, com os mesmos números
8. Medidas: `blender -b <carro>.blend -P blueprint.py -- <script do ateliê> <pasta>`, o carro em linhas brancas, sem perspetiva, de lado, de frente, de trás e de cima
9. Fumo do arranque, uma simulação igual para todos: `blender -b --factory-startup -P smoke.py -- <pasta>`
10. Túnel de vento (só o GT3 RS, para já): `tunnel.py` faz a imagem, a máscara e um corte do carro; `blender -b -P airflow.py -- <pasta> <pasta>/air.bin` calcula o caminho do ar; `pictures.py <carro> <site> tunnel=<pasta>` leva-os para o site. Sem o `-b`, o primeiro mostra a imagem a formar-se numa janela, numa cópia do ficheiro.
11. Converter para o site: `python pictures.py <nome> site/public/carros <tipo>=<pasta>`, com `config`, `cut`, `profile`, `card`, `nose`, `photos`, `views`, `lines`, `drive`, `park`, `enter` e `clip`. Os três últimos passam pelo `video.py`, que grava os vídeos com o Blender: transparentes nas marcas (WebM) e normais na página do carro (MP4). O `drive.json` do arranque vai para `arranque` em `data/carros.json`. Para o fumo: `python pictures.py smoke site/public <pasta>`

Os renders podem ser interrompidos: ao recomeçar, só se fazem as imagens que faltam.
