"""분위기(빛 세트) 세 벌: 낮 · 밤 · 리미널 (look §15-18, 리미널 = 컨셉 §7-4 이상 공간)
- 맵에는 셋 다 들어 있고, 플레이 중엔 C++ ADormGameMode가 액터 태그 Mood_Day / Mood_Night / Mood_Liminal 로 하나만 켬
  (시간대가 밤이면 밤 · 특수 상황은 SetMoodByName · 콘솔 `DormMood day|night|liminal|auto`).
- 태그 없는 것 = 늘 켜짐(하늘빛·비상구 초록 불 등).
- 편집기(플레이 아님)에서는 낮만 보이게 저장 — 밤·리미널 빛·후처리·안개는 꺼 둠(편집기 찍기 shoot_level이 섞이지 않게).
build_hq_slice.py 끝에서 부름(DORM_HQ_MOODS=1, 기본). 숫자는 모두 [작업값] — 게임 창 재기(dev/look_shots.py mood=…)로 맞춤.
"""
import math

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

DAY, NIGHT, LIM = "Mood_Day", "Mood_Night", "Mood_Liminal"
F_NIGHT, F_LIM = "HQ/Mood_Night", "HQ/Mood_Liminal"

# ---- 밤 [작업값] ----
NIGHT_EV = 1.5            # 고정 노출(EV100): 손전등(60 cd, 2 m ≈ 15 lux)이 비춘 곳이 중간 밝기, 달빛만 받는 곳은 3~4단 어둡게
MOON_LUX = 2.0            # 달빛(남쪽 복도 창으로 듦) — 실제 보름달 0.1~0.3 lux보다 조금 밝게(게임에서 형태가 읽히게)
STREET_CD = 400.0         # 201호 북쪽 창밖 가로등(나트륨빛) — 방 바닥 ≈ 2 lux
FOOT_CD = 4.0             # 복도 발밑 야간등
EXIT_CD = 4.0             # 비상구 초록 불(늘 켜짐)
WASH_NIGHT = 6.0          # 세면실에 하나만 남은 형광등(밤에 가 볼 곳)
ENTRY_CD = 120.0
WINDOW_GLOW = 1.5         # 201호 창 안쪽 창빛(그림자 없음)          # 현관 밖 보안등

FLICKER = ("Night_WashLamp", "Lim_FluoLight_2", "Lim_Wash_Light_1")  # 깜빡이는 등 [작업값]

# ---- 리미널 [작업값] ----
# 사람·생활 흔적은 리미널에서 사라짐(낮·밤 태그만 붙임 → 리미널에선 숨김): "아는 방인데 텅 빔"이 가장 이상함(사용자 12-01 "리미널 더 이상하게")
EMPTY = ("Card_", "G_", "Memo_", "Photo_", "BedPhoto_", "Decor_", "C_Boots", "C_Slippers", "C_Trashbag", "C_Notice",
	"Shoe_Slippers", "Entry_Umbrella", "Entry_WetBoots", "Wash_Soap", "Wash_Bucket", "Bulb_", "Wire_", "Mat_",
	# 4차(사용자 12-01 "또 너무 평범해짐"): 창밖도 지움 → 창·유리문 너머 = 끝없는 누런 빛(안개). 평범한 건물·나무가 보이면 이상함이 깨짐
	"Far_", "Out_", "Cherry_", "Ground", "Clouds", "SkyAtmosphere")
LIM_K = 1.6               # 실내 빛 세기 배율(그림자 없는 복사본)
LIM_TINT = (1.0, 0.95, 0.62)  # 바랜 형광 노랑(초록기 살짝)
LIM_BIAS = -1.2           # 노출 보정 — 0.3은 Lumen 없던 SM5 기준(12-01 SM6에서 L* 88~93 하얗게 날아감 → -1.2, 살짝 과노출은 남김)


def log(msg):
	unreal.log(f"[DormMood] {msg}")


def fluo_tubes(acts, label, folder):
	"""형광등 틀(fluorescent_ceiling_lamp — 스캔 모델이라 관 없이 빈 틀만 있음, 사용자 12-02 "등이 없어 틀만 있고")에 관 두 개를 끼움.
	틀 로컬: 길이 x ±62 · 폭 y ±15 · 아래로 열림(z −19..0) → 관은 x ±58 · y ±6 · z −9. 낮·리미널 = 빛나는 관 · 밤 = 꺼진 관(틀 빛이 꺼지므로)"""
	import hq_spaces
	cyl = unreal.load_asset("/Engine/BasicShapes/Cylinder.Cylinder")
	lit = hq_spaces._special_mat("M_HQ_FluoTubeLit", (1.0, 0.99, 0.96), 0.3, emissive=6.0)
	off = hq_spaces._special_mat("M_HQ_FluoTubeOff", (0.82, 0.83, 0.83), 0.25)
	out = []
	for k, fx in enumerate(acts):
		t = fx.get_actor_transform()
		yaw = fx.get_actor_rotation().yaw
		for j, ly in enumerate((-6.0, 6.0)):
			for nm, mat, tags in (("Lit", lit, (DAY, LIM)), ("Off", off, (NIGHT,))):
				p = t.transform_location(unreal.Vector(0.0, ly, -9.0))
				a = eas.spawn_actor_from_object(cyl, p, unreal.Rotator(roll=0.0, pitch=90.0, yaw=yaw))
				a.set_actor_scale3d(unreal.Vector(0.026, 0.026, 1.16))  # 지름 2.6 cm(T8) · 길이 116
				c = a.static_mesh_component
				c.set_material(0, mat)
				c.set_cast_shadow(False)
				c.set_collision_profile_name("NoCollision")
				a.set_actor_label(f"{label}_Tube{k}{j}{nm}")
				a.set_folder_path(folder)
				_tags(a, add=tags)
				out.append(a)
	return out


def _tags(a, add=(), drop=()):
	t = [str(x) for x in a.tags if str(x) not in drop]
	for x in add:
		if x not in t:
			t.append(x)
	a.set_editor_property("tags", [unreal.Name(x) for x in t])


def _has(a, tag):
	return any(str(x) == tag for x in a.tags)


def _set(s, name, value):
	try:
		s.set_editor_property(f"override_{name}", True)
		s.set_editor_property(name, value)
		return True
	except Exception as e:  # noqa: BLE001
		log(f"후처리 {name} 못 바꿈: {e}")
		return False


def _hide_in_editor(a):
	"""저장 상태 = 낮. 밤·리미널 것은 편집기에서 꺼 둠(플레이 땐 C++가 다시 정함)"""
	if isinstance(a, unreal.PostProcessVolume):
		a.set_editor_property("enabled", False)
	elif isinstance(a, unreal.ExponentialHeightFog):
		a.component.set_visibility(False, True)
	else:
		for c in a.get_components_by_class(unreal.LightComponentBase):
			c.set_visibility(False, True)


def _spawn(cls, label, loc, rot=None, folder=F_NIGHT):
	a = eas.spawn_actor_from_class(cls, unreal.Vector(*loc), rot or unreal.Rotator(0.0, 0.0, 0.0))
	a.set_actor_label(label)
	a.set_folder_path(folder)
	return a


def _look(src, dst):
	dx, dy, dz = (dst[i] - src[i] for i in range(3))
	yaw = math.degrees(math.atan2(dy, dx))
	pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
	return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)


def _point(label, loc, cd, col, rad, tag=NIGHT, shadows=True, src=4.0):
	a = _spawn(unreal.PointLight, label, loc)
	c = a.point_light_component
	c.set_mobility(unreal.ComponentMobility.MOVABLE)
	c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
	c.set_intensity(cd)
	c.set_light_color(unreal.LinearColor(*col, 1.0))
	c.set_attenuation_radius(rad)
	c.set_cast_shadows(shadows)
	c.set_editor_property("source_radius", src)
	if tag:
		_tags(a, add=(tag,))
	return a


def tag_day():
	"""지금 맵의 빛·후처리·안개 = 낮(하늘빛은 늘 켜짐: 밤엔 하늘이 검어 저절로 0)"""
	n = 0
	for a in eas.get_all_level_actors():
		lb = a.get_actor_label()
		if any(_has(a, t) for t in (DAY, NIGHT, LIM)) or lb.startswith("Always_"):
			continue
		if isinstance(a, (unreal.DirectionalLight, unreal.PointLight, unreal.RectLight, unreal.SpotLight)) or lb in ("PPV", "Fog"):
			_tags(a, add=(DAY,))
			n += 1
	log(f"낮 태그 {n}개")


def night_global(g):
	"""밤 중 맵 어디서나 같은 것: 달빛 · 후처리 · 안개 (칸 키트 시험 맵도 씀, 12-01)"""
	# 1) 달빛: 남쪽(중정 쪽) 복도 창으로 비스듬히 — 하늘 대기의 두 번째 빛(밤하늘이 아주 어두운 남색이 되고 하늘빛이 그걸 받아 은은한 바탕빛)
	moon = _spawn(unreal.DirectionalLight, "Night_Moon", (0, 0, 2000), unreal.Rotator(roll=0.0, pitch=-30.0, yaw=100.0))
	mc = moon.light_component
	mc.set_mobility(unreal.ComponentMobility.MOVABLE)
	mc.set_intensity(MOON_LUX)
	mc.set_light_color(unreal.LinearColor(0.62, 0.72, 1.0, 1.0))
	for k, v in (("atmosphere_sun_light", True), ("atmosphere_sun_light_index", 1), ("light_source_angle", 1.0), ("volumetric_scattering_intensity", 2.0)):
		try:
			mc.set_editor_property(k, v)
		except Exception as e:  # noqa: BLE001
			log(f"달빛 {k} 못 바꿈: {e}")
	_tags(moon, add=(NIGHT,))
	# 2) 201호 북쪽 창밖 가로등(따뜻한 나트륨빛) — 차가운 달빛과 섞임
	pv, fog = _night_post()
	return [moon, pv, fog]


def night(g):
	"""고퀄 한 칸: 전역 + 그 좌표에 묶인 빛(가로등·201호 창빛·발밑등·세면실 등·현관 보안등)"""
	box, mat = g["box"], g.get("_mood_emissive")
	CH = g["CH"]
	moon, pv, fog = night_global(g)
	src = (660, 1080, 430)
	sl = _spawn(unreal.SpotLight, "Night_StreetLamp", src, _look(src, (600, 600, 40)))
	c = sl.spot_light_component
	c.set_mobility(unreal.ComponentMobility.MOVABLE)
	c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
	c.set_intensity(STREET_CD)
	c.set_light_color(unreal.LinearColor(1.0, 0.70, 0.40, 1.0))
	c.set_attenuation_radius(1600.0)
	c.set_editor_property("outer_cone_angle", 32.0)
	c.set_editor_property("inner_cone_angle", 12.0)
	c.set_editor_property("source_radius", 15.0)
	_tags(sl, add=(NIGHT,))
	# 2-1) 201호 창빛: 가로등만으로는 창틀·커튼에 막혀 방바닥이 0이었음(게임 창 재기 L* 0.2) → 창 안쪽에 그림자 없는 넓은 빛(창으로 들어온 바깥빛 대신)
	wg = _spawn(unreal.RectLight, "Night_WindowGlow_201", (600, 700, 165), unreal.Rotator(roll=0.0, pitch=-20.0, yaw=-90.0))
	wc = wg.rect_light_component
	wc.set_mobility(unreal.ComponentMobility.MOVABLE)
	wc.set_intensity(WINDOW_GLOW)
	wc.set_light_color(unreal.LinearColor(0.66, 0.74, 1.0, 1.0))
	wc.set_editor_property("source_width", 170.0)
	wc.set_editor_property("source_height", 120.0)
	wc.set_editor_property("barn_door_angle", 60.0)
	wc.set_attenuation_radius(700.0)
	wc.set_cast_shadows(False)
	_tags(wg, add=(NIGHT,))
	# 3) 복도 발밑 야간등(북쪽 벽 아래, 따뜻한 작은 불) — 등 몸통은 늘 보임
	for i, (x, y, yaw_in) in enumerate(((300, 117.5, -1), (900, 117.5, -1), (-250, 248.5, -1))):
		if mat:
			box(f"FootLamp_{i}", x - 8, x + 8, y - 1.2, y + 0.5, 26, 33, mat, folder=F_NIGHT)
		_point(f"Night_FootLight_{i}", (x, y - 8, 30), FOOT_CD, (1.0, 0.74, 0.45), 380.0, src=3.0)
	# 4) 비상구 초록 불 — 늘 켜짐(태그 없음)
	_point("Always_ExitGlow", (1180, 0, 92), EXIT_CD, (0.30, 1.0, 0.45), 420.0, tag=None, shadows=False, src=8.0)
	# 5) 세면실: 하나만 남은 형광등(밤에 가 볼 곳 · 웅웅 소리 자리)
	rl = _spawn(unreal.RectLight, "Night_WashLamp", (1000, 300, CH - 20), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0))
	rc = rl.rect_light_component
	rc.set_mobility(unreal.ComponentMobility.MOVABLE)
	rc.set_intensity(WASH_NIGHT)
	rc.set_light_color(unreal.LinearColor(0.86, 0.95, 1.0, 1.0))
	rc.set_editor_property("source_width", 110.0)
	rc.set_editor_property("source_height", 30.0)
	rc.set_editor_property("barn_door_angle", 80.0)
	rc.set_attenuation_radius(700.0)
	_tags(rl, add=(NIGHT,))
	# 6) 현관 밖 보안등 — 유리문으로 들어옴
	_point("Night_EntryLamp", (-640, 0, 280), ENTRY_CD, (1.0, 0.82, 0.58), 1000.0, src=6.0)
	# 7) 밤 후처리: 고정 노출 · 색 빠짐 · 푸른 기운 · 필름 잡음 · 가장자리 어둡게(컨셉 §7-1)
	return [moon, sl, rl, pv, fog]


def _night_post():
	pv = _spawn(unreal.PostProcessVolume, "PPV_Night", (0, 0, 0))
	pv.set_editor_property("unbound", True)
	pv.set_editor_property("priority", 1.0)
	s = pv.settings
	_set(s, "motion_blur_amount", 0.0)
	_set(s, "dynamic_global_illumination_method", unreal.DynamicGlobalIlluminationMethod.LUMEN)
	_set(s, "reflection_method", unreal.ReflectionMethod.LUMEN)
	_set(s, "auto_exposure_min_brightness", NIGHT_EV)
	_set(s, "auto_exposure_max_brightness", NIGHT_EV)
	_set(s, "auto_exposure_bias", 0.0)
	_set(s, "color_saturation", unreal.Vector4(0.55, 0.55, 0.55, 1.0))
	_set(s, "color_gain", unreal.Vector4(0.86, 0.94, 1.12, 1.0))
	_set(s, "film_grain_intensity", 0.35)
	_set(s, "vignette_intensity", 0.7)
	_set(s, "bloom_intensity", 0.6)
	_set(s, "film_toe", 0.45)
	pv.set_editor_property("settings", s)
	_tags(pv, add=(NIGHT,))
	# 8) 밤 안개: 어두운 남색 + 볼류메트릭(손전등 빛기둥이 보이게)
	fog = _spawn(unreal.ExponentialHeightFog, "Fog_Night", (0, 0, 0))
	fc = fog.component
	fc.set_fog_density(0.02)
	fc.set_start_distance(0.0)
	fc.set_volumetric_fog(True)
	for k, v in (("fog_inscattering_luminance", unreal.LinearColor(0.004, 0.006, 0.014, 1.0)),
			("volumetric_fog_scattering_distribution", 0.6), ("volumetric_fog_extinction_scale", 1.0)):
		try:
			fc.set_editor_property(k, v)
		except Exception as e:  # noqa: BLE001
			log(f"밤 안개 {k} 못 바꿈: {e}")
	_tags(fog, add=(NIGHT,))
	return pv, fog


def liminal(g, area=(-520.0, 1220.0, -260.0, 760.0)):
	"""이상 공간(백룸식): 실내 빛을 그림자 없이 · 고르게 · 바랜 노랑으로 복사. 해는 끔(낮 태그) → 창밖 = 하얀 안개"""
	out = []
	for a in eas.get_all_level_actors():
		if not _has(a, DAY) or not isinstance(a, (unreal.PointLight, unreal.RectLight, unreal.SpotLight)):
			continue
		if a.get_actor_label().startswith("BulbLight_"):  # 줄전구(생활 흔적)는 리미널에서 사라짐 → 빛도 복사 안 함
			continue
		l = a.get_actor_location()
		if not (area[0] < l.x < area[1] and area[2] < l.y < area[3]):  # 건물 안 빛만
			continue
		d = eas.duplicate_actor(a, None, unreal.Vector(0, 0, 0))
		d.set_actor_label("Lim_" + a.get_actor_label())
		d.set_folder_path(F_LIM)
		_tags(d, add=(LIM,), drop=(DAY,))
		for c in d.get_components_by_class(unreal.LightComponent):
			c.set_mobility(unreal.ComponentMobility.MOVABLE)
			c.set_intensity(c.get_editor_property("intensity") * LIM_K)
			col = c.get_editor_property("light_color")
			c.set_light_color(unreal.LinearColor(col.r / 255 * LIM_TINT[0], col.g / 255 * LIM_TINT[1], col.b / 255 * LIM_TINT[2], 1.0))
			c.set_cast_shadows(False)
		out.append(d)
	n_light = len(out)
	pv = _spawn(unreal.PostProcessVolume, "PPV_Liminal", (0, 0, 0), folder=F_LIM)
	pv.set_editor_property("unbound", True)
	pv.set_editor_property("priority", 1.0)
	s = pv.settings
	_set(s, "motion_blur_amount", 0.0)
	_set(s, "dynamic_global_illumination_method", unreal.DynamicGlobalIlluminationMethod.LUMEN)
	_set(s, "reflection_method", unreal.ReflectionMethod.LUMEN)
	_set(s, "indirect_lighting_intensity", 1.6)
	_set(s, "auto_exposure_bias", LIM_BIAS)
	# 2차(더 이상하게): 한 가지 누런 색으로 몰기 · 사람·생활 흔적 사라짐(EMPTY)
	# 3차(사용자 12-01 "너무 뿌예져서 눈 아파"): 뿌옇게 하는 것 5개(안개 0.08·검정 들어 올림·먼 곳 흐림·블룸 2·색 번짐 2.5)를 겹쳐 대비가 거의 없었음
	#   → 먼 곳 흐림·검정 들어 올림 뺌, 안개·블룸·색 번짐 크게 줄임. 이상함은 "텅 빈 방 + 누런 단색 + 그림자 없음"으로
	# 4차(사용자 "또 너무 평범해짐"): 흐림 없이 이상하게 — 누런 한 색으로 더 몰기 · 노출 올려 흰 벽이 살짝 날아감 · 빛나는 곳(형광등·창)만 번짐(문턱값)
	_set(s, "color_saturation", unreal.Vector4(0.50, 0.50, 0.50, 1.0))
	_set(s, "color_contrast", unreal.Vector4(1.0, 1.0, 1.0, 1.0))
	_set(s, "color_gain", unreal.Vector4(1.06, 1.02, 0.55, 1.0))
	_set(s, "film_grain_intensity", 0.3)
	_set(s, "scene_fringe_intensity", 0.6)   # 색 번짐(싼 캠코더) — 가장자리만 살짝
	_set(s, "bloom_intensity", 1.5)
	_set(s, "bloom_threshold", 1.2)          # 화면 전체가 아니라 아주 밝은 곳(형광등·창 너머 빛)만 번짐
	_set(s, "vignette_intensity", 0.4)
	_set(s, "film_toe", 0.45)
	pv.set_editor_property("settings", s)
	_tags(pv, add=(LIM,))
	fog = _spawn(unreal.ExponentialHeightFog, "Fog_Liminal", (0, 0, 0), folder=F_LIM)
	fc = fog.component
	fc.set_fog_density(0.02)   # 3차: 0.08은 방 안까지 우유처럼 뿌얬음 → 창밖·복도 끝만
	fc.set_start_distance(600.0)
	fc.set_volumetric_fog(False)
	try:
		fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(10.0, 9.4, 6.8, 1.0))
	except Exception as e:  # noqa: BLE001
		log(f"리미널 안개 색 못 바꿈: {e}")
	_tags(fog, add=(LIM,))
	log(f"리미널: 그림자 없는 실내 빛 복사 {n_light}개")
	return out + [pv, fog]


def follow_footlamps():
	"""벽 붙이기(wall_snap) 뒤: 발밑 야간등 불빛을 등 몸통 바로 앞(복도 쪽 8 cm)으로"""
	acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
	for lb, a in acts.items():
		if not lb.startswith("FootLamp_"):
			continue
		lt = acts.get("Night_FootLight_" + lb.split("_")[-1])
		if lt:
			o, _ = a.get_actor_bounds(False)
			lt.set_actor_location(unreal.Vector(o.x, o.y - 8.0, o.z), False, False)


def build(g):
	# 발밑등 몸통 재질(따뜻한 자체 밝기)
	mk = g.get("_special_mat_for_mood")
	g["_mood_emissive"] = mk("M_HQ_FootLamp", (1.0, 0.78, 0.50), 0.4, emissive=6.0) if mk else None
	tag_day()
	n = 0
	for a in eas.get_all_level_actors():
		if a.get_actor_label().startswith(EMPTY) and not a.get_components_by_class(unreal.LightComponentBase):
			_tags(a, add=(DAY, NIGHT))
			n += 1
	log(f"리미널에서 사라지는 생활 흔적 {n}개")
	made = night(g) + liminal(g)
	for a in eas.get_all_level_actors():
		if (_has(a, NIGHT) or _has(a, LIM)) and not _has(a, DAY):
			_hide_in_editor(a)
	# 깜빡이는 형광등(C++ UDormFlickerSubsystem이 태그 Flicker를 봄): 밤 = 세면실에 하나 남은 등 · 리미널 = 복도 끝 등·세면실 등 하나
	n = 0
	for a in eas.get_all_level_actors():
		if a.get_actor_label() in FLICKER:
			_tags(a, add=("Flicker",))
			n += 1
	log(f"깜빡이는 등 {n}개 {FLICKER}")
	try:  # 분위기 소리(hq_sound.py) — 소리가 실패해도 빛은 저장되게
		import hq_sound
		hq_sound.build()
	except Exception as e:  # noqa: BLE001
		log(f"소리 놓기 실패: {e}")
	log(f"분위기 세 벌 완료(밤·리미널 {len(made)}개 추가, 편집기에선 낮만 보임)")
