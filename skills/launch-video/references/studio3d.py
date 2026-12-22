"""Petit studio 3D : un objet bien éclairé, rendu image par image avec Blender. Installation : pip install bpy

    from studio3d import *
    start(1280, 720, samples=16); m = mat('#c9331a', rough=.35, coat=1)
    b = cylinder((0, 0, 0), .9, .3, m, bevel=.06); rig('rim'); camera((0, -5, .6), (0, 0, 0), lens=70)
    render('clips/bouton', 45, lambda p: turn(b, z=20 * p))       # p va de 0 à 1

    python studio3d.py demo.jpg                                   # un bouton sous deux lumières, pour vérifier

Coordonnées : x à droite, y vers le fond, z en haut. La caméra se met en y négatif."""
import math, os, sys, time
import bpy
from mathutils import Vector
D = bpy.data


def start(w=1280, h=720, samples=16, alpha=False):
    """samples : 8 à 16 pour une maquette ou un plan flou, 32 à 64 pour un plan tenu. Le débruitage est actif."""
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.samples, c.use_denoising, c.max_bounces = samples, True, 5
    r = s.render; r.resolution_x, r.resolution_y, r.film_transparent, r.use_persistent_data = w, h, alpha, True; r.image_settings.file_format = 'PNG' if alpha else 'JPEG'
    if alpha: r.image_settings.color_mode = 'RGBA'
    else: r.image_settings.quality = 95
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.world = D.worlds.new('w'); world('#000000', 0)
def world(color, strength): b = bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value = (*rgb(color), 1); b.inputs[1].default_value = strength
def rgb(c): c = c.lstrip('#'); return tuple((int(c[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def mat(color, rough=.4, metal=0, coat=0, glow=0, bump=0, scale=40, picture=None):
    """Matière. Métal : metal=1, rough=.2 à .35. Laque : coat=1. Papier, plâtre : rough=.9, bump=.1. picture = une image collée dessus (il faut des UV : card())."""
    m = D.materials.new('m'); N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; v = lambda k, x: setattr(b.inputs[k], 'default_value', x)
    v('Base Color', (*rgb(color), 1)); v('Roughness', rough); v('Metallic', metal); v('Coat Weight', coat)
    if glow: v('Emission Color', (*rgb(color), 1)); v('Emission Strength', glow)
    if picture: t = N.new('ShaderNodeTexImage'); t.image = D.images.load(os.path.abspath(picture)); L.new(t.outputs[0], b.inputs['Base Color'])
    if bump: t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 1.5; u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .01; L.new(t.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal'])
    return m


def _add(name, data, at): o = D.objects.new(name, data); bpy.context.collection.objects.link(o); o.location = at; return o
def _mesh(verts, faces, at, m, bevel=0, smooth=False):
    me = D.meshes.new('m'); me.from_pydata(verts, [], faces); me.materials.append(m); o = _add('o', me, at)   # maillage direct : bpy.ops devient très lent avec des centaines d'objets
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments, b.limit_method = bevel, 4, 'ANGLE'
    if smooth or bevel: me.shade_smooth(); o.modifiers.new('n', 'WEIGHTED_NORMAL').keep_sharp = True
    return o
def box(at, size, m, bevel=.02):
    a, b, c = (x / 2 for x in size); return _mesh([(-a, -b, -c), (a, -b, -c), (a, b, -c), (-a, b, -c), (-a, -b, c), (a, -b, c), (a, b, c), (-a, b, c)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], at, m, bevel)
def cylinder(at, r, depth, m, axis='y', bevel=.02, n=128):
    """axis = la direction vers laquelle regarde la face ronde : 'y' face à la caméra, 'z' posé à plat."""
    p = lambda a, d: {'y': (r * math.cos(a), d, r * math.sin(a)), 'z': (r * math.cos(a), r * math.sin(a), d), 'x': (d, r * math.cos(a), r * math.sin(a))}[axis]; A = [i / n * math.tau for i in range(n)]; h = depth / 2; o = _mesh([p(a, -h) for a in A] + [p(a, h) for a in A], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], at, m, bevel); o.data.validate(); import bmesh; q = bmesh.new(); q.from_mesh(o.data); bmesh.ops.recalc_face_normals(q, faces=q.faces); q.to_mesh(o.data); q.free(); return o
def card(at, w, h, m):
    """Un rectangle face à la caméra, avec des UV : photo, affiche, écran."""
    o = _mesh([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], at, m); u = o.data.uv_layers.new(); [setattr(u.data[i], 'uv', p) for i, p in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]; return o
def letters(s, at, size, depth, m, font=None, bevel=.01):
    c = D.curves.new('t', 'FONT'); c.body, c.size, c.extrude, c.bevel_depth, c.bevel_resolution, c.align_x, c.align_y = s, size, depth / 2, bevel, 3, 'CENTER', 'CENTER'
    if font: c.font = D.fonts.load(os.path.abspath(font))
    c.materials.append(m); o = _add('t', c, at); o.rotation_euler = (math.pi / 2, 0, 0); return o
def floor(m, z=-1, size=40): return _mesh([(-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0)], [(0, 1, 2, 3)], (0, 0, z), m)


def aim(o, to): o.rotation_euler = (Vector(to) - o.location).to_track_quat('-Z', 'Y').to_euler()
def light(at, to, power, w, h=None, color='#ffffff'): l = D.lights.new('l', 'AREA'); l.energy, l.color, l.shape, l.size, l.size_y = power, rgb(color), 'RECTANGLE', w, h or w; o = _add('l', l, at); aim(o, to); return o
def rig(kind='studio', k=1):
    """studio : grande lumière douce de côté + contour. rim : objet noir sur noir, seul le bord s'allume. day : soleil et ombre franche. Renvoie les lumières, pour les déplacer."""
    if kind == 'rim': return [light((-3.2, 2.2, 2.4), (0, 0, 0), 420 * k, .25, 3), light((3.4, 2.6, -.6), (0, 0, 0), 160 * k, .2, 3, '#ffb070')]
    if kind == 'day': s = D.lights.new('s', 'SUN'); s.energy, s.angle = 4 * k, .02; o = _add('s', s, (-4, -4, 5)); aim(o, (0, 0, 0)); world('#bcd4ff', .5 * k); return [o]
    world('#20242c', .25 * k); return [light((-3.5, -2.5, 3), (0, 0, 0), 380 * k, 2.6), light((3, 2.6, 1.8), (0, 0, 0), 300 * k, .4, 3), light((2.5, -3.5, -.5), (0, 0, 0), 30 * k, 3)]
def camera(at, to=(0, 0, 0), lens=50, fstop=None):
    """lens : 24 immense vu d'en bas, 50 neutre, 85 et plus pour un gros plan. fstop : 1.4 à 2.8 pour un fond flou."""
    c = D.cameras.new('c'); c.lens = lens; o = _add('c', c, at); aim(o, to); bpy.context.scene.camera = o
    if fstop: c.dof.use_dof, c.dof.aperture_fstop, c.dof.focus_distance = True, fstop, (Vector(to) - Vector(at)).length
    return o
def turn(o, x=0, y=0, z=0): o.rotation_euler = tuple(map(math.radians, (x, y, z)))


def still(path): s = bpy.context.scene; s.render.filepath = os.path.abspath(path); os.makedirs(os.path.dirname(s.render.filepath), exist_ok=True); bpy.ops.render.render(write_still=True)
def render(folder, n, move):
    """n images 0001.jpg (ou .png) dans folder. move(p) place tout pour l'avancée p, de 0 à 1. Reprend où il s'était arrêté."""
    ext = 'png' if bpy.context.scene.render.film_transparent else 'jpg'; t0, made = time.time(), 0
    for i in range(n):
        f = f'{folder}/{i + 1:04d}.{ext}'
        if os.path.exists(f): continue
        move(i / max(1, n - 1)); still(f); made += 1
        if made in (1, 5) or made % 20 == 0: print(f'{folder} {i + 1}/{n}, {(time.time() - t0) / made:.1f} s par image', flush=True)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'demo.jpg'
    for kind in ('rim', 'studio'):
        start(960, 540, 16); body = mat('#1a1a1c', .3, coat=1); red = mat('#d5281a', .28, coat=1); floor(mat('#0b0b0c', .35), -1.05)
        cylinder((0, .2, 0), 1, .5, body, bevel=.07); cylinder((0, -.1, 0), .74, .3, red, bevel=.09); letters('OK', (0, -.26, 0), .5, .03, mat('#f4efe6', .4)); rig(kind); camera((1.1, -5.2, -.35), (0, 0, 0), 62, 2.8); t = time.time(); still(out.replace('.', f'-{kind}.')); print(kind, f'{time.time() - t:.1f} s')
