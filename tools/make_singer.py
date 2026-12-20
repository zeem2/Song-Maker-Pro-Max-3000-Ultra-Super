"""Build "Johan", the Sing pad character, and export it to assets/singer.glb.

Run from the repo folder (Blender 4.x or newer):
    blender --background --python tools/make_singer.py
Optional, after a "--":
    --no-previews        skip the preview renders (tools/previews/*.png)
    --detail 1|2         mesh detail (2 = default, 1 = lighter)

Johan is one round, rubbery indigo ball with big shiny eyes. The mouth is a real hole
in the ball: fleshy lips roll inward into a wet cavity with two rows of teeth,
and a long, wet tongue sticks out over the lower lip and hangs down. Every mouth shape key moves the lips, teeth and tongue together.
Everything is built from code: tweak the numbers below and run it again.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

# ---------------------------------------------------------------- settings
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'singer.glb')
PREV = os.path.join(ROOT, 'tools', 'previews')
MAX_BYTES = 1.5 * 1024 * 1024
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PREVIEWS = '--no-previews' not in ARGS
DETAIL = int(ARGS[ARGS.index('--detail') + 1]) if '--detail' in ARGS else 2

# colors (sRGB hex). App theme: #ffd84a #ff6ec7 #a46bff #2ed3b7
SKIN = '#22237a'          # rubbery indigo
PINK, TEAL, YELLOW = '#ff6ec7', '#2ed3b7', '#ffd84a'
LIP_FLESH, GUM, THROAT = '#d0566e', '#a3304a', '#2a070f'
TONGUE_TIP, TONGUE_BACK = '#ff7a9c', '#c2405f'
TONGUE_LEN, TONGUE_W = 0.62, 0.37   # how far the tongue hangs below the lip, and how wide it is
TOOTH = '#f2ecdc'

C = Vector((0, 0, 1.1))   # center of the ball (radius 1)
R = 1.0
MOUTH_PITCH = -0.30       # mouth center, radians below the "equator"
EYE_YAW, EYE_PITCH, EYE_R, LID_R = 0.33, 0.40, 0.24, 0.275
LID_OPEN, LID_SHUT = 52, -70   # eyelid edge, degrees above "straight ahead"

# mouth shapes: (half width, half height, jaw drop, smile), radians on the ball
MOUTHS = {
    'Basis':        (0.30, 0.03, 0.00, 0.06),
    'mouth_ooh':    (0.12, 0.13, -0.02, 0.00),
    'mouth_oh':     (0.19, 0.22, -0.05, 0.01),
    'mouth_aah':    (0.33, 0.34, -0.10, 0.03),
    'mouth_eh':     (0.37, 0.20, -0.05, 0.05),
    'mouth_ee':     (0.41, 0.10, -0.02, 0.07),
    'mouth_closed': (0.30, 0.004, 0.00, 0.06),
}
FAR = 1.0                 # past this angle from the mouth, the ball does not move

# ---------------------------------------------------------------- helpers
def lin(hex_):
    """sRGB hex -> linear RGBA (Blender colors are linear)."""
    h = hex_.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1,)

def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))

def mat(name, hex_, rough=0.5, emit=0.0, coat=0.0, two_sided=False, vcol=False):
    m = bpy.data.materials.new(name)
    if hasattr(m, 'use_nodes'):
        try: m.use_nodes = True
        except Exception: pass
    m.diffuse_color = lin(hex_)
    m.use_backface_culling = not two_sided
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = lin(hex_)
    p.inputs['Roughness'].default_value = rough
    if coat:   # a shiny coat on top: rubber, wet tongue, enamel
        p.inputs['Coat Weight'].default_value = coat
        p.inputs['Coat Roughness'].default_value = 0.15
    if emit:
        p.inputs['Emission Color'].default_value = lin(hex_)
        p.inputs['Emission Strength'].default_value = emit
    if vcol:   # color comes from the mesh's "Col" attribute (skin -> lips -> throat)
        n = nt.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'Col'
        nt.links.new(n.outputs['Color'], p.inputs['Base Color'])
    return m

def ball_dir(a, b):
    """Direction from the ball's center for a point (a right, b up) radians away from the mouth center."""
    m = Vector((0, -math.cos(MOUTH_PITCH), math.sin(MOUTH_PITCH)))
    up = (Vector((0, 0, 1)) - m * m.z).normalized()
    x = Vector((1, 0, 0))
    rho = math.hypot(a, b)
    if rho < 1e-9: return m
    return math.cos(rho) * m + math.sin(rho) * (a * x + b * up) / rho

def sph(yaw, pitch, r=1.0):
    """Point on the ball by yaw (right +) and pitch (up +). The front is -Y."""
    return C + r * Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))

def smooth(me):
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))

def link(name, me, m):
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for x in (m if isinstance(m, list) else [m]):
        me.materials.append(x)
    return ob

def apply_subsurf(ob, levels=1):
    bpy.context.view_layer.objects.active = ob
    mod = ob.modifiers.new('sub', 'SUBSURF')
    mod.levels = mod.render_levels = levels
    bpy.ops.object.modifier_apply(modifier=mod.name)

def ball(name, m, center, size, rot=None, segs=16, rings=8, sub=1):
    """A smooth squashed sphere: built low-poly, then subdivided."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1)
    bm.transform(Matrix.Translation(center) @ (rot or Matrix()) @ Matrix.Diagonal(Vector(size)).to_4x4())
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(name, me, m)
    if sub: apply_subsurf(ob, sub)
    smooth(ob.data)
    return ob

def grid_mesh(name, verts, faces, mats):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.update(); smooth(me)
    return link(name, me, mats)

def add_keys(ob, params, shapes, fn):
    """Shape keys: fn(params, shape) gives one vertex's position for that shape."""
    ob.shape_key_add(name='Basis', from_mix=False)
    for name, shape in shapes.items():
        if name == 'Basis': continue
        k = ob.shape_key_add(name=name, from_mix=False)
        for i, p in enumerate(params):
            k.data[i].co = fn(p, shape)

def vcolor(ob, cols):
    a = ob.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(cols):
        a.data[i].color = c

# ---------------------------------------------------------------- the ball with its mouth
# Each vertex of the ball has (zone, t, theta): theta goes around the mouth.
#  skin:   t 0 (lip edge) .. 1 (FAR), then the rest of the ball to the back pole
#  lip:    t 0 (lip edge) .. 1, the lip rolling inward
#  cavity: t 0 (inside the lip) .. 1 (the throat at the back)
def rim(theta, shape):
    sx, sy, drop, smile = shape
    u, v = math.cos(theta), math.sin(theta)
    return sx * u, sy * v + drop + smile * u * u

def ball_pos(p, shape):
    zone, t, th = p
    ea, eb = rim(th, shape)
    if zone == 'skin':
        fa, fb = FAR * math.cos(th), FAR * math.sin(th)
        w = t ** 1.3
        a, b = ea + (fa - ea) * w, eb + (fb - eb) * w
        puff = 0.035 * math.exp(-t * 9)          # lips push out a little
        return C + R * (1 + puff) * ball_dir(a, b)
    if zone == 'back':                           # the rest of the ball, not moved by the mouth
        rho = FAR + (math.pi - FAR) * t
        return C + R * ball_dir(rho * math.cos(th), rho * math.sin(th))
    sx, sy, drop, smile = shape
    if zone == 'lip':                            # roll over the edge into the mouth
        phi = t * math.pi * 0.6
        s = 1 - 0.10 * math.sin(phi)
        return C + R * (1 + 0.035 * math.cos(phi) - 0.13 * math.sin(phi)) * ball_dir(ea * s + 0 * drop, eb * s + (1 - s) * drop)
    # cavity: a round pocket that bulges out behind the lips, then narrows to the throat
    cb = drop - 0.3 * sy
    k = (1 - t ** 1.6) * (1 + 0.45 * math.sin(math.pi * min(1, t * 1.4)))
    a, b = ea * 0.9 * k, cb + (eb * 0.9 - cb) * k
    return C + R * (0.87 - 0.42 * t) * ball_dir(a, b)

def build_ball(d):
    ns = 40 * d
    zones = [('back', 10 * d, False), ('skin', 9 * d, True), ('lip', 3 * d, True), ('cavity', 6 * d, True)]
    # rings go from the back pole, over the ball, to the lip edge, into the throat
    rings = []
    for i in range(10 * d, 0, -1): rings.append(('back', i / (10 * d)))
    for i in range(9 * d, -1, -1): rings.append(('skin', i / (9 * d)))
    for i in range(1, 3 * d + 1): rings.append(('lip', i / (3 * d)))
    for i in range(1, 6 * d + 1): rings.append(('cavity', i / (6 * d)))
    P = [('back', 1.0, 0.0)]                     # back pole
    for z, t in rings:
        for j in range(ns): P.append((z, t, 2 * math.pi * j / ns))
    P.append(('cavity', 1.0, 0.0))               # deepest point of the throat
    F = [(0, 1 + (j + 1) % ns, 1 + j) for j in range(ns)]
    for r in range(len(rings) - 1):
        a, b = 1 + r * ns, 1 + (r + 1) * ns
        for j in range(ns):
            j2 = (j + 1) % ns
            F.append((a + j, a + j2, b + j2, b + j))
    last, end = 1 + (len(rings) - 1) * ns, len(P) - 1
    F += [(last + j, last + (j + 1) % ns, end) for j in range(ns)]
    ob = grid_mesh('Ball', [ball_pos(p, MOUTHS['Basis']) for p in P], F, M['skin'])
    # skin color, fading to fleshy lips, gums, then a dark throat
    skin, lip, gum, throat = lin(SKIN), lin(LIP_FLESH), lin(GUM), lin(THROAT)
    def col(p):
        z, t, _ = p
        if z in ('back', 'skin'): return skin
        if z == 'lip': return mix(skin, lip, min(1, t * 2.2)) if t < 0.45 else mix(lip, gum, (t - 0.45) / 0.55)
        return mix(gum, throat, min(1, t * 1.25))
    vcolor(ob, [col(p) for p in P])
    add_keys(ob, P, MOUTHS, ball_pos)
    return ob

# ---------------------------------------------------------------- teeth and tongue
def tooth_frame(th, shape, upper):
    """Where a tooth sits: just behind the lip, at angle th around the mouth."""
    ea, eb = rim(th, shape)
    sx, sy, drop, smile = shape
    root = C + R * 0.905 * ball_dir(ea * 0.93, eb * 0.93 + 0.012 * (1 if upper else -1))
    n = (root - C).normalized()
    mid = C + R * 0.9 * ball_dir(0, drop + smile * 0.3)
    down = (mid - root); down -= n * down.dot(n)
    if down.length < 1e-6: down = Vector((0, 0, -1 if upper else 1))
    down.normalize()
    side = n.cross(down).normalized()
    return root, side, down, n

UPPER = [math.radians(a) for a in (52, 66, 80, 90, 100, 114, 128)]
LOWER = [math.radians(a) for a in (238, 254, 270, 286, 302)]

def tooth_pos(p, shape):
    th, upper, lx, ly, lz = p
    root, side, down, n = tooth_frame(th, shape, upper)
    sx, sy = shape[0], shape[1]
    span = UPPER if upper else LOWER
    gap = (span[1] - span[0]) * max(sx, 0.08)          # arc length between teeth
    size = max(0.45, min(1.0, gap / 0.075))
    front = 1 - abs(math.cos(th)) * 0.35                # front teeth a bit bigger
    w = 0.085 * size * front
    h = (0.10 if upper else 0.075) * front * max(0.55, size)
    h = min(h, 0.15 + sy * 0.6)
    return root + side * (lx * w) + down * (ly * h) + n * (lz * 0.03)

def build_teeth(d):
    # one rounded tooth, made of a subdivided box (x side to side, y root to tip, z front to back)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x, v.co.y + 0.5, v.co.z))
    me = bpy.data.meshes.new('tooth'); bm.to_mesh(me); bm.free()
    tmp = link('tooth', me, M['tooth']); apply_subsurf(tmp, 1)
    base = [(v.co.x * 1.0, v.co.y, v.co.z) for v in tmp.data.vertices]
    faces = [tuple(f.vertices) for f in tmp.data.polygons]
    bpy.data.objects.remove(tmp); bpy.data.meshes.remove(me)
    P, F = [], []
    for upper, span in ((True, UPPER), (False, LOWER)):
        for th in span:
            o = len(P)
            # taper the tip and round the biting edge a little
            P += [(th, upper, x * (1 - 0.08 * y), y * (1 - 0.12 * abs(x) * 2), z) for x, y, z in base]
            F += [tuple(o + i for i in f) for f in faces]
    ob = grid_mesh('Teeth', [tooth_pos(p, MOUTHS['Basis']) for p in P], F, M['tooth'])
    add_keys(ob, P, MOUTHS, tooth_pos)
    return ob

def tongue_line(v, shape):
    """Middle line of the tongue: v 0 = root deep in the mouth, 1 = the tip hanging below the chin."""
    sx, sy, drop, smile = shape
    root = C + R * 0.70 * ball_dir(0, drop - 0.2 * sy)
    lip = C + R * 1.055 * ball_dir(0, drop - sy + 0.015)       # resting on the lower lip
    if v <= 0.3:                                                # inside: rises from the root to the lip
        s = v / 0.3
        p = root + (lip - root) * s
        return p + (C - p).normalized() * (-0.05 * math.sin(math.pi * s))
    s = (v - 0.3) / 0.7                                         # outside: curls over the lip and hangs down
    ctrl = lip + Vector((0, -0.17, -0.06))
    tip = lip + Vector((0, -0.13, -TONGUE_LEN))
    return (1 - s) ** 2 * lip + 2 * (1 - s) * s * ctrl + s * s * tip

def tongue_pos(p, shape):
    v, ang = p
    c = tongue_line(v, shape)
    tng = (tongue_line(min(1, v + 0.01), shape) - tongue_line(max(0, v - 0.01), shape)).normalized()
    X = Vector((1, 0, 0))
    top = tng.cross(X).normalized()                             # the top of the tongue faces up/out
    w = TONGUE_W * (0.75 + 0.25 * min(1, v / 0.4))              # narrower at the root
    if v > 0.82:                                                # rounded tip
        w *= math.sqrt(max(0.0, 1 - ((v - 0.82) / 0.18) ** 2))
    h = 0.075 * (0.4 + 0.6 * w / TONGUE_W)
    cu, su = math.cos(ang), math.sin(ang)
    groove = 0.022 * math.exp(-cu * cu * 25) * max(0.0, su)    # the line down the middle
    return c + X * (w / 2 * cu) + top * (h / 2 * su - groove)

def build_tongue(d):
    nv, na = 18 * d, 12 * d
    P = [(v / nv, 2 * math.pi * k / na) for v in range(nv + 1) for k in range(na)]
    F = []
    for i in range(nv):
        a, b = i * na, (i + 1) * na
        F += [(a + k, a + (k + 1) % na, b + (k + 1) % na, b + k) for k in range(na)]
    F.append(tuple(range(na - 1, -1, -1)))                      # cap the root (hidden in the throat)
    ob = grid_mesh('Tongue', [tongue_pos(p, MOUTHS['Basis']) for p in P], F, M['tongue'])
    vcolor(ob, [mix(lin(TONGUE_BACK), lin(TONGUE_TIP), min(1, p[0] * 1.6)) for p in P])
    add_keys(ob, P, MOUTHS, tongue_pos)
    return ob
# ---------------------------------------------------------------- eyes, lids, brows
def eye_center(side):
    return sph(side * EYE_YAW, EYE_PITCH, 0.88)

def lid_pos(p, edge_deg):
    side, t, beta = p
    E = eye_center(side)
    a = math.radians(edge_deg + t * (200 - edge_deg))   # from the edge over the top to the back
    F, U, X = Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))
    return E + LID_R * (math.sin(beta) * X + math.cos(beta) * (math.cos(a) * F + math.sin(a) * U))

def build_lids(d):
    na, nb = 6 * d, 10 * d
    P, F = [], []
    for side in (1, -1):
        base = len(P)
        for i in range(na + 1):
            for j in range(nb + 1):
                P.append((side, i / na, -math.pi / 2 + math.pi * j / nb))
        for i in range(na):
            for j in range(nb):
                a = base + i * (nb + 1) + j
                F.append((a, a + 1, a + nb + 2, a + nb + 1))
    ob = grid_mesh('Lids', [lid_pos(p, LID_OPEN) for p in P], F, M['lid'])
    add_keys(ob, P, {'blink': LID_SHUT}, lid_pos)
    return ob

def build_brows(d):
    bm = bmesh.new()
    for side in (1, -1):
        tmp = bmesh.new()
        bmesh.ops.create_uvsphere(tmp, u_segments=8 * d, v_segments=4 * d + 2, radius=1)
        c = sph(side * (EYE_YAW + 0.02), EYE_PITCH + 0.36, 1.0)
        R_ = Matrix.Rotation(math.radians(-12 * side), 4, 'Y') @ Matrix.Rotation(math.radians(-50), 4, 'X')
        tmp.transform(Matrix.Translation(c) @ R_ @ Matrix.Diagonal((0.14, 0.035, 0.04, 1)))
        me = bpy.data.meshes.new('tmp'); tmp.to_mesh(me); tmp.free()
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new('Brows'); bm.to_mesh(me); bm.free(); smooth(me)
    ob = link('Brows', me, M['brow'])
    ob.shape_key_add(name='Basis', from_mix=False)
    k = ob.shape_key_add(name='brows_up', from_mix=False)
    for i, v in enumerate(me.vertices):
        inner = max(0.0, 1 - abs(v.co.x) / EYE_YAW)      # lift the inner ends a bit more
        k.data[i].co = v.co + Vector((0, 0.07, 0.09 + 0.03 * inner))
    return ob

def build_eyes(d):
    parts = []
    for side in (1, -1):
        E = eye_center(side)
        parts.append(ball('EyeWhite', M['eye'], E, (EYE_R,) * 3, segs=12 * d, rings=6 * d))
        parts.append(ball('Pupil', M['pupil'], E + Vector((0, -0.18, 0)), (0.13, 0.07, 0.14), segs=10 * d, rings=5 * d))
        parts.append(ball('Shine', M['shine'], E + Vector((side * 0.045, -0.21, 0.065)), (0.04,) * 3, segs=6, rings=4, sub=0))
    return parts

def build_decal(name, m, yaw, pitch, rx, ry, d):
    segs, rings = 16 * d, 2 * d
    P = [(0.0, 0.0)] + [(i / rings, 2 * math.pi * j / segs) for i in range(1, rings + 1) for j in range(segs)]
    F = [(0, 1 + j, 1 + (j + 1) % segs) for j in range(segs)]
    for i in range(1, rings):
        a, b = 1 + (i - 1) * segs, 1 + i * segs
        F += [(a + j, b + j, b + (j + 1) % segs, a + (j + 1) % segs) for j in range(segs)]
    V = [sph(yaw + rx * a * math.cos(t), pitch + ry * a * math.sin(t), 1.006) for a, t in P]
    return grid_mesh(name, V, F, m)

# ---------------------------------------------------------------- build it all
def build(d):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global M
    M = {
        'skin': mat('Skin', SKIN, 0.38, coat=0.6, vcol=True),
        'lid': mat('Lid', SKIN, 0.38, coat=0.6, two_sided=True),
        'eye': mat('EyeWhite', '#fbf7ff', 0.2, coat=0.5), 'pupil': mat('Pupil', '#120a24', 0.15, coat=0.6),
        'shine': mat('Shine', '#ffffff', 0.2, emit=1.5),
        'tooth': mat('Tooth', TOOTH, 0.22, coat=0.5),
        'tongue': mat('Tongue', TONGUE_TIP, 0.18, coat=1.0, two_sided=True, vcol=True),
        'brow': mat('Brow', YELLOW, 0.5),
    }
    ballob = build_ball(d)
    head_parts = [build_teeth(d), build_tongue(d)] + build_eyes(d)   # no eyelids or brows
    body_parts = []   # just the ball: no antenna, cheeks, arms or feet

    # armature: "body" (bounce) and its child "head" (tilt). The ball bends between them like rubber.
    arm_data = bpy.data.armatures.new('Rig')
    rig = bpy.data.objects.new('Rig', arm_data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    b = arm_data.edit_bones.new('body'); b.head = (0, 0, 0); b.tail = (0, 0, 0.6)
    h = arm_data.edit_bones.new('head'); h.head = (0, 0, 0.6); h.tail = (0, 0, 2.2); h.parent = b
    bpy.ops.object.mode_set(mode='OBJECT')
    def rigged(ob):
        ob.parent = rig
        mod = ob.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
    for bone, parts in (('head', head_parts), ('body', body_parts)):
        for ob in parts:
            g = ob.vertex_groups.new(name=bone)
            g.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
            rigged(ob)
    gh, gb = ballob.vertex_groups.new(name='head'), ballob.vertex_groups.new(name='body')
    for v in ballob.data.vertices:
        w = min(1.0, max(0.0, (v.co.z - (C.z - 0.75)) / 0.6))
        w = w * w * (3 - 2 * w)
        if w > 0: gh.add([v.index], w, 'REPLACE')
        if w < 1: gb.add([v.index], 1 - w, 'REPLACE')
    rigged(ballob)
    return rig

# ---------------------------------------------------------------- export
def export(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    op = bpy.ops.export_scene.gltf
    ok = {p.identifier for p in op.get_rna_type().properties}
    want = dict(filepath=path, export_format='GLB', export_apply=True, export_morph=True,
                export_morph_normal=True, export_skins=True, export_animations=False,
                export_yup=True, export_materials='EXPORT', export_cameras=False, export_lights=False,
                export_texcoords=False, export_extras=False, export_vertex_color='MATERIAL')
    op(**{k: v for k, v in want.items() if k in ok})
    return os.path.getsize(path)

# ---------------------------------------------------------------- preview renders
def previews():
    sc = bpy.context.scene
    eng = {e.identifier for e in sc.render.bl_rna.properties['engine'].enum_items}
    sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in eng else 'BLENDER_EEVEE_NEXT'
    try: sc.eevee.taa_render_samples = 8
    except Exception: pass
    sc.render.resolution_x = sc.render.resolution_y = 360
    w = bpy.data.worlds.new('W'); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = w.node_tree.nodes.get('Background')
    if bg: bg.inputs[0].default_value = (0.08, 0.05, 0.14, 1); bg.inputs[1].default_value = 1
    def light(name, loc, power, size):
        L = bpy.data.lights.new(name, 'AREA'); L.energy = power; L.size = size
        o = bpy.data.objects.new(name, L); o.location = loc
        o.rotation_euler = (C - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(o)
    light('Key', (2.5, -4, 4), 900, 3); light('Fill', (-3.5, -3, 1.5), 400, 4); light('Rim', (0, 3, 3.5), 500, 2)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    os.makedirs(PREV, exist_ok=True)
    for f in os.listdir(PREV):
        if f.endswith('.png'): os.remove(os.path.join(PREV, f))
    keyed = [o for o in sc.objects if o.type == 'MESH' and o.data.shape_keys]
    def set_keys(on):
        for o in keyed:
            for k in o.data.shape_keys.key_blocks[1:]:
                k.value = 1.0 if k.name in on else 0.0
    def shot(name, on, loc, target, lens=50):
        set_keys(on)
        cam.location = loc; cam.data.lens = lens
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(PREV, name + '.png')
        bpy.ops.render.render(write_still=True)
    shot('full_body', ['mouth_eh'], (1.8, -6.0, 1.9), (0, 0, 1.05))
    for k in ['Basis'] + [n for n in MOUTHS if n != 'Basis']:
        shot(k, [k], (0, -4.2, 1.45), (0, 0, 1.05), 55)
    shot('aah_side', ['mouth_aah'], (2.6, -3.2, 1.2), (0, 0, 0.95), 55)
    set_keys([])

# ---------------------------------------------------------------- main
size = 0
for d in ([DETAIL, 1] if DETAIL > 1 else [DETAIL]):
    build(d)
    size = export(OUT)
    print(f'[make_singer] detail {d}: {OUT} is {size / 1024:.0f} KB')
    if size <= MAX_BYTES: break
    print('[make_singer] too big, trying a lighter mesh')
if size > MAX_BYTES:
    raise SystemExit('[make_singer] model is still over 1.5 MB')
if PREVIEWS:
    previews()
    print('[make_singer] previews in', PREV)
