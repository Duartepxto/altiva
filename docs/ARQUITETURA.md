# Arquitetura

## Stack
- Next.js (App Router), React, TypeScript
- React Three Fiber, drei, postprocessing
- Zustand (cor escolhida, luzes, dentro ou fora do carro)
- CSS simples, num só ficheiro. A interface é pequena e não precisa de mais
- Prisma e MySQL, Better Auth
- Stripe (teste), Vercel

É próxima da stack da LoveReality, para o esforço ir para o 3D e para o produto.

## Pastas
O site está em `site/`. Os carros vêm de `data/carros.json`.

    site/app/            páginas: a garagem e uma por carro
    site/components/     interface por cima do 3D
    site/scene/          sala, carros, luzes, materiais e câmara
    site/lib/            carros, lugares na garagem e estado, com testes
    site/public/models/  carros leves, gerados por cars/shared/tools/web.py

Ficam para a fase 4: `lib/catalog` (regras e preços), `lib/server` (encomendas e Stripe) e `prisma`.

## Princípio
A configuração é só uma lista de ids de opções. A cena 3D, o preço e o resumo derivam dela.

## Dados
User, Model, OptionGroup, Option, OptionRule, Configuration (código, ids, total),
Order (cópia dos preços no momento da compra, estado), OrderEvent.

## Desempenho 3D
Cada carro tem duas versões, comprimidas com Draco e com texturas WebP:

- `hall`, com cerca de 200 mil triângulos, para se ver ao longe. Estão todas na garagem.
- `close`, com o modelo inteiro. Só se carrega quando se vai até ao carro e sai da memória depois.

Criar as duas: `blender -b carro.blend -P cars/shared/tools/web.py -- site/public/models <nome>`.
