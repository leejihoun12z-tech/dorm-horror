"""고퀄 한 칸 — 반실사(Stylized Realism) 시험 (사용자 11-30 "반실사 시험해", 이환·무한대·실버 팰리스식).
build_hq_slice.py가 DORM_HQ_SR=1일 때 부른다(0 = 지금 셀 룩 그대로).

원칙(사용자가 붙여 준 가이드 + ref-anime-interiors): 모양·빛은 PBR/Lumen 그대로, 배경엔 셀 띠·외곽선을 끄고
빛을 연출(보조광·림) · 그림자 차갑게/하이라이트 따뜻하게 · 공기(볼류메트릭 포그) · 은은한 블룸.
값은 전부 [작업값] — 가이드의 범위 안 가운데쯤에서 시작.
"""
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
	unreal.log(f"[DormHQ] {msg}")


def _set(s, name, value):
	"""PostProcessSettings의 override_<name>을 켜고 값을 넣음(이름이 없으면 건너뜀)"""
	try:
		s.set_editor_property(f"override_{name}", True)
		s.set_editor_property(name, value)
		return True
	except Exception as e:  # noqa: BLE001
		log(f"후처리 {name} 못 바꿈: {e}")
		return False


def stylize():
	acts = eas.get_all_level_actors()
	by = {a.get_actor_label(): a for a in acts}

	# 1) 배경 셀 셰이딩 끄기 — 종이인형(캐릭터)에만 남길 것
	if "PPV_Toon" in by:
		by["PPV_Toon"].set_editor_property("blend_weight", 0.0)

	# 2) 주광: 부드러운 그림자 · 빛줄기
	sun = by.get("Sun")
	if sun:
		lc = sun.light_component
		for k, v in (("light_source_angle", 2.0), ("volumetric_scattering_intensity", 3.0)):  # 그림자 경계 1.5~3.0 · 빛줄기 2~4
			try:
				lc.set_editor_property(k, v)
			except Exception as e:  # noqa: BLE001
				log(f"주광 {k} 못 바꿈: {e}")
		lc.set_light_color(unreal.LinearColor(1.0, 0.84, 0.66, 1.0))

	# 3) 하늘빛: 그림자가 시커멓게 죽지 않게
	sky = by.get("SkyLight")
	if sky:
		sky.light_component.set_intensity(1.35)                  # 1.2~1.5

	# 4) 안개: 볼류메트릭 + 아이보리 산란, 원경만 흐리게
	fog = by.get("Fog")
	if fog:
		fc = fog.component
		fc.set_fog_density(0.012)                                  # 0.005~0.02
		fc.set_start_distance(1500.0)                              # 10~30 m
		fc.set_volumetric_fog(True)
		for k, v in (("volumetric_fog_scattering_distribution", 0.4), ("volumetric_fog_extinction_scale", 1.2)):
			try:
				fc.set_editor_property(k, v)
			except Exception as e:  # noqa: BLE001
				log(f"안개 {k} 못 바꿈: {e}")
		try:
			fc.set_editor_property("volumetric_fog_albedo", unreal.Color(r=240, g=232, b=214, a=255))
		except Exception as e:  # noqa: BLE001
			log(f"안개 색 못 바꿈: {e}")

	# 5) 후처리: Lumen 간접광 키우기 · 색 온도 나누기 · 블룸 · 로컬 노출
	ppv = by.get("PPV")
	if ppv:
		s = ppv.settings
		_set(s, "dynamic_global_illumination_method", unreal.DynamicGlobalIlluminationMethod.LUMEN)
		_set(s, "reflection_method", unreal.ReflectionMethod.LUMEN)
		_set(s, "lumen_final_gather_quality", 2.0)                # 1.5~2.0
		_set(s, "indirect_lighting_intensity", 1.8)               # 1.5~2.5
		_set(s, "color_gain_shadows", unreal.Vector4(0.94, 0.98, 1.10, 1.0))    # 그림자 차갑게
		_set(s, "color_gain_highlights", unreal.Vector4(1.07, 1.02, 0.93, 1.0)) # 하이라이트 따뜻하게
		_set(s, "color_saturation", unreal.Vector4(1.08, 1.08, 1.08, 1.0))
		_set(s, "bloom_intensity", 0.45)
		_set(s, "local_exposure_highlight_contrast_scale", 0.8)
		_set(s, "local_exposure_shadow_contrast_scale", 0.9)
		ppv.set_editor_property("settings", s)

	# 6) 보조광(그림자 없음): 창가 따뜻한 채움 · 문 쪽 차가운 채움 · 복도 림
	for label, loc, col, inten, rad in (
			("SR_Fill_Window", (600, 640, 200), (1.0, 0.82, 0.62), 3.0, 520.0),
			("SR_Fill_Door", (620, 190, 230), (0.74, 0.82, 1.0), 1.6, 480.0),
			("SR_Rim_Corridor", (900, -60, 240), (0.80, 0.86, 1.0), 2.0, 700.0)):
		pl = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*loc))
		pl.set_actor_label(label)
		pl.set_folder_path("HQ/SR")
		c = pl.point_light_component
		c.set_intensity(inten)
		c.set_light_color(unreal.LinearColor(*col, 1.0))
		c.set_attenuation_radius(rad)
		c.set_cast_shadows(False)
		c.set_editor_property("source_radius", 40.0)
	log("반실사 시험 설정(DORM_HQ_SR)")
