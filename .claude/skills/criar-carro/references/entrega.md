# Fim: imagens, comparação e documentos

1. **Imagens finais:** `carro.py imagens <slug> all atelier` (em segundo plano). Vistas só deste carro vão em `vistas`, no `carro.json`: `"nome": [[posição], [alvo], distância focal]`; as de dentro começam por `interior`.
2. **Comparação com fotografias novas**, que não serviram para modelar:
   - `medidas/estudo.json`: por fotografia, `size`, `camera`, `target`, `f`, `paint`, `wheel`, `caliper` e `marks` (nome da peça e centro, ou caixa esquerda, cima, direita, baixo). Marcar as **pontas** das peças. Exemplos em `cars/porsche-911-gt3-rs/study`.
   - `carro.py comparar <slug>` calcula os desvios em centímetros e escreve `medidas/comparacao.json`.
   - `study_sheet.py` faz a folha para ver. Só entra em `study` com fotografias de licença livre, com autor em `CREDITS.md` e matrícula desfocada.
3. **`README.md`** do carro, como os dos outros: por fora, por dentro, luzes, estudo, modelo e código.
4. **`PENDENTES.md`:** tudo o que não foi confirmado, o que ficou de fora e cada diferença aceite em `aceites`.
5. **`FONTES.md`** completo.
6. `verificar`, mostrar ao utilizador, esperar. Com a aprovação: `aprovar`, a linha do carro no `README.md` do repositório, commit, push e etiqueta `<slug>-v1.0`.

O site é outro trabalho: ver `docs/ARQUITETURA.md`.
