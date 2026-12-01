"""확인용 (12-02 대화 = 빌보드 그대로): 장산범·팔척 앞에 서서 말 걸기 → 카메라 줌 → 대사 넘기기 → 돌아오기를 찍는다(사람 조작 없음).
원본 = shoot_cards_faces.py. 장면 캡처(SceneCapture, 대화창 없음) + 게임 화면 찍기(Shot showui, 대화창 포함)를 같이.
실행: UnrealEditor.exe DormHorror.uproject -ExecCmds="py <이 파일>"
결과: Saved/Screenshots/WindowsEditor/talk/<카드>_<장면>.png (+ 같은 폴더 위 ScreenShot*.png) + 로그 [DormTalkShot]
"""
import builtins
import os

import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "Screenshots", "WindowsEditor", "talk")
RES = (1280, 720)


def log(msg):
	unreal.log(f"[DormTalkShot] {msg}")


def gw():
	return ues.get_game_world()


def pawn():
	w = gw()
	return unreal.GameplayStatics.get_player_pawn(w, 0) if w else None


def put(x, y, yaw, pitch=0.0):
	p = pawn()
	p.set_actor_location(unreal.Vector(x, y, 100), False, True)
	p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


# 카드 라벨 끝, 플레이어 자리(앞)
CARDS = [
	("Jangsan", (80, 50, 0.0, 4.0)),
	("Hachi", (300, -30, 0.0, 8.0)),
]
# (장면 이름, 할 일, 그 뒤 기다릴 초) — 할 일: start / adv / none
STEPS = [
	("0_before", "none", 0.0),
	("1_zoom25", "start", 0.18),
	("2_zoom60", "none", 0.27),
	("3_line1_typing", "none", 0.55),
	("4_line1_done", "none", 1.6),
	("5_line2", "adv", 2.2),
	("6_line3", "adv", 2.2),
	("7_line4", "adv", 2.2),
	("8_leave30", "end", 0.16),
	("9_back", "none", 1.0),
]
st = {"t": 0.0, "card": 0, "step": 0, "phase": "boot", "wait": 0.0, "shot": False}
builtins._dorm_talk = st


def capture_actor():
	acts = unreal.GameplayStatics.get_all_actors_of_class(gw(), unreal.SceneCapture2D)
	return acts[0] if acts else None


def follow(cap):
	p = pawn()
	cam = p.get_component_by_class(unreal.CameraComponent)
	cap.set_actor_location_and_rotation(cam.get_world_location(), cam.get_world_rotation(), False, True)
	cap.capture_component2d.set_editor_property("fov_angle", cam.get_editor_property("field_of_view"))
	cap.capture_component2d.capture_scene()


def card(label_end):
	for c in unreal.GameplayStatics.get_all_actors_of_class(gw(), unreal.DormPaperCard):
		if c.get_actor_label().endswith(label_end):
			return c
	return None


def tick(dt):
	if gw() is None or pawn() is None:
		st["wait"] += dt
		if st["wait"] > 90:
			log("플레이가 안 시작됨")
			unreal.SystemLibrary.quit_editor()
		return
	st["t"] += dt
	cap = capture_actor()
	if cap is None:
		log("캡처 액터 없음")
		unreal.SystemLibrary.quit_editor()
		return
	if st["phase"] == "boot":
		put(60, -30, 180.0, 0.0)
		if st["t"] < 3.0:
			return
		st["phase"], st["t"] = "place", 0.0
	if st["card"] >= len(CARDS):
		if st["t"] > 1.5:
			log("끝")
			unreal.SystemLibrary.quit_editor()
		return
	label, front = CARDS[st["card"]]
	c = card(label)
	p = pawn()
	if st["phase"] == "place":
		put(*front)
		if st["t"] < 2.5:   # 팝업·몸 돌리기 끝나게
			follow(cap)
			return
		st["phase"], st["t"] = "act", 0.0
	name, act, wait = STEPS[st["step"]]
	if st["phase"] == "act":
		if act == "start":
			ok = p.start_talk(c)
			log(f"{label} start_talk {ok} 후보 {p.get_talk_candidate()}")
		elif act == "adv":
			p.advance_talk()
		elif act == "end":
			while p.is_talking() and st.get("guard", 0) < 20:   # 남은 줄 넘겨 끝내기
				st["guard"] = st.get("guard", 0) + 1
				p.advance_talk()
				p.advance_talk()
			st["guard"] = 0
		st["phase"], st["t"], st["shot"] = "wait", 0.0, False
	follow(cap)
	if st["phase"] == "wait" and st["t"] >= wait:
		fn = f"{label}_{name}.png"
		unreal.RenderingLibrary.export_render_target(gw(), cap.capture_component2d.texture_target, OUT, fn)
		cam = p.get_component_by_class(unreal.CameraComponent)
		log(f"{fn} 대화 {p.is_talking()} 표정 {c.get_editor_property('expression')} 시야 {cam.get_editor_property('field_of_view'):.1f}")
		if name in ("4_line1_done", "6_line3", "0_before", "2_zoom60"):
			unreal.SystemLibrary.execute_console_command(gw(), "Shot showui")
		st["step"] += 1
		if st["step"] >= len(STEPS):
			st["step"] = 0
			st["card"] += 1
			st["phase"], st["t"] = "place", 0.0
		else:
			st["phase"], st["t"] = "act", 0.0


try:
	unreal.get_default_object(unreal.EditorPerformanceSettings).set_editor_property("throttle_cpu_when_not_foreground", False)
except Exception as e:  # noqa: BLE001
	log(f"성능 설정 못 바꿈: {e}")
les.load_level("/Game/Maps/HQ_Slice")
_cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
_comp = _cap.capture_component2d
_rt = unreal.RenderingLibrary.create_render_target2d(ues.get_editor_world(), RES[0], RES[1], unreal.TextureRenderTargetFormat.RTF_RGBA8)
_comp.set_editor_property("texture_target", _rt)
_comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
_comp.set_editor_property("fov_angle", 80.0)
_comp.set_editor_property("capture_every_frame", True)
_comp.set_editor_property("always_persist_rendering_state", True)
_pps = _comp.get_editor_property("post_process_settings")
_pps.set_editor_property("override_auto_exposure_bias", True)
_pps.set_editor_property("auto_exposure_bias", 1.5)
_comp.set_editor_property("post_process_settings", _pps)
builtins._dorm_talk_handle = unreal.register_slate_post_tick_callback(tick)
unreal.SystemLibrary.execute_console_command(None, "t.IdleWhenNotForeground 0")
les.editor_request_begin_play()
log("플레이 요청")
