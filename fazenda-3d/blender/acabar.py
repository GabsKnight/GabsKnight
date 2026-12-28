"""Junta os três canais de luz assada em luz.webp e luzchao.webp (raiz quadrada, máximo 4)."""
import sys, numpy as np
from PIL import Image
O = sys.argv[1]; MINA = len(sys.argv) > 2 and sys.argv[2] == 'mina'; Z = np.load(O + '/luz.npz'); GAN = {'r': 1.0, 'g': 1.0, 'b': 1.0}
for p in ('luz', 'luzchao'):
    a = np.stack([Z[p + c] * GAN[c] for c in 'rgb'], -1)
    if p == 'luzchao' and not MINA: # borda do mapa: luz constante, para o chão distante emendar
        n = a.shape[0]; g = np.abs(np.linspace(-34, 34, n)); e = np.clip((np.maximum(*np.meshgrid(g, g)) - 28) / 5, 0, 1)[..., None]; a = a * (1 - e) + np.array([.22, 0, 0]) * e
    Image.fromarray((np.sqrt(np.clip(a / 4, 0, 1)) * 255 + .5).astype('uint8')).save(f'{O}/{p}.webp', quality=88, method=5)
