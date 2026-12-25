# Como fazemos um carro

Guia para modelar um carro de raiz, por código, no Blender. Nasceu do GT3 RS e serve para os próximos.

## Ordem de trabalho
1. **Confirmar o carro exato**: marca, modelo, versão, ano, carroçaria, caixa, cor e interior. Um carro parecido não serve (chegámos a fazer um GT3 em vez de um GT3 RS).
2. **Juntar referências**: medidas oficiais (comprimento, largura, altura, distância entre eixos, vias, pneus) e fotos de frente, lado, trás, três quartos, de cima e do interior. As fotos vêem-se no navegador e **não entram no repositório**.
3. **Medir nas fotos**: marcar os mesmos pontos em várias fotos e resolver as câmaras (`tools/solve_cameras.py`).
4. **Superfície exterior**: linhas de carácter em `surface.py`, comparadas com as fotos ainda sem detalhes.
5. **Painéis**: portas, capot, vidros e óticas cortados na superfície, com folgas reais.
6. **Aberturas**: cada abertura leva paredes, fundo e grelha.
7. **Rodas, luzes e detalhes**.
8. **Materiais e texturas**.
9. **Interior**.
10. **Verificar**, atualizar as imagens e enviar para o GitHub.

## Regras aprendidas
- **O perfil engana.** De lado, os guarda-lamas escondem o capot. A altura do capot mede-se na foto de frente e nas de três quartos.
- **Marcar o mesmo ponto dos dois lados do carro** (pontas da asa, espelhos). É o que fixa a distância da câmara; sem isso as alturas ficam erradas vários centímetros.
- **Nada de grelhas em textura**: usar `honeycomb()`, que modela a malha.
- **Nenhum buraco**: atrás de cada abertura há sempre `recess()` ou uma conduta fechada.
- **Cortar primeiro as cavas das rodas**, para os painéis acabarem no sítio certo.
- **Letreiros e emblemas decalcam-se** de uma imagem direita, não se escrevem com uma fonte parecida.
- **Peças personalizáveis separadas**: um objeto e um material por peça (jantes, pinças, bancos, pespontos, cintos, frisos).
- Pretos diferentes para plástico, couro, alcantara e borracha. Um preto único parece um painel sem textura.
- **Verniz:** uma ondulação muito fraca só no verniz (`orange_peel`) tira o ar de espelho de computador. Forte de mais parte os reflexos: confirmar sempre num grande plano.
- **Lentes:** prismas ou estrias moldados por dentro e fundo espelhado. Vermelho ou laranja liso parece plástico pintado.
- **Cores no fim, com a foto ao lado:** pretos do interior e luzes do painel ficam quase sempre claros de mais à primeira.
- Texturas geradas por código, repetíveis e guardadas dentro do ficheiro, com `Principled BSDF` simples para exportar bem para a Web.

## Ferramentas
| Ficheiro | Para que serve |
|---|---|
| `scripts/surface.py` | Superfície da carroçaria |
| `scripts/kit.py` | Cortes, tubos, grelhas, recessos, letras |
| `scripts/looks.py` | Materiais e texturas |
| `scripts/build.py` | Constrói o carro completo |
| `scripts/studio.py` | Estúdio e câmaras |
| `tools/solve_cameras.py` | Descobre as câmaras das fotos |
| `tools/measure.py` | Passa pontos da foto para o carro |
| `tools/compare.py` e `tools/overlay.py` | Sobrepõem o modelo às fotos |

Construir: `blender -b --factory-startup -P modelo/scripts/build.py -- saida.blend`. Acrescentar `exterior` no fim salta o interior e poupa tempo.

## Verificações antes de enviar
- Sobreposição com as fotos em pelo menos quatro ângulos.
- Medidas finais iguais às oficiais.
- Nenhum objeto vazio e nenhum corte falhado (`BADCUT`, `EMPTY`).
- Nenhuma abertura a deixar ver através do carro.
- Texturas guardadas no ficheiro e exportação para glTF a funcionar.
- O que não foi confirmado em fotos fica escrito em `PENDENTES.md`.
