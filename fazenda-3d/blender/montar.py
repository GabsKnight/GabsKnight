"""python montar.py SAIDA [amostras] [mapa|mina|mata|aldeia]  — cria a cena, assa a luz e exporta bruto.glb, luz.npz e o .blend"""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from kit import *
import importlib, kit
from pecas import lamps
OUT = sys.argv[1]; SPP = int(sys.argv[2]) if len(sys.argv) > 2 else 0; os.makedirs(OUT, exist_ok=True)
mapa = importlib.import_module(sys.argv[3] if len(sys.argv) > 3 else 'mapa'); NOME = getattr(mapa, 'NOME', 'fazenda'); SOL = getattr(mapa, 'SOL', dict(energia=1.5, direcao=(.55, -.42, -1), ceu=.16))
D = mapa.build(); json.dump(D, open(OUT + '/mapa.json', 'w'), separators=(',', ':'), default=float)
for n, g in groups.items(): print(n, len(g.faces), 'faces', len(g.lines), 'linhas')
FIGURAS = getattr(mapa, 'FIGURAS', []); EXTRAS = getattr(mapa, 'EXTRAS', []); DENS = getattr(mapa, 'DENS', {}); BAKED = ['mapa', 'roof', *EXTRAS, *FIGURAS]; SIZE = int(os.environ.get('LUZ', getattr(mapa, 'LUZ', 2048)))   # figuras: recebem luz assada, mas não fazem sombra no cenário (podem ser escondidas)

def pack(gs):
    """cada face vira um retângulo no atlas de luz (prateleiras por altura)"""
    F = []
    for nome, g in gs:
        k_ = DENS.get(nome, 1) # menos detalhe de luz onde não faz falta
        for i, (p, *_ ) in enumerate(g.faces):
            e = p[1] - p[0]; L = np.linalg.norm(e); e = e / (L + 1e-9); n = np.cross(e, p[2] - p[1]); n /= np.linalg.norm(n) + 1e-9; f = np.cross(n, e); q = np.stack([(p - p[0]) @ e, (p - p[0]) @ f], 1); q = (q - q.min(0)) * k_; s = q.max(0)
            if s[1] > s[0]: q = np.stack([q[:, 1], s[0] - q[:, 0]], 1); s = s[::-1]
            F.append((g, i, q, s))
    dens = 40.0
    while True:
        I = [(max(1, math.ceil(s[0] * dens)), max(1, math.ceil(s[1] * dens))) for *_, s in F]; order = sorted(range(len(F)), key=lambda k: (-I[k][1], -I[k][0])); x = y = h = 0; pos = {}
        for k in order:
            w, hh = I[k][0] + 3, I[k][1] + 3
            if x + w > SIZE: x = 0; y += h; h = 0
            pos[k] = (x, y); x += w; h = max(h, hh)
        if y + h <= SIZE: break
        dens *= .96
    print('densidade da luz: %.1f px/m' % dens)
    for _, g in gs: g.lm = [None] * len(g.faces)
    for k, (g, i, q, s) in enumerate(F): g.lm[i] = (np.array(pos[k]) + 1.5 + q / np.maximum(s, 1e-6) * np.array(I[k])) / SIZE
pack([(n, groups[n]) for n in BAKED])

bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
B = lambda P: np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
mat = bpy.data.materials.new('fazenda'); mat.use_nodes = True; bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); bsdf.inputs['Base Color'].default_value = (.42, .42, .42, 1); bsdf.inputs['Roughness'].default_value = 1; bsdf.inputs['Specular IOR Level'].default_value = 0
inode = mat.node_tree.nodes.new('ShaderNodeTexImage'); mat.node_tree.nodes.active = inode
def mesh(name, faces, lm=None, m=mat):
    V, idx, uv, l2, col, k = [], [], [], [], [], 0
    for i, (p, u, c, la) in enumerate(faces):
        n = len(p); V.append(p); idx.append(tuple(range(k, k + n))); k += n; uv.append(u); col.append(np.tile([*c, la / 255], (n, 1))); l2.append(lm[i] if lm else np.zeros((n, 2)))
    me = bpy.data.meshes.new(name); me.from_pydata(B(np.concatenate(V)), [], idx); me.shade_flat()
    for nm, a in (('uv', uv), ('luz', l2)): me.uv_layers.new(name=nm).data.foreach_set('uv', np.concatenate(a).astype('f').ravel())
    ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.concatenate(col).astype('f').ravel()); me.color_attributes.active_color = ca
    me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
objs = {n: mesh(n, g.faces, getattr(g, 'lm', None)) for n, g in groups.items()}
def ink(name, L):
    me = bpy.data.meshes.new('ink_' + name); me.from_pydata(B(np.array(L).reshape(-1, 3)), [(2 * i, 2 * i + 1) for i in range(len(L))], []); o = bpy.data.objects.new('ink_' + name, me); sc.collection.objects.link(o); return o
inks = [ink(n, g.lines) for n, g in groups.items() if g.lines]
# terreno facetado
if hasattr(mapa, 'terreno'): tf = mapa.chao_f
else:
    nT = 64; rr = np.random.RandomState(4); g1 = np.linspace(-mapa.E, mapa.E, nT + 1); T = [[(x + (rr.uniform(-.28, .28) if 0 < i < nT else 0), z + (rr.uniform(-.28, .28) if 0 < j < nT else 0)) for j, z in enumerate(g1)] for i, x in enumerate(g1)]
    tv = [np.array([x, mapa.height(x, z) - .0, z]) for r in T for x, z in r]; tf = []
    def tri(a, b, c): p = np.array([a, b, c]); u = np.stack([(p[:, 0] + mapa.E) / (2 * mapa.E), 1 - (p[:, 2] + mapa.E) / (2 * mapa.E)], 1); t = 1 + rr.uniform(-.07, .07); tf.append((p, u, (.9 * t,) * 3, 0))
    for i in range(nT):
        for j in range(nT):
            a, b, c, d = (tv[(i + u) * (nT + 1) + j + v] for u, v in ((0, 0), (0, 1), (1, 0), (1, 1)))
            for t in (((a, b, c), (b, d, c)) if (i + j) % 2 else ((a, b, d), (a, d, c))): tri(*t)
objs['chao'] = mesh('chao', tf, [u for _, u, *_ in tf]); TERRA = ['chao']
if hasattr(mapa, 'terreno'): objs['chao_teto'] = mesh('chao_teto', mapa.teto_f, [u for _, u, *_ in mapa.teto_f]); TERRA.append('chao_teto')
for n in TERRA: objs[n].data.uv_layers['luz'].active_render = True

if SPP:
    ex = []
    arv = [(f'pinheiro{v}', x, mapa.height(x, z) - .1, z, s, r) for x, z, s, r, v in D['trees']] if 'trees' in D else [(D['repete'][n].get('n', n), *t) for n in mapa.extras_terreno()['extra'] for t in D['repete'][n]['l']]
    for nm, x, y, z, s, r in arv: o = bpy.data.objects.new('t', objs[nm].data); o.location = (x, -z, y); o.scale = (s,) * 3; o.rotation_euler.z = r; sc.collection.objects.link(o); ex.append(o)
    for n, o in objs.items(): o.hide_render = n not in ('mapa', 'roof', 'longe', *EXTRAS, *TERRA)
    for o in inks: o.hide_render = True
    # faces brilhantes não fazem sombra sobre as próprias lâmpadas: ficam invisíveis para a luz
    gm = bpy.data.materials.new('brilho'); gm.use_nodes = True; nt = gm.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(tr.outputs[0], out.inputs[0]); gi = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = gi
    for n in BAKED:
        me = objs[n].data; me.materials.append(gm); me.polygons.foreach_set('material_index', np.array([1 if (la in (GLOW, ELEC) and c.sum() > 1.6) else 0 for _, _, c, la in groups[n].faces], 'i'))
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.use_adaptive_sampling = False; cy.max_bounces = 3; cy.diffuse_bounces = 3; cy.sample_clamp_indirect = 3; cy.use_light_tree = True; sc.render.threads_mode = 'AUTO'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1)
    L = {'r': [], 'g': [], 'b': []}
    def add(k, d, loc): o = bpy.data.objects.new('L', d); o.location = (loc[0], -loc[2], loc[1]); sc.collection.objects.link(o); L[k].append(o); return o
    s = bpy.data.lights.new('lua', 'SUN'); s.energy = SOL['energia']; s.angle = .05; o = add('r', s, (0, 30, 0)); import mathutils; o.rotation_euler = mathutils.Vector(SOL['direcao'] if NOME == 'fazenda' else (SOL['direcao'][0], SOL['direcao'][1], -abs(SOL['direcao'][2]))).to_track_quat('-Z', 'Y').to_euler()
    for p, w, k, r in lamps: d = bpy.data.lights.new('l', 'POINT'); d.energy = w; d.shadow_soft_size = r; add(k, d, p)
    for p, t, w, h in kit.lights_win:
        d = bpy.data.lights.new('j', 'AREA'); d.shape = 'RECTANGLE'; d.size = w; d.size_y = h; d.energy = 16 * w * h; o = add('g', d, p); v = mathutils.Vector((t[0] - p[0], -(t[2] - p[2]), t[1] - p[1])); o.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler()
    sc.render.bake.use_pass_color = False; sc.render.bake.margin = 2; sc.render.bake.use_clear = True; sc.render.bake.margin_type = 'EXTEND'
    res = {}
    for part, names, size in (('luz', BAKED, SIZE), ('luzchao', TERRA, getattr(mapa, 'CHAO_LUZ', 1024))):
        if part not in os.environ.get('PARTES', 'luz luzchao').split(): continue   # PARTES=luz refaz só construções e figuras
        for ch in 'rgb':
            t = time.time(); im = bpy.data.images.new(part + ch, size, size, float_buffer=True, is_data=True); inode.image = im; gi.image = im; bg.inputs[1].default_value = SOL['ceu'] if ch == 'r' else 0
            for k in L:
                for o in L[k]: o.hide_render = k != ch
            for i, n in enumerate(names):
                for f in FIGURAS: objs[f].hide_render = n not in FIGURAS
                bpy.ops.object.select_all(action='DESELECT'); o = objs[n]; o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.uv_layers.active = o.data.uv_layers['luz']; sc.render.bake.use_clear = i == 0
                bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'})
            a = np.empty(size * size * 4, 'f'); im.pixels.foreach_get(a); res[part + ch] = a.reshape(size, size, 4)[::-1, :, 0].copy(); print('luz', part, ch, '%.0fs' % (time.time() - t), 'média %.3f p99 %.3f' % (a[::4].mean(), np.percentile(a[::4], 99)), flush=True)
    np.savez_compressed(OUT + '/luz.npz', **res)
    for o in ex: bpy.data.objects.remove(o)
    for n in BAKED: objs[n].data.polygons.foreach_set('material_index', np.zeros(len(objs[n].data.polygons), 'i')); objs[n].data.materials.pop()
    for o in objs.values(): o.hide_render = False
for o in objs.values(): o.data.uv_layers.active = o.data.uv_layers['uv']; o.data.uv_layers['uv'].active_render = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT + f'/{NOME}.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=OUT + '/bruto.glb', use_mesh_edges=True, export_materials='NONE', export_vertex_color='ACTIVE', export_normals=True, export_yup=True, export_apply=False)
print('pronto', os.path.getsize(OUT + '/bruto.glb') // 1024, 'KB')
