# Superfície da carroçaria

`code/surface.py` tem só números; as contas estão em `cars/shared/base/form.py`.

- `LINES` são linhas de carácter ao longo do carro, do centro de baixo ao centro de cima: chão, soleira, ponto mais largo, ombro, base e topo do vidro, tejadilho. Escrever em metros e apagar `scaled()`. Oito a doze linhas chegam.
- Nas pontas, as linhas ficam direitas; `NOSE` e `TAIL` puxam o perfil para trás conforme a altura.
- `ARCH_F` e `ARCH_R` são centro e raio das cavas, medidos na fotografia de lado.
- `details(v, f)` faz vincos ao longo da normal, com `crest()` e `normals()`. Só depois de a forma geral estar certa.

Ordem que resulta:
1. Perfil de lado: comprimento, altura, eixos, tejadilho.
2. Vista de cima e de frente: larguras. **A altura do capô mede-se de frente e a três quartos**, porque de lado os guarda-lamas tapam-no.
3. Três quartos: ombro, cavas, traseira.
4. Vincos.

Em cada volta: `construir`, sobrepor às fotografias, corrigir onde está pior.

```
blender -b cars/<slug>/<slug>.blend -P cars/shared/tools/compare.py -- cars/<slug>/medidas/cameras.json <saidas> <recorte,recorte> 16
python cars/shared/tools/overlay.py <saidas> <fotos> <recorte,recorte> <saidas>/folha.jpg
```

As folhas têm fotografias dentro: ficam na pasta das referências, nunca no repositório.

- **Dobras:** a superfície não pode voltar para trás sobre si. Linhas demasiado juntas ou cruzadas nas pontas são a causa habitual. Uma dobra de 3 mm chega para um corte falhar.
- **Medidas:** as pontas arredondadas comem cerca de 5 mm de cada lado; acertar com as linhas, não com escala.
- Ver com os reflexos: as luzes do pavilhão mostram ondas que o contorno não mostra.
