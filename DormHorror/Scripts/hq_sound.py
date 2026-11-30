"""분위기 소리 놓기(look §15-18): 합성 소리(tools/audio/make_ambience.py → assets/audio/*.wav)를 가져와 맵에 둠.
- 리미널: 천장 형광등 자리마다 웅웅(3D, 가까이 가면 커짐) + 공간 가득 바탕 소리(2D)
- 밤: 정적(2D, 아주 작게) + 세면실에 하나 남은 형광등 웅웅(3D — 소리로도 "저기 불이 켜져 있다")
- 낮: 조용한 아침 방 녹음(2D, 작게 — kyles 413852 CC0, tools/audio/make_day_room.py) [사용자 12-01 "방2"]
- 음악(2D, 끊김 없는 반복, tools/audio/compose_day_theme.py game) [확정, 사용자 12-01]: 낮 = 직접 만든 어쿠스틱 · 리미널 = 어긋난 로파이 · 밤 = 음악 없음
AmbientSound에 태그 Mood_* → 플레이 중 C++ ADormGameMode가 재생·멈춤. 저장 상태는 자동 재생 끔(편집기에서 안 울림).
hq_lighting.build 끝에서 부름.
"""
import os

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
DEST = "/Game/Audio"
DAY, NIGHT, LIM = "Mood_Day", "Mood_Night", "Mood_Liminal"


def log(msg):
	unreal.log(f"[DormSound] {msg}")


# 소리 자산 자체 볼륨 [작업값] — 놓인 AmbientSound 볼륨(_place)과 곱해짐. 맵을 다시 짓지 않고 크기만 고칠 때 이 표 + apply_asset_volumes()
# 12-01 게임 중 녹음(복도 서 있기·걷기): 낮 = 음악 -33·방 -35 dB에 발소리 봉우리 -26.5 → 발소리가 4 dB밖에 안 뜸(밤은 5~10 dB, 사용자 "좋아")
#   → 낮 음악 -5 dB·방 -7 dB · 리미널 = 음악 -36 dB로 웅웅(-30)에 묻힘 → 음악 +4 dB·리미널 바탕 -3.5 dB
# 2차(발소리만 따로 녹음해 비교 — 걸음 봉우리 50 ms 대 분위기 소리 RMS): 밤 +3.9 dB(사용자 "좋아" 기준) · 낮 -0.6(묻힘) · 리미널 -3.7(음악 전과 비슷, 웅웅이 원래 큼)
#   → 낮을 밤처럼 +4 dB 쪽으로: 낮 음악·방 소리 각 -4.4 dB. 리미널은 그대로(사용자 귀로 확인)
ASSET_VOL = {"music_day": 0.34, "day_room": 0.27, "music_liminal": 1.6, "liminal_room": 0.67}


def import_new(names):
	"""맵을 짓지 않고 소리 자산만 새로 가져옴(소리 채팅이 맵 짓기 없이 쓸 때)"""
	for n in names:
		_import(n, loop=False)
		log(f"가져옴 SW_{n}")


def apply_asset_volumes():
	"""이미 가져온 소리 자산의 볼륨만 ASSET_VOL로 바꿔 저장(맵은 안 건드림)"""
	for name, v in ASSET_VOL.items():
		sw = unreal.load_asset(f"{DEST}/SW_{name}")
		if sw:
			sw.set_editor_property("volume", v)
			eal.save_loaded_asset(sw)
			log(f"자산 볼륨 SW_{name} = {sw.get_editor_property('volume')}")


def _import(name, loop=True):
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
		sw.set_editor_property("looping", loop)
		if name in ASSET_VOL:
			sw.set_editor_property("volume", ASSET_VOL[name])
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


# 울림(리버브) [작업값]: 낮 = 거의 마름 · 밤 = 빈 복도 · 리미널 = 길게 울리는 텅 빈 공간
REVERBS = {
	"RE_Day": dict(decay_time=0.6, gain=0.18, gain_hf=0.6, density=0.6, diffusion=0.7, late_gain=0.8, late_delay=0.01, reflections_gain=0.3, reflections_delay=0.005),
	# 1차(밤 1.4초·0.32 · 리미널 3.2초·0.45)는 게임 중 녹음에서 멈춘 뒤 꼬리(40 dB 줄어드는 시간)가 낮 270 · 밤 280 · 리미널 610 ms — 밤이 낮과 거의 같았음 → 세게
	"RE_Night": dict(decay_time=2.0, gain=0.55, gain_hf=0.7, density=0.9, diffusion=0.9, late_gain=2.0, late_delay=0.025, reflections_gain=0.8, reflections_delay=0.012),
	"RE_Liminal": dict(decay_time=4.0, gain=0.8, gain_hf=0.85, density=1.0, diffusion=1.0, late_gain=3.0, late_delay=0.035, reflections_gain=1.0, reflections_delay=0.025),
}


def _asset(name, cls, factory):
	p = f"{DEST}/{name}"
	if eal.does_asset_exist(p):
		return unreal.load_asset(p)
	return unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, DEST, cls, factory)


def steps():
	"""발소리 12개 · 감쇠(울림 보내기) · 분위기별 울림 · 나무 바닥 태그"""
	for surf in ("tile", "wood"):
		for k in range(6):  # 2차: 녹음된 구두 발소리 6개씩(tools/audio/slice_steps.py)
			_import(f"step_{surf}_{k}", loop=False)
	sa = _asset("SA_Step", unreal.SoundAttenuation, unreal.SoundAttenuationFactory())
	if sa:
		st = sa.get_editor_property("attenuation")
		for k, v in (("falloff_distance", 1500.0), ("attenuation_shape_extents", unreal.Vector(150, 0, 0)), ("enable_reverb_send", True)):
			try:
				st.set_editor_property(k, v)
			except Exception as e:  # noqa: BLE001
				log(f"감쇠 {k} 못 바꿈: {e}")
		sa.set_editor_property("attenuation", st)
		eal.save_loaded_asset(sa)
	for name, vals in REVERBS.items():
		rv = _asset(name, unreal.ReverbEffect, unreal.ReverbEffectFactory())
		if not rv:
			continue
		for k, v in vals.items():
			try:
				rv.set_editor_property(k, v)
			except Exception as e:  # noqa: BLE001
				log(f"울림 {name}.{k} 못 바꿈: {e}")
		eal.save_loaded_asset(rv)
	_import("flash_click", loop=False)  # 손전등 철컥(C++ ToggleFlashlight, tools/audio/slice_flash.py)
	# 형광등 깜빡임 소리(Freesound CC0, tools/audio/slice_flicker.py) + 감쇠(9 m에서 사라짐)
	for kind in ("burst", "click"):
		for k in range(6):
			_import(f"flicker_{kind}_{k}", loop=False)
	sf = _asset("SA_Fluo", unreal.SoundAttenuation, unreal.SoundAttenuationFactory())
	if sf:
		st = sf.get_editor_property("attenuation")
		for k, v in (("falloff_distance", 900.0), ("attenuation_shape_extents", unreal.Vector(100, 0, 0)), ("enable_reverb_send", True)):
			try:
				st.set_editor_property(k, v)
			except Exception as e:  # noqa: BLE001
				log(f"감쇠 {k} 못 바꿈: {e}")
		sf.set_editor_property("attenuation", st)
		eal.save_loaded_asset(sf)
	n = 0
	for a in eas.get_all_level_actors():
		if a.get_actor_label() in WOOD_FLOORS:
			t = [x for x in a.tags if str(x) != "Surface_Wood"] + [unreal.Name("Surface_Wood")]
			a.set_editor_property("tags", t)
			n += 1
	log(f"발소리: 12개 · 울림 3개 · 나무 바닥 {n}개")


WOOD_FLOORS = ("Floor_Room",)  # 201호 마루(그 밖 = 타일·인조석)


def build():
	hum = _import("fluo_hum")
	room_l = _import("liminal_room")
	room_n = _import("night_room")
	room_d = _import("day_room")
	mus_d = _import("music_day")
	mus_l = _import("music_liminal")
	n = 0
	if hum:
		for a in eas.get_all_level_actors():
			lb = a.get_actor_label()
			# 리미널 천장 형광등(사각 조명 복사본)마다
			if lb.startswith("Lim_") and isinstance(a, unreal.RectLight):
				l = a.get_actor_location()
				_place(f"Snd_{lb}", hum, (l.x, l.y, l.z - 10), LIM, 0.45, falloff=550.0, inner=80.0)
				n += 1
			if lb == "Night_WashLamp":
				l = a.get_actor_location()
				_place("Snd_Night_WashHum", hum, (l.x, l.y, l.z - 10), NIGHT, 0.6, falloff=900.0, inner=100.0)
	if room_l:
		_place("Snd_Liminal_Room", room_l, (500, 0, 150), LIM, 0.6)  # 1차 0.9·1.0은 발소리가 웅웅보다 7 dB밖에 안 커서 묻힘(게임 중 녹음)
	if room_n:
		_place("Snd_Night_Room", room_n, (500, 0, 150), NIGHT, 1.0)
	if room_d:
		_place("Snd_Day_Room", room_d, (500, 0, 150), DAY, 0.5)  # [작업값] 발소리(낮 0.55배)보다 낮게 — 게임 중 녹음으로 맞출 것
	# 음악 볼륨 [작업값]: 파일은 둘 다 -21 dBFS — 발소리·환경음 밑에 깔리게 낮춤. 게임 중 녹음으로 맞출 것
	if mus_d:
		_place("Snd_Music_Day", mus_d, (500, 0, 150), DAY, 0.35, folder="HQ/Sound/Music")
	if mus_l:
		_place("Snd_Music_Liminal", mus_l, (500, 0, 150), LIM, 0.45, folder="HQ/Sound/Music")
	steps()
	log(f"분위기 소리: 리미널 형광등 {n}곳 + 바탕 · 밤 정적 + 세면실 웅웅 · 낮 아침 방 · 음악 낮·리미널")
