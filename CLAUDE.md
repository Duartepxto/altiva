# Instruções para construir este projeto

Lê primeiro `docs/PRODUTO.md`, `docs/DESIGN.md` e `docs/PLANO.md`.

## Como trabalhar
- Uma fase de cada vez, pela ordem do plano. Não avances sem cumprir os critérios de "feito".
- Antes de programar uma fase, propõe o plano em poucas linhas e espera pelo meu OK.
- Pull requests pequenas. Marca as caixas em `docs/PLANO.md` quando terminares.
- Fala comigo em português de Portugal. Código e commits em inglês.

## Regras
- TypeScript estrito. Sem `any`.
- O catálogo vem de `data/catalogo.json` (mais tarde da base de dados). Nada de opções ou preços escritos nos componentes.
- O preço final é sempre calculado e validado no servidor.
- Stripe só em modo de teste. Nunca guardar chaves no repositório.
- O primeiro carro é um Porsche 911 GT3 RS (992) modelado por nós de raiz, só para portfólio: indicar no site que não há ligação à Porsche. Fotografias servem só de referência e não entram no repositório. Única exceção: as do estudo em `cars/porsche-911-gt3-rs/study`, só com licença livre, creditadas e com a matrícula desfocada.
- Cada recurso externo (modelo 3D, HDRI, som, textura) fica registado em `CREDITS.md` com autor e licença.
- Testes para o cálculo de preços e para as regras de compatibilidade.
- Se algo não estiver definido aqui, pergunta em vez de inventar.
