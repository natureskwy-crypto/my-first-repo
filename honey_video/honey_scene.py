"""검은 돌 위로 마누카 꿀이 아주 느리게 떨어지는 5초(24fps, 120프레임) 영상을 Blender로 렌더링한다.

사용법: python honey_scene.py OUT_DIR [--res 720] [--samples 64] [--frames 1-120]
배경은 투명(그림자만 남김)으로 렌더링하고, 흰색 합성은 render.sh 의 ffmpeg가 한다.
"""
import argparse, math, os, sys
import bpy
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--res", type=int, default=720)          # 가로 픽셀, 세로는 16:9 비율
ap.add_argument("--samples", type=int, default=64)
ap.add_argument("--frames", default="1-120")
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

FPS, FRAMES = 24, 120
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------- 재질 ----------
def honey_material():
    m = bpy.data.materials.new("ManukaHoney")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.4, 0.15, 0.014, 1)        # 짙은 호박색, 불투명한 버터빛
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Subsurface Weight"].default_value = 0.35                  # 크리미한 속광
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.06)
    b.inputs["Subsurface Scale"].default_value = 0.05
    b.inputs["Transmission Weight"].default_value = 0.0
    b.inputs["IOR"].default_value = 1.49
    b.inputs["Coat Weight"].default_value = 1.0                         # 젖은 듯한 광택
    b.inputs["Coat Roughness"].default_value = 0.03
    # 미세 기포/결정 느낌: 아주 작은 노이즈로 색을 살짝 흔든다
    nt = m.node_tree
    tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = 180; tex.inputs["Detail"].default_value = 2
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.34, 0.12, 0.01, 1)
    ramp.color_ramp.elements[1].color = (0.48, 0.19, 0.022, 1)
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m

def stone_material():
    m = bpy.data.materials.new("BlackStone")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.006, 0.006, 0.0065, 1)
    b.inputs["Roughness"].default_value = 0.5
    tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = 90; tex.inputs["Detail"].default_value = 8
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
    nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    rtex = nt.nodes.new("ShaderNodeTexNoise"); rtex.inputs["Scale"].default_value = 12
    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.inputs["To Min"].default_value = 0.38; rmap.inputs["To Max"].default_value = 0.62
    nt.links.new(rtex.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], b.inputs["Roughness"])
    return m

# ---------- 돌 두 개 (아래 큰 돌 + 위에 살짝 비껴 올린 작은 돌) ----------
STONES = [  # (중심, 반지름)
    (Vector((0.0, 0.0, 0.42)), Vector((1.15, 0.95, 0.42))),
    (Vector((0.15, 0.10, 1.05)), Vector((0.75, 0.60, 0.32))),
]
smat = stone_material()
for i, (c, r) in enumerate(STONES):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, location=c)
    o = bpy.context.object; o.name = f"Stone{i}"; o.scale = r
    bpy.ops.object.shade_smooth()
    tex = bpy.data.textures.new(f"StoneDisp{i}", "CLOUDS"); tex.noise_scale = 0.9
    d = o.modifiers.new("Disp", "DISPLACE"); d.texture = tex; d.strength = 0.05; d.mid_level = 0.5
    o.data.materials.append(smat)

# ---------- 바닥: 그림자만 받는 투명 바닥 ----------
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
floor = bpy.context.object; floor.is_shadow_catcher = True

# ---------- 조명 / 월드 ----------
world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.12
def area(name, loc, rot, size, power, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, "AREA"); l.size = size; l.energy = power; l.color = color
    o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    scene.collection.objects.link(o)
area("Key", (-3.0, -2.5, 5.0), (35, 0, -40), 4.0, 1400)                  # 위-왼쪽 소프트박스
area("Fill", (4.0, -3.0, 2.0), (70, 0, 50), 3.0, 350, (1.0, 0.97, 0.93))
area("Rim", (0.5, 4.0, 3.5), (-55, 0, 180), 2.5, 700)                    # 꿀 가장자리 하이라이트

# ---------- 카메라 (9:16, 아주 느린 줌인) ----------
cam_data = bpy.data.cameras.new("Cam"); cam_data.lens = 50; cam_data.sensor_fit = "VERTICAL"; cam_data.sensor_height = 24
cam_data.dof.use_dof = True; cam_data.dof.aperture_fstop = 5.6
cam = bpy.data.objects.new("Cam", cam_data); scene.collection.objects.link(cam); scene.camera = cam
target = Vector((-0.1, 0.0, 1.05))
cam_data.dof.focus_distance = 7.0

# ---------- 꿀: 메타볼 ----------
mb = bpy.data.metaballs.new("Honey"); mb.resolution = 0.05; mb.render_resolution = 0.018; mb.threshold = 0.6
honey = bpy.data.objects.new("Honey", mb); scene.collection.objects.link(honey)
mb.materials.append(honey_material())

def ease(x):          # 0..1 -> 0..1 부드러운 가감속
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def surface(i, phi, d):
    """i번 돌 표면에서 방향 d(xy 단위벡터), 고도각 phi 지점과 그 법선"""
    c, r = STONES[i]
    p = c + Vector((r.x * math.cos(phi) * d.x, r.y * math.cos(phi) * d.y, r.z * math.sin(phi)))
    n = Vector(((p.x - c.x) / r.x ** 2, (p.y - c.y) / r.y ** 2, (p.z - c.z) / r.z ** 2)).normalized()
    return p, n

def lower_top_z(x, y):
    c, r = STONES[0]
    k = ((x - c.x) / r.x) ** 2 + ((y - c.y) / r.y) ** 2
    return c.z + r.z * math.sqrt(max(0.0, 1 - k))

# 꿀이 흘러갈 길: 위 돌 꼭대기 → 왼쪽 앞 가장자리 → 아래 돌로 떨어짐 → 아래 돌 옆면 → 바닥
D = Vector((-0.6, -0.8, 0)).normalized()
CONTACT, _ = surface(1, math.radians(90), D)
path = []   # (점, 법선)
for k in range(40):
    phi = math.radians(90 - 100 * k / 39)                        # 90° → -10°
    path.append(surface(1, phi, D))
edge = path[-1][0]
drop_z = lower_top_z(edge.x, edge.y)
for k in range(1, 8):                                            # 위 돌 아래로 늘어지는 구간
    z = edge.z + (drop_z - edge.z) * k / 7
    path.append((Vector((edge.x, edge.y, z)), Vector((D.x, D.y, 0.3)).normalized()))
c0, r0 = STONES[0]
u0 = math.sqrt(((edge.x - c0.x) / r0.x) ** 2 + ((edge.y - c0.y) / r0.y) ** 2)
phi0 = math.acos(min(1.0, u0))
for k in range(1, 40):                                           # 아래 돌 표면을 타고 옆면까지
    phi = phi0 + (math.radians(-55) - phi0) * k / 39
    path.append(surface(0, phi, D))
side = path[-1][0]
POOL = Vector((side.x + D.x * 0.12, side.y + D.y * 0.12, 0.0))
for k in range(1, 8):                                            # 바닥까지
    p = side.lerp(POOL, k / 7); path.append((p, Vector((0, 0, 1))))
cum = [0.0]
for a, b in zip(path, path[1:]):
    cum.append(cum[-1] + (b[0] - a[0]).length)
L = cum[-1]

def at(s):
    s = min(max(s, 0.0), L)
    for i in range(1, len(cum)):
        if cum[i] >= s:
            f = (s - cum[i - 1]) / max(1e-6, cum[i] - cum[i - 1])
            return path[i - 1][0].lerp(path[i][0], f), path[i - 1][1].lerp(path[i][1], f).normalized()
    return path[-1]

T_CONTACT, TOP_Z = 1.0, 5.2
def build(t):
    for e in list(mb.elements):
        mb.elements.remove(e)
    def ball(p, r, stiff=2.0):
        e = mb.elements.new(); e.co = p; e.radius = r; e.stiffness = stiff

    # 1) 위에서 내려오는 굵은 꿀 줄기 (자기 무게로 아래쪽이 가늘어진다)
    head = TOP_Z + (CONTACT.z + 0.06 - TOP_Z) * ease(t / T_CONTACT) ** 0.8
    z = TOP_Z + 0.6
    while z > head:
        f = (TOP_Z + 0.6 - z) / (TOP_Z + 0.6 - CONTACT.z)
        sway = 0.025 * math.sin(1.3 * t + z * 1.7)
        ball(Vector((CONTACT.x + sway, CONTACT.y, z)), 0.15 - 0.04 * f)
        z -= 0.045
    if t < T_CONTACT + 0.4:                                      # 떨어지는 끝의 둥근 방울
        ball(Vector((CONTACT.x, CONTACT.y, head)), 0.17, 2.4)

    if t <= T_CONTACT:
        return
    tc = t - T_CONTACT

    # 2) 닿은 자리에서 접히며 쌓이는 꿀 (느슨한 똬리가 점점 넓고 높아진 둔덕이 된다)
    grow = ease(tc / 3.0)
    for k in range(int(min(10, tc * 4)) + 1):
        a = k * 1.3 + 0.4 * tc
        rr = 0.06 + 0.16 * grow * (k % 3) / 2
        ball(Vector((CONTACT.x + rr * math.cos(a), CONTACT.y + rr * math.sin(a), CONTACT.z + 0.05 + 0.05 * grow)), 0.15 + 0.05 * grow)
    ball(CONTACT + Vector((0, 0, 0.03)), 0.2 + 0.12 * grow, 1.4)

    # 3) 돌을 타고 천천히 흘러내리는 넓은 꿀 막 (앞쪽은 혀처럼 둥글고 좁아진다)
    front = L * ease(tc / 3.7) * 1.02
    s = 0.0
    while s < front:
        p, nrm = at(s)
        q, _ = at(s + 0.02)
        side = nrm.cross((q - p).normalized() if (q - p).length > 1e-6 else Vector((0, 0, -1))).normalized()
        taper = min(1.0, (front - s) / 0.35)
        top = max(0.0, 1 - s / cum[39])                          # 위 돌 위에서는 넓게 퍼진다
        half = (0.05 + 0.22 * top * grow) * (0.4 + 0.6 * taper)
        r = 0.11 * (0.7 + 0.3 * taper)
        w = -half
        while w <= half + 1e-6:
            ball(p + nrm * r * 0.35 + side * w, r * (1 - 0.25 * abs(w) / max(half, 1e-6)))
            w += 0.05
        s += 0.045
    # 가장자리에 매달려 늘어지는 무거운 방울
    if front > cum[39]:
        fp, _ = at(front)
        ball(fp + Vector((0, 0, -0.04)), 0.14, 2.4)

    # 4) 바닥에 고이는 꿀
    if front >= L:
        over = min(1.0, (t - (T_CONTACT + 3.7)) / 0.4) if t > T_CONTACT + 3.7 else 0.0
        e = mb.elements.new(); e.type = "ELLIPSOID"; e.co = POOL + Vector((0, 0, 0.02))
        e.radius = 0.3 + 0.18 * over; e.size_x = 1.4 + 0.5 * over; e.size_y = 1.1 + 0.4 * over; e.size_z = 0.3

# ---------- 렌더 설정 ----------
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.resolution_x = args.res
scene.render.resolution_y = round(args.res * 16 / 9)
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
scene.render.fps = FPS

a, b = (int(x) for x in args.frames.split("-"))
os.makedirs(args.out, exist_ok=True)
for f in range(a, b + 1):
    t = (f - 1) / FPS
    build(t)
    dist = 9.0 - 0.5 * ease(t / 5)                              # 아주 느린 줌인
    cam.location = target + Vector((0, -dist, 0.9)).normalized() * dist
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.dof.focus_distance = (target - cam.location).length
    scene.frame_set(f)
    scene.render.filepath = os.path.join(args.out, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("frame", f, flush=True)
