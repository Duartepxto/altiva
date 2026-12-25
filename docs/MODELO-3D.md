# Modelos para a Web

Os carros são nossos. Os ficheiros do Blender têm mais de um milhão de triângulos cada e são demasiado pesados para o site, por isso cada carro precisa de uma versão leve.

## Requisitos
- GLB com menos de cerca de 15 MB depois de comprimido.
- Peças separadas e com nome: carroçaria, vidros, jantes, pinças, bancos, volante.
- Um material por zona que se possa mudar (pintura, couro, costuras).
- Interior separado, para carregar só quando for preciso.
- Luzes nos materiais `lit_*` ([como funcionam](LUZES.md)).
- O modelo original não muda: a versão leve é gerada a partir dele.
