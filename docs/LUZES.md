# Luzes que ligam e desligam

Todos os carros têm dois interruptores: médios (que acendem também as luzes de trás) e travão.

| Estado | `low_beam` | `brake` | O que acende |
| --- | --- | --- | --- |
| Desligado | 0 | 0 | Nada |
| Médios | 1 | 0 | Médios, luz de presença, farolins e, no Accord e no M2, a matrícula |
| Travão | 1 | 1 | O mesmo, com os farolins mais fortes e a terceira luz de travão |

## No Blender
Escolher o objeto `Light_switch`, por cima do capô, e mudar `low_beam` e `brake` em *Object Properties > Custom Properties*. Valores a meio também servem, por exemplo para uma animação.

- Os ficheiros de todos os carros já trazem os interruptores.
- Se o GT3 RS for construído de novo, juntam-se com um comando:

```
blender -b cars/porsche-911-gt3-rs/gt3rs.blend -P cars/shared/lights.py -- install gt3rs
```

## Fotografias
```
blender -b cars/honda-accord-tourer/accord.blend -P cars/shared/lights.py -- render accord <pasta> all
blender -b cars/porsche-911-gt3-rs/gt3rs.blend -P cars/shared/lights.py -- render gt3rs <pasta> all
blender -b cars/honda-nsx-r/nsx.blend -P cars/shared/lights.py -- render nsx <pasta> all
blender -b cars/honda-s2000-cr/s2000.blend -P cars/honda-s2000-cr/code/night.py -- <pasta> all
blender -b cars/bmw-m2/m2.blend -P cars/bmw-m2/code/night.py -- <pasta> all
blender -b cars/bmw-m2/m2_cs.blend -P cars/bmw-m2/code/night.py -- <pasta> all
blender -b cars/bmw-m2/m2_mperformance.blend -P cars/bmw-m2/code/night.py -- <pasta> all
blender -b cars/ferrari-296-gt3/ferrari296gt3.blend -P cars/ferrari-296-gt3/code/night.py -- <pasta> all
```

## No site
Cada peça que acende tem um material só dela, com o nome a começar por `lit_` (`lit_headlight_projector`, `lit_tail_guide`…). Para ligar e desligar basta mudar a intensidade da emissão desses materiais. As forças de cada estado estão na tabela `CARS` de [lights.py](../cars/shared/lights.py).

## Escolhas nossas, por confirmar
- **Accord:** que a barra clara do farol acende com os médios, e que partes do farolim são presença e travão.
- **GT3 RS:** a força de cada segmento do farol e do farolim. A terceira luz de travão são mesmo as duas barras ao centro da tampa do motor, como se vê em fotografias de um GT3 RS em pista, e só acende a parte do meio; a força é escolha nossa.
- **NSX-R:** que o projetor de fora é o dos médios. A travar, acendem com força duas lâmpadas redondas por lado e a fila de LED da asa, como numa fotografia de um NSX-R real; a força da luz de presença é escolha nossa.
- **M2, M2 CS e M2 M Performance:** a força de cada luz. Os farolins usam a mesma linha vermelha para presença e travão, mais forte a travar.
- **296 GT3:** a luz de chuva, ao centro da traseira, acende com os médios, como na fotografia da apresentação. A barra de cima do farolim acende com os médios e fica mais forte a travar; a diferença entre os dois é escolha nossa.
- Os médios têm o corte da circulação pela direita, a subir do lado da berma. No NSX-R é ao contrário, porque o carro é japonês. Não medimos a posição do corte num carro real.
