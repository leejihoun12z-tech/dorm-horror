"""확인용 (12-02 「한 번에」): 긴 대화 선택지 · 지워지는 대사 · 짧은 말 대답(보고 고르기)을 사람 조작 없이 찍고 로그로.
원본 = shoot_bark.py. 화면 찍기 = Shot showui(UI 포함, 편집기 창이 앞에 있어야 저장됨).
실행: UnrealEditor.exe DormHorror.uproject -ExecCmds="py <이 파일>"
결과: Saved/Screenshots/WindowsEditor/ScreenShot*.png (찍은 순서 = 로그 [DormChoiceShot] shot …)
"""
import builtins
import time

import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)


def log(msg):
	unreal.log(f"[DormChoiceShot] {msg}")


def gw():
	return ues.get_game_world()


def pawn():
	w = gw()
	return unreal.GameplayStatics.get_player_pawn(w, 0) if w else None


def bark():
	return pawn().get_controller().get_bark()


def card(label_end):
	for c in unreal.GameplayStatics.get_all_actors_of_class(gw(), unreal.DormPaperCard):
		if c.get_actor_label().endswith(label_end):
			return c
	return None


def put(x, y, yaw, pitch=0.0):
	p = pawn()
	p.set_actor_location(unreal.Vector(x, y, 100), False, True)
	p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


def shot(name):
	unreal.SystemLibrary.execute_console_command(gw(), "Shot showui")
	log(f"shot {name}")


# ---- 할 일들 ----
def a_hachi_place():
	put(300, -30, 0.0, 8.0)        # 카드가 튀어나오고 몸을 돌릴 때까지 기다린 뒤 말 걸기
def a_hachi_talk():
	log(f"팔척 말 걸기 {pawn().start_talk(card('Hachi'))}")
def a_skip_to_choice():
	p = pawn()
	for _ in range(30):
		if p.is_choosing_talk() or not p.is_talking():
			break
		p.advance_talk()
	log(f"선택지 {p.is_choosing_talk()}")
def a_move_down():
	pawn().move_talk_choice(1)
def a_choose():
	pawn().advance_talk()          # 지금 가리킨 것 고르기(= E·스페이스)
def a_finish():
	p = pawn()
	for _ in range(30):
		if not p.is_talking():
			break
		p.advance_talk()
def a_backmouth_place():
	put(690, 340, 90.0, 6.0)
def a_backmouth_talk():
	log(f"후타바 말 걸기 {pawn().start_talk(card('Backmouth'))}")
def a_skip_line0():
	pawn().advance_talk()   # 0줄(짧아서 이미 다 보임) → 1줄(지워지는 말 있음)로
def a_none():
	pass
def a_far():
	put(-400, -30, 0.0, 4.0)
def a_near_jangsan():
	put(80, 50, 0.0, -9.0)      # 장산범 앞 · 살짝 내려다봄(몸 옆 대답 쪽)
def a_ensure_replies():
	b = bark()
	log(f"대답 {b.get_reply_count()}개 · 골라짐 {b.get_selected_reply()}")
def a_pick():
	log(f"interact → 대답 말하기")
	pawn().interact()


# (이름, 할 일, 그 뒤 기다릴 초, 찍기)
STEPS = [
	("0_hachi_place", a_hachi_place, 2.5, False),
	("1_hachi_talk", a_hachi_talk, 1.6, False),
	("2_choices", a_skip_to_choice, 0.8, True),
	("3_choice_moved", a_move_down, 0.6, True),
	("4_after_choice", a_choose, 1.6, True),
	("5_end", a_finish, 1.6, False),
	("6a_backmouth_place", a_backmouth_place, 2.5, False),
	("6_backmouth", a_backmouth_talk, 1.4, False),
	("7_struck_typing", a_skip_line0, 0.35, True),
	("8_struck_crossed", a_none, 0.9, True),
	("9_end", a_finish, 1.6, False),
	("10_far", a_far, 1.5, False),
	("11_near", a_near_jangsan, 1.2, False),
	("12_replies", a_ensure_replies, 0.3, True),
	("13_pick", a_pick, 1.2, True),
]
AIMS = [(y, p) for p in (-8.0, -13.0, -18.0) for y in (6.0, 11.0, 16.0, 21.0, -6.0, -11.0, -16.0)]
st = {"i": 0, "phase": "boot", "t0": None, "wait": 0.0, "retry": 0}
builtins._dorm_choice = st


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
		a_far()
		if el < 6.0:
			return
		bark().set_editor_property("bark_cooldown", 1.0)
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
		# 대답 없는 짧은 말이 나왔으면 한 번 멀어졌다가 다시(다음 말은 다른 줄)
		if name == "12_replies" and bark().get_reply_count() == 0 and st["retry"] < 3:
			st["retry"] += 1
			log("대답 없는 짧은 말 → 다시")
			st["i"] = STEPS.index(("10_far", a_far, 1.5, False))
			st["phase"], st["t0"] = "act", time.monotonic()
			return
		# 대답이 떴는데 안 골라졌으면 시선을 조금씩 돌려 대답을 봄(사람은 직접 봄)
		if name == "12_replies" and bark().get_reply_count() > 0 and bark().get_selected_reply() < 0 and st.get("aim", 0) < len(AIMS):
			yaw, pitch = AIMS[st["aim"]]
			st["aim"] = st.get("aim", 0) + 1
			pawn().get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
			st["t0"] = time.monotonic() - wait + 0.25
			return
		p = pawn()
		log(f"{name}: 대화 {p.is_talking()} 선택지 {p.is_choosing_talk()} 대답 {bark().get_reply_count()} 골라짐 {bark().get_selected_reply()}")
		if take:
			shot(name)
		st["i"] += 1
		st["phase"], st["t0"] = "act", time.monotonic()


les.load_level("/Game/Maps/HQ_Slice")
builtins._dorm_choice_handle = unreal.register_slate_post_tick_callback(tick)
unreal.SystemLibrary.execute_console_command(None, "t.IdleWhenNotForeground 0")
les.editor_request_begin_play()
log("플레이 요청")
