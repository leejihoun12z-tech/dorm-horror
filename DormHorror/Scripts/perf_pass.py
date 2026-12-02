"""성능 처리(배경 8단계 일부, 사용자 12-03 "렉 최적화") — 지은 맵에 마지막으로 한 번:
① 빛 반경: 낮 빛 66개가 전부 반경 10 m(엔진 기본값)였음 — 짓기에서 set_attenuation_radius가 고정(Stationary) 빛에는 안 먹어서 900·700 같은 값이 안 들어갔음.
   반경이 크면 한 화면에 그림자 빛이 수십 개 겹쳐 가상 그림자 지도 비용이 커지고 "MaxLightsPerPixel" 경고(화면 노란 글씨)가 뜸 → 종류별 상한으로 줄임(편집기 속성으로 직접)
② 나나이트: 불투명·마스크 재질만 쓰는 메시를 나나이트로 — 바깥 나무(17만 삼각형 × 19 등 약 900만 삼각형, 나나이트 아님)·합친 덩어리·모서리 깎기 메시 ·
   엔진 상자/원기둥(1,300개)은 나나이트 켠 복사본(/Game/Kit/Nanite/)으로 바꿔 끼움. 반투명 재질이 하나라도 있으면 그대로(나나이트는 반투명을 못 그림)
측정: 게임 창 fps(scratchpad perf.sh) — 처리 전 26~46 fps, 그림자 끄면 57~85 → 그림자 비용이 대부분이었음(12-03)"""
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary

RADIUS_CAP = {"RectLightComponent": 700.0, "PointLightComponent": 650.0, "SpotLightComponent": 900.0}  # [작업값] cm
NANITE_DIR = "/Game/Kit/Nanite"
SKIP_NANITE = ("/Game/Characters", "/Game/Kit/Merged/SM_SM_F1_Shop_Coolers")  # 카드(종이인형)는 손대지 않음


def log(msg):
	unreal.log(f"[DormPerf] {msg}")


def _blend(m):
	"""재질 인스턴스가 섞기 방식을 덮어쓰면 그쪽(glb 가져온 재질은 기본 재질은 불투명인데 인스턴스에서 반투명으로 바꿔 둠 — 12-03 걸림)"""
	if m is None:
		return unreal.BlendMode.BLEND_OPAQUE
	try:
		cur = m
		while isinstance(cur, unreal.MaterialInstance):
			o = cur.get_editor_property("base_property_overrides")
			if o.get_editor_property("override_blend_mode"):
				return o.get_editor_property("blend_mode")
			cur = cur.get_editor_property("parent")
		return m.get_base_material().blend_mode
	except Exception:  # noqa: BLE001
		return None


def _solid(mats):
	ok = (unreal.BlendMode.BLEND_OPAQUE, unreal.BlendMode.BLEND_MASKED)
	return all(_blend(m) in ok for m in mats)


def lights():
	n = 0
	for a in eas.get_all_level_actors():
		for lc in a.get_components_by_class(unreal.LocalLightComponent):
			cap = RADIUS_CAP.get(type(lc).__name__)
			if cap and lc.attenuation_radius > cap:
				lc.set_editor_property("attenuation_radius", cap)
				n += 1
	log(f"빛 반경 줄임 {n}개")
	return n


def _nanite_copy(src_path):
	name = src_path.split("/")[-1].split(".")[0]
	dst = f"{NANITE_DIR}/{name}_N"
	if not eal.does_asset_exist(dst):
		eal.duplicate_asset(src_path.split(".")[0], dst)
	sm = unreal.load_asset(dst)
	ns = sm.get_editor_property("nanite_settings")
	if not ns.enabled:
		ns.enabled = True
		sm.set_editor_property("nanite_settings", ns)
		eal.save_loaded_asset(sm, False)  # 편집기 속성 바꾸기는 더럽힘 표시가 안 돼서 강제 저장
	return sm


def nanite():
	"""메시 자산별로 쓰는 재질이 모두 불투명·마스크면 나나이트 켬. 엔진 기본 도형은 복사본으로 바꿔 끼움"""
	comps = {}
	for a in eas.get_all_level_actors():
		for c in a.get_components_by_class(unreal.StaticMeshComponent):
			sm = c.static_mesh
			if sm is not None:
				comps.setdefault(sm.get_path_name(), []).append(c)
	on, swapped, skipped, off = 0, 0, 0, 0
	for path, cs in comps.items():
		if path.startswith(SKIP_NANITE):
			continue
		sm = cs[0].static_mesh
		if path.startswith(NANITE_DIR):  # 앞서 바꿔 끼운 것 중 반투명 재질이면 원래 도형으로 되돌림
			orig = unreal.load_asset("/Engine/BasicShapes/" + path.split("/")[-1].split(".")[0][:-2])
			for c in cs:
				mats = [c.get_material(i) for i in range(c.get_num_materials())]
				if not _solid(mats) and orig:
					c.set_editor_property("static_mesh", orig)
					for i, m in enumerate(mats):
						c.set_material(i, m)
					off += 1
			continue
		if path.startswith("/Engine/BasicShapes/"):
			if "Plane" in path:  # 종이·명패(양면 판) — 그대로
				continue
			nsm = None
			for c in cs:
				if _solid([c.get_material(i) for i in range(c.get_num_materials())]):
					nsm = nsm or _nanite_copy(path)
					mats = [c.get_material(i) for i in range(c.get_num_materials())]
					c.set_editor_property("static_mesh", nsm)  # set_static_mesh는 고정(Static) 부품에 안 먹음
					for i, m in enumerate(mats):
						c.set_material(i, m)
					swapped += 1
			continue
		ns = sm.get_editor_property("nanite_settings")
		mats = [c.get_material(i) for c in cs for i in range(c.get_num_materials())]
		if not _solid(mats):
			if ns.enabled:  # 반투명이 섞였는데 켜져 있으면 끔(나나이트는 반투명을 못 그림)
				ns.enabled = False
				sm.set_editor_property("nanite_settings", ns)
				eal.save_loaded_asset(sm, False)  # 편집기 속성 바꾸기는 더럽힘 표시가 안 돼서 강제 저장
				off += 1
			skipped += 1
			continue
		if ns.enabled:
			continue
		ns.enabled = True
		sm.set_editor_property("nanite_settings", ns)
		eal.save_loaded_asset(sm, False)  # 편집기 속성 바꾸기는 더럽힘 표시가 안 돼서 강제 저장
		on += 1
	log(f"나나이트 켬 메시 {on}개 · 기본 도형 바꿔 끼움 {swapped}개 · 반투명이라 둠 {skipped}개(그중 끔 {off}개)")
	return on, swapped


def run():
	lights()
	nanite()


if __name__ == "__main__":
	run()
