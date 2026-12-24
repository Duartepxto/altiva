# Honda NSX-R (NA2, 2002): estado e passagem de testemunho

**Em pausa desde 24-12-2026**, até o Accord e o GT3 RS estarem terminados. Ainda não há modelo para ver: só a superfície da carroçaria.

## Feito
- Versão confirmada nos documentos da Honda de maio de 2002 (mercado japonês, volante à direita, 6 velocidades): 4430 x 1810 x 1160 mm, entre-eixos 2530, vias 1510/1540, pneus 215/40R17 e 255/40R17, jantes BBS brancas.
- Câmaras de 9 fotografias resolvidas (erro mediano 1,4 px). Fotografias: [anúncio 19045821 no PistonHeads](https://www.pistonheads.com/buy/listing/19045821), vistas só no navegador.
- `surface.py`: superfície principal. A silhueta foi sobreposta, a olho, às fotografias de frente, lado, traseira e três quartos.
- Contornos dos painéis traçados nas fotografias e projetados na superfície (portas, vidros, faróis, capô, entradas de ar, farolins, tampa, para-choques, asa).

As medidas, as câmaras, os contornos (`contornos.txt`) e os programas de medição estão na pasta de notas partilhada entre sessões, em `nsx-medidas/`. Não têm fotografias. Os programas têm caminhos para uma pasta temporária: corrigir antes de usar.

## Diferenças conhecidas na superfície
| Ponto | O que está modelado | O que falta |
|---|---|---|
| Altura do tejadilho | 1,160 m, a oficial | As fotografias dão cerca de 1,143 m; confirmar com outra fotografia de lado |
| Topo do guarda-lamas traseiro, junto ao farolim | Ainda baixo: três pontos do contorno do farolim falham a superfície | Subir as linhas 5 e 6 entre x 4,18 e 4,36 (na fotografia, z perto de 0,86) |
| Última alteração (guarda-lamas traseiro e para-brisas) | Feita, mas não voltou a ser sobreposta às fotografias | Repetir a sobreposição |

## Falta fazer
1. Painéis, vidros, faróis, farolins, asa, jantes, travões, escapes e difusor. O código do Accord (`kit.py`, `looks.py`, `studio.py`, `wheels.py`) serve de base.
2. Interior: bacquets Recaro, volante MOMO, consola prateada, manómetros, portas, alcatifa vermelha.
3. Comparação do modelo com as fotografias, escrita em `COMPARACAO.md`.
4. Verificações: furos, dimensões, texturas incluídas, glTF, ficheiro abaixo de 50 MB.
5. Renders finais, `README.md` e esta lista.

## Pedidos novos para quando se retomar
- Realismo máximo: comparar cada render de perto e peça a peça com fotografias reais. Atenção à forma dos bancos e encostos, cintos presos e passados como no carro, vidro que se veja que é vidro e com o tom certo, forro e pilares fechados sem chapa exterior visível por dentro, texturas e costuras à escala real.
- Renders finais na cena do atelier usada no GT3 RS (`modelo/scripts/scenes.py` em `origin/feat/gt3rs-model`), com vistas de trás e do habitáculo.

## Por confirmar
- Que partes do farolim acendem como presença e como travão.
- Posição exata da tampa do combustível (guarda-lamas traseiro esquerdo): vista, mas ainda não medida.
