# Medidas

| Ficheiro | O que tem |
| --- | --- |
| `refs.json` | Ligações às fotografias. As imagens não estão aqui |
| `pts.json` | Pontos marcados em cada fotografia |
| `solve.py` | Calcula a posição das câmaras e dos pontos |
| `cams.json` | As doze câmaras calculadas |
| `pontos_resolvidos.txt` | Erro de cada câmara e posição de cada ponto, em metros |
| `cam.py` | Passa pontos do carro para a fotografia e o contrário |
| `vista_da_foto.py` | Mostra o modelo visto da câmara de uma fotografia |
| `distancias.py` | Distância de cada ponto ao modelo |
| `overlay.html` | Põe a fotografia e o modelo um por cima do outro. Precisa de um servidor local e das imagens feitas por `vista_da_foto.py` |

Eixos: metros, zero no eixo da frente, x cresce para a traseira, y para a direita do carro, z para cima.
