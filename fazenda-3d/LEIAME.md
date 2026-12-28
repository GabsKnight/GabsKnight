# Mapas 3D low poly

Mapas para andar pelo navegador, no celular ou no computador. Modelos e luz feitos no Blender por script, exibidos com Three.js.

- **Fazenda na névoa:** casa mobiliada, celeiro com oficina e ferraria, à noite.
- **Mineradora tomada:** cava a céu aberto com máquinas, corpos e zumbis, e uma mina escavada na parede norte.

## Abrir

Abra `mapas.html`: os dois mapas em um arquivo só. Precisa de internet para carregar o Three.js.

Para testar mudanças no código sem gerar esse arquivo, rode `python3 -m http.server 8000` nesta pasta e acesse <http://localhost:8000>.
Depois de mudar algo, gere o arquivo de novo com `python3 pagina_unica.py`.

## Modos e ajustes

**Configurações**: andar, voar (atravessa paredes e objetos) ou vista aérea; som.
**NPC**: uma aba por criatura, com a chave que mostra ou esconde. As criaturas ficam em `src/npcs.js`.

| Tecla | Ação |
|---|---|
| 1, 2, 3 | Andar, voar, vista aérea |
| 4 | Telhados ou cobertura da mina (voando ou na vista aérea) |
| 5, 6, 7 | Abre ou fecha Lugares, NPC, Configurações |
| 8 | Som |
| Z | Zumbis |
| M | Voltar à escolha de mapas |

## Pastas

| Onde | O que é |
|---|---|
| `index.html`, `src/main.js` | Página, menu, controles, câmera, colisões e animações |
| `src/mapas.js` | Um registro por mapa: textos, cores do céu e da luz, câmera aérea |
| `src/mina.js` | Zumbis e urubus da mineradora |
| `src/luz.js` | Material: cores da luz, vento nas plantas, rocha dos paredões |
| `src/som.js` | Sons sintetizados (nenhum arquivo de áudio) |
| `modelos/<mapa>/` | Arquivos gerados de cada mapa |
| `blender/*.blend` | Cenas para abrir no Blender |
| `blender/mapa.py`, `pecas.py`, `texturas.py` | Fazenda e móveis |
| `blender/mina.py`, `pecas_mina.py`, `texturas_mina.py` | Mineradora, máquinas, minérios e zumbis |

## Alterar um mapa

    pip install bpy pillow numpy scipy shapely
    blender/gerar.sh mina 8        # rascunho
    blender/gerar.sh mina 64       # qualidade final
    blender/gerar.sh fazenda 64

O `gerar.sh` recria o `.blend`: mudanças feitas à mão no Blender não entram no mapa e são substituídas.

## Incluir outro mapa

Crie o módulo em `blender/`, um registro em `src/mapas.js`, um botão `ir-<mapa>` com a capa em `index.html` e o nome na lista de `pagina_unica.py`.
