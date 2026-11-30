"""고퀄 한 칸(HQ_Slice) — 벽은 스캔 재질 그대로 두고 **천·작은 소품으로** 따뜻한 색을 더한다
(사용자 11-30 "여자 기숙사 색감이 아니야" → 벽 덧칠은 하얗게 날려 실패 §15-9 → "소품·천으로 시도", look-exploration §15-10).
build_hq_slice.py가 DORM_HQ_SOFT=1(기본)일 때 부른다.

넣는 것: 창 커튼(주름) · 아래층 침대 커튼 · 줄무늬 러그 · 이불 색(분홍/라벤더) · 게시판 메모·사진 · 침대 위 사진 줄 + 전구 줄(따뜻한 빛)
색은 채도를 낮춘 따뜻한 파스텔 [작업값] — 하얗게 뜨지 않게 밝기를 0.75 이하로 둠.
"""
import math
import random

import unreal

import hq_renovate as R

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
SPHERE = unreal.load_asset("/Engine/BasicShapes/Sphere")
CYL = unreal.load_asset("/Engine/BasicShapes/Cylinder")

# [작업값] 따뜻한 파스텔(어둡게 눌러 둠)
ROSE = (0.62, 0.36, 0.38)
PEACH = (0.66, 0.44, 0.34)
BUTTER = (0.76, 0.64, 0.38)
MINT = (0.40, 0.56, 0.47)
LILAC = (0.50, 0.44, 0.62)
CREAM = (0.68, 0.62, 0.52)

TINT_CODE = """
float lum = dot(C, float3(0.3, 0.59, 0.11));
return lerp(C, lum * T * K, A);
"""


def log(msg):
	unreal.log(f"[DormHQ] {msg}")


def slab(label, c, size, yaw, mat, mesh=CUBE, folder="HQ/Soft"):
	"""가운데 c(cm), 크기 size(cm), yaw 도로 기본 도형 하나"""
	a = eas.spawn_actor_from_object(mesh, unreal.Vector(*c), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
	a.set_actor_scale3d(unreal.Vector(size[0] / 100, size[1] / 100, size[2] / 100))
	a.static_mesh_component.set_material(0, mat)
	a.static_mesh_component.set_cast_shadow(size[0] > 3 and size[2] > 3)
	a.set_actor_label(label)
	a.set_folder_path(folder)
	return a


def pleats(label, p0, p1, z0, z1, mat, n=4, depth=5.0, step=2.5):
	"""p0→p1(수평 두 점) 사이에 물결 커튼: 좁은 판(step cm)을 사인 곡선을 따라 촘촘히 이어 붙임.
	n = 물결 수, depth = 물결 깊이(앞뒤 폭). 판자 블라인드처럼 보이던 지그재그 판을 대신함"""
	dx, dy = p1[0] - p0[0], p1[1] - p0[1]
	length = math.hypot(dx, dy)
	ux, uy = dx / length, dy / length
	nx, ny = -uy, ux
	base_yaw = math.degrees(math.atan2(dy, dx))
	k = max(2, int(length / step))
	amp = depth / 2
	for i in range(k):
		t = (i + 0.5) / k
		ph = 2 * math.pi * n * t
		off = amp * math.sin(ph)
		slope = amp * 2 * math.pi * n / length * math.cos(ph)  # d(off)/d(거리)
		seg = length / k
		cx = p0[0] + dx * t + nx * off
		cy = p0[1] + dy * t + ny * off
		yaw = base_yaw + math.degrees(math.atan(slope))
		slab(f"{label}_{i}", (cx, cy, (z0 + z1) / 2), (seg * math.sqrt(1 + slope * slope) + 0.8, 0.8, z1 - z0), yaw, mat)


def bounds(acts):
	lo = [1e9] * 3
	hi = [-1e9] * 3
	for a in acts:
		o, e = a.get_actor_bounds(False)
		for i, (c, h) in enumerate(((o.x, e.x), (o.y, e.y), (o.z, e.z))):
			lo[i] = min(lo[i], c - h)
			hi[i] = max(hi[i], c + h)
	return lo, hi


def make_tint_master(sample):
	m = R._fresh_material("M_HQ_Tint")
	bc = R._node(m, unreal.MaterialExpressionTextureSampleParameter2D, -900, -200)
	bc.set_editor_property("parameter_name", "BaseColorTexture")
	bc.set_editor_property("texture", sample)
	bc.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
	c = R._custom(m, TINT_CODE, ("C", "T", "K", "A"), unreal.CustomMaterialOutputType.CMOT_FLOAT3, -400, -100)
	mel = unreal.MaterialEditingLibrary
	mel.connect_material_expressions(bc, "RGB", c, "C")
	mel.connect_material_expressions(R._vector(m, "Tint", ROSE, -700, 100), "", c, "T")
	mel.connect_material_expressions(R._scalar(m, "K", 1.6, -700, 230), "", c, "K")
	mel.connect_material_expressions(R._scalar(m, "Amount", 0.85, -700, 310), "", c, "A")
	mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
	mel.connect_material_property(R._scalar(m, "Rough", 0.9, -400, 150), "", unreal.MaterialProperty.MP_ROUGHNESS)
	mel.recompile_material(m)
	unreal.EditorAssetLibrary.save_loaded_asset(m)
	return m


def soften(g):
	make_color_mat = g["make_color_mat"]
	acts = eas.get_all_level_actors()
	by = lambda pre: [a for a in acts if a.get_actor_label().startswith(pre)]  # noqa: E731
	rnd = random.Random(7)
	fab = {n: make_color_mat(f"M_HQ_Fab_{n}", c, 0.92) for n, c in (("rose", ROSE), ("peach", PEACH), ("butter", BUTTER), ("mint", MINT), ("lilac", LILAC), ("cream", CREAM))}
	paper = {n: make_color_mat(f"M_HQ_Paper_{n}", c, 0.8) for n, c in (("yellow", (0.82, 0.74, 0.36)), ("pink", (0.70, 0.40, 0.46)), ("mint", (0.42, 0.62, 0.50)), ("white", (0.80, 0.79, 0.76)), ("photo", (0.16, 0.15, 0.17)))}
	rod = make_color_mat("M_HQ_Rod", (0.70, 0.70, 0.68), 0.4)

	put, ext = g["put"], g["ext"]
	fab_src = unreal.load_asset("/Game/Ext/Surfaces/fabric_clothes_cotton_plain_weave_white/MI_fabric_clothes_cotton_plain_weave_white")
	# 1) 창 커튼(살구, 양쪽으로 묶음) — 천 모델(Sketchfab "Window"의 커튼 두 장) + Megascans 면 천 표면에 살구색. 없으면 물결 판
	win = by("R_Back_win")
	wc = [m for m in ext("sf_window_curtains") if m.get_name().startswith("Curtain_")]
	if win:
		lo, hi = bounds(win)
		y = 698  # 벽 안쪽 면(720 - 두께) 바로 앞. 모듈 bounds는 창턱까지 깊어서 쓰지 않음 — 창가 책상 소품과 안 겹치게
		x0, x1 = lo[0] + 5, hi[0] - 5
		slab("Curtain_Rod", ((x0 + x1) / 2, y, 262), (x1 - x0 + 30, 2.5, 2.5), 0, rod)
		if len(wc) >= 2 and fab_src:
			peach = R.mi("MI_HQ_Fabric_Peach", fab_src, None, {"Tint": (0.92, 0.66, 0.52)})
			for m, x, nm in ((wc[0], x0 + 14, "L"), (wc[1], x1 - 14, "R")):
				for a in put([m], x, y - 6, 92, -90, f"Curtain_{nm}", h=170, folder="HQ/Soft"):  # 한쪽 면만 그려지는 모델 — yaw 90이면 방에서 뒷면이라 안 보였음
					a.static_mesh_component.set_material(0, peach)
		else:
			pleats("Curtain_L", (x0 - 12, y), (x0 + 38, y), 95, 260, fab["peach"], n=8, depth=5)
			pleats("Curtain_R", (x1 - 38, y), (x1 + 12, y), 95, 260, fab["peach"], n=8, depth=5)

	# 2) 아래층 침대 커튼 — 꽃무늬 커튼 모델(Sketchfab "Curtain Fabric with Organic Pattern", 원래 무늬 그대로). 없으면 분홍 물결 판
	# 침대 커튼·막대는 뺌: 막대가 침대 틀에서 떨어져 허공에 뜨고 커튼이 걸레처럼 늘어짐(사용자 11-30)
	bunk = by("Bunk_W")

	# 2-1) 아래층 침대 발치에 누빔 이불(Sketchfab "Pillow & Quilt"의 이불만) — 접은 수건은 위층으로
	quilt = [m for m in ext("sf_pillow_quilt") if m.get_name() == "Object_3"]
	if quilt and bunk:
		eas.destroy_actors([a for a in acts if a.get_actor_label() == "G_Towel_Bed"])
		acts = eas.get_all_level_actors()  # 지운 액터가 목록에 남으면 뒤에서 오류
		pass  # 누빔 이불(G_Quilt)은 뺌: 잘린 모양으로 침대 밖에 삐져나옴(사용자 11-30)

	# 3) 줄무늬 러그(크림 + 분홍 줄) — 방 가운데
	flat = R.make_flat_master()
	rug = R.mi("MI_HQ_RugStripe", flat, {"GX": 1000, "GY": 14, "LW": 4.5, "Var": 0.0, "Rough": 0.95}, {"Col": CREAM, "Col2": ROSE})
	slab("Rug", (612, 470, 0.5), (130, 90, 1.0), 0, rug)

	# 4) 이불 색: 아래층 분홍 · 위층 라벤더(무늬는 남기고 색만)
	def blankets(lbl):
		return [a for a in by(lbl) if a.get_actor_label() == lbl and isinstance(a, unreal.StaticMeshActor)
			and a.static_mesh_component.static_mesh.get_name() in ("Object_6", "Object_10")]
	low = blankets("Bunk_W")
	if low:
		_, tex = R._src_textures(low[0].static_mesh_component.static_mesh)
		if "BaseColorTexture" in tex:
			tint = make_tint_master(tex["BaseColorTexture"])
			for lbl, col in (("Bunk_W", ROSE), ("Bunk_W_Upper", LILAC)):
				inst = R.mi(f"MI_HQ_Blanket_{lbl}", tint, {"K": 1.7, "Amount": 0.85}, {"Tint": col}, {"BaseColorTexture": tex["BaseColorTexture"]})
				for a in blankets(lbl):
					a.static_mesh_component.set_material(0, inst)

	# 5) 게시판 메모·사진(동쪽 벽)
	pin = by("Wall_Pinboard")
	if pin:
		lo, hi = bounds(pin)
		x = lo[0] - 0.4
		for i in range(9):
			y = rnd.uniform(lo[1] + 8, hi[1] - 8)
			z = rnd.uniform(lo[2] + 8, hi[2] - 8)
			kind = rnd.choice(("yellow", "pink", "mint", "white", "yellow"))
			slab(f"Memo_{i}", (x, y, z), (0.3, 7.5, 7.5), 0, paper[kind])
		for i in range(4):  # 폴라로이드: 흰 테 + 어두운 사진
			y = lo[1] + 12 + i * (hi[1] - lo[1] - 24) / 3
			z = hi[2] - 14 - (i % 2) * 6
			slab(f"Photo_{i}", (x, y, z), (0.3, 8.8, 10.5), 0, paper["white"])
			slab(f"Photo_{i}_img", (x - 0.25, y, z + 0.8), (0.3, 7.4, 7.4), 0, paper["photo"])

	# 6) 침대 위 서쪽 벽: 사진 줄 + 전구 줄(따뜻한 빛)
	west = by("R_West")
	if west and bunk:
		lo_w, hi_w = bounds(west)
		lo_b, hi_b = bounds([a for a in bunk if a.get_actor_label() == "Bunk_W"])
		# 벽 모듈 bounds(hi_w)는 기둥 면이라 회벽에서 10 cm 뜸 + 줄이 기둥을 가로지름(사용자 11-30) → 회벽 칸·회벽 면을 쏴서 찾음
		import wall_snap
		world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
		ign = [a for a in eas.get_all_level_actors() if not a.get_actor_label().startswith(("R_West", "W_", "End_"))]
		spans, deep = wall_snap.plaster_spans(world, (-1, 0), lo_b[0] + 30, lo_b[1], hi_b[1], (180.0, 205.0, 228.0), ign)
		spans = [sp for sp in spans if sp[1] - sp[0] > 40]
		if spans and deep is not None:
			s0, s1 = max(spans, key=lambda sp: sp[1] - sp[0])
			x, y0, y1 = deep, s0 + 6, s1 - 6
		else:
			x, y0, y1 = hi_w[0], lo_b[1] + 10, hi_b[1] - 10
		glow = R.mi("MI_HQ_Bulb", flat, {"GX": 1000, "GY": 1000, "LW": 0, "Var": 0, "Rough": 0.3}, {"Col": (1.0, 0.8, 0.5), "Col2": (1.0, 0.8, 0.5), "Emissive": (40.0, 22.0, 8.0)})
		wire = make_color_mat("M_HQ_Wire", (0.05, 0.05, 0.05), 0.5)
		n = 14
		for i in range(n + 1):
			t = i / n
			y = y0 + (y1 - y0) * t
			z = 205 - 12 * math.sin(math.pi * t)  # 처진 줄(침대 위 175 바로 위)
			slab(f"Bulb_{i}", (x + 2.5, y, z - 3.0), (3.6, 3.6, 4.4), 0, glow, SPHERE)
			if i < n:
				y2 = y0 + (y1 - y0) * (i + 1) / n
				z2 = 205 - 12 * math.sin(math.pi * (i + 1) / n)
				ang = math.degrees(math.atan2(z2 - z, y2 - y))
				w = slab(f"Wire_{i}", (x + 1.0, (y + y2) / 2, (z + z2) / 2), (0.4, math.hypot(y2 - y, z2 - z), 0.4), 0, wire)
				w.set_actor_rotation(unreal.Rotator(roll=-ang, pitch=0.0, yaw=0.0), False)  # +ang면 기울기가 반대라 전선이 끊긴 막대처럼 보였음
		for k, t in enumerate((0.25, 0.75)):  # 전구 빛 두 개(약하게)
			pl = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x + 15, y0 + (y1 - y0) * t, 196))
			pl.set_actor_label(f"BulbLight_{k}")
			pl.set_folder_path("HQ/Soft")
			c = pl.point_light_component
			c.set_intensity(1.0)
			c.set_light_color(unreal.LinearColor(1.0, 0.72, 0.42, 1.0))
			c.set_attenuation_radius(160.0)
			c.set_cast_shadows(False)
		for i in range(5):  # 사진 줄(전구 줄 밑, 집게로 건 폴라로이드)
			t = (i + 0.5) / 5
			y = y0 + (y1 - y0) * t
			z = 205 - 12 * math.sin(math.pi * t) + 20  # 전구 줄 위쪽 벽
			slab(f"BedPhoto_{i}", (x + 0.6, y, z), (0.3, 12.0, 14.0), 0, paper["white"])
			slab(f"BedPhoto_{i}_img", (x + 0.9, y, z + 1.2), (0.3, 10.0, 10.0), 0, paper[rnd.choice(("photo", "pink", "mint", "photo"))])
	extra(g, paper)
	log("천·소품 색 더함(DORM_HQ_SOFT)")


def extra(g, paper):
	"""옷 걸기(받아 둔 Clothes 세트) · 복도 문 앞 털 슬리퍼 줄(색 바꿈) · 복도 벽 공지문"""
	put, ext = g["put"], g["ext"]
	CW = g["CW"]
	# 1) 옷: Clothes 세트(@naira001)는 옷걸이 여러 벌이 한 줄 — 가운데 묶음은 옷걸이 스탠드에, 오른쪽 묶음은 문 옆 벽 고리에
	clothes = ext("sf_clothes_hanging")
	pick = lambda names: [m for m in clothes if m.get_name() in names]  # noqa: E731
	stand = []  # 스탠드 코트는 뺌: 사람이 입은 모양(팔 벌림) 그대로라 투명인간처럼 보임(사용자 11-30)
	hook = put(pick(("Object_11", "Object_12", "Object_13")), 655, 150, 88, 0, "G_Clothes_Hook", s=0.01, folder="HQ/Soft")
	# 옷걸이 고리가 없어 티셔츠가 벽 앞 허공에 떠 보였음(사용자 11-30) → 벽 고리 + 어깨 위 옷걸이 막대
	if hook:
		lo, hi = bounds(hook)
		cx, cy, top = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2]
		wood = g["make_color_mat"]("M_HQ_HangerWood", (0.55, 0.40, 0.26), 0.5)
		metal = g["make_color_mat"]("M_HQ_HookMetal", (0.25, 0.25, 0.27), 0.35)
		slab("G_Clothes_HookPeg", (cx, (146 + cy) / 2, top + 6), (2.0, max(2.0, cy - 146 + 2), 2.0), 0, metal)
		slab("G_Clothes_HookBar", (cx, cy, top + 0.5), (36.0, 1.6, 1.6), 0, wood)
		slab("G_Clothes_HookNeck", (cx, cy, top + 3.5), (1.0, 1.0, 6.0), 0, metal)
	# 받은 옷이 검은색이라 무거움 → 무늬는 남기고 베이지 코트·분홍 티로
	if clothes:
		for acts, col, nm in ((stand, (0.70, 0.60, 0.46), "beige"), (hook, ROSE, "rose")):
			for a in acts:
				# 옷 텍스처가 거의 검은색이라 색 바꾸기(밝기 × 색)로는 어둡게만 나옴 → 천 색 재질로 칠함
				inst = g["make_color_mat"](f"M_HQ_Cloth_{nm}", col, 0.92)
				for i in range(a.static_mesh_component.get_num_materials()):
					a.static_mesh_component.set_material(i, inst)
	# 2) 복도 방문 앞 털 슬리퍼 세 켤레(분홍·민트·버터) — 원래 무늬는 남기고 색만
	sl = ext("sf_fuzzy_slippers")
	if sl:
		_, t0 = R._src_textures(sl[0])
		tint = make_tint_master(t0.get("BaseColorTexture"))
		for k, (x, col, nm) in enumerate(((615, ROSE, "rose"), (652, MINT, "mint"), (689, BUTTER, "butter"))):
			acts = put(sl, x, CW / 2 - 22, 0, -90 + (k - 1) * 8, f"C_Slippers_{nm}", folder="HQ/Soft")
			for a in acts:
				mesh = a.static_mesh_component.static_mesh
				_, tx = R._src_textures(mesh)
				if "BaseColorTexture" in tx:
					inst = R.mi(f"MI_HQ_Slipper_{nm}_{mesh.get_name()[-8:]}", tint, {"K": 1.8, "Amount": 0.9}, {"Tint": col}, {"BaseColorTexture": tx["BaseColorTexture"]})
					a.static_mesh_component.set_material(0, inst)
	# 3) 복도 북쪽 벽 공지문(A4) 세 장 — 벽 앞면 y ≈ CW/2 - 2
	y = CW / 2 - 2.3
	# (처음엔 x 262~318에 붙였는데 분전반 뒤에 가려짐 → 방문 오른쪽 빈 벽으로)
	for i, (x, z, kind, yaw) in enumerate(((702, 160, "white", 0), (730, 155, "yellow", 0), (758, 162, "pink", 0))):
		slab(f"C_Notice_{i}", (x, y, z), (21.0, 0.3, 29.7), yaw, paper[kind])
	slab("C_Notice_Tape", (730, y - 0.2, 171), (6.0, 0.3, 2.0), 0, paper["white"])



def relayout_string_lights():
	"""침대 위 전구·사진 줄(Bulb_/Wire_/BedPhoto_/BulbLight_)을 서쪽 벽 회벽 칸 안 · 회벽 면으로 옮김.
	2단계(finish_hq_slice.py)에서 부름 — 짓는 순간엔 벽 충돌이 아직 없어 기둥·회벽을 못 잼(look §15-16)"""
	import wall_snap
	world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
	acts = eas.get_all_level_actors()
	grp = [a for a in acts if a.get_actor_label().startswith(("Bulb_", "Wire_", "BedPhoto_", "BulbLight_"))]
	bunk = [a for a in acts if a.get_actor_label() == "Bunk_W"]
	if not grp or not bunk:
		return
	lo_b, hi_b = bounds(bunk)
	lo_g, hi_g = bounds([a for a in grp if isinstance(a, unreal.StaticMeshActor)])
	ign = [a for a in acts if not a.get_actor_label().startswith(("R_West", "W_", "End_"))]
	spans, deep = wall_snap.plaster_spans(world, (-1, 0), lo_b[0] + 30, lo_b[1] - 40, hi_b[1] + 40, (lo_g[2] + 2, (lo_g[2] + hi_g[2]) / 2, hi_g[2] - 2), ign)
	spans = [sp for sp in spans if sp[1] - sp[0] > 40]
	if not spans or deep is None:
		log("전구 줄: 회벽 칸을 못 찾음")
		return
	s0, s1 = max(spans, key=lambda sp: sp[1] - sp[0])
	y0n, y1n = s0 + 5, s1 - 5
	k = (y1n - y0n) / max(1.0, hi_g[1] - lo_g[1])
	dx = deep - lo_g[0] + 0.3
	for a in grp:
		l = a.get_actor_location()
		a.set_actor_location(unreal.Vector(l.x + dx, y0n + (l.y - lo_g[1]) * k, l.z), False, False)
		if a.get_actor_label().startswith("Wire_"):
			sc = a.get_actor_scale3d()
			a.set_actor_scale3d(unreal.Vector(sc.x, sc.y * k, sc.z))
	log(f"전구 줄: 회벽 칸 y {y0n:.0f}..{y1n:.0f} · 벽 쪽으로 {dx:.1f} cm · 가로 {k:.2f}배")
