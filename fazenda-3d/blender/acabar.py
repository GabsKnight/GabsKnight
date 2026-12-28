"""Junta os três canais de luz assada em luz.webp e luzchao.webp (raiz quadrada, máximo 4)."""
import sys, numpy as np
from PIL import Image
O = sys.argv[1]; FAZENDA = len(sys.argv) < 3 or sys.argv[2] == 'fazenda'; Z = np.load(O + '/luz.npz'); GAN = {'r': 1.0, 'g': 1.0, 'b': 1.0}
for p in ('luz', 'luzchao'):
    a = np.stack([Z[p + c] * GAN[c] for c in 'rgb'], -1)
    if p == 'luzchao' and FAZENDA: # borda do mapa: luz constante, para o chão distante emendar
        n = a.shape[0]; g = np.abs(np.linspace(-34, 34, n)); e = np.clip((np.maximum(*np.meshgrid(g, g)) - 28) / 5, 0, 1)[..., None]; a = a * (1 - e) + np.array([.22, 0, 0]) * e
    if len(sys.argv) > 2 and sys.argv[2] in ('mata', 'aldeia') and p == 'luzchao': a[..., 0] = np.maximum(a[..., 0], .13) # sob os arbustos: escuro, mas não preto
    Image.fromarray((np.sqrt(np.clip(a / 4, 0, 1)) * 255 + .5).astype('uint8')).save(f'{O}/{p}.webp', quality=88, method=5)
