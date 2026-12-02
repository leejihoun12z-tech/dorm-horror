"""확인용 (UI 장치 1 공간 말풍선): 사람 조작 없이 카드에서 멀리 → 가까이 가서 말풍선이 뜨는지 낮·밤으로 찍는다.
원본 = shoot_phone.py. 화면 찍기 = Shot showui(UI 포함, 편집기 창이 앞에 있어야 저장됨).
실행: UnrealEditor.exe DormHorror.uproject -ExecCmds="py <이 파일>"
결과: Saved/Screenshots/WindowsEditor/ScreenShot*.png (찍은 순서 = 로그 [DormBarkShot] shot …)
"""
import builtins
import time

import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)


def log(msg):
	unreal.log(f"[DormBarkShot] {msg}")


def gw():
	return ues.get_game_world()


def pawn():
	w = gw()
	return unreal.GameplayStatics.get_player_pawn(w, 0) if w else None


def bark():
	return pawn().get_controller().get_bark()


def put(x, y, yaw, pitch=0.0):
	p = pawn()
	p.set_actor_location(unreal.Vector(x, y, 100), False, True)
	p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


def far():
	put(-400, -30, 0.0, 4.0)
def near_jangsan():
	put(80, 50, 0.0, 4.0)          # 장산범(250,50) 앞 1.7 m — 화면 가운데 조금 왼쪽
def near_jangsan_right():
	put(80, 50, -26.0, 4.0)        # 장산범이 화면 오른쪽(62% 넘게)에 오게 고개를 왼쪽으로 → 말풍선이 머리 왼쪽에 붙어야 함
def night():
	unreal.SystemLibrary.execute_console_command(gw(), "DormMood night")


def state(tag):
	b = bark()
	log(f"{tag}: 말풍선 {b.is_showing()}")


# (이름, 할 일, 그 뒤 기다릴 초, 찍기)
STEPS = [
	("0_far", far, 1.5, False),
	("1_day_jangsan", near_jangsan, 1.0, True),
	("2_far", far, 1.5, False),
	("3_day_jangsan_right", near_jangsan_right, 1.0, True),
	("4_far_night", lambda: (far(), night()), 2.0, False),
	("5_night_jangsan", near_jangsan, 1.0, True),
]
st = {"i": 0, "phase": "boot", "t0": None, "wait": 0.0}
builtins._dorm_bark = st


def tick(dt):
	if gw() is None or pawn() is None:
		st["wait"] += dt
		if st["wait"] > 120:
			log("플레이가 안 시작됨")
			unreal.SystemLibrary.quit_editor()
		return
	if st["t0"] is None:
		st["t0"] = time.monotonic()
	el = time.monotonic() - st["t0"]
	if st["phase"] == "boot":
		far()
		if el < 6.0:
			return
		bark().set_editor_property("bark_cooldown", 1.0)   # 시험: 같은 카드도 바로 다시 말하게
		st["phase"], st["t0"] = "act", time.monotonic()
		return
	if st["i"] >= len(STEPS):
		if el > 2.0:
			log("끝")
			unreal.SystemLibrary.quit_editor()
		return
	name, act, wait, take = STEPS[st["i"]]
	if st["phase"] == "act":
		act()
		st["phase"], st["t0"] = "wait", time.monotonic()
		return
	if el >= wait:
		state(name)
		if take:
			unreal.SystemLibrary.execute_console_command(gw(), "Shot showui")
			log(f"shot {name}")
		st["i"] += 1
		st["phase"], st["t0"] = "act", time.monotonic()


les.load_level("/Game/Maps/HQ_Slice")
builtins._dorm_bark_handle = unreal.register_slate_post_tick_callback(tick)
unreal.SystemLibrary.execute_console_command(None, "t.IdleWhenNotForeground 0")
les.editor_request_begin_play()
log("플레이 요청")
