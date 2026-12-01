"""칸 키트 시험 맵 /Game/Maps/Kit_Test — 키트 함수(kit_cells.py)만으로 복도 5칸 + 1인실·2인실·계단·엘리베이터·세면·샤워·화장실·층 휴게를 짓고
고퀄 한 칸과 같은 마감(반실사 v2 재질·회벽·Lumen 품질)을 입힘. 배경 2단계 끝 기준: "지금 칸과 같은 품질인지 비교"(bg-roadmap).
실행: UnrealEditor.exe DormHorror.uproject -ExecutePythonScript=<이 파일> -unattended  (환경 변수는 고퀄 한 칸 짓기와 같음: DORM_HQ_CLEAN_DIR·DORM_HQ_PLASTER_DIR·DORM_HQ_FLOOR_DIR·DORM_PH_DIR)
- 고퀄 한 칸의 함수는 build_hq_slice.py를 맨 끝 main() 없이 읽어서 씀(원래 짓기는 그대로)
- 분위기 세 벌(낮·밤·리미널)도 칸 단위로(kit_cells.moods) · 2단계(벽 붙이기)는 없음 — 가구는 props.csv snap으로 붙임
- 자리: x 5000부터(고퀄 한 칸의 구역별 빛 배율 상자와 안 겹치게)
"""
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
if HERE not in sys.path:
	sys.path.insert(0, HERE)

MAP = "/Game/Maps/Kit_Test"

# 고퀄 한 칸의 함수들(맨 끝 main() 줄만 빼고 실행)
src = open(os.path.join(HERE, "build_hq_slice.py"), encoding="utf-8").read()
src = src[:src.rstrip().rfind("main()")]
g = {"__file__": os.path.join(HERE, "build_hq_slice.py"), "__name__": "build_hq_slice_lib"}
exec(compile(src, "build_hq_slice.py", "exec"), g)

import hq_finish  # noqa: E402
import hq_quality  # noqa: E402
import hq_stylized  # noqa: E402
import kit_cells  # noqa: E402
import kit_decor  # noqa: E402

X0 = kit_cells.TEST_X0
LAYOUT = kit_cells.TEST_LAYOUT  # 복도 칸(방 종류, None = 방 없는 칸, 폭 300)

les, eas, eal = g["les"], g["eas"], g["eal"]
log = kit_cells.log


def main():
	floor_mat = g["make_floor_mat"]()
	plaster = g["make_color_mat"]("M_HQ_Plaster", (0.80, 0.77, 0.70), 0.9)
	g["plaster"] = plaster
	if eal.does_asset_exist(MAP):
		les.load_level(MAP)
		eas.destroy_actors(eas.get_all_level_actors())
	else:
		les.new_level(MAP)
	g["world"]()
	for a in eas.get_all_level_actors():  # world()가 고퀄 한 칸 자리에 놓는 등은 빼고 칸마다 새로
		if a.get_actor_label().startswith(("Fluo_", "FluoLight_", "Lamp_", "LampLight_")):
			eas.destroy_actor(a)
		elif a.get_actor_label() == "PlayerStart":
			a.set_actor_location(unreal.Vector(X0 + 60, -30, 100), False, False)
	CW, CH, MOD, box = g["CW"], g["CH"], g["MOD"], g["box"]
	rows = kit_cells.load_rows()
	x = X0
	cells = []
	for label, kind in LAYOUT:
		W = kit_cells.WIDTH.get(kind, 300.0)
		cells.append((label, x, W, kind))
		kit_cells.corridor_cell(g, x, W, kind not in (None, "lounge", "stairs"), label, open_front=(kind == "lounge"), skip_north=(kind == "stairs"))
		if kind == "stairs":
			kit_cells.stair_cell(g, x, label)
		elif kind in kit_cells.WET:
			kit_cells.wash_cell(g, x, label, kind)
		elif kind:
			kit_cells.room_cell(g, x, kind, label, rows)
		x += W
	x1 = x
	# 바닥·땅·지붕(한 덩어리씩 — clean_surfaces가 Floor_Room·Floor_Corridor 이름으로 바닥 재질을 바꿈)
	terr = g["ext_mi"]("Surfaces/old_terrazzo_tiles") or floor_mat
	box("Floor_Corridor", X0 - 220, x1 + 220, -150, CW / 2, -10, 0, terr)
	box("Floor_Room", X0 - 220, x1 + 220, CW / 2, CW / 2 + kit_cells.D + 40, -10, 0, floor_mat)
	box("Ground", X0 - 3000, x1 + 3000, -3000, 3000, -60, -12, g["make_grass_mat"]() or floor_mat)
	# 지붕 판(빛 새는 것 막기) — 계단실 위는 뚫음(위층 참으로 올라가는 자리)
	holes = [(cx + kit_cells.ELEV_W, cx + W_ - 12, CW / 2 + kit_cells.STAIR_V0, CW / 2 + kit_cells.D) for lb, cx, W_, k in cells if k == "stairs"]
	ya, yb = -400, CW / 2 + kit_cells.D + 40
	xs = X0 - 220
	for hx0, hx1, hy0, hy1 in holes:
		box(f"Roof_{int(xs)}", xs, hx0, ya, yb, CH + 20, CH + 40, plaster)
		box(f"Roof_{int(hx0)}_S", hx0, hx1, ya, hy0, CH + 20, CH + 40, plaster)
		box(f"Roof_{int(hx0)}_N", hx0, hx1, hy1, yb, CH + 20, CH + 40, plaster)
		xs = hx1
	box(f"Roof_{int(xs)}", xs, x1 + 220, ya, yb, CH + 20, CH + 40, plaster)
	# 복도 양 끝 = 고퀄 한 칸과 같은 창 모듈 + 옆 벽(방 없는 쪽은 방 옆벽 대신)
	for xe, yaw in ((X0, -90), (x1, 90)):
		sgn = 1 if yaw == -90 else -1
		for k, y in (("window_wood_modular", 100 * sgn), ("wall_wooden_modular_02", 300 * sgn), ("wall_wooden_modular_02", -100 * sgn)):
			if xe == X0 and y == 300 and LAYOUT[0][1]:  # 첫 칸에 방이 있으면 그 방 서쪽 벽과 같은 면이라 겹침(깜빡임) → 뺌
				continue
			g["place"](g["mq"](k), xe, y, 0, yaw, f"End_{k}", folder="Kit/End")
	log(f"칸 {len(LAYOUT)}개 · x {X0:.0f}..{x1:.0f}")
	# 고퀄 한 칸과 같은 마감
	hq_stylized.stylize()
	hq_stylized.clean_surfaces()
	hq_finish.finish(g, materials_only=True)
	if os.environ.get("DORM_HQ_MOODS", "1") == "1":  # 낮·밤·리미널(칸 단위 — kit_cells.moods)
		kit_cells.moods(g, cells, (X0 - 300, x1 + 300, -260, CW / 2 + kit_cells.D + 60))
	os.environ["DORM_HQ_Q_SKIP"] = "props"  # 둘레 소품은 고퀄 한 칸 좌표
	hq_quality.apply(g)
	kit_decor.prepare()  # 벽 꾸미기 종이 재질(붙이기는 2단계 finish_kit_test)
	les.save_current_level()
	log(f"저장 {MAP}: 액터 {len(eas.get_all_level_actors())}개")


main()
