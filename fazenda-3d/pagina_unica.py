"""Junta página, código, modelos e texturas em um só arquivo: fazenda.html (abre com dois cliques ou em qualquer hospedagem)."""
import base64, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ler = lambda f: open(f, encoding='utf8').read()
cod = '\n'.join('// ===== ' + f + ' =====\n' + re.sub(r"^import .* from '(\./.*|three.*)';\n", '', ler('src/' + f), flags=re.M).replace('export ', '') for f in ('luz.js', 'som.js', 'main.js'))
cod = "import * as THREE from 'three';\nimport { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';\n" + cod
assert '</script' not in cod
arq = '\n'.join(f'<script type="text/plain" id="arq-{n}">{base64.b64encode(open("modelos/" + n, "rb").read()).decode()}</script>' for n in ('mapa.json', 'texturas.webp', 'chao.webp', 'luzchao.webp', 'luz.webp', 'fazenda.glb'))
aviso = """<script>
// se a biblioteca 3D não carregar, avisa em vez de ficar parado
addEventListener('error', e => { const m = document.getElementById('msg'), g = document.getElementById('go'); if (g.hidden && m) { m.textContent = 'Não foi possível carregar o mapa. Verifique a internet e recarregue a página.'; document.getElementById('load').hidden = true } }, true);
</script>
"""
h = ler('index.html'); alvo = '<script type="module" src="src/main.js"></script>'; assert alvo in h
h = h.replace('<script type="importmap">', aviso + '<script type="importmap">').replace(alvo, arq + '\n<script type="module">\n' + cod + '\n</script>')
open('fazenda.html', 'w', encoding='utf8').write(h); print(len(h) // 1024, 'KB')
