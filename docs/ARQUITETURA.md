# Arquitetura

## Stack
- Next.js (App Router), React, TypeScript
- Imagens feitas no Blender, desenhadas num canvas. Não há 3D ao vivo
- CSS simples, num só ficheiro. A interface é pequena e não precisa de mais
- Prisma e MySQL, Better Auth
- Stripe (teste), Vercel

É próxima da stack da LoveReality, para o esforço ir para os carros e para o produto.

## Pastas
O site está em `site/`. Os carros vêm de `data/carros.json`. Todos os carros têm página de apresentação. Um carro só tem configurador quando tem lá `volta`, `vistas`, `detalhes`, `interior` e `categorias`.

    site/app/            páginas: entrada, `carros` (lista e apresentação) e `configurar`
    site/components/     menu, entrada, lista, destaques, configurador e a volta (useTurn)
    site/lib/            carros, escolhas e contas da volta, com testes
    site/public/carros/  imagens de cada carro

Ficam para a fase 4: `lib/catalog` (regras e preços), `lib/server` (encomendas e Stripe) e `prisma`.

## Princípio
A configuração é só uma lista de ids de opções. As imagens, o preço e o resumo derivam dela.

## Dados
User, Model, OptionGroup, Option, OptionRule, Configuration (código, ids, total),
Order (cópia dos preços no momento da compra, estado), OrderEvent.

## Imagens de um carro
O carro, a sala e as luzes ficam parados e é a câmara que anda à volta, em 144 posições. Assim a cena só se prepara uma vez, e cada imagem demora cerca de 6 segundos. Cada posição tem uma imagem leve, para quando a câmara se mexe, e uma nítida, para quando para.

1. Volta completa: `blender -b <carro>.blend -P cars/shared/tools/turntable.py -- <script do ateliê> <pasta> 144 48 2560 1440`
2. Catálogo: o mesmo, com outra pasta e a terminar em `144 80 1440 900 14:27:1 card`
3. Detalhes e interior do GT3 RS: `blender -b gt3rs.blend -P cars/porsche-911-gt3-rs/code/closeups.py -- <pasta> all 128 2560 1440`
4. Converter para o site: `python cars/shared/tools/pictures.py <nome> site/public/carros turn=<pasta> close=<pasta> card=<pasta>`
5. Imagens das páginas de apresentação, para todos os carros: `python cars/shared/tools/pictures.py pages site/public/carros`

O passo 1 pode ser interrompido: ao recomeçar, só faz as imagens que faltam.
