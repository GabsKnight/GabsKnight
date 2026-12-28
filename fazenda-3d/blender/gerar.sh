#!/bin/sh
# Refaz modelos, luz e texturas. Uso: blender/gerar.sh [amostras] (64 = qualidade final)
# Requer: pip install bpy pillow numpy  |  Node.js com npx
set -e; cd "$(dirname "$0")"; T=${TMPDIR:-/tmp}/fazenda; PY=${PY:-python3}
$PY montar.py "$T" "${1:-64}"; $PY texturas.py "$T"; $PY acabar.py "$T"
${GLTF:-npx -y @gltf-transform/cli@4.5.1} quantize "$T/bruto.glb" "$T/fazenda.glb" --quantize-position 16 --quantization-volume scene
mkdir -p ../modelos; cp "$T"/fazenda.glb "$T"/mapa.json "$T"/*.webp ../modelos/; cp "$T/fazenda.blend" .
$PY ../pagina_unica.py
