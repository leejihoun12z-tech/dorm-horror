"""아무 레벨이나 열어 편집기 화면(게임 보기)에서 몇 곳을 찍는다. 플레이하지 않는다(레벨의 시퀀스·폰에 안 휘둘림). 끝나면 편집기를 닫는다.
실행: UnrealEditor.exe DormHorror.uproject -ExecCmds="py <이 파일>"   (Git Bash면 MSYS_NO_PATHCONV=1 붙이기)
환경 변수:
  DORM_SHOT_LEVEL  레벨 경로 (예: /Game/JapaneseStyleRoom/Levels/Map_Day)
  DORM_SHOT_PREFIX 파일 이름 앞부분 (기본 lv)
  DORM_SHOT_WAIT   셰이더 기다리는 초 (기본 90)
  DORM_SHOT_VIEWS  "x,y,z,yaw,pitch;..." (cm). 비우면 PlayerStart(없으면 카메라 액터) 자리에서 네 방향
  DORM_SHOT_MPC    "이름=값,..." 찍기 전에 MPC_Dorm 값 바꾸기(편집기 월드)
결과: Saved/Screenshots/WindowsEditor/<prefix>_<n>.png + 로그 [DormLevelShot]
"""
import builtins
import os

import unreal

LEVEL = os.environ.get("DORM_SHOT_LEVEL", "/Game/JapaneseStyleRoom/Levels/Map_Day")
PREFIX = os.environ.get("DORM_SHOT_PREFIX", "lv")
WAIT = float(os.environ.get("DORM_SHOT_WAIT", "90"))
VIEWS_ENV = os.environ.get("DORM_SHOT_VIEWS", "")
RES = (1600, 900)

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
	unreal.log(f"[DormLevelShot] {msg}")


def views():
	if VIEWS_ENV:
		out = []
		for s in VIEWS_ENV.split(";"):
			x, y, z, yaw, pitch = (float(v) for v in s.split(","))
			out.append((unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)))
		return out
	acts = eas.get_all_level_actors()
	base = [a for a in acts if isinstance(a, unreal.PlayerStart)] or [a for a in acts if isinstance(a, unreal.CameraActor)]
	if not base:
		log("PlayerStart·카메라 없음 → 원점")
		loc, yaw0 = unreal.Vector(0, 0, 160), 0.0
	else:
		loc = base[0].get_actor_location()
		loc = unreal.Vector(loc.x, loc.y, loc.z + 60)
		yaw0 = base[0].get_actor_rotation().yaw
		log(f"기준 {base[0].get_actor_label()} {loc}")
	return [(loc, unreal.Rotator(roll=0.0, pitch=-5.0, yaw=yaw0 + d)) for d in (0, 90, 180, 270)]


st = {"t": 0.0, "phase": "wait", "views": [], "i": 0, "placed": False}
builtins._dorm_lvshot = st


def tick(dt):
	st["t"] += dt
	if st["phase"] == "wait" and st["t"] >= WAIT:
		les.editor_set_game_view(True)
		st["views"] = views()
		mpc = os.environ.get("DORM_SHOT_MPC", "")
		if mpc:
			m = unreal.load_asset("/Game/Look/MPC_Dorm")
			for kv in mpc.split(","):
				k, v = kv.split("=")
				unreal.MaterialLibrary.set_scalar_parameter_value(ues.get_editor_world(), m, k, float(v))
			log(f"MPC {mpc}")
		tw = os.environ.get("DORM_SHOT_TOON", "")  # PPV_Toon 무게(0 = 툰 끔)
		if tw:
			for a in eas.get_all_level_actors():
				if a.get_actor_label() == "PPV_Toon":
					a.set_editor_property("blend_weight", float(tw))
			log(f"PPV_Toon 무게 {tw}")
		log(f"보기 {len(st['views'])}개")
		st["phase"] = "shoot"
		st["t"] = 0.0
	elif st["phase"] == "shoot":
		if st["i"] >= len(st["views"]):
			st["phase"] = "quit"
			st["t"] = 0.0
			return
		if not st["placed"]:
			loc, rot = st["views"][st["i"]]
			ues.set_level_viewport_camera_info(loc, rot)
			st["placed"] = True
			st["t"] = 0.0
			return
		if st["t"] < 3.0:
			return
		name = f"{PREFIX}_{st['i']}"
		unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), f"HighResShot {RES[0]}x{RES[1]} filename={name}")
		log(f"찍음 {name}")
		st["i"] += 1
		st["placed"] = False
		st["t"] = -1.0
	elif st["phase"] == "quit" and st["t"] > 4.0:
		log("끝")
		unreal.SystemLibrary.quit_editor()


les.load_level(LEVEL)
log(f"레벨 {LEVEL}")
builtins._dorm_lvshot_handle = unreal.register_slate_post_tick_callback(tick)
