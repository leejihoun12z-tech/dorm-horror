"""확인용: 별관 회색 상자(Dorm_Blockout)를 플레이하며 곳곳을 찍고, 계단을 실제로 걸어 올라가 본 뒤 편집기를 닫는다.
실행: UnrealEditor.exe DormHorror.uproject -ExecCmds="py <이 파일>"
결과: Saved/Screenshots/WindowsEditor/bo_*.png + 로그 [DormShot]
"""
import builtins
import math

import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

R, CW, CELL, Y = 5.5, 2.4, 3.0, 10.2  # build_dorm_blockout.py와 같게
A, B, OUT = R + CW, R + CW + Y, Y + 2 * (R + CW)
X0 = OUT - R
FH = 320.0
M0, M1 = R + CW / 2, OUT - R - CW / 2


def log(msg):
	unreal.log(f"[DormShot] {msg}")


def world():
	return ues.get_game_world()


def pawn():
	return unreal.GameplayStatics.get_player_pawn(world(), 0)


def day():
	return unreal.DormDaySubsystem.get(world())


def put(x, y, floor, yaw, pitch=0.0, z=100.0):
	"""평면 m 좌표 → UE (X=x, Y=-y), yaw 0 = 동, 90 = 남, -90 = 북, 180 = 서"""
	p = pawn()
	p.set_actor_location(unreal.Vector(x * 100, -y * 100, (floor - 1) * FH + z), False, True)
	p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


def look_at(x, y, floor, tx, ty, pitch=0.0, z=100.0):
	put(x, y, floor, math.degrees(math.atan2(-(ty - y), tx - x)), pitch, z)


def shot(name):
	loc = pawn().get_actor_location()
	log(f"{name}: 위치 ({loc.x / 100:.1f}, {-loc.y / 100:.1f}) m, 높이 {loc.z:.0f} · 밤={day().is_night()}")
	unreal.SystemLibrary.execute_console_command(world(), f"HighResShot 1600x900 filename=bo_{name}")


def move(vec):
	st["move"] = vec


def where(tag):
	loc = pawn().get_actor_location()
	log(f"{tag}: 평면 ({loc.x / 100:.2f}, {-loc.y / 100:.2f}) m, 발 높이 약 {loc.z - 88:.0f}cm (층 {1 + (loc.z - 88) / FH:.2f})")


SOUTH, NORTH, WEST = unreal.Vector(0, 1, 0), unreal.Vector(0, -1, 0), unreal.Vector(-1, 0, 0)

STEPS = [
	(0.0, lambda: look_at(B - 1.6, 1.0, 1, A + CELL, 2.2, -8)),
	(1.0, lambda: shot("01_office_hatch")),
	(0.5, lambda: put(M0, M0, 1, 0, -3)),
	(1.0, lambda: shot("02_f1_corridor")),
	(0.5, lambda: look_at(M1, M0, 1, X0 + 4.4, 3.0, -5)),
	(1.0, lambda: shot("03_stair_lobby")),
	# 계단 걷기: 1층 → 층계참 → 2층
	(0.5, lambda: put(X0 + 4.45, 5.3, 1, 90)),
	(0.5, lambda: move(SOUTH)),
	(2.6, lambda: (move(None), where("층계참 도착"))),
	(0.3, lambda: move(WEST)),
	(0.8, lambda: (move(None), where("층계참 서쪽"))),
	(0.3, lambda: move(NORTH)),
	(2.8, lambda: (move(None), where("2층 도착"))),
	(0.5, lambda: shot("04_arrive_f2")),
	(0.5, lambda: put(M0, M0, 2, 0, -3)),
	(1.0, lambda: shot("05_f2_corridor")),
	(0.5, lambda: put(A + 4.2 + 2.1, 5.0, 2, 90, -10)),
	(1.0, lambda: shot("06_room201")),
	(0.5, lambda: put((A + B) / 2, M1, 3, 90, -5)),
	(1.0, lambda: shot("07_f3_courtyard")),
	(0.5, lambda: put(M0 + 0.5, B + CW / 2, 4, 180, 0)),
	(1.0, lambda: shot("08_f4_endwindow")),
	(0.5, lambda: put(A + 1.5, -16.0, 1, -90, 12)),
	(1.5, lambda: shot("09_outside")),
	(0.5, lambda: look_at(A + 1.0, 2.0, 5, B, B, -22)),
	(1.0, lambda: shot("10_roof")),
	(0.5, lambda: look_at(A + 6.6, OUT - R + 0.6, 1, OUT - 1.0, OUT - 2.0, -10)),
	(1.0, lambda: shot("12_shop")),
	(0.5, lambda: look_at(X0 + 0.8, A + 0.6, 1, OUT - 1.0, B - 1.0, -10)),
	(1.0, lambda: shot("13_lounge")),
	(0.5, lambda: look_at(M0, M0 + 0.8, 2, M0 - 1.5, 1.0, -8)),
	(1.0, lambda: shot("14_f2_wc_shower")),
	(0.5, lambda: look_at(M0 + 0.5, A + 2.5, 1, M0 - 0.4, R - 0.5, -8)),
	(1.0, lambda: shot("15_f1_wc_w_m")),
	(0.5, lambda: (day().advance_phase(), day().advance_phase(), day().advance_phase())),  # 아침 → 순찰(밤)
	(0.3, lambda: put(M0, M0, 2, 0, -3)),
	(0.2, lambda: pawn().set_flashlight(True)),
	(1.5, lambda: shot("11_f2_night")),
	(1.0, lambda: unreal.SystemLibrary.quit_editor()),
]

st = {"t": 0.0, "i": 0, "started": False, "wait": 0.0, "move": None}
builtins._dorm_shot = st


def tick(dt):
	if world() is None or pawn() is None:
		st["wait"] += dt
		if st["wait"] > 90:
			log("플레이가 안 시작됨")
			unreal.SystemLibrary.quit_editor()
		return
	if not st["started"]:
		st["started"] = True
		st["t"] = -3.0
		log("플레이 시작")
	if st["move"] is not None:
		pawn().add_movement_input(st["move"], 1.0)
	st["t"] += dt
	while st["i"] < len(STEPS) and st["t"] >= STEPS[st["i"]][0]:
		st["t"] -= STEPS[st["i"]][0]
		try:
			STEPS[st["i"]][1]()
		except Exception as e:  # noqa: BLE001
			log(f"단계 {st['i']} 실패: {e}")
		st["i"] += 1


les.load_level("/Game/Maps/Dorm_Blockout")
builtins._dorm_shot_handle = unreal.register_slate_post_tick_callback(tick)
les.editor_request_begin_play()
