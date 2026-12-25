# BMW M2 (G87): peças que se podem trocar

O modelo é o **M2 de série**. Esta página diz que peças estão separadas e o que as pode substituir. As do **M2 CS já estão modeladas** e montadas em `m2_cs.blend`, com os mesmos nomes de objeto (ver [COMPARACAO-CS.md](COMPARACAO-CS.md)). As **M Performance também**, em `m2_mperformance.blend` (ver [COMPARACAO-MP.md](COMPARACAO-MP.md)). As opções da BMW ainda **não estão modeladas**.

Cada peça é um objeto com nome próprio em `m2.blend`. `_L` e `_R` são os lados, `FL`, `FR`, `RL` e `RR` são as rodas. `*` quer dizer "todos os que começam assim".

## Por fora

| Peça | Objetos | Material | Trocas possíveis |
| --- | --- | --- | --- |
| Para-choques da frente | `front_bumper`, `tow_cover_front` | `paint` | Entradas de ar em carbono (M Performance) |
| Lábio da frente | `front_splitter` | `trim` | Preto mate (CS), carbono (M Performance) |
| Grelha | `kidney_*`, `name_grille_*` | `trim`, `black_satin`, `paint` | Grelha própria do CS |
| Entradas laterais | `duct_*` | `paint`, `trim`, `black_satin` | Carbono (M Performance) |
| Capô | `bonnet` | `paint` | |
| Tejadilho | `roof` | `paint` | Carbono (opção; de série no CS), teto de abrir (opção) |
| Aba do tejadilho | não existe no de série | | Preto brilhante (M Performance) |
| Tampa da mala | `boot_lid`, `name_boot_*`, `badge_rear_*` | `paint`, `trim`, `chrome` | Tampa em carbono com bico de pato (CS) |
| Aileron | `spoiler` | `paint` | Lábio ou asa em carbono (M Performance) |
| Para-choques de trás | `rear_bumper`, `bumper_pocket_*`, `reflector_*` | `paint` | |
| Difusor | `diffuser*` | `trim` | Carbono (CS e M Performance) |
| Escape | `exhaust_tip*`, `exhaust_silencer` | `tip`, `steel` | Preto mate (CS), titânio (M Performance) |
| Capas dos espelhos | `mirror_cap_*`, `mirror_shell_*` | `trim` | Carbono (CS e M Performance) |
| Embaladeiras | parte de `body_shell` | `paint` | Abas em carbono, que se acrescentam por fora (M Performance) |
| Antena | `aerial_fin` | `trim` | Capa em aramida (M Performance) |
| Jantes | `rim_*`, `spokes_*`, `wheel_*`, `nut_well_*` | `wheel`, `wheel_black`, `nut` | Bicolores ou prateadas (opção), forjadas dourado mate (CS), raios cruzados de 20/21 polegadas (M Performance) |
| Pinças | `caliper_*` | `caliper` | Travões de carbono-cerâmica com pinças vermelhas (opção do CS) |
| Discos | `brake_disc_*`, `brake_bell_*` | `disc`, `cast` | Carbono-cerâmica (opção do CS) |

O tejadilho, o capô, a tampa da mala e os para-choques usam o mesmo material `paint`. Para dar outra cor a um só, basta atribuir-lhe um material novo.

## Por dentro

| Peça | Objetos | Material | Trocas possíveis |
| --- | --- | --- | --- |
| Bancos da frente | `seat_*_L`, `seat_*_R` | `leather`, `badge_lit` | Bacquets M Carbon (opção; de série no CS), capas de encosto em carbono e Alcantara (M Performance) |
| Bancos de trás | `seat_*_rear_*`, `seat_rear_*` | `leather` | |
| Volante | `steering_wheel*`, `airbag_*`, `horn_badge_*`, `trim_wheel_*` | `wheel_leather`, `graphite` | Alcantara (opção; de série no CS), volante M Performance Pro |
| Patilhas | `shift_paddle_*` | `trim` | Carbono (M Performance) |
| Frisos do tablier | `trim_dash*` | `graphite` | Alumínio ou carbono (opção), carbono com Alcantara (M Performance) |
| Frisos da consola | `trim_console*`, `console_plate*` | `graphite` | Alumínio ou carbono (opção), consola toda em carbono (CS) |
| Frisos das portas | `trim_door_*` | `graphite` | Os mesmos do tablier |
| Forras das portas | `door_trim_*`, `door_pattern_*` | `leather`, `soft_plastic` | Forra iluminada com "CS" (CS) |
| Apoio de braço | `armrest_*` | `leather` | Alcantara (M Performance) |
| Costuras | todos os `*stitch*`, `*piping*` e `*quilt*` | `stitch` | Outra cor |
| Alavanca | `selector_*` | `wheel_leather`, `trim`, `red` | Caixa manual de 6 velocidades (opção) |
| Cintos | `belt_*` | `belt` | Cintos M (CS) |
| Soleiras | `sill_plate*` | `sill_plate` | "M2 CS" com contorno vermelho (CS), carbono (M Performance) |
| Forro do teto | `headliner*`, `pillar_lining_*` | `headliner` | |
| Ecrãs | `display_*`, `screen_*`, `gauge_*` | `screen_*` | Desenho próprio, troca-se à vontade |

## O que existe para trocar

### M2 CS (G87): modelado

Código em `cs_body.py`, `cs_wheels.py`, `cs_cabin.py` e `cs_looks.py`. Para construir: `blender -b --factory-startup -P build.py -- m2_cs.blend cs`.

| Peça | O que muda |
| --- | --- |
| Tampa da mala | Carbono, com bico de pato integrado |
| Tejadilho | Carbono à vista, de série |
| Difusor e capas dos espelhos | Carbono à vista |
| Lábio da frente | Preto mate |
| Grelha | Preta, própria do CS |
| Jantes | Forjadas, dois raios, dourado mate, 19 à frente e 20 atrás |
| Escape | Quatro ponteiras em preto mate |
| Altura | 8 mm mais baixo |
| Travões | M Compound com pinças vermelhas; carbono-cerâmica em opção |
| Interior | Bacquets M Carbon com "CS" iluminado, volante em Alcantara, frisos e consola em carbono, cintos M |
| Cores | Sapphire Black, Velvet Blue, M Brooklyn Grey e M Portimao Blue |

Fonte: [BMW, o novo M2 CS](https://newsroom.bmwgroup.com/global/the-new-bmw-m2-cs_20260723103708797/).

### M Performance Parts: modeladas, menos as assinaladas

Código em `mp_body.py`, `mp_wheels.py`, `mp_cabin.py` e `mp_looks.py`. Para construir: `blender -b --factory-startup -P build.py -- m2_mperformance.blend mp`.

| Zona | Peças |
| --- | --- |
| Frente | Lábio, entradas de ar e capas dos espelhos em carbono |
| Lados | Abas das embaladeiras e abas laterais, à frente e atrás, em carbono |
| Traseira | Asa e difusor em carbono; aba do tejadilho em preto brilhante. Lábio da mala: **por modelar** |
| Escape | Silenciador em titânio, cerca de 8 kg mais leve |
| Jantes | Raios cruzados, cinco parafusos, 20 à frente e 21 atrás, Frozen Gold Bronze. Em preto mate e as de porca central (raios em Y): **por modelar** |
| Suspensão | Molas reguláveis, até 10 mm mais baixo: **por modelar** |
| Interior | Volante Pro, patilhas e soleiras em carbono, frisos em carbono ou carbono com Alcantara, joelheiras e apoio de braço em Alcantara, capas de encosto |
| Pormenores | Fita de reboque, capa da antena em aramida |
| Track Kit | Asa em pescoço de cisne e suspensão regulável, só para tração traseira: **por modelar** |

Fontes: [BMW, M Performance Parts](https://newsroom.bmwgroup.com/global/exuding-pure-driving-pleasure-and-intense-racing-passion-the-bmw-m-performance-parts-for-the-new-bmw-m2), [BMWBLOG, março de 2023](https://www.bmwblog.com/2023/03/16/bmw-m2-with-m-performance-2023/) e, para o Track Kit, [BMW M](https://www.bmw-m.com/en/all-models/overview-m-and-m-performance/bmw-m2/2024/bmw-m2.html). Não confirmámos o catálogo e as referências atuais.

### Opções da BMW para o M2 normal
| Opção | Escolhas |
| --- | --- |
| Cores | Três lisas, cinco metalizadas e seis BMW Individual, segundo a BMW M. Nomes que encontrámos: Alpine White, Sao Paulo Yellow, Fire Red, M Portimao Blue, Skyscraper Grey, Black Sapphire, Java Green, Voodoo Blue, Grigio Telesto, Twilight Purple e Borusan Turkish Blue, além das foscas Frozen Pure Grey e Frozen Portimao Blue |
| Jantes 930 M | Preto (as do modelo), bicolor ou prateado |
| Tejadilho | Pintado (o do modelo) ou M carbono, cerca de 6 kg mais leve |
| Bancos | M Sport em Vernasca (os do modelo) ou bacquets M Carbon |
| Volante | Pele M (o do modelo) ou Alcantara |
| Frisos | Dark Graphite mate (os do modelo), alumínio ou carbono |
| Caixa | Automática de 8 (a do modelo) ou manual de 6 |

Fontes: [BMW, o novo M2](https://newsroom.bmwgroup.com/global/the-new-bmw-m2), [BMW M](https://www.bmw-m.com/en/all-models/overview-m-and-m-performance/bmw-m2/2024/bmw-m2.html), [BMWBLOG, cores de 2025](https://www.bmwblog.com/2024/09/03/2025-bmw-m2-new-colors-performance-upgrades/). As combinações possíveis mudam de país para país.

## Ordem que sugerimos
1. Cores, jantes bicolores e prateadas, tejadilho e frisos em carbono: quase só materiais.
2. M2 CS: feito.
3. M Performance: feito, menos o que está assinalado em cima.
