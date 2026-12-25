# Luzes que ligam e desligam

O Accord e o GT3 RS têm dois interruptores: médios (que acendem também as luzes de trás) e travão.

| Estado | `low_beam` | `brake` | O que acende |
| --- | --- | --- | --- |
| Desligado | 0 | 0 | Nada |
| Médios | 1 | 0 | Médios, luz de presença, farolins e, no Accord, a matrícula |
| Travão | 1 | 1 | O mesmo, com os farolins mais fortes e a terceira luz de travão |

## No Blender
Escolher o objeto `Light_switch`, por cima do capô, e mudar `low_beam` e `brake` em *Object Properties > Custom Properties*. Valores a meio também servem, por exemplo para uma animação.

- `modelo/accord/accord.blend` já traz os interruptores.
- No GT3 RS juntam-se ao ficheiro do ramo `feat/gt3rs-model` com um comando, que não mexe em mais nada:

```
blender -b modelo/gt3rs.blend -P modelo/lights.py -- install gt3rs
```

## Fotografias
```
blender -b modelo/accord/accord.blend -P modelo/lights.py -- render accord <pasta> all
```

## No site
Cada peça que acende tem um material só dela, com o nome a começar por `lit_` (`lit_headlight_projector`, `lit_tail_guide`…). Para ligar e desligar basta mudar a intensidade da emissão desses materiais. As forças de cada estado estão na tabela `CARS` de [lights.py](lights.py).

## Escolhas nossas, por confirmar
- **Accord:** que a barra clara do farol acende com os médios, e que partes do farolim são presença e travão.
- **GT3 RS:** a força de cada segmento do farol e do farolim. A terceira luz de travão são mesmo as duas barras ao centro da tampa do motor, como se vê em fotografias de um GT3 RS em pista, e só acende a parte do meio; a força é escolha nossa.
- Os médios têm o corte da circulação pela direita, a subir do lado da berma. Não medimos a posição do corte num carro real.
