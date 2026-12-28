# Fazenda na névoa

Mapa 3D low poly para andar pelo navegador. Modelos e luz feitos no Blender por script, exibidos com Three.js.

## Abrir

Abra `fazenda.html`: é o mapa inteiro em um arquivo só, para computador e celular. Precisa de internet para carregar o Three.js.

Para testar mudanças no código sem gerar esse arquivo, rode `python3 -m http.server 8000` nesta pasta e acesse <http://localhost:8000>.
Depois de mudar algo, gere o arquivo de novo com `python3 pagina_unica.py`.

## Pastas

| Onde | O que é |
|---|---|
| `index.html`, `src/main.js` | Página, controles, câmera, colisões e animações |
| `src/luz.js` | Material do mapa: cores da lua, dos lampiões e do fogo, vento nas plantas |
| `src/som.js` | Sons sintetizados (nenhum arquivo de áudio) |
| `modelos/` | Arquivos gerados: modelos, texturas, luz e dados do mapa |
| `blender/fazenda.blend` | Cena para abrir no Blender |
| `blender/*.py` | Scripts que geram tudo: `mapa.py` (planta e construções), `pecas.py` (móveis e objetos), `texturas.py`, `montar.py` (cálculo da luz) |

## Alterar o mapa

    pip install bpy pillow numpy
    blender/gerar.sh 8     # rascunho
    blender/gerar.sh 64    # qualidade final

Na planta, 24 pixels da imagem de referência equivalem a 1 metro, com a origem no centro.
O `gerar.sh` recria o `fazenda.blend`: mudanças feitas à mão no Blender não entram no mapa e são substituídas.
