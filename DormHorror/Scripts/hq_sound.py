"""분위기 소리 놓기(look §15-18): 합성 소리(tools/audio/make_ambience.py → assets/audio/*.wav)를 가져와 맵에 둠.
- 리미널: 천장 형광등 자리마다 웅웅(3D, 가까이 가면 커짐) + 공간 가득 바탕 소리(2D)
- 밤: 정적(2D, 아주 작게) + 세면실에 하나 남은 형광등 웅웅(3D — 소리로도 "저기 불이 켜져 있다")
- 낮: 아직 없음(생활 소리는 나중)
AmbientSound에 태그 Mood_* → 플레이 중 C++ ADormGameMode가 재생·멈춤. 저장 상태는 자동 재생 끔(편집기에서 안 울림).
hq_lighting.build 끝에서 부름.
"""
import os

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
DEST = "/Game/Audio"
NIGHT, LIM = "Mood_Night", "Mood_Liminal"


def log(msg):
	unreal.log(f"[DormSound] {msg}")


def _import(name):
	src = os.path.normpath(os.path.join(unreal.Paths.project_dir(), "..", "assets", "audio", f"{name}.wav"))
	if not os.path.exists(src):
		log(f"소리 파일 없음 {src} — python -I tools/audio/make_ambience.py assets/audio")
		return None
	task = unreal.AssetImportTask()
	task.set_editor_property("filename", src)
	task.set_editor_property("destination_path", DEST)
	task.set_editor_property("destination_name", f"SW_{name}")
	task.set_editor_property("automated", True)
	task.set_editor_property("replace_existing", True)
	task.set_editor_property("save", False)
	unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
	sw = unreal.load_asset(f"{DEST}/SW_{name}")
	if sw:
		sw.set_editor_property("looping", True)
		eal.save_loaded_asset(sw)
	return sw


def _place(label, sw, loc, tag, volume, falloff=None, inner=0.0, folder="HQ/Sound"):
	a = eas.spawn_actor_from_class(unreal.AmbientSound, unreal.Vector(*loc))
	a.set_actor_label(label)
	a.set_folder_path(folder)
	c = a.audio_component
	c.set_sound(sw)
	c.set_editor_property("auto_activate", False)
	c.set_editor_property("volume_multiplier", volume)
	if falloff is None:  # 2D: 어디서나 같은 크기
		c.set_editor_property("allow_spatialization", False)
	else:
		c.set_editor_property("override_attenuation", True)
		att = c.get_editor_property("attenuation_overrides")
		att.set_editor_property("attenuation_shape_extents", unreal.Vector(inner, 0, 0))
		att.set_editor_property("falloff_distance", falloff)
		c.set_editor_property("attenuation_overrides", att)
	a.set_editor_property("tags", [unreal.Name(tag)])
	return a


def build():
	hum = _import("fluo_hum")
	room_l = _import("liminal_room")
	room_n = _import("night_room")
	n = 0
	if hum:
		for a in eas.get_all_level_actors():
			lb = a.get_actor_label()
			# 리미널 천장 형광등(사각 조명 복사본)마다
			if lb.startswith("Lim_") and isinstance(a, unreal.RectLight):
				l = a.get_actor_location()
				_place(f"Snd_{lb}", hum, (l.x, l.y, l.z - 10), LIM, 0.9, falloff=550.0, inner=80.0)
				n += 1
			if lb == "Night_WashLamp":
				l = a.get_actor_location()
				_place("Snd_Night_WashHum", hum, (l.x, l.y, l.z - 10), NIGHT, 0.8, falloff=900.0, inner=100.0)
	if room_l:
		_place("Snd_Liminal_Room", room_l, (500, 0, 150), LIM, 1.0)
	if room_n:
		_place("Snd_Night_Room", room_n, (500, 0, 150), NIGHT, 1.0)
	log(f"분위기 소리: 리미널 형광등 {n}곳 + 바탕 · 밤 정적 + 세면실 웅웅")
