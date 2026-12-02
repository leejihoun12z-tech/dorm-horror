"""배경 4단계: 1·2층을 한 맵에 /Game/Maps/Dorm12 — 칸 키트로 ㅁ자 두 층을 쌓고 주 계단(남동)으로 잇는다. 데모 범위 = 1·2층(bg-roadmap). 크기·배치는 [작업값].
평면 = tools/dev/building_plan.py(F1_W·F1_MID·F1_CORNER · UP_W) · 2층 칸은 build_floor2.WINGS 그대로.
짓는 법(두 단계): ① -ExecutePythonScript=<이 파일> -unattended  ② -ExecCmds="py DormHorror/Scripts/finish_dorm.py" -unattended
- build_floor2와 같은 방식: 날개(층 × 남·서·북·동 = 8개)를 멀리(x 30000~) 한 줄씩 짓고, 2단계에서 꾸민 뒤 돌려 + 층 높이만큼 올려 ㅁ자로 옮김.
- 날개 하나 = 칸 목록(로컬 x 0부터 B까지 이어짐). x < A는 모서리(복도 쪽 곁방·복도 모서리), A..B는 중정 창이 있는 복도.
- 1층 [작업값]: 남 = 화장실(남·여 — 회색 상자 판은 남자 화장실을 곁방 자리에 뒀는데, 키트는 2층처럼 곁방을 작은 홀로 두고 두 칸으로 나눔) · 현관 홀 · 사감실(2칸, 창구) /
  서 = 비상계단·지하(잠김) · 옛 문패 방(잠김) · 창고(잠김) / 북 = 매점(북동 모서리 + 끝 칸) · 세탁실 / 동 = 계단·엘리베이터 · 휴게·취사실(3칸).
"""
import math
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
if HERE not in sys.path:
	sys.path.insert(0, HERE)
os.environ["DORM_FLOOR2_LIB"] = "1"
import build_floor2 as F2  # noqa: E402  (숫자·중정·중정 쪽 가짜 창)

MAP = "/Game/Maps/Dorm12"
RD, CWD, A, B, OUT, FH = F2.RD, F2.CWD, F2.A, F2.B, F2.OUT, F2.FH
RX, RY, CENTER = F2.RX, F2.RY, F2.CENTER
STG, GAP = 30000.0, 3000.0
YAW = {"S": 0.0, "W": 90.0, "N": 180.0, "E": -90.0}

# 1층: 날개 → [(라벨, 종류, 로컬 x0, 폭)] (로컬 +x 순서)
F1 = {
	"S": (("F1_ToiletM", "toilet", 0.0, 370.0), ("F1_ToiletW", "toilet", 370.0, 420.0), ("F1_Entry", "entry", 790.0, 300.0), ("F1_Office", "office", 1090.0, 720.0)),
	"W": (("F1_Exit", "locked", 0.0, 420.0), ("F1_Basement", "locked", 420.0, 370.0), ("F1_OldRoom", "locked", 790.0, 300.0), ("F1_Storage", "locked", 1090.0, 720.0)),
	"N": (("F1_Shop", "shop", 0.0, 1210.0), ("F1_Laundry", "laundry", 1210.0, 600.0)),
	"E": (("F1_Shaft", "shaft", 0.0, 370.0), ("F1_Stairs", "stairs", 370.0, 420.0), ("F1_Kitchen", "kitchen", 790.0, 1020.0)),
}


def f2_cells():
	out = {}
	for wn, _, corner, mids in F2.WINGS:
		cells = [(lb, kind, lx, W) for lb, kind, lx, W in corner]
		x = A
		for lb, kind, W in mids:
			cells.append((lb, kind, x, W))
			x += W
		out[wn] = tuple(cells)
	return out


FLOORS = {1: F1, 2: f2_cells()}
FRONT = dict(F2.FRONT, entry="open", office="door", shop="door", laundry="door", kitchen="door")
DOOR_W = dict(F2.DOOR_W, F1_Exit=150.0, F1_Basement=110.0, F1_OldRoom=150.0, F1_Storage=180.0, F1_Shop=180.0, F1_Laundry=160.0,
	F1_Kitchen=180.0, F1_Office=160.0, F1_ToiletM=150.0)  # 미닫이 열린 틈 ≈ (문 폭 − 14)/2 − 2 — 120은 51 cm라 캐릭터(지름 60)가 못 지나감(걷기 시험)
SMALL_WASH = {"F1_ToiletM": (250.0, 260.0)}  # 1층 남자 화장실 = 1인 화장실(폭 2.5 · 깊이 2.6 m, 사용자 12-03 "한 칸으로 작게") — 나머지는 막힌 덩어리
COURT_DOOR = (1, "S", A)  # 중정으로 나가는 문: 1층 남쪽 복도, 현관 홀 맞은편 칸(사용자 12-03)
DOOR_AT = {"F1_Shop": 515.0}  # 매점 문 = 복도 쪽 벽 가운데(구석이라 이상했음 — 사용자 12-02 걸어 보기, kit_f1.shop_extras v4)
PLATES = dict(F2.PLATES, F1_ToiletM="plate_toilet_m", F1_ToiletW="plate_toilet_w", F1_Office="plate_office", F1_Shop="plate_shop",
	F1_Laundry="plate_laundry", F1_Kitchen="plate_kitchen", F1_Exit="plate_exit", F1_Basement="plate_basement", F1_Storage="plate_storage",
	F1_OldRoom="plate_old")
WINGS = [(f, wn) for f in sorted(FLOORS) for wn in ("S", "W", "N", "E")]  # 짓는 곳 순서


def wing_off(j):
	return STG + j * GAP


def cells_stage():
	out = []
	for j, (f, wn) in enumerate(WINGS):
		for lb, kind, lx, W in FLOORS[f][wn]:
			out.append((lb, wing_off(j) + lx, W, kind))
	return out


def to_final(j, x, y):
	f, wn = WINGS[j]
	lx, ly = x - wing_off(j), y
	px, py = RX + lx, RY - (CWD / 2 + RD) + ly
	a = math.radians(YAW[wn])
	dx, dy = px - CENTER[0], py - CENTER[1]
	return CENTER[0] + dx * math.cos(a) - dy * math.sin(a), CENTER[1] + dx * math.sin(a) + dy * math.cos(a), YAW[wn], (f - 1) * FH


def wing_of(x, y):
	if abs(y) > 1500 or x < STG - 700:
		return None
	j = int((x - STG + 700) // GAP)
	return j if 0 <= j < len(WINGS) else None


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
	import kit_f1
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
	K.DOOR_AT.update(DOOR_AT)
	K.SMALL_WASH.update(SMALL_WASH)
	K.FRONT_IN["F1_Entry"] = False
	K.BACK["F1_Entry"] = "door"
	K.NO_SIDE.update({("F1_Entry", "East"), ("F1_Office", "West")})  # 창구 벽(kit_f1.hatch_wall)
	terr = g["ext_mi"]("Surfaces/old_terrazzo_tiles") or floor_mat
	top = max(FLOORS)
	for j, (f, wn) in enumerate(WINGS):
		off = wing_off(j)
		F = f"Kit/F{f}{wn}"
		cells = FLOORS[f][wn]
		# --- 모서리 복도 쪽(곁방 0..R + 복도 모서리 R..A) ---
		s = A / (2 * MOD)
		for i in range(2):
			place(mq("ceiling_wooden_old_01")[:1], off + s * MOD * i, -CW / 2, CH + 8, 0, f"Ceil_F{f}{wn}C_{i}", scale=(s, 0.8, 1), folder=F)
		K._fluo(g, off + RD / 2, f"F{f}{wn}C_Nook", F)
		K._fluo(g, off + (RD + A) / 2, f"F{f}{wn}C_Turn", F)
		place(mq("wall_wooden_modular_01"), off, CW / 2, 0, -90, f"W_F{f}{wn}C_Out", scale=(CW / MOD, 1, 1), folder=F)
		for i in range(2):
			place(mq("wall_wooden_modular_01"), off + RD / 2 * i, -CW / 2 + F2.SIDE_IN, 0, 0, f"W_F{f}{wn}C_Side{i}", scale=(RD / 2 / MOD, 1, 1), folder=F)
		box(f"Out_F{f}{wn}_West", off - 20, off, -CW / 2, CW / 2 + RD + 20, 0, CH + 20, outer, F)
		# --- 칸 ---
		for lb, kind, lx, W in cells:
			x0 = off + lx
			K.WOVR[lb] = W
			K.front_wall(g, x0, W, lb, FRONT[kind])
			if kind == "stairs":
				K.stair_cell(g, x0, lb, cap=(f == top), below=(f > 1), above=(f < top))
			elif kind in K.WET:
				K.wash_cell(g, x0, lb, kind)
			elif kind in ("single", "double", "lounge", "entry", "office", "shop", "laundry", "kitchen"):
				K.room_cell(g, x0, kind, lb, rows)
				ex = getattr(kit_f1, f"{kind}_extras", None)
				if ex:
					ex(g, x0, lb, W)
			else:  # 잠긴 칸·배관 칸: 안은 비움, 바깥만 막음
				box(f"Out_{lb}_Back", x0, x0 + W, CW / 2 + RD, CW / 2 + RD + 20, 0, CH + 20, outer, F)
			if kind == "office":
				kit_f1.hatch_wall(g, x0, lb)
		# 복도(중정 창 쪽): A..B를 칸 경계로 나눠 corridor_cell(앞벽은 위에서 지음)
		cuts = sorted({A, B} | {lx for _, _, lx, _ in cells if A < lx < B})
		for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
			K.corridor_cell(g, off + a, b - a, False, f"F{f}{wn}_C{k}", front="none", court_door=(f, wn, a) == COURT_DOOR)
		# --- 바닥 · 층 사이 판 · 지붕 · 위 덩어리 — 날개와 같이 돌림 ---
		sfx = "" if j == 0 else f"_F{f}{wn}"
		yA, yB = -CW / 2, CW / 2 + RD + 20
		hole = None
		if wn == "E":  # 계단실(로컬 370..790): 위층이 있으면 층 사이 판 · 위층 바닥에 구멍
			sx = off + 370.0
			# 구멍 가장자리를 2 cm 더 넓힘: 판 옆면(2층 나무 바닥 · 층 사이 판)이 계단 위 판(Stair_UpperSlab)·승강로 벽 면과 같은 자리라
			# 나무 무늬 띠가 지지직 깜빡였음(사용자 12-03) → 판 끝을 그 덩어리 속에 숨김
			hole = (sx + K.ELEV_W - 2, sx + 420.0 - 12, CW / 2 + K.STAIR_V0 - 2, CW / 2 + RD)

		def slab(name, z0, z1, mat):
			if hole is None:
				box(name, off - 20, off + B, yA, yB, z0, z1, mat, F)
				return
			hx0, hx1, hy0, hy1 = hole
			box(f"{name}_0", off - 20, hx0, yA, yB, z0, z1, mat, F)
			box(f"{name}_HS", hx0, hx1, yA, hy0, z0, z1, mat, F)
			box(f"{name}_HN", hx0, hx1, hy1, yB, z0, z1, mat, F)
			box(f"{name}_1", hx1, off + B, yA, yB, z0, z1, mat, F)
		if f > 1 and hole is not None:  # 위층 바닥(복도·방 판)도 계단 구멍을 비움
			hx0, hx1, hy0, hy1 = hole
			box(f"Floor_Corridor{sfx}", off, off + B, -CW / 2, CW / 2, -10, 0, terr, F)
			for k, (a0, a1, b0, b1) in enumerate(((off - 20, hx0, CW / 2, yB), (hx0, hx1, CW / 2, hy0), (hx1, off + B, CW / 2, yB))):
				box(f"Floor_Room{sfx}" + ("" if k == 0 else f"_{k}"), a0, a1, b0, b1, -10, 0, floor_mat, F)
		else:
			box(f"Floor_Corridor{sfx}", off, off + B, -CW / 2, CW / 2, -10, 0, terr, F)
			box(f"Floor_Room{sfx}", off - 20, off + B, CW / 2, yB, -10, 0, floor_mat, F)
		if f < top:  # 층 사이 판(위층 바닥 판 −10..0 아래, 겹치지 않게)
			slab(f"Roof_F{f}{wn}", CH + 20, CH + 30, plaster)
		else:  # 맨 위 = 지붕 + 3·4층 덩어리(남동 계단 모서리는 비움) + 중정 쪽 가짜 창
			slab(f"Roof_F{f}{wn}", CH + 20, CH + 40, plaster)
			box(f"Out_F{f}{wn}_Above", off + (A if wn == "E" else -20), off + B, yA, yB, CH + 40, CH + 40 + 2 * FH, outer, F)
			F2.facade_windows(g, f"F{f}{wn}", off, (CH + 40, CH + 40 + FH), F)
		log(f"{f}층 {wn} 날개: 칸 {len(cells)}")
	# 중정(1층 땅 높이) · 땅 · 시작 자리(사감실 안, 문을 봄)
	F2.court(g, z=-12.0)
	# 땅 = 2 km 사방(먼 언덕까지 이어지게 — 처음 ±60 m는 끝이 지평선 아래로 끊겨 사막처럼 보였음) + 바깥(5단계, outside.py)
	box("Ground", CENTER[0] - 100000, CENTER[0] + 100000, CENTER[1] - 100000, CENTER[1] + 100000, -60, -12, g["make_grass_mat"]() or floor_mat, "Kit/World")
	if os.environ.get("DORM_OUTSIDE", "1") == "1":
		import outside
		outside.build(g, RX, RY, OUT, 790.0 + 150.0)
	for a in eas.get_all_level_actors():
		if a.get_actor_label() == "PlayerStart":
			a.set_actor_location(unreal.Vector(RX + 1450, RY - (CWD / 2 + RD) + 300, 100), False, False)
			a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=270.0), False)
	cells = cells_stage()
	log(f"칸 {len(cells)}개")
	hq_stylized.stylize()
	hq_stylized.clean_surfaces()
	by = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
	for base in ("Floor_Corridor", "Floor_Room"):
		if base in by:
			m = by[base].static_mesh_component.get_material(0)
			for lb_, a in by.items():
				if lb_.startswith(base + "_"):
					a.static_mesh_component.set_material(0, m)
	hq_finish.finish(g, materials_only=True)
	if os.environ.get("DORM_HQ_MOODS", "1") == "1":
		K.moods(g, cells, (STG - 700, STG + len(WINGS) * GAP, -400, 1000))
	os.environ["DORM_HQ_Q_SKIP"] = "props"
	hq_quality.apply(g)
	kit_decor.prepare()
	les.save_current_level()
	log(f"저장 {MAP}(1단계 — 날개는 아직 짓는 곳에): 액터 {len(eas.get_all_level_actors())}개")


if __name__ == "__main__" or not os.environ.get("DORM_DORM_LIB"):
	main()
