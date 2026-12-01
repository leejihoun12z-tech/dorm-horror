"""확인용 (12-02 사용자 "밤에 빛 없는 데서 라이트 안 켜면 캐릭터가 아예 안 보임 — 진짜 조금만 밝게 · 그냥 대화하면 안 보임"):
밤·손전등 끔 상태에서 카드 자체 밝기(Glow)와 대화 밝기(TalkGlow)를 단계별로 바꿔 같은 자리에서 찍는다. 비교로 손전등 켜고 대화도 한 장.
원본 = shoot_talk.py(장면 캡처라 편집기 창이 뒤에 있어도 저장됨, UI 없음).
실행: UnrealEditor.exe DormHorror.uproject -ExecCmds="py <이 파일>"
결과: Saved/Screenshots/WindowsEditor/glow/<카드>_<장면>.png + 로그 [DormGlow]
"""
import builtins
import os
import time

import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "Screenshots", "WindowsEditor", "glow")
RES = (1280, 720)
GLOWS = [0.0, 0.02, 0.04, 0.06]
TALKS = [0.06, 0.1, 0.15]
CARDS = [("Jangsan", (80, 50, 0.0, 4.0)), ("Hachi", (300, -30, 0.0, 8.0))]


def log(msg):
	unreal.log(f"[DormGlow] {msg}")


def gw():
	return ues.get_game_world()


def pawn():
	w = gw()
	return unreal.GameplayStatics.get_player_pawn(w, 0) if w else None


def put(x, y, yaw, pitch=0.0):
	p = pawn()
	p.set_actor_location(unreal.Vector(x, y, 100), False, True)
	p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


def cards():
	return unreal.GameplayStatics.get_all_actors_of_class(gw(), unreal.DormPaperCard)


def card(label_end):
	for c in cards():
		if c.get_actor_label().endswith(label_end):
			return c
	return None


def set_glow(v):
	for c in cards():
		c.set_glow(v)


def end_talk():
	p = pawn()
	for _ in range(40):
		if not p.is_talking():
			return
		p.advance_talk()


# 장면 목록: (이름, 할 일, 기다릴 초)
def plan():
	steps = []
	for label, front in CARDS:
		steps.append((f"{label}_place", ("place", label, front), 3.0, False))
		for g in GLOWS:
			steps.append((f"{label}_pre_g{g:.2f}", ("glow", g), 0.8, True))
		for t in TALKS:
			steps.append((f"{label}_talk_t{t:.2f}", ("talk", label, t, 0.03), 2.6, True))
			steps.append((f"{label}_end", ("end",), 1.6, False))
		steps.append((f"{label}_talk_flash", ("talkflash", label), 2.6, True))
		steps.append((f"{label}_end2", ("end",), 1.6, False))
	return steps


STEPS = plan()
st = {"i": 0, "phase": "boot", "t0": None, "wait": 0.0}
builtins._dorm_glow = st


def capture_actor():
	acts = unreal.GameplayStatics.get_all_actors_of_class(gw(), unreal.SceneCapture2D)
	return acts[0] if acts else None


def follow(cap):
	cam = pawn().get_component_by_class(unreal.CameraComponent)
	cap.set_actor_location_and_rotation(cam.get_world_location(), cam.get_world_rotation(), False, True)
	cap.capture_component2d.set_editor_property("fov_angle", cam.get_editor_property("field_of_view"))
	cap.capture_component2d.capture_scene()


def do(act):
	p = pawn()
	kind = act[0]
	if kind == "place":
		end_talk()
		p.set_flashlight(False)
		put(*act[2])
	elif kind == "glow":
		set_glow(act[1])
	elif kind == "talk":
		c = card(act[1])
		set_glow(act[3])
		p.set_flashlight(False)
		c.set_editor_property("talk_glow", act[2])
		log(f"start_talk {p.start_talk(c)}")
	elif kind == "talkflash":
		c = card(act[1])
		set_glow(0.0)
		c.set_editor_property("talk_glow", 0.0)
		p.set_flashlight(True)
		log(f"start_talk(손전등) {p.start_talk(c)}")
	elif kind == "end":
		end_talk()
		p.set_flashlight(False)


def tick(dt):
	if gw() is None or pawn() is None:
		st["wait"] += dt
		if st["wait"] > 120:
			log("플레이가 안 시작됨")
			unreal.SystemLibrary.quit_editor()
		return
	cap = capture_actor()
	if st["t0"] is None:
		st["t0"] = time.monotonic()
	el = time.monotonic() - st["t0"]
	if st["phase"] == "boot":
		if el < 3.0:
			return
		unreal.SystemLibrary.execute_console_command(gw(), "DormMood night")
		st["phase"], st["t0"] = "act", time.monotonic()
		return
	if st["i"] >= len(STEPS):
		log("끝")
		unreal.SystemLibrary.quit_editor()
		return
	name, act, wait, take = STEPS[st["i"]]
	if st["phase"] == "act":
		do(act)
		st["phase"], st["t0"] = "wait", time.monotonic()
		return
	follow(cap)
	if el >= wait:
		if take:
			unreal.RenderingLibrary.export_render_target(gw(), cap.capture_component2d.texture_target, OUT, f"{name}.png")
			log(f"{name} 대화 {pawn().is_talking()} 손전등 {pawn().is_flashlight_on()}")
		st["i"] += 1
		st["phase"], st["t0"] = "act", time.monotonic()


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
_comp.set_editor_property("capture_every_frame", True)
_comp.set_editor_property("always_persist_rendering_state", True)
_pps = _comp.get_editor_property("post_process_settings")
_pps.set_editor_property("override_auto_exposure_bias", True)
_pps.set_editor_property("auto_exposure_bias", 1.5)
_comp.set_editor_property("post_process_settings", _pps)
builtins._dorm_glow_handle = unreal.register_slate_post_tick_callback(tick)
unreal.SystemLibrary.execute_console_command(None, "t.IdleWhenNotForeground 0")
les.editor_request_begin_play()
log("플레이 요청")
