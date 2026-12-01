"""확인용 (UI 한 벌 v1, 휴대폰): 사람 조작 없이 알림 한 줄 → 폰 꺼냄(손전등 그대로) → 넣음 → 밤 알림 → 밤 점검표 → 꺼낸 채 F(손전등만 바뀜, 폰 그대로)를 찍고 상태를 로그로.
손전등과 폰은 따로 [사용자 12-02 "켜 둔 채로"].
원본 = shoot_talk.py. 화면 찍기 = Shot showui(UI 포함, 편집기 창이 앞에 있어야 저장됨).
실행: UnrealEditor.exe DormHorror.uproject -ExecCmds="py <이 파일>"
결과: Saved/Screenshots/WindowsEditor/ScreenShot*.png (찍은 순서 = 로그 [DormPhoneShot] shot …) + 상태 로그
"""
import builtins
import time

import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)


def log(msg):
	unreal.log(f"[DormPhoneShot] {msg}")


def gw():
	return ues.get_game_world()


def pawn():
	w = gw()
	return unreal.GameplayStatics.get_player_pawn(w, 0) if w else None


def phone():
	return pawn().get_controller().get_phone()


def day():
	return unreal.DormDaySubsystem.get(gw())


def shot(name):
	unreal.SystemLibrary.execute_console_command(gw(), "Shot showui")
	log(f"shot {name}")


def state(tag):
	p = pawn()
	log(f"{tag}: 폰 {phone().is_phone_out()} 손전등 {p.is_flashlight_on()} 시간대 {day().get_phase_id()} 밤 {day().is_night()}")


def a_day_note():
	day().advance_phase()            # 아침 → 낮: 207호 알림
def a_flash_on_phone_out():
	pawn().set_flashlight(True)
	phone().set_phone_out(True)
def a_phone_in():
	phone().set_phone_out(False)
def a_night():
	day().advance_phase()            # → 점호
	day().advance_phase()            # → 심야 순찰(밤)
	unreal.SystemLibrary.execute_console_command(gw(), "DormMood night")
def a_none():
	pass
def a_phone_out():
	phone().set_phone_out(True)
def a_press_f():
	pawn().toggle_flashlight()       # 꺼낸 채 F → 손전등만 바뀌고 폰은 그대로


# (이름, 할 일, 그 뒤 기다릴 초, 찍기)
STEPS = [
	("1_peek_day", a_day_note, 1.4, True),
	("2_out_day(손전등 그대로 켜짐?)", a_flash_on_phone_out, 1.2, True),
	("3_in(손전등 그대로?)", a_phone_in, 1.0, False),
	("4_peek_night", a_night, 1.6, True),
	("5_peek_unknown", a_none, 5.2, True),
	("6_out_night_checklist", a_phone_out, 1.2, True),
	("7_press_f(폰 그대로·손전등 바뀜?)", a_press_f, 1.0, True),
]
st = {"t": 0.0, "i": 0, "phase": "boot", "wait": 0.0}
st["t0"] = None
builtins._dorm_phone = st


def tick(dt):
	if gw() is None or pawn() is None:
		st["wait"] += dt
		if st["wait"] > 90:
			log("플레이가 안 시작됨")
			unreal.SystemLibrary.quit_editor()
		return
	if st["t0"] is None:
		st["t0"] = time.monotonic()
	el = lambda: time.monotonic() - st["t0"]   # 실제 시계(편집기가 느려도 알림 5초와 맞게)
	if st["phase"] == "boot":
		p = pawn()
		p.set_actor_location(unreal.Vector(60, -30, 100), False, True)
		p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0))
		if el() < 7.0:               # 시작 알림(아침)이 지나가게
			return
		state("시작")
		st["phase"], st["t0"] = "act", time.monotonic()
	if st["i"] >= len(STEPS):
		if el() > 2.0:
			log("끝")
			unreal.SystemLibrary.quit_editor()
		return
	name, act, wait, take = STEPS[st["i"]]
	if st["phase"] == "act":
		act()
		st["phase"], st["t0"] = "wait", time.monotonic()
		return
	if st["phase"] == "wait" and el() >= wait:
		state(name)
		if take:
			shot(name)
		st["i"] += 1
		st["phase"], st["t0"] = "act", time.monotonic()


try:
	unreal.get_default_object(unreal.EditorPerformanceSettings).set_editor_property("throttle_cpu_when_not_foreground", False)
except Exception as e:  # noqa: BLE001
	log(f"성능 설정 못 바꿈: {e}")
les.load_level("/Game/Maps/HQ_Slice")
builtins._dorm_phone_handle = unreal.register_slate_post_tick_callback(tick)
unreal.SystemLibrary.execute_console_command(None, "t.IdleWhenNotForeground 0")
les.editor_request_begin_play()
log("플레이 요청")
