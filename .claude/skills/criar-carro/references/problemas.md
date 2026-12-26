# Problemas já vistos

| O que se vê | Porquê | O que fazer |
| --- | --- | --- |
| Todas as medidas da superfície longe dos pontos, na mesma direção | As marcas têm outra origem | x = 0 na ponta da frente, z = 0 no chão |
| Alturas erradas vários centímetros, larguras certas | A distância da câmara não está fixa | Marcar o mesmo ponto dos dois lados |
| Uma fotografia piora todas as outras | É de outra versão, ou foi cortada fora do centro | Tirá-la e resolver outra vez |
| `BADCUT`, `BADPANEL` | O contorno coincide com arestas, ou a superfície dobra | Desviar o contorno 1 mm; ver `folds` |
| Rasgo num painel | Dobra na superfície | Espalhar os pontos antes de alisar |
| Peça que aparece como lâmina cheia | Contorno mal preenchido | `patch()` ou `sheet()` |
| Riscos de luz entre painéis | Falta a tira preta por trás da folga | Acrescentá-la |
| Vê-se o chão pela cava da roda | Falta a parede da cava | Fechá-la |
| Reflexo preto ou duplo no para-brisas | O vidro tem duas faces | O anel de luz do ateliê já fica invisível para reflexos; não o ligar |
| Os reflexos partem-se em manchas | Ondulação do verniz forte de mais | Baixar em `orange_peel` |
| O carro roda e a pinça também | A pinça não se chama `caliper_*` | Mudar o nome |
| A verificação fala de um erro já corrigido | O ficheiro é de antes da correção | `construir` e só depois `verificar` |
