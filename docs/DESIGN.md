# Design

## Sensação
Silencioso, preciso, caro. O carro é o protagonista; a interface quase desaparece.

## Regras visuais
- Fundo quase preto, texto marfim, um só tom de destaque (champanhe).
- Muito espaço vazio. Poucas palavras. Sem caixas nem sombras desnecessárias.
- Uma letra de título com carácter e uma sem serifa neutra, ambas com licença livre.
- Controlos finos em baixo; o 3D ocupa o ecrã todo.
- Movimento lento e suave. Respeitar `prefers-reduced-motion`.

## Cena 3D
- Iluminação de estúdio com HDRI e painéis de luz que desenham linhas na carroçaria.
- Pintura com verniz (clearcoat) e variantes metálica, mate e pérola.
- Chão escuro com reflexo suave e sombra de contacto.
- Pós-processamento discreto: bloom leve e antialiasing.
- Câmaras: frente 3/4, perfil, traseira, jante, asa, interior. Cada categoria leva a câmara à peça.
- Cenários (fase 4): estúdio, estrada ao pôr do sol, pista à noite.

## Telemóvel
Desenhado desde o início: 3D em cima, opções numa folha em baixo.

## Qualidade mínima
- 60 fps num portátil comum e 30 fps num telemóvel médio.
- Ecrã de carregamento cuidado, com progresso real.
- Sem WebGL: mostrar imagens do carro e manter a encomenda a funcionar.
