"""별관 전체 회색 상자: building-layout.md §14~§18 평면(1~4층 + 옥상)을 실제 치수로 짓는다. 크기·배치는 [작업값].
실행(끝나면 편집기가 닫힘):
  UnrealEditor.exe DormHorror.uproject -ExecutePythonScript="<이 파일>"
평면 숫자는 tools/dev/building_plan.py와 같다. 한쪽을 바꾸면 다른 쪽도 고친다.
좌표: 평면 x = 동(→ UE +X), 평면 y = 북(→ UE -Y), 남서 바깥 모서리가 원점. 평면은 m, 높이는 cm.
"""
import os

import unreal

MAP = "/Game/Maps/Dorm_Blockout"
# 모듈 키트 스타일 (Scripts/build_kit.py): "Toon" / "Real" / "none"(회색 상자만). 환경 변수 DORM_KIT_STYLE로 고름 [작업값]
KIT = os.environ.get("DORM_KIT_STYLE", "Toon")
KIT = None if KIT.lower() == "none" else KIT
KIT_CACHE = {}
# 룩: "toon" = 화풍 S06 빛 + S31 셀 셰이딩 [확정, 사용자 11-29] (색 팔레트 + PP_Toon 후처리) / "gray" = 회색 상자 색
LOOK = os.environ.get("DORM_LOOK", "toon").lower()
# 툰 천장 등 = 아래만 비추는 사각 조명(rect) — 점광원이 천장에 밝은 타원·바닥에 둥근 고리를 만들어서 (look-exploration §13) [작업값]
LAMP = os.environ.get("DORM_LAMP", "rect" if LOOK == "toon" else "point").lower()
LAMP_K = float(os.environ.get("DORM_LAMP_K", "0.6"))  # 사각 천장 등 세기 배율 — 0.6 = 벽 얼룩이 가장 적음 (§13 시험 r3)
SHAFTS = os.environ.get("DORM_SHAFTS", "1" if LOOK == "toon" else "0") == "1"  # 창빛 줄기 판
# 해 방향 (build_world와 같게): 툰 = 남서쪽 낮은 해
SUN_PITCH, SUN_YAW = (-36.0, -70.0) if LOOK == "toon" else (-55.0, -55.0)
CUBE = "/Engine/BasicShapes/Cube.Cube"

# ---- 평면 [작업값] (building-layout §11·§17) ----
R, CW, CELL, N = 5.5, 2.4, 3.0, 3  # 방 깊이 · 복도 폭 · (옛) 방 폭 · 날개 가운데 칸 수
# 칸 폭은 칸마다 다름 (사용자 11-29 "2인실 기준으로 너무 작아"): 1인실 3.0m · 2인실·옛 큰 방 4.2m
W1, W2 = 3.0, 4.2
UP_W = {"S": [W2, W2, 1.8],  # S 마지막 = 청소 도구실
	 "W": [W1, W2, W1], "N": [W1, W1, W2], "E": [W2, W1, W1]}  # 2~4층 (S 마지막 = 층 휴게 코너)
F1_W = {"S": [3.0, 3.6, 3.6], "E": [3.4, 3.4, 3.4], "N": [3.0, 3.0, 4.2], "W": [3.6, 3.6, 3.0]}  # 1층
Y = sum(UP_W["S"])
# 매점 = 1층 N 끝 칸 + 북동 모서리, 휴게실·취사실 = 1층 E 3칸 (사용자 11-29 자리 바꿈) [작업값]
WING = R + CW
OUT = Y + 2 * WING
A, B = WING, WING + Y
FH, CH = 320.0, 260.0  # 층 높이 · 천장 높이 (§10 표)
T = 0.2  # 벽 두께 m
SLAB = 20.0
FLOORS = 4
X0 = OUT - R  # 남동 모서리(주 계단·엘리베이터) 정사각형의 서쪽 끝

# 주 계단: 두 번 꺾는 계단(한 번에 10단 · 16cm · 28cm). u = x - X0, v = y
STAIR_HOLE = (X0 + 1.7, X0 + 5.3, 0.1, 5.0)
ELEV = (X0 + 0.05, X0 + 1.6, 0.1, 5.3)
STEPS, RISE, RUN = 10, 16.0, 0.28

tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
MEL = unreal.MaterialEditingLibrary

MATS = {}
MESH = None
FOLDER = "Blockout"
COUNT = {"actors": 0}


def log(msg):
	unreal.log(f"[DormBlock] {msg}")


# ---------- 재질 (회색 상자 색 구분용) ----------
GRAY_COLORS = {
	"wall": (0.62, 0.62, 0.60), "outer": (0.55, 0.53, 0.50), "floor": (0.33, 0.32, 0.30), "ceil": (0.78, 0.78, 0.76),
	"door": (0.40, 0.25, 0.14), "locked": (0.30, 0.07, 0.07), "stair": (0.58, 0.42, 0.28), "elev": (0.42, 0.45, 0.50),
	"ground": (0.20, 0.24, 0.18), "furn": (0.52, 0.47, 0.40), "roof": (0.45, 0.44, 0.42),
	"exit": (0.10, 0.55, 0.22), "red": (0.60, 0.07, 0.05),
}
# S06 애니 배경(크림 벽 · 푸른 벽 · 따뜻한 창빛) + S31 셀 셰이딩(나무색 문·가구) 팔레트 [작업값]
TOON_COLORS = dict(GRAY_COLORS,
	wall=(0.86, 0.82, 0.74), outer=(0.50, 0.63, 0.80), floor=(0.68, 0.60, 0.50), ceil=(0.93, 0.91, 0.87),
	door=(0.58, 0.34, 0.16), locked=(0.42, 0.16, 0.12), stair=(0.66, 0.46, 0.28), elev=(0.48, 0.58, 0.70),
	furn=(0.72, 0.52, 0.32), roof=(0.62, 0.60, 0.56), ground=(0.40, 0.52, 0.32), frame=(0.56, 0.37, 0.21))
GRAY_COLORS["frame"] = GRAY_COLORS["elev"]
# 툰 재질 1차: 이 색 이름은 무늬 재질(Scripts/build_look.py M_DormSurface)의 인스턴스 — 숫자 = Pattern (look-exploration §14) [작업값]
SURFACE = {"floor": 1.0, "wall": 2.0, "outer": 3.0} if LOOK == "toon" else {}
COLORS = TOON_COLORS if LOOK == "toon" else GRAY_COLORS


def make_mats():
	parent = unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial")
	surf = unreal.load_asset("/Game/Look/M_DormSurface") if SURFACE and eal.does_asset_exist("/Game/Look/M_DormSurface") else None
	try:
		log(f"부모 재질 색 이름: {[str(n) for n in MEL.get_vector_parameter_names(parent)]}")
	except Exception as e:  # noqa: BLE001
		log(f"색 이름 못 읽음: {e}")
	for k, c in COLORS.items():
		path = f"/Game/Blockout/MI_Block_{k}"
		if eal.does_asset_exist(path):
			mi = unreal.load_asset(path)
		else:
			mi = tools.create_asset(f"MI_Block_{k}", "/Game/Blockout", unreal.MaterialInstanceConstant,
				unreal.MaterialInstanceConstantFactoryNew())
		mi.set_editor_property("parent", surf if (surf and k in SURFACE) else parent)
		MEL.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(c[0], c[1], c[2], 1.0))
		if surf and k in SURFACE:
			MEL.set_material_instance_scalar_parameter_value(mi, "Pattern", SURFACE[k])
		MEL.update_material_instance(mi)
		eal.save_loaded_asset(mi)
		MATS[k] = mi


# ---------- 상자 ----------
def P(x, y, z):
	return unreal.Vector(x * 100.0, -y * 100.0, z)


def rbox(name, x1, x2, y1, y2, za, zb, mat="wall"):
	"""평면 [x1,x2]×[y1,y2] m, 높이 [za,zb] cm 인 상자"""
	x1, x2 = min(x1, x2), max(x1, x2)
	y1, y2 = min(y1, y2), max(y1, y2)
	sx, sy, sz = (x2 - x1) * 100.0, (y2 - y1) * 100.0, zb - za
	if sx < 1 or sy < 1 or sz < 1:
		return None
	a = eas.spawn_actor_from_class(unreal.StaticMeshActor, P((x1 + x2) / 2, (y1 + y2) / 2, (za + zb) / 2))
	a.set_actor_label(name)
	a.set_actor_scale3d(unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))
	smc = a.static_mesh_component
	smc.set_static_mesh(MESH)
	smc.set_material(0, MATS[mat])
	a.set_folder_path(FOLDER)
	COUNT["actors"] += 1
	return a


# 문·창 종류: (폭 m, 아래 cm, 위 cm, 채움 재질 또는 None)
OPEN = {
	"room": (0.9, 0, 210, "door"),  # 닫힌 방문
	"locked": (0.9, 0, 210, "locked"),  # 잠긴 문
	"opening": (1.0, 0, 210, None),  # 열린 출입구
	"wide": (2.0, 0, 230, None),  # 매점·휴게 같은 넓은 입구
	"arch": (2.4, 0, 250, None),  # 현관 홀 ↔ 복도
	"window": (1.2, 90, 210, None),
	"court": (1.6, 90, 220, None),  # 중정 창
	"small": (0.8, 150, 210, None),  # 화장실 높은 창
	"endwin": (1.0, 80, 220, None),  # 4층 '복도 끝' 창문(수칙 6)
	"outdoor": (1.8, 0, 230, None),  # 현관 바깥문
	"courtdoor": (1.2, 0, 220, None),  # 1층 중정 문
	"hatch": (1.2, 100, 200, None),  # 사감실 창구
}


def wall(name, axis, c, s1, s2, z0, ops=(), h=FH, mat="wall", ext=True):
	"""axis 'x' = y=c 선을 따라 x s1..s2 / 'y' = x=c 선을 따라 y s1..s2. ops = [(가운데 m, 종류)]"""
	e = T / 2

	def piece(a1, a2, za, zb, m=mat, th=e):
		if axis == "x":
			return rbox(name, a1, a2, c - th, c + th, z0 + za, z0 + zb, m)
		return rbox(name, c - th, c + th, a1, a2, z0 + za, z0 + zb, m)

	ex = e if ext else 0.0  # 칸 사이 벽은 늘이지 않음(바깥벽 면과 겹쳐 줄무늬가 생김)
	cur = s1 - ex
	for mid, kind in sorted(ops):
		w, lo, hi, fill = OPEN[kind]
		o1, o2 = mid - w / 2, mid + w / 2
		piece(cur, o1, 0, h)
		if lo > 0:
			piece(o1, o2, 0, lo)
		if hi < h:
			piece(o1, o2, hi, h)
		if fill:
			a = piece(o1, o2, lo, hi, fill, 0.03)
			if KIT and a:
				a.static_mesh_component.set_visibility(False)
		cur = o2
	piece(cur, s2 + ex, 0, h)


def slab(name, z_top, th, holes, mat, keep_court=False):
	"""바깥 정사각형 − 중정 − 구멍들을 격자로 나눠 상자로 채움"""
	outs = ([] if keep_court else [(A, B, A, B)]) + list(holes)
	xs = sorted({0.0, OUT, A, B, *[h[0] for h in holes], *[h[1] for h in holes]})
	ys = sorted({0.0, OUT, A, B, *[h[2] for h in holes], *[h[3] for h in holes]})
	for j in range(len(ys) - 1):
		cy = (ys[j] + ys[j + 1]) / 2
		run = None
		for i in range(len(xs) - 1):
			cx = (xs[i] + xs[i + 1]) / 2
			inside = not any(r[0] < cx < r[1] and r[2] < cy < r[3] for r in outs)
			if inside:
				run = (run[0] if run else xs[i], xs[i + 1])
			elif run:
				rbox(name, run[0], run[1], ys[j], ys[j + 1], z_top - th, z_top, mat)
				run = None
		if run:
			rbox(name, run[0], run[1], ys[j], ys[j + 1], z_top - th, z_top, mat)


def kit(name, x, y, z, yaw, mat="ceil"):
	"""모듈 키트 부품 하나 놓기. (x,y) 평면 m, z cm, yaw = 부품 앞(+X)이 볼 방향. 충돌 없음(장식)"""
	if not KIT:
		return None
	path = f"/Game/Kit/{KIT}/{name}"
	if path not in KIT_CACHE:
		KIT_CACHE[path] = unreal.load_asset(path)
	a = eas.spawn_actor_from_class(unreal.StaticMeshActor, P(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
	a.set_actor_label(f"Kit_{name}")
	smc = a.static_mesh_component
	smc.set_static_mesh(KIT_CACHE[path])
	smc.set_material(0, MATS[mat])
	smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
	a.set_folder_path(FOLDER + "_Kit")
	COUNT["kit"] = COUNT.get("kit", 0) + 1
	return a


def kit_door(kind, x, y, z0, yaw, plate=True):
	"""문 구멍 하나에 문틀(+문짝·번호판). (x,y) = 벽 앞면(복도 쪽) 가운데"""
	if kind not in ("room", "locked", "opening"):
		return
	kit("SM_DoorFrame", x, y, z0, yaw)
	if kind in ("room", "locked"):
		kit("SM_DoorLeaf", x, y, z0, yaw, "door" if kind == "room" else "locked")
	if plate:
		kit("SM_Plate", x, y, z0 + 224, yaw, "elev")


def label(text, x, y, z, yaw, size=22.0, color=(0.05, 0.05, 0.05)):
	a = eas.spawn_actor_from_class(unreal.TextRenderActor, P(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
	a.set_actor_label(f"Label_{text}")
	t = a.text_render
	t.set_text(text)
	t.set_world_size(size)
	t.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
	t.set_text_render_color(unreal.Color(r=int(color[0] * 255), g=int(color[1] * 255), b=int(color[2] * 255), a=255))
	a.set_folder_path(FOLDER)


def light(name, x, y, z, cd, color=(1.0, 0.95, 0.88), tag="Dorm_Ceiling", radius=650.0, shadows=False, size=(60.0, 60.0), yaw=0.0):
	"""천장 등. LAMP == "rect"이고 낮 천장 등(Dorm_Ceiling)이면 아래를 비추는 사각 조명(size = 길이·폭 cm, yaw = 긴 쪽 방향)"""
	if LAMP == "rect" and tag == "Dorm_Ceiling":
		a = eas.spawn_actor_from_class(unreal.RectLight, P(x, y, z + 20), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=yaw))
		a.set_actor_label(name)
		c = a.rect_light_component
		c.set_editor_property("source_width", size[0])
		c.set_editor_property("source_height", size[1])
		c.set_editor_property("barn_door_angle", 45.0)  # 70 = 벽에 둥근 얼룩, 30 = 가장자리가 딱딱함
		c.set_editor_property("barn_door_length", 25.0)
		cd = cd * LAMP_K
	else:
		a = eas.spawn_actor_from_class(unreal.PointLight, P(x, y, z))
		a.set_actor_label(name)
		c = a.point_light_component
	c.set_mobility(unreal.ComponentMobility.MOVABLE)
	c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
	c.set_intensity(cd)
	c.set_light_color(unreal.LinearColor(*color, 1.0))
	c.set_attenuation_radius(radius)
	c.set_cast_shadows(shadows)
	a.tags = [tag]
	a.set_folder_path(FOLDER)
	return a


SHAFT_MAT = {}


def shaft(name, x, y, z0, op):
	"""창빛 줄기: 창(가운데 x, 벽 안쪽 면 y, 폭·아래·위)에서 해 방향으로 뻗는 빛 판 3장(축 둘레 0·60·120°).
	셀 셰이딩 뒤에 덧그림(M_LightShaft = 더하기·DOF 뒤 반투명) — 진짜 볼류메트릭 안개는 셀 단계에 묻혀서 안 보임 (look-exploration §13)"""
	if "m" not in SHAFT_MAT:
		SHAFT_MAT["m"] = unreal.load_asset("/Game/Look/M_LightShaft") if eal.does_asset_exist("/Game/Look/M_LightShaft") else None
		SHAFT_MAT["plane"] = unreal.load_asset("/Engine/BasicShapes/Plane.Plane")
	if SHAFT_MAT["m"] is None:
		return
	import math
	w, lo, hi, _ = op
	p, yw = math.radians(-SUN_PITCH), math.radians(SUN_YAW)
	# 해 빛이 나아가는 방향(평면 m 좌표: x 동, y 북, z 위)
	d = (math.cos(p) * math.cos(yw), -math.cos(p) * math.sin(yw), -math.sin(p))
	zc = (lo + hi) / 2 / 100.0  # 창 가운데 높이 m
	L = min(zc / -d[2], 4.5)  # 창 가운데에서 바닥까지(최대 4.5m)
	cx, cy, cz = x + d[0] * L / 2, y + d[1] * L / 2, zc + d[2] * L / 2
	rot = unreal.MathLibrary.make_rot_from_x(unreal.Vector(d[0], -d[1], d[2]))
	for k, roll in enumerate((0.0, 60.0, 120.0)):
		a = eas.spawn_actor_from_class(unreal.StaticMeshActor, P(cx, cy, z0 + cz * 100),
			unreal.Rotator(roll=roll, pitch=rot.pitch, yaw=rot.yaw))
		a.set_actor_label(f"{name}_{k}")
		smc = a.static_mesh_component
		smc.set_static_mesh(SHAFT_MAT["plane"])
		smc.set_material(0, SHAFT_MAT["m"])
		smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
		smc.set_cast_shadow(False)
		a.set_actor_scale3d(unreal.Vector(L, w * 0.9, 1.0))  # 판 100cm 기준: 길이 L m, 폭 = 창 폭
		a.tags = ["Dorm_DayOnly"]  # 밤엔 숨김(DormGameMode::ApplyPhaseLighting)
		a.set_folder_path(FOLDER + "_Shaft")


def thing(id_, x1, x2, y1, y2, za, zb):
	"""쓰는 물건(data/interactables.csv 의 Id)"""
	a = eas.spawn_actor_from_class(unreal.DormInteractable, P((x1 + x2) / 2, (y1 + y2) / 2, (za + zb) / 2))
	a.set_actor_label(f"I_{id_}")
	a.set_actor_scale3d(unreal.Vector((x2 - x1), (y2 - y1), (zb - za) / 100.0))
	a.set_editor_property("id", id_)
	a.set_folder_path(FOLDER)
	return a


# ---------- 층 설계 ----------
# 칸 하나 = (표시, 문 종류, 칸 수) · None = 앞 칸에 합쳐짐. 순서: S/N 서→동, W/E 남→북 (building_plan.MID와 같음)
def upper_mids(f):
	vacant = (3, 5, 6, 7, 8, 9, 10) if f == 4 else ()

	def cell(n):
		if n == 4:
			return (f"{f}04", "locked", 1)  # 옛 큰 방(빈 창고)
		if n in vacant:
			return (f"{f}{n:02d}", "locked", 1)
		if f == 2 and n == 1:
			return ("201", "opening", 1)  # 시험용으로 열어 둔 2인실
		return (f"{f}{n:02d}", "room", 1)

	return {
		"S": [cell(2), cell(1), ("JANITOR", "room", 1)],
		"W": [cell(3), cell(4), cell(5)],
		"N": [cell(6), cell(7), cell(8)],
		"E": [cell(11), cell(10), cell(9)],
	}


F1_MIDS = {
	"S": [("HALL", "arch", 1), ("OFFICE", "opening", 2), None],
	"E": [("LOUNGE", "wide", 3), None, None],
	"N": [("LAUNDRY", "opening", 2), None, ("SHOP", "wide", 1)],
	"W": [("STORAGE", "locked", 2), None, ("OLD", "locked", 1)],
}
# 모서리: h = 가로선(y=R 또는 y=OUT-R) 조각, v = 세로선 조각. None = 막힌 벽, "open" = 벽 없음, 그 밖 = OPEN 종류
CORNERS = {
	1: {"SE": ("STAIRS", "open", "open"), "SW": (("WC-W", "WC-M"), "opening", "opening"), "NE": ("SHOP", "wide", None),
		"NW": ("EXIT-B1", "locked", "open")},
	"up": {"SE": ("STAIRS", "open", "open"), "SW": ("WC+SHOWER", "opening", None), "NE": ("LOUNGE", "wide", None),
		"NW": ("EXIT", "locked", "open")},
}
MERGE = {1: {("N", N)}}  # 1층 매점 = N 마지막 칸 + 북동 모서리 → 그 사이 벽만 뺌


def edges(widths):
	e = [A]
	for w in widths:
		e.append(e[-1] + w)
	return e


def cell_span(ws, i, span):
	"""칸 i부터 span칸의 (시작, 끝) — S/N은 x, W/E는 y"""
	e = edges(ws)
	return e[i], e[i + span]


def build_floor(f):
	global FOLDER
	FOLDER = f"Blockout/F{f}"
	z0 = (f - 1) * FH
	mids = F1_MIDS if f == 1 else upper_mids(f)
	corners = CORNERS[1] if f == 1 else CORNERS["up"]
	merge = MERGE.get(f, set())
	widths = F1_W if f == 1 else UP_W

	# 바닥 · 천장
	slab(f"F{f}_Floor", z0, SLAB, [] if f == 1 else [STAIR_HOLE], "floor")
	slab(f"F{f}_Ceil", z0 + CH + 10, 10, [STAIR_HOLE], "ceil")

	# --- 복도 쪽 벽 (방·모서리 ↔ 복도) ---
	lines = {  # side: (축, 선 위치, 문 표시 쪽 바깥 방향 yaw, 복도 쪽으로 미는 방향)
		"S": ("x", R, -90.0, +1), "N": ("x", OUT - R, 90.0, -1),
		"W": ("y", R, 0.0, +1), "E": ("y", OUT - R, 180.0, -1),
	}
	for side, (axis, c, yaw, push) in lines.items():
		ops = []
		cells = mids[side]
		i = 0
		while i < N:
			e = cells[i]
			if e is None:
				i += 1
				continue
			name, kind, span = e
			s1, s2 = cell_span(widths[side], i, span)
			m = (s1 + s2) / 2
			ops.append((m, kind))
			off = c + push * (T / 2 + (0.045 if KIT else 0.02))
			face = c + push * T / 2
			fx, fy = (m, face) if axis == "x" else (face, m)
			kit_door(kind, fx, fy, z0, yaw)
			lz = z0 + (240 if KIT else 232)
			if axis == "x":
				label(name, m, off, lz, yaw, 13 if KIT else 22)
			else:
				label(name, off, m, lz, yaw, 13 if KIT else 22)
			i += span
		wall(f"F{f}_{side}_CorrWall", axis, c, A, B, z0, ops)

	# 모서리 조각: (모서리, 가로/세로, 선, 범위)
	seg = {
		("SW", "h"): ("x", R, R, A), ("SW", "v"): ("y", R, R, A),
		("SE", "h"): ("x", R, B, OUT - R), ("SE", "v"): ("y", OUT - R, R, A),
		("NW", "h"): ("x", OUT - R, R, A), ("NW", "v"): ("y", R, B, OUT - R),
		("NE", "h"): ("x", OUT - R, B, OUT - R), ("NE", "v"): ("y", OUT - R, B, OUT - R),
	}
	for (k, hv), (axis, c, s1, s2) in seg.items():
		name, h, v = corners[k]
		kind = h if hv == "h" else v
		if isinstance(name, tuple):  # 가로·세로 문이 서로 다른 방 (1층 여자/남자 화장실)
			name = name[0] if hv == "h" else name[1]
		if kind == "open":
			continue
		ops = [((s1 + s2) / 2, kind)] if kind else []
		wall(f"F{f}_{k}_{hv}", axis, c, s1, s2, z0, ops)
		if kind:
			yaw = {("SW", "h"): -90, ("NW", "h"): 90, ("NE", "h"): 90, ("SW", "v"): 0, ("NE", "v"): 180}.get((k, hv), 0)
			push = 1 if yaw in (-90, 0) else -1
			off = c + push * (T / 2 + 0.02)
			face = c + push * T / 2
			kit_door(kind, *(((s1 + s2) / 2, face) if axis == "x" else (face, (s1 + s2) / 2)), z0, yaw, plate=False)
			if axis == "x":
				label(name, (s1 + s2) / 2, off, z0 + 232, yaw, 16)
			else:
				label(name, off, (s1 + s2) / 2, z0 + 232, yaw, 16)

	# --- 칸 사이 벽 ---
	parts = {"S": ("y", 0.0, R), "N": ("y", OUT - R, OUT), "W": ("x", 0.0, R), "E": ("x", OUT - R, OUT)}
	for side, (axis, d1, d2) in parts.items():
		cells = mids[side]
		for i in range(N + 1):
			if 0 < i < N and cells[i] is None:
				continue
			if (side, i) in merge:
				continue
			pos = edges(widths[side])[i]
			ops = []
			if f == 1 and side == "S" and i == 1:
				ops = [(2.2, "hatch")]  # 사감실 창구 → 현관 홀
			# 칸 사이 벽은 pos 선, d1..d2 범위 (S/N은 세로벽, W/E는 가로벽)
			wall(f"F{f}_{side}_Part{i}", "y" if axis == "y" else "x", pos, d1 + T / 2, d2 - T / 2, z0, ops, ext=False)

	if f == 1:  # 남서: 여자 화장실(남쪽) ↔ 남자 화장실(서쪽) 사이 벽
		wall("F1_SW_WCsplit", "x", R, 0.0 + T / 2, R - T / 2, z0, ext=False)
		light("F1_L_WC_M", R / 2, R + CW / 2, z0 + CH - 25, 6.0)

	# 북서: 막다른 구석(복도가 서쪽 바깥벽까지 이어짐) ↔ 비상계단 방
	wall(f"F{f}_NW_nook", "x", OUT - R, 0.0, R, z0)

	# --- 중정 쪽 벽 ---
	mids_c = [A + (i + 0.5) * Y / N for i in range(N)]  # 중정 창·복도 불은 고르게 3개
	cc = {sd: [(a + b) / 2 for a, b in zip(edges(widths[sd]), edges(widths[sd])[1:])] for sd in widths}  # 칸 가운데
	for side, (axis, c) in {"S": ("x", A), "N": ("x", B), "W": ("y", A), "E": ("y", B)}.items():
		ops = [(m, "court") for m in mids_c]
		if f == 1 and side == "E":
			ops[1] = (mids_c[1], "courtdoor")
		wall(f"F{f}_{side}_CourtWall", axis, c, A, B, z0, ops, mat="outer")
		s_, kyaw = {"S": (-1, 90.0), "N": (1, -90.0), "W": (-1, 180.0), "E": (1, 0.0)}[side]
		face = c + s_ * T / 2
		for m, kind in ops:
			if kind != "court":
				continue
			fx, fy = (m, face) if axis == "x" else (face, m)
			kit("SM_Window", fx, fy, z0 + 90, kyaw, "frame")
			kit("SM_Radiator", fx, fy, z0, kyaw, "ceil")

	# --- 바깥벽 ---
	def win(sd):
		return [(m, "window") for m in cc[sd]]
	outer = {
		"S": ("x", 0.0, win("S") + [(A / 2, "small")]),
		"N": ("x", OUT, win("N") + [(B + WING / 2, "small")]),
		"W": ("y", 0.0, win("W") + [(A / 2, "small")]),
		"E": ("y", OUT, win("E") + [(B + WING / 2, "small")]),
	}
	if f == 1:
		outer["S"] = ("x", 0.0, [(cc["S"][0], "outdoor")] + win("S")[1:] + [(A / 2, "small")])
		outer["E"] = ("y", OUT, win("E") + [(B + 1.2, "opening"), (B + 4.6, "window")])  # 매점 뒷문(알바생 출입)
	if f == 4:
		outer["W"][2].append((B + CW / 2, "endwin"))
	for side, (axis, c, ops) in outer.items():
		wall(f"F{f}_{side}_Outer", axis, c, 0.0, OUT, z0, ops, mat="outer")
	if SHAFTS:
		for m, kind in outer["S"][2]:
			if kind == "window":
				shaft(f"F{f}_Shaft{m:.1f}", m, T / 2, z0, OPEN[kind])

	# --- 주 계단 · 엘리베이터 ---
	rbox(f"F{f}_Elevator", *ELEV, z0, z0 + FH, "elev")
	label("ELEV", ELEV[0] + 0.8, ELEV[3] + 0.02, z0 + 150, -90.0, 18)
	for k in range(STEPS):
		top = z0 + RISE * (k + 1)
		rbox(f"F{f}_Stair1", X0 + 3.6, X0 + 5.3, 5.0 - RUN * (k + 1), 5.0 - RUN * k, top - 36, top, "stair")
		top2 = z0 + FH / 2 + RISE * (k + 1)
		rbox(f"F{f}_Stair2", X0 + 1.7, X0 + 3.4, 2.2 + RUN * k, 2.2 + RUN * (k + 1), top2 - 36, top2, "stair")
	rbox(f"F{f}_Landing", X0 + 1.7, X0 + 5.3, 0.1, 2.2, z0 + FH / 2 - SLAB, z0 + FH / 2, "stair")
	rbox(f"F{f}_StairWall", X0 + 3.4, X0 + 3.6, 2.2, 5.0, z0, z0 + FH, "wall")
	label(f"{f}F", X0 + 4.45, A - 0.12, z0 + 200, 90.0, 40, (0.6, 0.1, 0.05))

	# --- 불: 복도(방마다 1) · 공용 공간 · 비상구 ---
	zc = z0 + CH - 25
	m0, m1 = R + CW / 2, OUT - R - CW / 2
	pts = [(m, m0) for m in mids_c] + [(m, m1) for m in mids_c] + [(m0, m) for m in mids_c] + [(m1, m) for m in mids_c]
	pts += [(m0, m0), (m1, m0), (m0, m1), (m1, m1)]
	for i, (x, y) in enumerate(pts):
		along_x = abs(y - m0) < 0.01 or abs(y - m1) < 0.01  # 남·북 복도는 동서로 김
		lyaw = 90.0 if along_x and not (abs(x - m0) < 0.01 or abs(x - m1) < 0.01) else 0.0
		if LOOK == "toon":
			light(f"F{f}_L_Corr{i}", x, y, zc, 8.0, (1.0, 0.95, 0.88), radius=900.0, size=(110.0, 35.0), yaw=lyaw)
		else:
			light(f"F{f}_L_Corr{i}", x, y, zc, 7.0, (0.92, 1.0, 0.95))
		kit("SM_Lamp", x, y, z0 + CH, lyaw)
	h1 = (mids_c[0] + mids_c[1]) / 2
	for x, y in ((h1, m0), (m1, h1), (h1, m1), (m0, h1)):
		kit("SM_Hatch", x, y, z0 + CH, 0.0)
	kit("SM_Exit", X0 + 2.0, A - T / 2, z0 + 215, 90.0, "exit")  # 계단 쪽 벽
	kit("SM_Extinguisher", A - 0.4, R + T / 2, z0, -90.0, "red")
	light(f"F{f}_L_Stair", X0 + 2.5, 5.5, zc, 6.0)
	if f > 1:
		light(f"F{f}_L_Wet", A / 2, R / 2, zc, 8.0)  # 화장실·샤워실·세면 (남서)
	light(f"F{f}_L_Exit", m1, m0, z0 + 230, 1.5, (0.3, 1.0, 0.45), "Dorm_Night", 500.0)
	light(f"F{f}_L_ExitNW", R / 2, B + CW / 2, z0 + 230, 1.0, (0.3, 1.0, 0.45), "Dorm_Night", 400.0)


def furnish_f1():
	global FOLDER
	FOLDER = "Blockout/F1_Furniture"
	# 사감실 (S 1~2칸): 창구 앞 책상 · 택배 선반 · 숙직 침대
	HX = A + F1_W["S"][0]  # 현관 홀 ↔ 사감실 벽(창구)
	thing("desk", HX + 0.2, HX + 0.9, 1.4, 3.0, 0, 75)
	rbox("Office_Shelf", B - 0.5, B - 0.1, 2.6, 4.6, 0, 180, "furn")  # 택배 선반
	thing("bed", B - 1.0, B - 0.15, 0.3, 2.3, 0, 45)
	rbox("Office_KeyBox", HX + 0.12, HX + 0.2, 3.6, 4.2, 120, 180, "furn")
	light("F1_L_Office0", HX + 1.8, 2.7, CH - 25, 12.0)
	light("F1_L_Office1", B - 1.8, 2.7, CH - 25, 12.0)
	# 현관 홀: 신발장 · 우편함
	rbox("Hall_ShoeRack", A + 0.15, A + 0.55, 0.6, 4.4, 0, 120, "furn")
	rbox("Hall_Mailbox", HX - 0.5, HX - 0.15, 3.3, 4.6, 100, 170, "furn")
	light("F1_L_Hall", (A + HX) / 2, 2.7, CH - 25, 9.0)

	# 세탁실 (N 0~1칸): 세탁기 6 · 건조기 2(겹쳐 쌓기)
	for i in range(6):
		x = A + 0.3 + i * 0.75
		rbox("Laundry_Washer", x, x + 0.65, OUT - 0.85, OUT - 0.2, 0, 90, "ceil")
		if i < 2:
			rbox("Laundry_Dryer", x, x + 0.65, OUT - 0.85, OUT - 0.2, 92, 180, "ceil")
	light("F1_L_Laundry0", A + 1.5, OUT - R / 2, CH - 25, 9.0)
	light("F1_L_Laundry1", A + 4.5, OUT - R / 2, CH - 25, 9.0)
	# 휴게실·취사실 (E 3칸): 소파 · 낮은 탁자 · TV · 싱크대 · 냉장고 · 전자레인지 자리 · 쪽지 게시판
	rbox("Lounge_Sofa", X0 + 1.2, X0 + 3.4, A + 0.3, A + 1.2, 0, 80, "furn")
	rbox("Lounge_Table", X0 + 1.6, X0 + 3.0, A + 1.8, A + 2.6, 0, 45, "furn")
	rbox("Lounge_TV", X0 + 1.7, X0 + 2.9, A + 4.2, A + 4.4, 80, 160, "elev")
	rbox("Kitchen_Counter", OUT - 0.75, OUT - 0.15, A + 5.0, B - 1.2, 0, 90, "furn")
	rbox("Kitchen_Fridge", OUT - 0.85, OUT - 0.15, B - 1.1, B - 0.2, 0, 185, "ceil")
	rbox("Lounge_NoteBoard", X0 + 0.12, X0 + 0.2, A + 0.5, A + 2.5, 110, 200, "furn")
	for i, y in enumerate((A + 1.7, A + 5.1, A + 8.5)):
		light(f"F1_L_Lounge{i}", X0 + R / 2, y, CH - 25, 9.0)
	# 매점 (N 끝 칸 + 북동 모서리, ㄱ자): 진열대 2줄 · 북쪽 벽 냉장 쇼케이스 · 계산대 · 뒷문(동쪽 바깥)
	SX = A + F1_W["N"][0] + F1_W["N"][1]  # 세탁실 ↔ 매점 벽
	for y in (OUT - R + 1.3, OUT - R + 3.0):
		rbox("Shop_Shelf", SX + 0.8, OUT - 1.6, y, y + 0.6, 0, 150, "furn")
	rbox("Shop_Fridge", SX + 0.4, OUT - 0.4, OUT - 0.75, OUT - 0.15, 0, 200, "elev")
	rbox("Shop_Counter", X0 + 1.2, X0 + 3.2, B + 0.6, B + 1.3, 0, 100, "furn")
	for i, (x, y) in enumerate(((SX + 2.0, OUT - R / 2), (B + 1.5, OUT - R / 2), (X0 + 3.0, OUT - R / 2), (X0 + R / 2, B + 1.2))):
		light(f"F1_L_Shop{i}", x, y, CH - 25, 10.0, (0.95, 1.0, 1.0))
	light("F1_L_WC", A / 2, R / 2, CH - 25, 6.0)


def furnish_201():
	"""2층 201호(2인실)를 열어 두고 가구를 넣어 크기 감 보기"""
	global FOLDER
	FOLDER = "Blockout/F2_Furniture"
	z0 = FH
	x1, x2 = A + UP_W["S"][0], A + UP_W["S"][0] + UP_W["S"][1]
	for xa, xb in ((x1 + 0.1, x1 + 1.0), (x2 - 1.0, x2 - 0.1)):
		rbox("R201_Bed", xa, xb, 0.2, 2.2, z0, z0 + 45, "furn")
	for xa, xb in ((x1 + 0.1, x1 + 0.7), (x2 - 0.7, x2 - 0.1)):
		rbox("R201_Desk", xa, xb, 2.4, 3.6, z0, z0 + 75, "furn")
		rbox("R201_Wardrobe", xa, xb, 4.0, 5.1, z0, z0 + 200, "furn")
	light("F2_L_R201", (x1 + x2) / 2, R / 2, z0 + CH - 25, 9.0)
	rbox("F2_Lounge_Water", OUT - 0.7, OUT - 0.2, OUT - R + 0.3, OUT - R + 0.8, z0, z0 + 130, "ceil")
	rbox("F2_Lounge_Sofa", OUT - 3.0, OUT - 0.3, OUT - 1.1, OUT - 0.3, z0, z0 + 80, "furn")
	light("F2_L_Lounge", OUT - R / 2, OUT - R / 2, z0 + CH - 25, 9.0)


def build_roof():
	global FOLDER
	FOLDER = "Blockout/Roof"
	z0 = FLOORS * FH
	slab("Roof_Slab", z0, SLAB, [STAIR_HOLE], "roof")
	# 바깥 난간 · 중정 난간
	for side, (axis, c) in {"S": ("x", 0.0), "N": ("x", OUT), "W": ("y", 0.0), "E": ("y", OUT)}.items():
		wall(f"Roof_{side}_Parapet", axis, c, 0.0, OUT, z0, h=100, mat="outer")
	for side, (axis, c) in {"S": ("x", A), "N": ("x", B), "W": ("y", A), "E": ("y", B)}.items():
		wall(f"Roof_{side}_Rail", axis, c, A, B, z0, h=100, mat="outer")
	# 계단탑(남동): 옥상 문은 잠김 (점검 8)
	wall("Roof_Tower_N", "x", R, X0, OUT, z0, [(X0 + 2.55, "locked")], h=CH, mat="outer")
	wall("Roof_Tower_W", "y", X0, 0.0, R, z0, h=CH, mat="outer")
	wall("Roof_Tower_S", "x", 0.0, X0, OUT, z0, h=CH, mat="outer")
	wall("Roof_Tower_E", "y", OUT, 0.0, R, z0, h=CH, mat="outer")
	rbox("Roof_Tower_Lid", X0 - 0.1, OUT, 0.0, R + 0.1, z0 + CH, z0 + CH + 20, "roof")
	rbox("Roof_ElevMachine", *ELEV, z0, z0 + CH, "elev")
	# 물탱크(북동) · 옛 굴뚝(북서) · 옛 TV 안테나
	rbox("Roof_WaterTank", OUT - 5.0, OUT - 1.4, OUT - 5.0, OUT - 1.4, z0, z0 + 260, "elev")
	rbox("Roof_Chimney", 1.2, 3.0, OUT - 3.0, OUT - 1.2, z0, z0 + 350, "outer")
	rbox("Roof_Antenna", OUT / 2 + 4.9, OUT / 2 + 5.1, OUT - 3.0, OUT - 2.8, z0, z0 + 400, "elev")


def build_world():
	global FOLDER
	FOLDER = "Blockout/World"
	rbox("Ground", -300.0, OUT + 300.0, -300.0, OUT + 300.0, -60, -1, "ground")  # 창밖 지평선까지
	toon = LOOK == "toon"
	# 툰: 남서쪽 낮은 해 → 남쪽 방 창으로 따뜻한 빛이 깊게 들어옴 (S06)
	sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 3000),
		unreal.Rotator(roll=0.0, pitch=SUN_PITCH, yaw=SUN_YAW))
	sun.set_actor_label("Sun")
	sc = sun.light_component
	sc.set_intensity(10.0 if toon else 5.0)
	if toon:
		sc.set_light_color(unreal.LinearColor(1.0, 0.82, 0.62, 1.0))
	sc.set_editor_property("atmosphere_sun_light", True)
	sun.tags = ["Dorm_Ceiling"]
	sky = eas.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
	sky.set_actor_label("SkyAtmosphere")
	skl = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 2000))
	skl.set_actor_label("SkyLight")
	slc = skl.light_component
	slc.set_mobility(unreal.ComponentMobility.MOVABLE)
	slc.set_editor_property("real_time_capture", True)
	slc.set_intensity(1.3 if toon else 1.0)
	if toon:
		slc.set_light_color(unreal.LinearColor(0.82, 0.90, 1.0, 1.0))
	fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
	fog.set_actor_label("Fog")
	fog.component.set_fog_density(0.01)
	for a in (sun, sky, skl, fog):
		a.set_folder_path(FOLDER)
	ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
	ppv.set_actor_label("PPV")
	ppv.set_editor_property("unbound", True)
	s = ppv.settings
	s.set_editor_property("override_auto_exposure_bias", True)
	s.set_editor_property("auto_exposure_bias", -0.6 if toon else -1.5)  # 노출은 고정(r.DefaultFeature.AutoExposure=False). 툰 -0.6 = 사각 천장 등 0.6배에 맞춤
	s.set_editor_property("override_motion_blur_amount", True)  # 움직임 흐림 끔 (사용자 11-29 "어지러움")
	s.set_editor_property("motion_blur_amount", 0.0)
	if toon and eal.does_asset_exist("/Game/Look/PP_Toon"):
		wb = unreal.WeightedBlendables()
		wb.set_editor_property("array", [unreal.WeightedBlendable(weight=1.0, object=unreal.load_asset("/Game/Look/PP_Toon"))])
		s.set_editor_property("weighted_blendables", wb)
		s.set_editor_property("override_bloom_intensity", True)
		s.set_editor_property("bloom_intensity", 0.9)
		s.set_editor_property("override_color_saturation", True)
		s.set_editor_property("color_saturation", unreal.Vector4(1.35, 1.35, 1.35, 1.0))
		s.set_editor_property("override_color_contrast", True)
		s.set_editor_property("color_contrast", unreal.Vector4(1.12, 1.12, 1.12, 1.0))
		s.set_editor_property("override_white_temp", True)
		s.set_editor_property("white_temp", 7200.0)  # 기준 6500보다 높이면 화면이 따뜻해짐
	ppv.set_editor_property("settings", s)
	ppv.set_folder_path(FOLDER)
	ps = eas.spawn_actor_from_class(unreal.PlayerStart, P(B - 3.0, 3.0, 100), unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
	ps.set_actor_label("PlayerStart")
	ps.set_folder_path(FOLDER)


def main():
	global MESH
	MESH = unreal.load_asset(CUBE)
	make_mats()
	if eal.does_asset_exist(MAP):
		les.load_level(MAP)
		eas.destroy_actors(eas.get_all_level_actors())
	else:
		les.new_level(MAP)
	build_world()
	for f in range(1, FLOORS + 1):
		build_floor(f)
	furnish_f1()
	furnish_201()
	build_roof()
	les.save_current_level()
	log(f"레벨 저장 {MAP}: 키트 {KIT} 부품 {COUNT.get('kit', 0)}개 · 상자 {COUNT['actors']}개 · 전체 {len(eas.get_all_level_actors())}개 · 바깥 {OUT:g}m · 높이 {FLOORS * FH / 100:g}m")


main()
