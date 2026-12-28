# Mapas 3D low poly

Mapas para andar pelo navegador, no celular ou no computador. Modelos e luz feitos no Blender por script, exibidos com Three.js.

- **Fazenda na névoa:** casa mobiliada, celeiro com oficina e ferraria.
- **Mineradora tomada:** cava a céu aberto com máquinas, corpos e zumbis, e uma mina escavada na parede norte.
- **O mercador da estrada:** carruagem-loja puxada por um cavalo negro, numa estrada de terra no meio da mata, com o médico da peste no balcão.
- **Aldeia da deusa:** vila nórdica cercada de paliçada, com capela e cemitério, casa do alquimista, salão, quartel, depósito, cinco casas mobiliadas e uma Gaia de galhos na praça.

## Abrir

Abra `mapas.html`: todos os mapas em um arquivo só. Precisa de internet para carregar o Three.js.

Para testar mudanças no código sem gerar esse arquivo, rode `python3 -m http.server 8000` nesta pasta e acesse <http://localhost:8000>.
Depois de mudar algo, gere o arquivo de novo com `python3 pagina_unica.py`.

## Modos e ajustes

**Configurações**: andar, voar (atravessa paredes e objetos) ou vista aérea; horário (dia, tarde ou noite), névoa, chuva e som. Cada mapa começa com o seu clima; o que for escolhido ali vale para todos.
**NPC**: uma aba por criatura, com a chave que mostra ou esconde. As criaturas ficam em `src/npcs.js`.

| Tecla | Ação |
|---|---|
| 1, 2, 3 | Andar, voar, vista aérea |
| 4 | Telhados, cobertura da mina ou teto da carruagem (voando ou na vista aérea) |
| 5, 6, 7 | Abre ou fecha Lugares, NPC, Configurações |
| 8 | Som |
| 9, 0, N | Horário, chuva, névoa |
| Z, X, H | Zumbis, médico da peste, cavalo |
| M | Voltar à escolha de mapas |

## Pastas

| Onde | O que é |
|---|---|
| `index.html`, `src/main.js` | Página, menu, controles, câmera, colisões e animações |
| `src/mapas.js` | Um registro por mapa: textos, cores de cada horário, câmera aérea |
| `src/mina.js` | Zumbis e urubus da mineradora |
| `src/mata.js` | Mercador e cavalo: olhar, falas, carinho |
| `src/clima.js` | Dia, tarde e noite, névoa e chuva |
| `src/luz.js` | Material: cores da luz, vento nas plantas, rocha dos paredões |
| `src/som.js` | Sons sintetizados (nenhum arquivo de áudio) |
| `modelos/<mapa>/` | Arquivos gerados de cada mapa |
| `blender/*.blend` | Cenas para abrir no Blender |
| `blender/mapa.py`, `pecas.py`, `texturas.py` | Fazenda e móveis |
| `blender/mina.py`, `pecas_mina.py`, `texturas_mina.py` | Mineradora, máquinas, minérios e zumbis |
| `blender/mata.py`, `itens.py`, `figuras.py`, `cavalo.py`, `texturas_mata.py` | Estrada e carruagem, mercadorias, mercador e cavalo |
| `blender/aldeia.py`, `pecas_aldeia.py`, `deusa.py`, `texturas_aldeia.py` | Aldeia, móveis e objetos nórdicos, estátua |

## Alterar um mapa

    pip install bpy pillow numpy scipy shapely
    blender/gerar.sh mina 8        # rascunho
    blender/gerar.sh mina 64       # qualidade final
    blender/gerar.sh fazenda 64
    blender/gerar.sh mata 40
    blender/gerar.sh aldeia 24

O `gerar.sh` recria o `.blend`: mudanças feitas à mão no Blender não entram no mapa e são substituídas.

## Incluir outro mapa

Crie o módulo em `blender/`, um registro em `src/mapas.js`, um botão `ir-<mapa>` com a capa em `index.html` e o nome na lista de `pagina_unica.py`.
