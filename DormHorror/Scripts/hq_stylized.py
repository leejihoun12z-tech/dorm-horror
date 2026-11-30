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


# ---------- v2: 깨끗한 표면 (DORM_HQ_SR=2, look §15-13) ----------
# 바탕색이 올드함의 1순위(ref-stylized-realism §5-5 ①②).
#  - 벽·천장·문·창 모듈 + 나무 가구(책상·의자·선반·걸이): 원래 스캔을 tools/look/clean_albedo.py로 때·얼룩 빼고 나무를 덜 붉게 한 텍스처로 바꿈
#    (원래 재질 인스턴스를 부모로 한 MI_Clean_* — 노멀·거칠기는 그대로라 질감은 남음)
#  - 방 바닥: 낡은 나무 마루 → Poly Haven laminate_floor_02(CC0) · 복도 바닥: 때 낀 인조석 → 깨끗한 인조석(terrazzo_floor)
# 환경 변수: DORM_HQ_CLEAN_DIR = 정리한 PNG 폴더 · DORM_HQ_FLOOR_DIR = laminate_floor_02 2k jpg 폴더
import os  # noqa: E402

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
CLEAN = "/Game/Ext/HQ/Clean"


def _import(path, dest, srgb, comp=None):
	name = os.path.splitext(os.path.basename(path))[0]
	t = unreal.AssetImportTask()
	t.filename = path
	t.destination_path = dest
	t.automated = True
	t.save = True
	t.replace_existing = True
	at.import_asset_tasks([t])
	tex = unreal.load_asset(f"{dest}/{name}")
	if tex is None:
		log(f"가져오기 실패 {path}")
		return None
	tex.set_editor_property("srgb", srgb)
	if comp is not None:
		tex.set_editor_property("compression_settings", comp)
	eal.save_loaded_asset(tex)
	return tex


def _laminate(folder):
	"""월드 투영 바닥 재질(한 장 = 2 m). 노멀 DirectX · ARM(AO·거칠기·금속)"""
	path = "/Game/Ext/HQ/M_HQ_Laminate"
	if eal.does_asset_exist(path):
		return unreal.load_asset(path)
	dest = "/Game/Ext/HQ/Laminate"
	diff = _import(os.path.join(folder, "laminate_floor_02_diff_2k.jpg"), dest, True)
	nor = _import(os.path.join(folder, "laminate_floor_02_nor_dx_2k.jpg"), dest, False, unreal.TextureCompressionSettings.TC_NORMALMAP)
	arm = _import(os.path.join(folder, "laminate_floor_02_arm_2k.jpg"), dest, False, unreal.TextureCompressionSettings.TC_MASKS)
	if not (diff and nor and arm):
		return None
	m = at.create_asset("M_HQ_Laminate", "/Game/Ext/HQ", unreal.Material, unreal.MaterialFactoryNew())
	wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -900, 0)
	mask = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -750, 0)
	mask.set_editor_property("r", True)
	mask.set_editor_property("g", True)
	mask.set_editor_property("b", False)
	mel.connect_material_expressions(wp, "", mask, "")
	div = mel.create_material_expression(m, unreal.MaterialExpressionDivide, -600, 0)
	div.set_editor_property("const_b", 200.0)
	mel.connect_material_expressions(mask, "", div, "A")
	ss = []
	for i, (tex, st) in enumerate(((diff, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),
			(nor, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL), (arm, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS))):
		s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -400, -200 + 220 * i)
		s.set_editor_property("texture", tex)
		s.set_editor_property("sampler_type", st)
		mel.connect_material_expressions(div, "", s, "UVs")
		ss.append(s)
	mel.connect_material_property(ss[0], "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
	mel.connect_material_property(ss[1], "RGB", unreal.MaterialProperty.MP_NORMAL)
	mel.connect_material_property(ss[2], "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
	mel.connect_material_property(ss[2], "G", unreal.MaterialProperty.MP_ROUGHNESS)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	return m


def clean_surfaces():
	cdir = os.environ.get("DORM_HQ_CLEAN_DIR", "")
	fdir = os.environ.get("DORM_HQ_FLOOR_DIR", "")
	# 1) 정리한 텍스처 가져오기: 파일 이름 = 원래 텍스처 이름
	clean = {}
	if cdir and os.path.isdir(cdir):
		for fn in sorted(os.listdir(cdir)):
			if fn.lower().endswith(".png"):
				tex = _import(os.path.join(cdir, fn), CLEAN, True)
				if tex:
					clean[tex.get_name()] = tex
	log(f"정리 텍스처 {len(clean)}장")
	# 2) 모듈 재질 바꾸기: BaseColorTexture가 정리 목록에 있으면 MI_Clean_<원래 재질>
	made, swapped = {}, 0
	for a in eas.get_all_level_actors():
		if not isinstance(a, unreal.StaticMeshActor):
			continue
		comp = a.static_mesh_component
		for i in range(comp.get_num_materials()):
			src = comp.get_material(i)
			if not isinstance(src, unreal.MaterialInstance):
				continue
			key = src.get_path_name()
			if key not in made:
				made[key] = None
				# 바탕색 텍스처가 정리 목록에 있으면(파라미터 이름은 재질마다 다름: BaseColorTexture·Albedo…)
				hits = [(t.parameter_info.name, clean[t.parameter_value.get_name()]) for t in src.texture_parameter_values
					if t.parameter_value and t.parameter_value.get_name() in clean]
				if hits:
					nm = f"MI_Clean_{src.get_name()}"
					p = f"{CLEAN}/{nm}"
					inst = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(nm, CLEAN, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
					mel.set_material_instance_parent(inst, src)
					for pname, tex in hits:
						mel.set_material_instance_texture_parameter_value(inst, pname, tex)
					eal.save_loaded_asset(inst)
					made[key] = inst
			if made[key]:
				comp.set_material(i, made[key])
				swapped += 1
	log(f"모듈 재질 바꿈 {swapped}칸 (새 재질 {sum(1 for v in made.values() if v)}개)")
	# 2-1) 때 데칼(물 샌 자국·금·발자국·손자국 D_*)은 낮 판에서 뺌 — 밝은 원목 위에선 갈색 페인트 자국처럼 튐
	#      (사용자 11-30 걸어 보기 "이런 부분은 왜 이렇게 된 거야"). 공포 날에만 다시 켤 것(ref-stylized-realism §5-3 뺄 것)
	grime = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("D_")]
	eas.destroy_actors(grime)
	log(f"때 데칼 뺌 {len(grime)}개")
	# 2-2) Nimikko 가구는 텍스처 대신 "어두운 나무" 재질 → 같은 팩의 밝은 나무(MI_Wood)로
	nim = "/Game/JapaneseFurniture_Modern/Materials/Wood"
	light = unreal.load_asset(f"{nim}/MI_Wood") if eal.does_asset_exist(f"{nim}/MI_Wood") else None
	n_nim = 0
	if light:
		for a in eas.get_all_level_actors():
			if not isinstance(a, unreal.StaticMeshActor):
				continue
			comp = a.static_mesh_component
			for i in range(comp.get_num_materials()):
				m = comp.get_material(i)
				if m and m.get_name() in ("MI_Wood_Dark", "MI_Wood_Dark_Small"):
					comp.set_material(i, light)
					n_nim += 1
	log(f"Nimikko 어두운 나무 → 밝은 나무 {n_nim}칸")
	# 3) 바닥
	by = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
	lam = _laminate(fdir) if fdir and os.path.isdir(fdir) else None
	if lam and "Floor_Room" in by:
		by["Floor_Room"].static_mesh_component.set_material(0, lam)
	terr = "/Game/Ext/Surfaces/terrazzo_floor/MI_terrazzo_floor"
	if eal.does_asset_exist(terr) and "Floor_Corridor" in by:
		by["Floor_Corridor"].static_mesh_component.set_material(0, unreal.load_asset(terr))
	log(f"바닥: 방 {'laminate' if lam else '그대로'} · 복도 {'깨끗한 인조석' if eal.does_asset_exist(terr) else '그대로'}")
	ceiling_bounce()
	apply_day_baseline()
	# 복도 옷걸이 막대(C_Rack) 그림자 끔: 바로 위 형광등이 막대 그림자를 벽에 떨어뜨리는데 그 자리엔 다른 빛이 거의 없어
	# 새까만 띠로 남음(v1부터 · 형광등 빛 크기를 키워도 그대로, 막대를 숨기면 사라짐으로 확인, look §15-13-4)
	for a in eas.get_all_level_actors():
		if a.get_actor_label() == "C_Rack":
			a.static_mesh_component.set_cast_shadow(False)


# 천장은 아래를 봐서 바닥에서 튄 빛만 받음 → 밝은 장판·인조석에서 올라오는 반사를 흉내 낸 위쪽 보조광(그림자 없음)
# (look §15-13-2) 값은 [작업값]. 천장 텍스처는 따로 --strength 3.2로 더 밝게 정리
CEIL_Z = 300.0  # build_hq_slice CH
BOUNCE = (  # 라벨, x, y, 색(바닥 색 쪽), 세기(cd)
	("SR_Bounce_Room_A", 600, 280, (1.0, 0.86, 0.70), 25.0),
	("SR_Bounce_Room_B", 600, 560, (1.0, 0.86, 0.70), 25.0),
	("SR_Bounce_Corr_0", 200, 0, (0.95, 0.93, 0.88), 18.0),
	("SR_Bounce_Corr_1", 600, 0, (0.95, 0.93, 0.88), 18.0),
	("SR_Bounce_Corr_2", 1000, 0, (0.95, 0.93, 0.88), 18.0),
	# 공간 늘리기(hq_spaces) — 천장이 새까맣게 나와서 같은 방식으로(look §15-14)
	("SR_Bounce_Wash_A", 1000, 300, (0.95, 0.95, 0.93), 20.0),
	("SR_Bounce_Wash_B", 900, 520, (0.95, 0.95, 0.93), 16.0),
	("SR_Bounce_Entry_A", -380, 0, (0.95, 0.93, 0.88), 20.0),
	("SR_Bounce_Entry_B", -130, 0, (0.95, 0.93, 0.88), 20.0),
)


def ceiling_bounce():
	for label, x, y, col, inten in BOUNCE:
		sl = eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, CEIL_Z - 140.0), unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0))
		sl.set_actor_label(label)
		sl.set_folder_path("HQ/SR")
		c = sl.spot_light_component
		try:
			c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
		except Exception as e:  # noqa: BLE001
			log(f"빛 단위 못 바꿈: {e}")
		c.set_intensity(inten)
		c.set_light_color(unreal.LinearColor(*col, 1.0))
		c.set_attenuation_radius(260.0)
		c.set_cast_shadows(False)
		c.set_editor_property("source_radius", 60.0)
		c.set_editor_property("inner_cone_angle", 30.0)
		c.set_editor_property("outer_cone_angle", 75.0)
	log(f"천장 반사 보조광 {len(BOUNCE)}개")



# ---------- 낮 기준(SR_Day) — look §15-17 [작업값] ----------
# 게임 창에서 다섯 자리를 찍어 CIE L*로 잰 값으로 정함(dev/look_shots.py + tools/look/look_metrics.py).
# 목표: 밝은 실내 = 화면 중앙값 L* 50~60 · 공간끼리 차이 8 이하 · 거의 검정(L*<6) 3% 이하 · 어두운 쪽 1% 지점 L* 3 이상(진한 검정 금지)
#       · 거의 흰색(L*>97) 2% 이하(창밖 제외)
# 재 보니(11-30): 복도·세면실 55 · 201호 33(뭉개짐 14%) → 노출은 그대로(-0.3) 두고 201호 안 빛만 3배 + 톤 곡선 어두운 끝 0.55 → 0.4
SR_DAY = {"exposure_bias": -0.3, "film_toe": 0.4, "room_light_k": 3.0}
ROOM_201 = (400.0, 800.0, 120.0, 720.0)


def apply_day_baseline():
	acts = eas.get_all_level_actors()
	n = 0
	for a in acts:
		if not isinstance(a, (unreal.PointLight, unreal.RectLight, unreal.SpotLight)):
			continue
		l = a.get_actor_location()
		if ROOM_201[0] < l.x < ROOM_201[1] and ROOM_201[2] < l.y < ROOM_201[3]:
			c = a.light_component
			c.set_intensity(c.intensity * SR_DAY["room_light_k"])
			n += 1
	for a in acts:
		if a.get_actor_label() == "PPV":
			st = a.settings
			_set(st, "auto_exposure_bias", SR_DAY["exposure_bias"])
			_set(st, "film_toe", SR_DAY["film_toe"])
			a.set_editor_property("settings", st)
	log(f"낮 기준(SR_Day): 201호 빛 {n}개 ×{SR_DAY['room_light_k']} · 노출 {SR_DAY['exposure_bias']} · 톤 곡선 어두운 끝 {SR_DAY['film_toe']}")
