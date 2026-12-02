"""룩 기준 잡기(look §15-17): 게임 창(-game)에서 정해진 자리들을 조건별로 찍는다 — 사용자가 실제로 보는 화면.
캡처(SceneCapture)는 Lumen 간접광·안개가 덜 나와 밝기를 재는 데 못 씀(look §15-12).
실행: UnrealEditor.exe <uproject> /Game/Maps/HQ_Slice -game -windowed -ResX=1600 -ResY=900 -ExecCmds="py <이 파일>"
환경 변수 DORM_LOOK_VARIANTS = "이름:설정,설정;이름:…"  설정 = mood=<day|night|liminal> · cmd=<콘솔 명령, 여러 개는 |로> · bias=<EV> · night · flash · sky=<배> · fluo=<배> · lamp=<배> · sun=<배> · room=<201호 안 빛 배> · toe=<톤 곡선 어두운 끝> · gi=<간접광 배(후처리 indirect_lighting_intensity)> · lut=<이름>:<세기>(/Game/Ext/HQ/Quality/T_HQ_LUT_<이름>, 낮 PPV만) · settle=<찍기 전 기다릴 초(경로 추적은 길게)> · hide=<라벨 앞글자, 여러 개는 |로 — 그 빛·물건 숨김>
결과: Saved/Screenshots/WindowsEditor/ScreenShot*.png(찍은 순서) + 로그 [DormLook] <번호> <변형> <자리> + [DormLookFps] <변형> <자리> <ms> <fps>(찍기 전 1.5초 평균 프레임)
밝기 재기: python -I tools/look/look_metrics.py <스샷 폴더> <로그>
"""
import builtins
import os

import unreal

VIEWS = [  # 이름, x, y, yaw, pitch(눈높이 = 서 있는 높이)
	("복도", 60, 0, 0.0, -3.0),
	("201호_문에서", 560, 200, 70.0, -8.0),
	("201호_창쪽", 600, 300, 90.0, -5.0),
	("세면실", 900, 250, 45.0, -8.0),
	("현관", -60, 0, 180.0, -5.0),
]
# 자리 바꾸기: DORM_LOOK_VIEWS="이름:x,y,yaw,pitch[,z];…" (없으면 위 다섯 자리 · z = 캐릭터 높이, 기본 100 — 2층은 440)
VIEW_Z = {}
if os.environ.get("DORM_LOOK_VIEWS"):
	VIEWS = []
	for chunk in [c for c in os.environ["DORM_LOOK_VIEWS"].split(";") if c]:
		nm, _, nums = chunk.partition(":")
		v = [float(t) for t in nums.split(",")]
		VIEWS.append((nm, v[0], v[1], v[2], v[3]))
		VIEW_Z[nm] = v[4] if len(v) > 4 else 100.0
SETTLE = float(os.environ.get("DORM_LOOK_SETTLE", "2.5"))  # 자리 옮긴 뒤 Lumen·TSR이 자리 잡는 시간(초) — fps 잴 땐 길게(평균 = 마지막 1.5초)

st = {"t": 0.0, "i": 0, "phase": "boot", "variants": [], "orig": {}}


def log(msg):
	unreal.log(f"[DormLook] {msg}")


def parse():
	out = []
	for chunk in [c for c in os.environ.get("DORM_LOOK_VARIANTS", "기본:").split(";") if c]:
		name, _, rest = chunk.partition(":")
		opts = {}
		for kv in [x for x in rest.split(",") if x]:
			k, _, v = kv.partition("=")
			opts[k.strip()] = v.strip() or "1"
		out.append((name, opts))
	return out


def ctx():
	"""게임 세계의 물체 하나(세계 찾기용) — 카드가 있으면 카드, 없으면(칸 키트 시험 맵 등) 플레이어 컨트롤러"""
	for c in unreal.ObjectIterator(unreal.DormPaperCard):
		w = c.get_world()
		if w is not None and "HQ_Slice" in w.get_name():
			return c
	for c in unreal.ObjectIterator(unreal.PlayerController):
		w = c.get_world()
		if w is not None and c.get_name() != "Default__PlayerController" and "Default__" not in c.get_name():
			return c
	return None


def actors(world_obj, cls):
	return list(unreal.GameplayStatics.get_all_actors_of_class(world_obj, cls))


def apply(c, opts):
	"""변형 적용: 처음 값을 기억해 두고 배율로 곱함"""
	o = st["orig"]
	for cmd in [x for x in opts.get("cmd", "").split("|") if x.strip()]:
		unreal.SystemLibrary.execute_console_command(c, cmd.strip())
	if "mood" in opts:  # 분위기(빛 세트): day · night · liminal · auto (C++ ADormGameMode, look §15-18)
		gm = unreal.GameplayStatics.get_game_mode(c)
		if gm is not None and hasattr(gm, "set_mood_by_name"):
			gm.set_mood_by_name(opts["mood"])
	for a in actors(c, unreal.PostProcessVolume):
		if a.get_name() not in o:
			o[a.get_name()] = a.settings.auto_exposure_bias
		if "Toon" in a.get_actor_label() if hasattr(a, "get_actor_label") else False:
			continue
		s = a.settings
		if s.override_auto_exposure_bias:
			s.auto_exposure_bias = float(opts.get("bias", o[a.get_name()]))
			if "gi" in opts:  # Lumen 간접광 세기(SM6에서 Lumen이 실제로 돌기 시작해 다시 맞춤, look §15-20)
				if "gi_" + a.get_name() not in o:
					o["gi_" + a.get_name()] = s.indirect_lighting_intensity
				s.override_indirect_lighting_intensity = True
				s.indirect_lighting_intensity = float(opts["gi"])
			if "lut" in opts and a.get_name() and ("PPV" == (a.get_actor_label() if hasattr(a, "get_actor_label") else "")):
				nm_, _, k_ = opts["lut"].partition(":")
				lut = unreal.load_asset(f"/Game/Ext/HQ/Quality/T_HQ_LUT_{nm_}") if nm_ != "0" else None
				s.override_color_grading_lut = lut is not None
				s.color_grading_lut = lut
				s.override_color_grading_intensity = True
				s.color_grading_intensity = float(k_ or 1.0)
			if "toe" in opts:  # 톤 곡선 어두운 끝(높을수록 진함, 기본 0.55)
				s.override_film_toe = True
				s.film_toe = float(opts["toe"])
			a.settings = s
	night = "night" in opts
	for cls, key in ((unreal.DirectionalLight, "sun"), (unreal.SkyLight, "sky"), (unreal.RectLight, "fluo"), (unreal.PointLight, "lamp"), (unreal.SpotLight, "spot")):
		for a in actors(c, cls):
			comp = a.light_component
			nm = a.get_name()
			if nm not in o:
				o[nm] = comp.intensity
			k = float(opts.get(key, 1.0))
			l = a.get_actor_location()
			if "room" in opts and 400 < l.x < 800 and 120 < l.y < 720 and key != "sun" and key != "sky":
				k *= float(opts["room"])  # 201호 안 빛만
			if night and key in ("sun", "fluo", "lamp", "spot"):
				k = 0.0 if key != "sun" else 0.0
			if night and key == "sky":
				k = float(opts.get("sky", 0.04))
			comp.set_intensity(o[nm] * k)
	hide = [x for x in opts.get("hide", "").split("|") if x]
	if hide:
		for a in actors(c, unreal.Actor):
			lb = a.get_actor_label() if hasattr(a, "get_actor_label") else a.get_name()
			if any(lb.startswith(h) or a.get_name().startswith(h) for h in hide):
				a.set_actor_hidden_in_game(True)
				for lc in a.get_components_by_class(unreal.LightComponent):
					lc.set_visibility(False)
	pawn = unreal.GameplayStatics.get_player_pawn(c, 0)
	if pawn is not None and hasattr(pawn, "set_flashlight"):
		pawn.set_flashlight("flash" in opts)


def tick(dt):
	st["t"] += dt
	c = ctx()
	if c is None:
		if st["t"] > 60:
			unreal.SystemLibrary.quit_editor()
		return
	pawn = unreal.GameplayStatics.get_player_pawn(c, 0)
	if pawn is None:
		return
	if st["phase"] == "boot":
		if st["t"] < 8:
			return
		st["variants"] = parse()
		st["phase"], st["t"], st["vi"], st["pi"] = "place", 0.0, 0, 0
		apply(c, st["variants"][0][1])
		log(f"변형 {st['variants'][0][0]} {st['variants'][0][1]}")
		return
	if st["phase"] == "quit":
		if st["t"] > 1.5:
			unreal.SystemLibrary.quit_editor()
		return
	vname, opts = st["variants"][st["vi"]]
	name, x, y, yaw, pitch = VIEWS[st["pi"]]
	if st["phase"] == "place":
		pawn.set_actor_location(unreal.Vector(x, y, VIEW_Z.get(name, 100.0)), False, True)
		pawn.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
		st["phase"], st["t"], st["fr"] = "shoot", 0.0, []
	elif st["phase"] == "shoot" and st["t"] <= float(opts.get("settle", SETTLE)):
		if st["t"] > float(opts.get("settle", SETTLE)) - 1.5:
			st["fr"].append(dt)
	elif st["phase"] == "shoot" and st["t"] > float(opts.get("settle", SETTLE)):
		fr = st["fr"] or [dt]
		ms = 1000.0 * sum(fr) / len(fr)
		unreal.log(f"[DormLookFps] {vname} {name} {ms:.2f} {1000.0 / ms:.1f}")
		unreal.SystemLibrary.execute_console_command(c, os.environ.get("DORM_LOOK_SHOT", "shot"))  # "shot showui" = stat unit 같은 화면 글자까지
		log(f"{st['i']} {vname} {name}")
		st["i"] += 1
		st["phase"], st["t"] = "after", 0.0
	elif st["phase"] == "after" and st["t"] > 0.6:  # 스샷은 다음 프레임에 저장 → 바로 다음 변형을 켜면 그 변형으로 찍혔음
		st["pi"] += 1
		st["phase"], st["t"] = "place", 0.0
		if st["pi"] >= len(VIEWS):
			st["pi"] = 0
			st["vi"] += 1
			if st["vi"] >= len(st["variants"]):
				st["phase"] = "quit"
				return
			apply(c, st["variants"][st["vi"]][1])
			log(f"변형 {st['variants'][st['vi']][0]} {st['variants'][st['vi']][1]}")
	elif st["phase"] == "quit" and st["t"] > 1.5:
		unreal.SystemLibrary.quit_editor()


builtins._dorm_look = unreal.register_slate_post_tick_callback(tick)
log("시작")
