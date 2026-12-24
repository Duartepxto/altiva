# Arquitetura

## Stack
- Next.js (App Router), React, TypeScript
- React Three Fiber, drei, postprocessing
- Zustand (estado da configuração)
- Tailwind e Framer Motion
- Prisma e MySQL, Better Auth
- Stripe (teste), Vercel

É próxima da stack da LoveReality, para o esforço ir para o 3D e para o produto.

## Pastas
    app/           páginas e rotas
    components/    interface
    scene/         tudo o que é 3D (câmaras, luzes, materiais, carro)
    lib/catalog/   tipos, regras e preços (lógica pura, com testes)
    lib/server/    encomendas, autenticação, Stripe
    prisma/        esquema e seed a partir de data/catalogo.json
    public/models/ GLB comprimido

## Princípio
A configuração é só uma lista de ids de opções. A cena 3D, o preço e o resumo derivam dela.

## Dados
User, Model, OptionGroup, Option, OptionRule, Configuration (código, ids, total),
Order (cópia dos preços no momento da compra, estado), OrderEvent.

## Desempenho 3D
GLB com compressão Draco ou Meshopt, texturas KTX2, carregar o interior só quando for preciso.
