"""확인용 (12-02 표정 카드): 팔척·장산범 앞에 서서 표정을 바꿔 가며 찍는다(사람 조작 없음). 원본 = shoot_cards_4view.py.
SetAffinity(0) = 기본 · SetAffinity(5) = 미소(호감도 평소 얼굴) · SetExpression(이름) = 웃음·빵 터짐·부끄러움·화남 + 옆에서 본 뒤 앞으로 돌아오면 표정 유지되는지.
실행: UnrealEditor.exe DormHorror.uproject -ExecCmds="py <이 파일>"
결과: Saved/Screenshots/WindowsEditor/cardfaces/<카드>_<장면>.png + 로그 [DormFace]
"""
import builtins
import os

import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "Screenshots", "WindowsEditor", "cardfaces")
RES = (960, 540)


def log(msg):
	unreal.log(f"[DormFace] {msg}")


def gw():
	return ues.get_game_world()


def pawn():
	w = gw()
	return unreal.GameplayStatics.get_player_pawn(w, 0) if w else None


def put(x, y, yaw, pitch=0.0):
	p = pawn()
	p.set_actor_location(unreal.Vector(x, y, 100), False, True)
	p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


# 카드 라벨 끝, 플레이어 자리(앞), 옆 자리
CARDS = [
	("Hachi", (300, -30, 0.0, 6.0), (470, -200, 90.0, 6.0)),
	("Jangsan", (80, 50, 0.0, 4.0), (250, -120, 90.0, 4.0)),
]
# (장면 이름, 할 일, 자리 front/side)
STEPS = [
	("1_neutral", ("aff", 0), "front"),
	("2_smile_aff5", ("aff", 5), "front"),
	("3_laugh", ("exp", "laugh"), "front"),
	("4_laugh_burst", ("exp", "laugh_burst"), "front"),
	("5_shy", ("exp", "shy"), "front"),
	("6_angry", ("exp", "angry"), "front"),
	("7_side_angry", ("exp", "angry"), "side"),
	("8_front_again_angry", ("exp", "angry"), "front"),
]
st = {"t": 0.0, "card": 0, "step": 0, "phase": "boot", "wait": 0.0}
builtins._dorm_face = st


def capture_actor():
	acts = unreal.GameplayStatics.get_all_actors_of_class(gw(), unreal.SceneCapture2D)
	return acts[0] if acts else None


def follow(cap):
	p = pawn()
	cam = p.get_component_by_class(unreal.CameraComponent)
	cap.set_actor_location_and_rotation(cam.get_world_location(), p.get_controller().get_control_rotation(), False, True)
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
		for c in unreal.GameplayStatics.get_all_actors_of_class(gw(), unreal.DormPaperCard):
			c.set_editor_property("demo_faces", False)
			faces = c.get_editor_property("faces")
			log(f"{c.get_actor_label()} 표정 {len(faces)}장")
		st["phase"], st["t"] = "step", 0.0
	if st["card"] >= len(CARDS):
		if st["t"] > 1.0:
			log("끝")
			unreal.SystemLibrary.quit_editor()
		return
	label, front, side = CARDS[st["card"]]
	c = card(label)
	name, (kind, val), where = STEPS[st["step"]]
	if st["phase"] == "step":
		if kind == "aff":
			c.set_expression(unreal.Name("None"))
			c.set_affinity(val)
		else:
			c.set_expression(unreal.Name(val))
		st["phase"], st["t"] = "settle", 0.0
	put(*(front if where == "front" else side))
	follow(cap)
	if st["phase"] == "settle" and st["t"] >= 2.2:   # 팝업·몸 돌리기·카드 뒤집기 끝나게
		fn = f"{label}_{name}.png"
		unreal.RenderingLibrary.export_render_target(gw(), cap.capture_component2d.texture_target, OUT, fn)
		log(f"{fn} 그림 {c.get_editor_property('front').get_name()} 평소 {c.resting_face()} 표정 {c.get_editor_property('expression')}")
		st["step"] += 1
		if st["step"] >= len(STEPS):
			st["step"] = 0
			st["card"] += 1
		st["phase"], st["t"] = "step", 0.0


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
_comp.set_editor_property("fov_angle", 50.0)
_comp.set_editor_property("capture_every_frame", True)
_comp.set_editor_property("always_persist_rendering_state", True)
_pps = _comp.get_editor_property("post_process_settings")
_pps.set_editor_property("override_auto_exposure_bias", True)
_pps.set_editor_property("auto_exposure_bias", 1.5)
_comp.set_editor_property("post_process_settings", _pps)
builtins._dorm_face_handle = unreal.register_slate_post_tick_callback(tick)
unreal.SystemLibrary.execute_console_command(None, "t.IdleWhenNotForeground 0")
les.editor_request_begin_play()
log("플레이 요청")
