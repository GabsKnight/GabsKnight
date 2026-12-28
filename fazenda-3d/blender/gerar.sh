#!/bin/bash
# Gera um mapa: ./gerar.sh fazenda|mina|mata|aldeia [amostras]   (8 = rascunho, 64 = qualidade final)
# Requer: pip install bpy pillow numpy scipy shapely  |  Node.js com npx
set -e; cd "$(dirname "$0")"; M=${1:-fazenda}; T=${TMPDIR:-/tmp}/mapa-$M; PY=${PY:-python3}
if [ "$M" != fazenda ]; then MOD=$M; TEX=texturas_$M.py; else MOD=mapa; TEX=texturas.py; fi
$PY montar.py "$T" "${2:-64}" $MOD; $PY $TEX "$T"; $PY acabar.py "$T" "$M"
${GLTF:-npx -y @gltf-transform/cli@4.5.1} quantize "$T/bruto.glb" "$T/cena.glb" --quantize-position 16 --quantization-volume scene
mkdir -p ../modelos/$M; cp "$T"/cena.glb "$T"/mapa.json "$T"/*.webp ../modelos/$M/; cp "$T/$M.blend" .
$PY ../pagina_unica.py
