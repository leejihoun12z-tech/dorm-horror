"""확인용 (12-01 4면 카드): 장산범 카드 둘레 네 자리(앞·오른쪽·왼쪽·뒤)에서 찍어 그림이 방향에 맞게 바뀌는지 본다(사람 조작 없음).
원본 = shoot_cards_play.py. 찍는 동안 카드가 플레이어 쪽으로 돌아서지 않게 turn_to_viewer를 끔.
실행: UnrealEditor.exe DormHorror.uproject -ExecCmds="py <이 파일>"
결과: Saved/Screenshots/WindowsEditor/cardplay/<장면>_<번호>.png + 로그 [DormCard4]
찍기 = SceneCapture2D(편집기 창이 뒤에 있거나 화면이 잠겨도 됨). 캡처는 Lumen 간접광이 덜 나옴 → 노출 +1.5.
"""
import builtins
import os

import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "Screenshots", "WindowsEditor", "card4view")
RES = (960, 540)


def log(msg):
	unreal.log(f"[DormCard4] {msg}")


def gw():
	return ues.get_game_world()


def pawn():
	w = gw()
	return unreal.GameplayStatics.get_player_pawn(w, 0) if w else None


def put(x, y, yaw, pitch=0.0):
	p = pawn()
	p.set_actor_location(unreal.Vector(x, y, 100), False, True)
	p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


# 장면: (이름, 시작까지 기다림, 플레이어 자리, 찍는 간격, 장 수)
# 장산범 = (250, 50) · 몸 방향 180(복도 입구 -X를 봄) → 캐릭터 오른쪽 = -Y · 왼쪽 = +Y
SCENES = [
	("front", 2.5, (40, 50, 0.0, -8.0), 0.0, 1),
	("right_side", 2.5, (250, -105, 90.0, -8.0), 0.0, 1),
	("left_side", 2.5, (250, 112, -90.0, -8.0), 0.0, 1),
	("back", 2.5, (460, 50, 180.0, -8.0), 0.0, 1),
	("front_again", 2.5, (40, 50, 0.0, -8.0), 0.0, 1),
	("turn_near", 0.3, (250, -105, 90.0, -8.0), 0.1, 14),   # turn_to_viewer 다시 켬: 옆(1.5 m) → 몸이 플레이어 쪽으로 돌며 앞 그림으로
]
st = {"t": 0.0, "scene": 0, "shot": 0, "phase": "boot", "wait": 0.0}
builtins._dorm_card4 = st


def capture_actor():
	acts = unreal.GameplayStatics.get_all_actors_of_class(gw(), unreal.SceneCapture2D)
	return acts[0] if acts else None


def follow(cap):
	p = pawn()
	cam = p.get_component_by_class(unreal.CameraComponent)
	cap.set_actor_location_and_rotation(cam.get_world_location(), p.get_controller().get_control_rotation(), False, True)
	cap.capture_component2d.capture_scene()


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
		if st["t"] < 3.0:  # 첫 화면 안정 — 그동안 복도 입구에서 뒤(서쪽 창)를 보게: 카드가 아직 안 올라오게
			put(60, -30, 180.0, 0.0)
			return
		cards = unreal.GameplayStatics.get_all_actors_of_class(gw(), unreal.DormPaperCard)
		log(f"카드 {len(cards)}장 접음")
		for c in cards:
			c.set_editor_property("turn_to_viewer", False)
		st["phase"], st["t"] = "folded", 0.0
	if st["phase"] == "folded":
		put(60, -30, 180.0, 0.0)
		if st["t"] < 1.0:
			return
		st["phase"], st["t"] = "place", 0.0
	sc = SCENES[st["scene"]] if st["scene"] < len(SCENES) else None
	if sc is None:
		if st["t"] > 1.0:
			log("끝")
			unreal.SystemLibrary.quit_editor()
		return
	name, wait, (x, y, yaw, pitch), gap, n = sc
	if st["phase"] == "place":
		put(x, y, yaw, pitch)   # 자리에 먼저 서고 기다린 뒤 찍음(카드 팝업·뒤집기가 끝나게)
		if st["t"] < wait:
			follow(cap)
			return
		p = pawn().get_actor_location()
		for c in unreal.GameplayStatics.get_all_actors_of_class(gw(), unreal.DormPaperCard):
			if c.get_actor_label().endswith("Jangsan") or "jangsan" in str(c.get_editor_property("front").get_name()):
				m = c.get_component_by_class(unreal.StaticMeshComponent)
				log(f"{name} 플레이어 ({p.x:.0f},{p.y:.0f}) 카드 {c.get_actor_location()} 그림 {c.get_editor_property('front').get_name()} 판 크기 {m.get_editor_property('relative_scale3d')}")
		if name == "turn_near":
			for c in unreal.GameplayStatics.get_all_actors_of_class(gw(), unreal.DormPaperCard):
				c.set_editor_property("turn_to_viewer", True)
		st["phase"], st["t"], st["shot"] = "shoot", 0.0, 0
		log(f"{name} 시작")
	follow(cap)
	if st["phase"] == "shoot" and st["t"] >= gap * st["shot"]:
		unreal.RenderingLibrary.export_render_target(gw(), cap.capture_component2d.texture_target, OUT, f"{name}_{st['shot']:02d}.png")
		st["shot"] += 1
		if st["shot"] >= n:
			log(f"{name} {n}장")
			st["scene"] += 1
			st["phase"], st["t"] = "place", 0.0


# 편집기 창이 뒤에 있어도 계속 그리게
try:
	unreal.get_default_object(unreal.EditorPerformanceSettings).set_editor_property("throttle_cpu_when_not_foreground", False)
except Exception as e:  # noqa: BLE001
	log(f"성능 설정 못 바꿈: {e}")
les.load_level("/Game/Maps/HQ_Slice")
# 캡처 액터는 편집기 세계에 놓아 두면 플레이 세계로 복사됨(저장은 안 함)
_cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
_comp = _cap.capture_component2d
_rt = unreal.RenderingLibrary.create_render_target2d(ues.get_editor_world(), RES[0], RES[1], unreal.TextureRenderTargetFormat.RTF_RGBA8)
_comp.set_editor_property("texture_target", _rt)
_comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
_comp.set_editor_property("fov_angle", 90.0)
_comp.set_editor_property("capture_every_frame", True)
_comp.set_editor_property("always_persist_rendering_state", True)
_pps = _comp.get_editor_property("post_process_settings")
_pps.set_editor_property("override_auto_exposure_bias", True)
_pps.set_editor_property("auto_exposure_bias", 1.5)
_comp.set_editor_property("post_process_settings", _pps)
builtins._dorm_card4_handle = unreal.register_slate_post_tick_callback(tick)
unreal.SystemLibrary.execute_console_command(None, "t.IdleWhenNotForeground 0")
les.editor_request_begin_play()
log("플레이 요청")
