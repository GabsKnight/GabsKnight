"""Junta página, código, modelos e texturas em um só arquivo: mapas.html (abre com dois cliques ou em qualquer hospedagem)."""
import base64, gzip, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ler = lambda f: open(f, encoding='utf8').read()
cod = '\n'.join('// ===== ' + f + ' =====\n' + re.sub(r"^import .* from '(\./.*|three.*)';\n", '', ler('src/' + f), flags=re.M).replace('export ', '') for f in ('luz.js', 'som.js', 'mapas.js', 'mina.js', 'mata.js', 'npcs.js', 'clima.js', 'main.js'))
cod = "import * as THREE from 'three';\nimport { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';\n" + cod
assert '</script' not in cod
b64 = lambda b: base64.b64encode(b).decode()
def embutir(n):
    b = open('modelos/' + n, 'rb').read(); gz = not n.endswith('.webp')
    return f'<script type="text/plain" id="arq-{n}"{" data-gz=1" if gz else ""}>{b64(gzip.compress(b, 9, mtime=0) if gz else b)}</script>'
arq = '\n'.join(embutir(f'{m}/{n}') for m in ('fazenda', 'mina', 'mata', 'aldeia') for n in ('mapa.json', 'texturas.webp', 'chao.webp', 'luzchao.webp', 'luz.webp', 'cena.glb'))
aviso = """<script>
// se a biblioteca 3D não carregar, avisa em vez de ficar parado
addEventListener('error', e => { if (e.target.tagName && e.target.tagName !== 'SCRIPT') return; // fonte ou imagem que falta não impede o mapa
  const m = document.getElementById('msg'), g = document.getElementById('go'), n = document.getElementById('menu'); if (n.hidden && g.hidden && m) { document.getElementById('start').hidden = false; m.textContent = 'Não foi possível carregar o mapa. Verifique a internet e recarregue a página.'; document.getElementById('load').hidden = true } }, true);
</script>
"""
h = ler('index.html'); alvo = '<script type="module" src="src/main.js"></script>'; assert alvo in h
h = h.replace('<script type="importmap">', aviso + '<script type="importmap">').replace(alvo, arq + '\n<script type="module">\n' + cod + '\n</script>')
h = re.sub(r'src="modelos/(capa-\w+\.webp)"', lambda m: 'src="data:image/webp;base64,' + b64(open('modelos/' + m[1], 'rb').read()) + '"', h)
open('mapas.html', 'w', encoding='utf8').write(h); print(len(h) // 1024, 'KB')
