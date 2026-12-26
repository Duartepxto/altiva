# Arquitetura

## Stack
- Next.js (App Router), React, TypeScript
- Imagens feitas no Blender, desenhadas num canvas. Não há 3D ao vivo
- CSS simples, num só ficheiro. A interface é pequena e não precisa de mais
- Prisma e MySQL, Better Auth
- Stripe (teste), Vercel

É próxima da stack da LoveReality, para o esforço ir para os carros e para o produto.

## Pastas
O site está em `site/`. Os carros vêm de `data/carros.json`. Todos os carros têm página de apresentação. Um carro só tem configurador quando tem lá `volta`, `vistas`, `detalhes`, `interior`, `categorias` e `precoBase`.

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
O carro, a sala e as luzes ficam parados e é a câmara que anda à volta, em até 144 posições. O GT3 RS usa 72 no site. Assim a cena só se prepara uma vez. As ferramentas estão em `cars/shared/tools`.

As cores prontas são as que têm `pronta` em `data/carros.json`.

1. Volta em cada cor: `blender -b <carro>.blend -P turntable.py -- <script do ateliê> <pasta>/<cor>/turn 144 40 1920 1080 0:144:1 room=showroom paint=<cor> show`
2. Detalhes e interior do GT3 RS: `blender -b gt3rs.blend -P cars/porsche-911-gt3-rs/code/closeups.py -- <pasta>/<cor>/close all 64 1920 1080 room=showroom paint=<cor>`
3. Carro recortado, para todos os carros: o passo 1 com `0,108`, e outra vez com `22:37`, sempre com `room=cutout card`. Os passos 22 a 36 são o carro a rodar na entrada
4. Movimento da página de apresentação: o passo 1 sem `room`, com `14:27:1 card`
5. Perfil da página de apresentação: o passo 1 com `144 160 3200 1280 0 room=cutout profile`
6. Rodas a girar: o passo 1 com `144 64 3200 1280 0:60 room=cutout spin=60 profile`. São 60 posições de uma volta, com a câmara do perfil. A pinça não gira. O fumo é uma simulação, igual para todos: `blender -b --factory-startup -P smoke.py -- <pasta> 60 40 1280 150`
7. Converter para o site: `python pictures.py <nome> site/public/carros show=<pasta> cut=<pasta> card=<pasta> profile=<imagem> wheels=<pasta> nose=<pasta>`. O `wheels` escreve o sítio das rodas, que vai para `rodas` em `data/carros.json`. Para o fumo: `python pictures.py smoke site/public <pasta>`
8. Imagens das páginas de apresentação: `python pictures.py pages site/public/carros`

Os renders podem ser interrompidos: ao recomeçar, só se fazem as imagens que faltam. A cor `azul` é a original e não precisa de `paint`.
