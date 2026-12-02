"""배경 3단계: 2층 전체 /Game/Maps/Floor2 — 칸 키트(kit_cells)로 ㅁ자 편복도 한 층을 짓는다. 크기·배치는 [작업값].
평면 숫자 = tools/dev/building_plan.py · build_dorm_blockout.py와 같음(방 깊이 5.5 · 복도 2.4 · 1인실 3.0 · 2인실 4.2 · 바깥 26 × 26 m · 중정 10.2 m).

짓는 법(두 단계, 고퀄 한 칸·칸 키트 시험 맵과 같음):
  ① UnrealEditor.exe DormHorror.uproject -ExecutePythonScript=<이 파일> -unattended   (환경 변수는 build_kit_test와 같음)
  ② -ExecCmds="py DormHorror/Scripts/finish_floor2.py" -unattended   (벽 꾸미기·가구 벽 붙이기 → 날개를 ㅁ자 자리로 돌림 → 저장 → 검사)
- 키트 함수는 복도가 +x로 뻗고 방이 +y 쪽인 한 줄만 짓는다 → **날개 네 개를 멀리(STG) 한 줄씩 지은 뒤** 2단계에서 꾸미기(선 쏘기)까지 끝내고
  날개마다 90°씩 돌려 ㅁ자 자리로 옮김(finish_floor2.place_wings). 바닥·지붕·1층·3~4층 덩어리도 날개에 붙여 같이 돌림.
- 날개 하나(로컬) = 모서리(x 0..A: 복도 쪽 '곁방' 0..R + 복도 모서리 R..A, 방 쪽 모서리 칸) + 가운데 칸 3개(A..B).
  날개 시작 끝 모서리를 그 날개가 가짐: 남 = 남서(화장실·샤워) · 서 = 북서(비상계단 잠김 + 막다른 구석) · 북 = 북동(층 휴게) · 동 = 남동(계단·엘리베이터).
- 모서리 '곁방'(복도 모서리 바깥 5.5 × 2.4)은 회색 상자 판에선 모서리 방의 일부였는데, 키트에선 복도가 이어진 작은 홀로 둠 [작업값] — 화장실·휴게 문이 여기로 남.
"""
import math
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
if HERE not in sys.path:
	sys.path.insert(0, HERE)

MAP = "/Game/Maps/Floor2"

# ---- 평면 [작업값] (cm) ----
RD, CWD = 550.0, 240.0          # 방 깊이 · 복도 폭
A = RD + CWD                    # 790 = 날개 깊이 = 모서리 끝
B = A + 1020.0                  # 1810 = 가운데 칸 끝(중정 한 변 10.2 m)
OUT = B + A                     # 2600
FH = 340.0                      # 층 높이(kit_cells.FH)
# ㅁ자 자리: 평면 남서 바깥 모서리 = UE (RX, RY), 평면 북 = UE -Y
RX, RY = 5000.0, 3000.0
CENTER = (RX + OUT / 2, RY - OUT / 2)
# 날개를 짓는 곳(멀리 한 줄) — 2단계에서 옮김
STG, GAP = 30000.0, 3000.0

# 날개: (이름, 돌림 yaw, 모서리 칸들[(라벨, 종류, 로컬 x0, 폭)], 가운데 칸들[(라벨, 종류, 폭)] — 로컬 +x 순서)
# 방 번호 = 순찰 순서(주 계단에서 시계 방향, building-layout §10-3) · 1인실 03·05·06·07·09·10 · 2인실 01·02·08·11 · 04 = 옛 큰 방(잠김) (§18)
WINGS = (
	("S", 0.0, (("SW_Shower", "shower", 0.0, 370.0), ("SW_Toilet", "toilet", 370.0, 420.0)),
		(("R202", "double", 420.0), ("R201", "double", 420.0), ("S_Closet", "locked", 180.0))),
	("W", 90.0, (("NW_Exit", "locked", 0.0, 790.0),),
		(("R205", "single", 300.0), ("R204", "locked", 420.0), ("R203", "single", 300.0))),
	("N", 180.0, (("NE_Lounge", "lounge", 0.0, 790.0),),
		(("R208", "double", 420.0), ("R207", "single", 300.0), ("R206", "single", 300.0))),
	("E", -90.0, (("SE_Shaft", "shaft", 0.0, 370.0), ("SE_Stairs", "stairs", 370.0, 420.0)),
		(("R211", "double", 420.0), ("R210", "single", 300.0), ("R209", "single", 300.0))),
)
FRONT = {"single": "door", "double": "door", "shower": "door", "toilet": "door", "wash": "door", "locked": "closed",
	"shaft": "wall", "lounge": "door", "stairs": "none"}  # 휴게 = 벽 + 문(처음 앞이 통째로 트여 이상했음 — 사용자 12-02)
DOOR_W = {"NW_Exit": 150.0, "NE_Lounge": 180.0}  # 넓은 칸은 문을 좁게(기본 = 칸 절반)
PLATES = {"R204": "plate_storage", "NW_Exit": "plate_exit", "S_Closet": "plate_closet"}  # 잠긴 칸 문 위 명패
SIDE_IN = 18.0  # 곁방 옆벽 모듈을 곁방 쪽으로 당기는 거리


def facade_windows(g, wn, off, z_floors, F):
	"""중정 쪽 덩어리(1층·3~4층) 면에 창(나무 틀 + 어두운 유리) — 2층 복도 창에서 내려다보면 민짜 벽이라 구덩이 같았음.
	날개 로컬: 중정 쪽 면 y = −CW/2 − 0(덩어리 면) · 가운데 칸 구간(A..B)에 3개씩 = 2층 복도 창과 같은 줄"""
	box = g["box"]
	frame = g["make_color_mat"]("M_Floor2_WinFrame", (0.45, 0.31, 0.19), 0.7)
	glass = g["make_color_mat"]("M_Floor2_WinGlass", (0.06, 0.07, 0.08), 0.08)
	y = -CWD / 2
	n = 0
	for z0 in z_floors:
		for i in range(3):
			cx = off + A + (i + 0.5) * (B - A) / 3
			box(f"Out_{wn}_Win{n}_Frame", cx - 75, cx + 75, y - 2.5, y, z0 + 95, z0 + 225, frame, F)
			box(f"Out_{wn}_Win{n}_Glass", cx - 68, cx + 68, y - 3.0, y - 2.5, z0 + 102, z0 + 218, glass, F)
			box(f"Out_{wn}_Win{n}_Mullion", cx - 2.5, cx + 2.5, y - 3.5, y - 3.0, z0 + 102, z0 + 218, frame, F)
			box(f"Out_{wn}_Win{n}_Sill", cx - 82, cx + 82, y - 7.0, y, z0 + 90, z0 + 95, frame, F)
			n += 1


def court(g, z=None):
	"""중정(1층 높이, 2층 복도 창에서 내려다봄): building-layout §19-2 — 낡은 벤치 · 마른 화단 · 배수구 · 빨래 건조대.
	처음엔 땅만 있어 빈 공간이었음(사용자 12-02 "중정은 그냥 빈 공간이야?"). ㅁ자 자리 좌표로 바로 지음(날개처럼 돌리지 않음)"""
	box, put, ext = g["box"], g["put"], g["ext"]
	F = "Kit/Court"
	x0, x1 = RX + A, RX + B               # 중정 서·동 (UE X)
	y0, y1 = RY - B, RY - A               # 중정 북·남 (UE Y)
	cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
	z = -FH - 12 if z is None else z      # 땅 윗면(2층 맵 = 1층 높이 · 1·2층 맵 = −12)
	pave = g["make_color_mat"]("M_Court_Paving", (0.52, 0.50, 0.47), 0.85)
	curb = g["make_color_mat"]("M_Court_Curb", (0.60, 0.58, 0.54), 0.9)
	soil = g["make_color_mat"]("M_Court_Soil", (0.16, 0.12, 0.09), 1.0)
	dry = g["make_color_mat"]("M_Court_DryGrass", (0.42, 0.34, 0.20), 0.95)
	wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood") or curb
	iron = g["make_color_mat"]("M_Court_Iron", (0.10, 0.10, 0.11), 0.6)
	# 십자 보도(콘크리트 판, 판마다 조금 틈) + 가운데 배수구
	for k in range(int((x1 - x0) // 100)):
		box(f"Court_PaveEW_{k}", x0 + k * 100 + 1, x0 + (k + 1) * 100 - 1, cy - 60, cy + 60, z, z + 4, pave, F)
	for k in range(int((y1 - y0) // 100)):
		ya = y0 + k * 100
		if abs((ya + 50) - cy) < 70:
			continue
		box(f"Court_PaveNS_{k}", cx - 60, cx + 60, ya + 1, ya + 99, z, z + 4, pave, F)
	box("Court_Drain", cx - 22, cx + 22, cy - 22, cy + 22, z + 4, z + 4.4, iron, F)
	for k in range(5):
		box(f"Court_DrainBar_{k}", cx - 20, cx + 20, cy - 18 + k * 9, cy - 16 + k * 9, z + 4.4, z + 5.2, iron, F)
	# 마른 화단 2개(북서·남동 칸): 콘크리트 턱 + 흙 + 마른 풀 포기
	import random
	rng = random.Random(202)
	for n, (bx, by) in enumerate(((x0 + 110, y0 + 110), (x1 - 330, y1 - 230))):
		w, d = 220, 120
		for k, (a0, a1, b0, b1) in enumerate(((bx, bx + w, by, by + 12), (bx, bx + w, by + d - 12, by + d), (bx, bx + 12, by, by + d), (bx + w - 12, bx + w, by, by + d))):
			box(f"Court_Bed{n}_Curb{k}", a0, a1, b0, b1, z, z + 32, curb, F)
		box(f"Court_Bed{n}_Soil", bx + 12, bx + w - 12, by + 12, by + d - 12, z, z + 26, soil, F)
		for t in range(9):  # 마른 풀 포기(가는 판 셋을 엇갈려)
			tx, ty = bx + 30 + rng.uniform(0, w - 60), by + 28 + rng.uniform(0, d - 56)
			hh = rng.uniform(18, 38)
			for j in range(3):
				a = j * 60 + rng.uniform(-10, 10)
				dx, dy = math.cos(math.radians(a)) * 9, math.sin(math.radians(a)) * 9
				box(f"Court_Bed{n}_Grass{t}_{j}", tx - abs(dx) - 0.4, tx + abs(dx) + 0.4, ty - abs(dy) - 0.4, ty + abs(dy) + 0.4, z + 26, z + 26 + hh, dry, F)
	# 낡은 벤치 2개(나무 판 3장 + 콘크리트 다리) — 보도 옆
	for n, (bx, by, along_x) in enumerate(((cx + 140, cy - 110, True), (cx - 110, cy + 160, False))):
		L, Wd = 150.0, 42.0
		for k in range(3):
			o = -Wd / 2 + k * 14 + 1
			if along_x:
				box(f"Court_Bench{n}_Slat{k}", bx - L / 2, bx + L / 2, by + o, by + o + 12, z + 42, z + 46, wood, F)
			else:
				box(f"Court_Bench{n}_Slat{k}", bx + o, bx + o + 12, by - L / 2, by + L / 2, z + 42, z + 46, wood, F)
		for k, s_ in enumerate((-1, 1)):
			if along_x:
				box(f"Court_Bench{n}_Leg{k}", bx + s_ * (L / 2 - 20) - 6, bx + s_ * (L / 2 - 20) + 6, by - Wd / 2, by + Wd / 2, z, z + 42, curb, F)
			else:
				box(f"Court_Bench{n}_Leg{k}", bx - Wd / 2, bx + Wd / 2, by + s_ * (L / 2 - 20) - 6, by + s_ * (L / 2 - 20) + 6, z, z + 42, curb, F)
	# 빨래 건조대 + 바구니(북동 칸 — 남향 벽 앞이라 볕이 듦. 처음 자리(남서)는 1층 중정 문 바로 앞이라 옮김, 12-03) · 빗자루·양동이(구석)
	rack = ext("sf_drying_rack")
	if rack:
		# Object_6 = 모델에 딸린 13 km 배경 공(전시용) — 빼지 않으면 건조대가 5 cm로 줄고 그 공의 충돌이 층 전체를 덮었음(12-02)
		put(rack, x1 - 200, y0 + 110, z, 0, "Court_DryingRack0", h=110, skip=("object_6",), folder=F)
		put(rack, x1 - 200, y0 + 235, z, 0, "Court_DryingRack1", h=110, skip=("object_6",), folder=F)
	basket = ext("sf_laundry_basket")
	if basket:
		put(basket, x1 - 380, y0 + 190, z, 30, "Court_Basket", h=32, folder=F)
	broom = ext("wooden_broom")
	if broom:
		put(broom, x1 - 30, y0 + 40, z, 80, "Court_Broom", h=130, folder=F)
	bucket = ext("industrial_interiorconstruction_equipment_bucket_plastic_white")
	if bucket:
		put(bucket, x1 - 60, y0 + 45, z, 0, "Court_Bucket", h=34, folder=F)
	# 중정 소품은 충돌 끔(2층에선 내려가지 않음) — 빨래 건조대 모델의 충돌 상자가 층 전체를 덮어 캐릭터가 복도 가운데에 못 섰음(12-02 걷기 시험)
	for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
		if a.get_actor_label().startswith(("Court_DryingRack", "Court_Basket", "Court_Broom", "Court_Bucket")) and isinstance(a, unreal.StaticMeshActor):
			c = a.static_mesh_component
			c.set_collision_profile_name("NoCollision")
			c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
			o, e = a.get_actor_bounds(False)
			unreal.log(f"[DormKit] 중정 {a.get_actor_label()}: 크기 {2 * e.x:.0f} × {2 * e.y:.0f} × {2 * e.z:.0f}")
	# 1층 중정 쪽 아래 물빠짐 턱(벽 밑 띠)
	for k, (a0, a1, b0, b1) in enumerate(((x0, x1, y0, y0 + 25), (x0, x1, y1 - 25, y1), (x0, x0 + 25, y0, y1), (x1 - 25, x1, y0, y1))):
		box(f"Court_Gutter{k}", a0, a1, b0, b1, z, z + 3, pave, F)


def wing_off(k):
	return STG + k * GAP


def cells_stage():
	"""2단계(kit_decor)가 받는 칸 목록 — 짓는 곳 좌표: (라벨, x0, 폭, 종류)"""
	out = []
	for k, (_, _, corner, mids) in enumerate(WINGS):
		off = wing_off(k)
		for lb, kind, lx, W in corner:
			out.append((lb, off + lx, W, kind))
		x = A
		for lb, kind, W in mids:
			out.append((lb, off + x, W, kind))
			x += W
	return out


def to_final(k, x, y):
	"""짓는 곳 좌표 → ㅁ자 자리(UE) 좌표 + 돌림 yaw"""
	lx, ly = x - wing_off(k), y
	px, py = RX + lx, RY - (CWD / 2 + RD) + ly  # 남 날개 자리(로컬 y 0 = 복도 가운데 = 평면 y 6.7 m)
	a = math.radians(WINGS[k][1])
	dx, dy = px - CENTER[0], py - CENTER[1]
	return CENTER[0] + dx * math.cos(a) - dy * math.sin(a), CENTER[1] + dx * math.sin(a) + dy * math.cos(a), WINGS[k][1]


def wing_of(x, y):
	"""짓는 곳 좌표가 어느 날개인지(아니면 None)"""
	if abs(y) > 1500 or x < STG - 700:
		return None
	k = int((x - STG + 700) // GAP)
	return k if 0 <= k < len(WINGS) else None


def main():
	src = open(os.path.join(HERE, "build_hq_slice.py"), encoding="utf-8").read()
	src = src[:src.rstrip().rfind("main()")]
	g = {"__file__": os.path.join(HERE, "build_hq_slice.py"), "__name__": "build_hq_slice_lib"}
	exec(compile(src, "build_hq_slice.py", "exec"), g)
	import hq_finish
	import hq_quality
	import hq_stylized
	import kit_cells as K
	import kit_decor
	les, eas, eal = g["les"], g["eas"], g["eal"]
	log = K.log

	floor_mat = g["make_floor_mat"]()
	plaster = g["make_color_mat"]("M_HQ_Plaster", (0.80, 0.77, 0.70), 0.9)
	g["plaster"] = plaster
	outer = g["make_color_mat"]("M_Floor2_Outer", (0.74, 0.70, 0.62), 0.9)
	if eal.does_asset_exist(MAP):
		les.load_level(MAP)
		eas.destroy_actors(eas.get_all_level_actors())
	else:
		les.new_level(MAP)
	g["world"]()
	for a in eas.get_all_level_actors():
		if a.get_actor_label().startswith(("Fluo_", "FluoLight_", "Lamp_", "LampLight_")):
			eas.destroy_actor(a)
	CW, CH, MOD, box, place, mq = g["CW"], g["CH"], g["MOD"], g["box"], g["place"], g["mq"]
	rows = K.load_rows()
	K.DOORW.update(DOOR_W)
	terr = g["ext_mi"]("Surfaces/old_terrazzo_tiles") or floor_mat
	for k, (wn, _, corner, mids) in enumerate(WINGS):
		off = wing_off(k)
		F = f"Kit/{wn}"
		# --- 모서리: 복도 쪽(곁방 0..R + 복도 모서리 R..A) 천장·등·벽 ---
		s = A / (2 * MOD)
		for i in range(2):  # 천장: 앞 날개 복도 천장과 겹치지 않게 y −120부터(겹치면 깜빡임)
			place(mq("ceiling_wooden_old_01")[:1], off + s * MOD * i, -CW / 2, CH + 8, 0, f"Ceil_{wn}C_{i}", scale=(s, 0.8, 1), folder=F)
		K._fluo(g, off + RD / 2, f"{wn}C_Nook", F)
		K._fluo(g, off + (RD + A) / 2, f"{wn}C_Turn", F)
		place(mq("wall_wooden_modular_01"), off, CW / 2, 0, -90, f"W_{wn}C_Out", scale=(CW / MOD, 1, 1), folder=F)  # 곁방 바깥벽
		for i in range(2):  # 곁방 중정 쪽 = 앞 날개 끝 방의 옆벽 — 모듈 뒤가 약 14 cm 튀어나와 18 cm 당김(처음엔 203·206·209호 책상·옷장이 벽에 박힘 — 검사)
			place(mq("wall_wooden_modular_01"), off + RD / 2 * i, -CW / 2 + SIDE_IN, 0, 0, f"W_{wn}C_Side{i}", scale=(RD / 2 / MOD, 1, 1), folder=F)
		box(f"Out_{wn}_West", off - 20, off, -CW / 2, CW / 2 + RD + 20, 0, CH + 20, outer, F)  # 건물 바깥벽(모듈 뒤)
		# --- 모서리 칸 ---
		for lb, kind, lx, W in corner:
			x0 = off + lx
			K.WOVR[lb] = W
			K.front_wall(g, x0, W, lb, FRONT[kind])
			if kind == "stairs":
				K.stair_cell(g, x0, lb)
			elif kind in K.WET:
				K.wash_cell(g, x0, lb, kind)
			elif kind == "lounge":
				K.room_cell(g, x0, kind, lb, rows)
			else:  # 잠긴 칸·배관 칸: 안은 비움, 바깥 쪽만 막음
				box(f"Out_{lb}_Back", x0, x0 + W, CW / 2 + RD, CW / 2 + RD + 20, 0, CH + 20, outer, F)
		# --- 가운데 칸 ---
		x = off + A
		for lb, kind, W in mids:
			K.WOVR[lb] = W
			K.corridor_cell(g, x, W, True, lb, front=FRONT[kind])
			if kind in ("single", "double"):
				K.room_cell(g, x, kind, lb, rows)
			else:
				box(f"Out_{lb}_Back", x, x + W, CW / 2 + RD, CW / 2 + RD + 20, 0, CH + 20, outer, F)
			x += W
		# --- 바닥 · 지붕 · 아래(1층)·위(3~4층) 덩어리 — 날개와 같이 돌림 ---
		sfx = "" if k == 0 else f"_{wn}"
		box(f"Floor_Corridor{sfx}", off, off + B, -CW / 2, CW / 2, -10, 0, terr, F)
		box(f"Floor_Room{sfx}", off - 20, off + B, CW / 2, CW / 2 + RD + 20, -10, 0, floor_mat, F)
		box(f"Out_{wn}_Below", off - 20, off + B, -CW / 2, CW / 2 + RD + 20, -FH, -10, outer, F)
		yA, yB = -CW / 2, CW / 2 + RD + 20
		if wn == "E":  # 계단실 위 = 위층 참으로 올라가는 구멍 · 위 덩어리는 계단 모서리를 비움
			sx = off + 370.0
			hx0, hx1, hy0, hy1 = sx + K.ELEV_W, sx + 420.0 - 12, CW / 2 + K.STAIR_V0, CW / 2 + RD
			box(f"Roof_{wn}_0", off - 20, hx0, yA, yB, CH + 20, CH + 40, plaster, F)
			box(f"Roof_{wn}_HS", hx0, hx1, yA, hy0, CH + 20, CH + 40, plaster, F)
			box(f"Roof_{wn}_HN", hx0, hx1, hy1, yB, CH + 20, CH + 40, plaster, F)
			box(f"Roof_{wn}_1", hx1, off + B, yA, yB, CH + 20, CH + 40, plaster, F)
			box(f"Out_{wn}_Above", off + A, off + B, yA, yB, CH + 40, CH + 40 + 2 * FH, outer, F)
		else:
			box(f"Roof_{wn}", off - 20, off + B, yA, yB, CH + 20, CH + 40, plaster, F)
			box(f"Out_{wn}_Above", off - 20, off + B, yA, yB, CH + 40, CH + 40 + 2 * FH, outer, F)
		facade_windows(g, wn, off, (-FH, CH + 40, CH + 40 + FH), F)
		log(f"날개 {wn}: 모서리 {len(corner)} · 칸 {len(mids)}")
	court(g)
	# 땅(ㅁ자 자리, 1층 바닥 높이) · 시작 자리(남 복도 201호 앞, 서쪽을 봄 = 순찰 방향)
	box("Ground", CENTER[0] - 6000, CENTER[0] + 6000, CENTER[1] - 6000, CENTER[1] + 6000, -FH - 60, -FH - 12, g["make_grass_mat"]() or floor_mat, "Kit/World")
	for a in eas.get_all_level_actors():
		if a.get_actor_label() == "PlayerStart":
			a.set_actor_location(unreal.Vector(RX + 1700, RY - (CWD / 2 + RD), 100), False, False)
			a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0), False)
	cells = cells_stage()
	log(f"칸 {len(cells)}개")
	# 마감(칸 키트 시험 맵과 같음)
	hq_stylized.stylize()
	hq_stylized.clean_surfaces()
	by = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
	for base in ("Floor_Corridor", "Floor_Room"):  # clean_surfaces는 이름 하나만 바꿈 → 나머지 날개 바닥에 같은 재질
		if base in by:
			m = by[base].static_mesh_component.get_material(0)
			for wn, *_ in WINGS[1:]:
				if f"{base}_{wn}" in by:
					by[f"{base}_{wn}"].static_mesh_component.set_material(0, m)
	hq_finish.finish(g, materials_only=True)
	if os.environ.get("DORM_HQ_MOODS", "1") == "1":
		K.moods(g, cells, (STG - 700, STG + len(WINGS) * GAP, -400, 1000))
	os.environ["DORM_HQ_Q_SKIP"] = "props"
	hq_quality.apply(g)
	kit_decor.prepare()
	les.save_current_level()
	log(f"저장 {MAP}(1단계 — 날개는 아직 짓는 곳에): 액터 {len(eas.get_all_level_actors())}개")


if __name__ == "__main__" or "unreal" in sys.modules and not os.environ.get("DORM_FLOOR2_LIB"):
	main()
