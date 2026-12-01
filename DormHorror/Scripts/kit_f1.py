"""1층 칸(배경 4단계, building-layout §14·§15·§19-2 · 평면 tools/dev/building_plan.py F1_*): 키트 방 껍데기(kit_cells.room_cell) 위에
모델이 없는 것만 직접 짓는다 — 사감실 창구 벽 · 현관 바깥문·우편함 · 세탁기·건조기 · 매점 계산대·냉동고·상품·셔터·옛 배식구·자판기 · 취사대.
모델로 놓는 가구는 data/props.csv(office·shop·laundry·kitchen·entry 줄). 좌표 = 칸 로컬(복도 +x, 방 +y, 복도 가운데 y 0) — 층 짓기가 날개째 돌림.
"""
import math
import random

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
	unreal.log(f"[DormF1] {msg}")


def _m(g, name, rgb, rough=0.6, metallic=0.0):
	import hq_finish
	return hq_finish._mat(name, rgb, rough, metallic=metallic)


def _glow(name, rgb, k):
	import hq_spaces
	return hq_spaces._special_mat(name, rgb, 0.4, emissive=k)


def _cyl(g, label, x, y, z0, z1, r, mat, F, axis="z"):
	"""원기둥(엔진 Cylinder, 지름 100 · 높이 100) — axis = 기둥 방향"""
	cyl = unreal.load_asset("/Engine/BasicShapes/Cylinder.Cylinder")
	h = z1 - z0
	if axis == "z":
		a = eas.spawn_actor_from_object(cyl, unreal.Vector(x, y, (z0 + z1) / 2))
		a.set_actor_scale3d(unreal.Vector(r / 50.0, r / 50.0, h / 100.0))
	else:  # y 방향으로 누움(앞을 보는 둥근 문) — z0..z1 = y 범위, (x, y=중심 높이) 대신 (x, z) 중심
		a = eas.spawn_actor_from_object(cyl, unreal.Vector(x, (z0 + z1) / 2, y), unreal.Rotator(roll=90.0, pitch=0.0, yaw=0.0))
		a.set_actor_scale3d(unreal.Vector(r / 50.0, r / 50.0, h / 100.0))
	a.static_mesh_component.set_material(0, mat)
	a.set_actor_label(label)
	a.set_folder_path(F)
	return a


# ---------------- 사감실 창구 벽(현관 홀 ↔ 사감실) ----------------
def hatch_wall(g, x, label):
	"""두 칸 사이 벽(x 선, 두께 16)을 상자로: 창구 구멍(폭 120 · 높이 95..165, 앞에서 240..360) + 받침 선반 + 미닫이 유리(반쯤 엶) + 양면 나무 징두리.
	방 옆벽 모듈 둘(현관 East·사감실 West)은 kit_cells.NO_SIDE로 빼고 이걸로 대신(§15 "창구 서쪽 벽 → 현관 홀")"""
	box, CW, CH = g["box"], g["CW"], g["CH"]
	F = f"Kit/{label}"
	plaster = g["plaster"]
	wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood") or plaster
	glass = g["make_color_mat"]("M_F1_HatchGlass2", (0.16, 0.19, 0.20), 0.02)  # 맑은 유리 느낌(문 젖빛 유리는 흰 판처럼 보였음)
	y0, y1 = CW / 2, CW / 2 + 550
	ha, hb, za, zb = CW / 2 + 240, CW / 2 + 360, 95, 165
	xa, xb = x - 8, x + 8
	box(f"R_{label}_Hatch_A", xa, xb, y0, ha, 0, CH + 20, plaster, F)
	box(f"R_{label}_Hatch_B", xa, xb, hb, y1, 0, CH + 20, plaster, F)
	box(f"R_{label}_Hatch_Low", xa, xb, ha, hb, 0, za, plaster, F)
	box(f"R_{label}_Hatch_High", xa, xb, ha, hb, zb, CH + 20, plaster, F)
	box(f"{label}_Hatch_Ledge", xa - 14, xb + 6, ha - 6, hb + 6, za - 3, za, wood, F)  # 서류를 주고받는 받침(현관 쪽으로 더 나옴)
	for k, (ya, yb) in enumerate(((ha, ha + 4), (hb - 4, hb))):
		box(f"{label}_Hatch_Jamb{k}", xa - 1, xb + 1, ya, yb, za, zb, wood, F)
	box(f"{label}_Hatch_Head", xa - 1, xb + 1, ha, hb, zb - 4, zb, wood, F)
	box(f"{label}_Hatch_Glass", x + 1, x + 2, ha + 50, hb - 4, za + 2, zb - 6, glass, F)  # 유리 한 짝을 반쯤 밀어 둠
	for side, (a, b) in (("W", (xa - 1.5, xa)), ("E", (xb, xb + 1.5))):  # 양면 징두리(방 벽 모듈과 같은 높이쯤)
		box(f"{label}_Hatch_Wains{side}", a, b, y0, y1, 0, 92, wood, F)
		box(f"{label}_Hatch_Rail{side}", a - (1.5 if side == "W" else 0), b + (1.5 if side == "E" else 0), y0, y1, 90, 95, wood, F)


# ---------------- 현관 홀 ----------------
def entry_extras(g, x0, label, W):
	"""바깥문(유리 두 짝, 닫힘 = 잠금 — 점검 1) + 발판 · 우산꽂이 · 우편함(방마다 칸) — 신발장·게시판·시계는 props.csv"""
	box, CW, CH = g["box"], g["CW"], g["CH"]
	F = f"Kit/{label}"
	yb = CW / 2 + 550  # 뒤(바깥)벽 선
	a, b = x0 + W / 2 - 80, x0 + W / 2 + 80
	steel = _m(g, "M_F1_DoorSteel", (0.32, 0.33, 0.34), 0.35, 1.0)
	import hq_finish
	glass = hq_finish._mat("M_F1_EntryGlassT", (0.62, 0.70, 0.72), 0.05, opacity=0.22)  # 비치는 유리(밖 길·맞은편 동이 보임) — 불투명 회색은 흰 판처럼 막혀 보였음(5단계)
	plaster = g["plaster"]
	box(f"R_{label}_Entry_Lintel", a, b, yb - 16, yb + 2, 230, CH + 20, plaster, F)
	for k, (p0, p1) in enumerate(((a, a + 6), (b - 6, b), (x0 + W / 2 - 2, x0 + W / 2 + 2))):
		box(f"{label}_Entry_Post{k}", p0, p1, yb - 10, yb, 0, 230, steel, F)
	box(f"{label}_Entry_Head", a, b, yb - 10, yb, 222, 230, steel, F)
	for k, (p0, p1) in enumerate(((a + 6, x0 + W / 2 - 2), (x0 + W / 2 + 2, b - 6))):
		box(f"{label}_Entry_Glass{k}", p0, p1, yb - 6, yb - 4, 6, 222, glass, F)
		box(f"{label}_Entry_Kick{k}", p0, p1, yb - 7, yb - 3, 0, 22, steel, F)
		hx = (x0 + W / 2 - 9) if k == 0 else (x0 + W / 2 + 7)
		box(f"{label}_Entry_Handle{k}", hx, hx + 2, yb - 10, yb - 6, 80, 150, steel, F)  # 유리 면(yb−6)에 붙임 — 처음 4 cm 떠 있었음(검사)
	box(f"{label}_Entry_Lock", x0 + W / 2 - 6, x0 + W / 2 + 6, yb - 12, yb - 10, 100, 112, _m(g, "M_F1_Brass", (0.62, 0.50, 0.25), 0.35, 1.0), F)
	mat = _m(g, "M_F1_Mat", (0.18, 0.17, 0.16), 0.95)
	box(f"{label}_Entry_Mat", x0 + W / 2 - 70, x0 + W / 2 + 70, yb - 110, yb - 20, 0, 1.2, mat, F)
	# 바깥: 디딤돌(문 밖 한 단)
	box(f"Out_{label}_Step", a - 40, b + 40, yb + 2, yb + 60, -12, -2, _m(g, "M_F1_Concrete", (0.55, 0.54, 0.51), 0.9), F)
	# 우편함: 동쪽 벽(창구 앞쪽) — 철판 칸 4 × 3 (방 번호 칸)
	mb = _m(g, "M_F1_Mailbox", (0.52, 0.55, 0.52), 0.5, 0.6)
	slot = _m(g, "M_F1_MailSlot", (0.08, 0.08, 0.08), 0.6)
	xm = x0 + W - 8
	ya, za = CW / 2 + 60, 110
	box(f"{label}_Mailbox", xm - 26, xm, ya, ya + 120, za, za + 72, mb, F)
	for r in range(3):
		for c in range(4):
			y = ya + 4 + c * 29
			z = za + 4 + r * 23
			box(f"{label}_MailSlot{r}{c}", xm - 26.5, xm - 26, y + 2, y + 25, z + 14, z + 17, slot, F)
			box(f"{label}_MailTag{r}{c}", xm - 26.5, xm - 26, y + 9, y + 18, z + 4, z + 9, _m(g, "M_F1_MailTag", (0.92, 0.90, 0.84), 0.8), F)
	# 우산꽂이(문 옆)
	_cyl(g, f"{label}_Umbrella", b + 25, yb - 30, 0, 50, 13, _m(g, "M_F1_UmbrellaBin", (0.30, 0.34, 0.38), 0.4, 0.8), F)


# ---------------- 사감실 ----------------
def office_extras(g, x0, label, W):
	"""열쇠함(방마다 고리 + 마스터키 + 맞는 게 없는 열쇠 하나, §19-2) · 내선 전화 · 바닥 택배 더미"""
	box, CW = g["box"], g["CW"]
	F = f"Kit/{label}"
	fy = CW / 2 + 18
	wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood") or g["plaster"]
	brass = _m(g, "M_F1_Brass", (0.62, 0.50, 0.25), 0.35, 1.0)
	# 열쇠함: 서쪽 벽(창구 앞쪽, 앞에서 110..190), 높이 140..200
	xk, ya = x0 + 10, fy + 100
	box(f"{label}_KeyBox", xk, xk + 8, ya, ya + 80, 135, 205, wood, F)
	box(f"{label}_KeyBox_Back", xk + 8, xk + 8.5, ya + 4, ya + 76, 139, 201, _m(g, "M_F1_KeyFelt", (0.15, 0.22, 0.18), 0.95), F)
	rng = random.Random(1979)
	for r in range(4):
		for c in range(6):
			y = ya + 10 + c * 12
			z = 192 - r * 15
			box(f"{label}_KeyHook{r}{c}", xk + 8.5, xk + 11, y - 0.4, y + 0.4, z - 0.4, z + 0.4, brass, F)
			if rng.random() < 0.8:  # 걸린 열쇠(몇 개는 빔 — 외출·분실)
				box(f"{label}_Key{r}{c}", xk + 10, xk + 10.6, y - 1.0, y + 1.0, z - 7, z - 0.5, brass, F)
	# 내선 전화(책상 끝)
	dark = _m(g, "M_F1_Phone", (0.12, 0.12, 0.13), 0.4)
	box(f"{label}_Phone", x0 + 40, x0 + 62, fy + 390, fy + 410, 79, 86, dark, F)
	box(f"{label}_PhoneHandset", x0 + 38, x0 + 64, fy + 392, fy + 398, 86, 89, dark, F)
	# 밤 = 책상 스탠드 하나 켜 둠(사감실 = 순찰 출발·복귀점, 밤에도 불 켜진 안전지대 — 처음엔 밤에 완전히 깜깜했음)
	import hq_lighting as L
	L._point(f"Night_DeskLamp_{label}", (x0 + 55, fy + 385, 125), 12.0, (1.0, 0.78, 0.52), 650.0, src=3.0)
	# 택배 보관 선반(props Shelf1·2 = 철제 선반 높이 200, 동쪽 벽 · 판 높이 ≈ 0.27·0.52·0.77 × 200) 위 상자
	parcel = _m(g, "M_F1_Parcel", (0.62, 0.47, 0.30), 0.9)
	rng = random.Random(15)
	n = 0
	for cy in (fy + 130, fy + 245):
		for z in (54, 104, 154):
			y = cy - 44
			while y < cy + 38:
				w, d, h = rng.uniform(22, 34), rng.uniform(24, 36), rng.uniform(12, 30)
				if rng.random() < 0.8:
					box(f"{label}_ShelfParcel{n}", x0 + W - 12 - 6 - d, x0 + W - 12 - 6, y, y + w, z + 1.5, z + 1.5 + h, parcel, F)
					n += 1
				y += w + 3
	# 바닥 택배 더미(선반 옆)
	parcel = _m(g, "M_F1_Parcel", (0.62, 0.47, 0.30), 0.9)
	tape = _m(g, "M_F1_Tape", (0.80, 0.72, 0.52), 0.6)
	for k, (dx, dy, w, d, h, z) in enumerate(((0, 0, 44, 34, 30, 0), (4, 2, 36, 28, 24, 30), (50, -4, 30, 30, 22, 0))):
		xa, yb0 = x0 + W - 150 + dx, fy + 20 + dy  # 앞벽 동쪽 구석(처음 선반 옆은 간이침대와 겹쳤음)
		box(f"{label}_ParcelP{k}", xa, xa + w, yb0, yb0 + d, z, z + h, parcel, F)
		box(f"{label}_ParcelPTape{k}", xa + w / 2 - 3, xa + w / 2 + 3, yb0 - 0.2, yb0 + d + 0.2, z + h - 0.1, z + h + 0.2, tape, F)


# ---------------- 세탁실 ----------------
def laundry_extras(g, x0, label, W):
	"""통돌이 세탁기 6(뒤 창 아래, 위 뚜껑 + 뒤 조작판) · 앞문 건조기 2(동쪽 벽) · 세제 통 · 분실물 상자"""
	box, CW = g["box"], g["CW"]
	F = f"Kit/{label}"
	fy = CW / 2 + 18
	white = _m(g, "M_F1_Appliance", (0.88, 0.88, 0.86), 0.35)
	panel = _m(g, "M_F1_AppPanel", (0.72, 0.73, 0.74), 0.3, 0.3)
	dark = _m(g, "M_F1_AppGlass", (0.06, 0.07, 0.08), 0.08)
	chrome = _m(g, "M_F1_Chrome", (0.75, 0.76, 0.78), 0.15, 1.0)
	disp = _glow("M_F1_AppDisplay", (0.30, 0.95, 0.60), 2.5)
	yb = fy + 532 - 10  # 뒤벽 안쪽(징두리 앞)
	for i in range(6):
		cx = x0 + 120 + i * 68
		a, b = cx - 31, cx + 31
		box(f"{label}_Washer{i}", a, b, yb - 64, yb, 0, 88, white, F)
		box(f"{label}_Washer{i}_Base", a + 1, b - 1, yb - 63, yb - 1, 0, 6, panel, F)
		box(f"{label}_Washer{i}_Lid", a + 3, b - 3, yb - 60, yb - 18, 88, 90, white, F)
		box(f"{label}_Washer{i}_LidGlass", a + 9, b - 9, yb - 54, yb - 24, 90, 90.6, dark, F)
		box(f"{label}_Washer{i}_Back", a, b, yb - 16, yb, 88, 104, panel, F)  # 뒤 조작판(통돌이)
		box(f"{label}_Washer{i}_Display", cx - 7, cx + 7, yb - 16.4, yb - 16, 96, 101, disp, F)
		_cyl(g, f"{label}_Washer{i}_Knob", cx + 18, 98, yb - 19, yb - 16, 3.0, chrome, F, axis="y")
		box(f"{label}_Washer{i}_Coin", cx - 24, cx - 14, yb - 16.4, yb - 16, 93, 99, chrome, F)  # 동전 넣는 곳(기숙사 세탁실)
	for i in range(2):  # 건조기: 동쪽 벽, 앞(−x) 둥근 문
		cy = fy + 170 + i * 72
		xa = x0 + W - 12 - 66
		box(f"{label}_Dryer{i}", xa, xa + 66, cy - 33, cy + 33, 0, 92, white, F)
		box(f"{label}_Dryer{i}_Panel", xa - 0.5, xa, cy - 33, cy + 33, 76, 90, panel, F)
		box(f"{label}_Dryer{i}_Display", xa - 0.9, xa - 0.5, cy - 8, cy + 8, 80, 86, disp, F)
		dr = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cylinder.Cylinder"), unreal.Vector(xa - 1.5, cy, 42), unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0))
		dr.set_actor_scale3d(unreal.Vector(0.52, 0.52, 0.03))
		dr.static_mesh_component.set_material(0, chrome)
		dr.set_actor_label(f"{label}_Dryer{i}_DoorRing")
		dr.set_folder_path(F)
		gl = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cylinder.Cylinder"), unreal.Vector(xa - 2.6, cy, 42), unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0))
		gl.set_actor_scale3d(unreal.Vector(0.42, 0.42, 0.02))
		gl.static_mesh_component.set_material(0, dark)
		gl.set_actor_label(f"{label}_Dryer{i}_DoorGlass")
		gl.set_folder_path(F)
	# 분실물 상자(골판지 — cardboard_box 모델은 납작해서 높이로 키우면 1 m 판이 됐음)
	parcel = _m(g, "M_F1_Parcel", (0.62, 0.47, 0.30), 0.9)
	bx, by = x0 + 80, fy + 420
	box(f"{label}_LostFound", bx, bx + 48, by, by + 36, 0, 34, parcel, F)
	box(f"{label}_LostFoundIn", bx + 2, bx + 46, by + 2, by + 34, 30, 34.4, _m(g, "M_F1_Cloth", (0.45, 0.30, 0.40), 0.95), F)
	# 세제 통(손잡이 달린 둥근 통) — 선반 옆 바닥
	rng = random.Random(77)
	cols = ((0.20, 0.45, 0.85), (0.95, 0.55, 0.20), (0.30, 0.70, 0.40), (0.90, 0.90, 0.92))
	for k in range(4):
		x, y = x0 + 75 + rng.uniform(-6, 6), fy + 180 + k * 26
		hh = 28 + rng.uniform(-3, 3)
		_cyl(g, f"{label}_Detergent{k}", x, y, 0, hh, 8, _m(g, f"M_F1_Det{k % 4}", cols[k % 4], 0.4), F)
		_cyl(g, f"{label}_DetergentCap{k}", x, y, hh, hh + 4, 3, _m(g, "M_F1_Cap", (0.95, 0.95, 0.95), 0.4), F)


# ---------------- 매점 ----------------
def shop_extras(g, x0, label, W):
	"""계산대 + 금전등록기 · 아이스크림 냉동고 · 상품(진열대 위 칸) · 막힌 옛 배식구(안쪽 벽) · 복도 쪽 셔터 · 곁방 동전 자판기"""
	box, CW, CH = g["box"], g["CW"], g["CH"]
	F = f"Kit/{label}"
	fy = CW / 2 + 18
	wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood") or g["plaster"]
	white = _m(g, "M_F1_Appliance", (0.88, 0.88, 0.86), 0.35)
	dark = _m(g, "M_F1_AppGlass", (0.06, 0.07, 0.08), 0.08)
	steel = _m(g, "M_F1_DoorSteel", (0.32, 0.33, 0.34), 0.35, 1.0)
	counter = _m(g, "M_F1_Counter", (0.80, 0.78, 0.72), 0.5)
	# 계산대(문 오른쪽, 앞벽을 따라)
	ca, cb = x0 + 240, x0 + 420
	box(f"{label}_Counter", ca, cb, fy + 30, fy + 85, 0, 92, wood, F)
	box(f"{label}_CounterTop", ca - 3, cb + 3, fy + 27, fy + 88, 92, 96, counter, F)
	box(f"{label}_Register", ca + 30, ca + 66, fy + 40, fy + 72, 96, 112, _m(g, "M_F1_Register", (0.20, 0.21, 0.22), 0.4), F)
	box(f"{label}_RegisterScreen", ca + 36, ca + 60, fy + 38, fy + 39, 104, 111, _glow("M_F1_RegScreen", (0.40, 0.80, 1.0), 1.5), F)
	# 냉동고(가운데 앞쪽): 흰 몸통 + 유리 뚜껑
	fa, fb = x0 + 820, x0 + 960
	box(f"{label}_Freezer", fa, fb, fy + 40, fy + 110, 0, 84, white, F)
	box(f"{label}_FreezerGlass", fa + 6, fb - 6, fy + 46, fy + 104, 84, 85, dark, F)
	# 상품: 진열대(뒤벽 4 · 가운데 2) 칸마다 색 상자(과자·라면·생필품) — 칸 높이는 모델(높이 180·150) 비율로
	rng = random.Random(1210)
	pal = ((0.85, 0.20, 0.18), (0.95, 0.75, 0.15), (0.20, 0.45, 0.80), (0.95, 0.95, 0.92), (0.30, 0.65, 0.35), (0.90, 0.45, 0.65))
	mats = [_m(g, f"M_F1_Goods{k}", c, 0.55) for k, c in enumerate(pal)]
	n = 0
	for (cx, cy, h) in [(330, 532 - 40, 180), (450, 532 - 40, 180), (570, 532 - 40, 180), (690, 532 - 40, 180), (520, 270, 150), (640, 270, 150)]:
		for lv in (0.27, 0.52, 0.77):
			z = h * lv + 1.5
			x = x0 + cx - 46
			while x < x0 + cx + 42:
				w = rng.uniform(8, 16)
				d = rng.uniform(10, 18)
				hh = rng.uniform(10, h * 0.2)
				box(f"{label}_Goods{n}", x, x + w, fy + cy - d / 2, fy + cy + d / 2, z, z + hh, mats[rng.randrange(len(mats))], F)
				x += w + rng.uniform(0.5, 2.0)
				n += 1
	# 막힌 옛 배식구(동쪽 안쪽 벽 = 원래 식당 자리, §14): 나무 테 + 들어간 회벽 메움
	xw = x0 + W - 12
	box(f"{label}_OldHatch_Frame", xw - 3, xw, fy + 200, fy + 330, 85, 170, wood, F)
	box(f"{label}_OldHatch_Fill", xw - 2, xw - 1, fy + 206, fy + 324, 91, 164, _m(g, "M_F1_OldFill", (0.70, 0.67, 0.60), 0.95), F)
	box(f"{label}_OldHatch_Sill", xw - 12, xw, fy + 196, fy + 334, 82, 86, wood, F)
	# 셔터(복도 쪽 문 위 말린 통 + 양옆 가이드) — 밤엔 내려옴(나중에 이벤트로)
	from kit_cells import DOORW, door_span
	a, b = door_span(x0, W, DOORW.get(label))
	box(f"{label}_Shutter_Box", a - 6, b + 6, CW / 2 - 18, CW / 2 - 0.5, 212, 236, steel, F)
	for k, (p0, p1) in enumerate(((a - 6, a - 1), (b + 1, b + 6))):
		box(f"{label}_Shutter_Guide{k}", p0, p1, CW / 2 - 6, CW / 2 - 0.5, 0, 212, steel, F)
	# 곁방 동전 자판기(문 옆 복도 쪽, 바깥벽에 등을 댐): 몸통 + 밝은 진열 창 + 버튼 줄
	va, vb = x0 + 14, x0 + 94
	box(f"{label}_Vending", va, vb, -60, 14, 0, 182, _m(g, "M_F1_Vending", (0.70, 0.12, 0.12), 0.45), F)
	box(f"{label}_VendingWindow", va + 6, vb - 22, 14, 14.6, 70, 170, _glow("M_F1_VendGlow", (0.95, 0.95, 0.88), 3.0), F)
	for k in range(8):
		z = 80 + k * 11
		box(f"{label}_VendingBtn{k}", vb - 16, vb - 8, 14, 15, z, z + 5, _glow("M_F1_VendBtn", (0.95, 0.70, 0.20), 2.0), F)
	box(f"{label}_VendingSlot", va + 10, vb - 26, 14, 15, 18, 34, dark, F)


# ---------------- 휴게·취사실 ----------------
def kitchen_extras(g, x0, label, W):
	"""취사대(동쪽 벽): 아래 장 + 스테인리스 상판 + 개수대 + 전기 버너 2구 + 위 장 — 소파·TV·식탁은 props.csv · TV·전자레인지는 kit_cells.lounge_extras"""
	box, CW = g["box"], g["CW"]
	F = f"Kit/{label}"
	fy = CW / 2 + 18
	white = _m(g, "M_F1_Cabinet", (0.86, 0.85, 0.80), 0.5)
	steel = _m(g, "M_F1_Chrome", (0.75, 0.76, 0.78), 0.15, 1.0)
	dark = _m(g, "M_F1_AppGlass", (0.06, 0.07, 0.08), 0.08)
	xa, xb = x0 + W - 12 - 62, x0 + W - 12
	ya, yb = fy + 150, fy + 430
	box(f"{label}_Counter", xa, xb, ya, yb, 0, 86, white, F)
	box(f"{label}_CounterTop", xa - 2, xb, ya, yb, 86, 90, steel, F)
	for k in range(int((yb - ya) // 56)):  # 문짝 선
		y = ya + 56 * (k + 1)
		box(f"{label}_CounterSeam{k}", xa - 0.4, xa, y - 0.5, y + 0.5, 6, 84, dark, F)
	# 개수대 + 수전
	sy = ya + 70
	box(f"{label}_Sink", xa + 8, xb - 8, sy - 30, sy + 30, 72, 90.2, dark, F)
	_cyl(g, f"{label}_Faucet", xb - 6, sy, 90, 118, 1.4, steel, F)
	box(f"{label}_FaucetSpout", xb - 26, xb - 5, sy - 1.2, sy + 1.2, 115, 118, steel, F)
	# 전기 버너 2구
	by = ya + 200
	box(f"{label}_Cooktop", xa + 6, xb - 6, by - 32, by + 32, 90, 91.5, _m(g, "M_F1_Cooktop", (0.04, 0.04, 0.05), 0.15), F)
	for k, dy in enumerate((-16, 16)):
		_cyl(g, f"{label}_Burner{k}", (xa + xb) / 2, by + dy, 91.5, 91.8, 9, _m(g, "M_F1_Burner", (0.25, 0.22, 0.20), 0.3), F)
	# 위 장
	box(f"{label}_Upper", xb - 34, xb, ya, yb, 150, 215, white, F)
	for k in range(int((yb - ya) // 56)):
		y = ya + 56 * (k + 1)
		box(f"{label}_UpperSeam{k}", xb - 34.4, xb - 34, y - 0.5, y + 0.5, 152, 213, dark, F)
