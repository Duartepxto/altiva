# Configurador

Na primeira versão do site, as categorias e opções de cada carro estão em `data/carros.json`. Uma opção só se pode escolher quando tem `pronta`, ou seja, quando as imagens dela existem. O preço é a base do carro (`precoBase`) mais o `preco` de cada opção, em cêntimos. São todos fictícios.

O catálogo com as regras, para a fase 4, está em `data/catalogo.json`. Preços em cêntimos de euro, todos fictícios.

## Categorias
1. Pintura: base, especial, por amostra (cor livre)
2. Jantes: desenho e cor
3. Pinças de travão
4. Aero e carbono: asa, capot, tejadilho, espelhos
5. Autocolantes
6. Interior: cor, material, costuras
7. Bancos
8. Pacotes

## Regras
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
