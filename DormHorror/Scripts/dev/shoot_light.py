"""빛 시험: 같은 자리에서 빛 설정만 바꿔 가며 찍는다(플레이 중에 바꿈, 레벨은 그대로). 끝나면 편집기를 닫는다.
실행: UnrealEditor.exe DormHorror.uproject -ExecCmds="py <이 파일>"
결과: Saved/Screenshots/WindowsEditor/lt_<보기>_<변형>.png + 로그 [DormLight]
변형(VARIANTS)은 아래 표 — 천장 등 감쇠·세기, 명암 단계 부드러움(MPC BandSoft), 볼류메트릭 안개(창빛 줄기).
"""
import builtins
import math
import os

import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

R, CW, Y = 5.5, 2.4, 10.2  # build_dorm_blockout.py와 같게
A, B, OUT = R + CW, R + CW + Y, Y + 2 * (R + CW)
X0 = OUT - R
FH = 320.0
M0 = R + CW / 2
SHOT = (1280, 720)
MPC = unreal.load_asset("/Game/Look/MPC_Dorm")


def log(msg):
	unreal.log(f"[DormLight] {msg}")


def world():
	return ues.get_game_world()


def pawn():
	return unreal.GameplayStatics.get_player_pawn(world(), 0)


def actors(cls):
	return unreal.GameplayStatics.get_all_actors_of_class(world(), cls)


def look_at(x, y, floor, tx, ty, pitch=0.0):
	p = pawn()
	p.set_actor_location(unreal.Vector(x * 100, -y * 100, (floor - 1) * FH + 100.0), False, True)
	yaw = math.degrees(math.atan2(-(ty - y), tx - x))
	p.get_controller().set_ignore_look_input(True)  # 실제 마우스가 시점을 돌리지 않게
	p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


BASE = {}


def remember():
	for a in actors(unreal.PointLight):
		if a.actor_has_tag("Dorm_Ceiling"):
			c = a.point_light_component
			BASE[a.get_name()] = (c.intensity, c.attenuation_radius)
	for a in actors(unreal.RectLight):
		if a.actor_has_tag("Dorm_Ceiling"):
			c = a.rect_light_component
			BASE[a.get_name()] = (c.intensity, c.attenuation_radius)
	fog = actors(unreal.ExponentialHeightFog)[0].component
	BASE["fog"] = fog.fog_density
	log(f"천장 등 {len(BASE) - 1}개 기억")


def apply(cfg):
	"""cfg: inv(역제곱 감쇠) · exp(감쇠 지수, inv=False일 때) · k(세기 배율) · rad(반경 배율) · src(광원 반지름 cm) · len(관 길이 cm)
	· soft(BandSoft) · vfog(볼류메트릭 안개) · fogd(안개 밀도) · scat(해 산란 세기)"""
	for a in actors(unreal.PointLight):
		if not a.actor_has_tag("Dorm_Ceiling"):
			continue
		c = a.point_light_component
		i0, r0 = BASE[a.get_name()]
		inv = cfg.get("inv", True)
		c.set_editor_property("use_inverse_squared_falloff", inv)
		c.set_editor_property("light_falloff_exponent", cfg.get("exp", 8.0))
		c.set_editor_property("source_radius", cfg.get("src", 0.0))
		c.set_editor_property("source_length", cfg.get("len", 0.0))
		c.set_editor_property("soft_source_radius", cfg.get("src", 0.0))
		c.set_attenuation_radius(r0 * cfg.get("rad", 1.0))
		c.set_intensity(i0 * cfg.get("k", 1.0))  # 렌더 상태 새로 고침도 됨
	for a in actors(unreal.RectLight):
		if not a.actor_has_tag("Dorm_Ceiling"):
			continue
		c = a.rect_light_component
		i0, r0 = BASE[a.get_name()]
		c.set_barn_door_angle(cfg.get("bd", 45.0))
		c.set_barn_door_length(cfg.get("bl", 25.0))
		c.set_intensity(i0 * cfg.get("k", 1.0))  # 기준 = 지은 값(LAMP_K 0.6 적용됨)
	unreal.MaterialLibrary.set_scalar_parameter_value(world(), MPC, "BandSoft", cfg.get("soft", 0.08))
	unreal.MaterialLibrary.set_scalar_parameter_value(world(), MPC, "ShaftStrength", cfg.get("shaft", 0.55))
	log(f"BandSoft = {unreal.MaterialLibrary.get_scalar_parameter_value(world(), MPC, 'BandSoft'):.2f} · cfg {cfg}")
	fog = actors(unreal.ExponentialHeightFog)[0].component
	fog.set_volumetric_fog(cfg.get("vfog", False))
	fog.set_fog_density(cfg.get("fogd", BASE["fog"]))
	for a in actors(unreal.DirectionalLight):
		a.light_component.set_volumetric_scattering_intensity(cfg.get("scat", 1.0))


# 천장 등: 역제곱(지금) vs 부드러운 감쇠(가운데 넓고 평평) — 세기는 이미지 평균 밝기로 맞춰 고름
VARIANTS = [  # 지은 값 그대로(r0) — 시험 기록은 look-exploration §13
	("r0_base", {}),
]
VIEWS = [
	("corr", lambda: look_at(M0, M0, 2, B, M0, -3)),
	("room", lambda: look_at(A + 6.3, 5.0, 2, A + 6.3, 0.0, -10)),
	("roomside", lambda: look_at(A + 4.6, 3.2, 2, A + 8.4, 0.6, -12)),
	("lounge", lambda: look_at(X0 + 0.8, A + 0.6, 1, OUT - 1.0, B - 1.0, -10)),
	("wet", lambda: look_at(1.0, 4.6, 2, 4.6, 1.0, -25)),
]
ONLY = os.environ.get("DORM_LIGHT_ONLY", "")  # 예: "v0,v6" — 일부 변형만
STEPS = [(0.5, remember)]
for vn, vfn in VIEWS:
	STEPS.append((0.5, vfn))
	for name, cfg in VARIANTS:
		if ONLY and name.split("_")[0] not in ONLY.split(","):
			continue
		STEPS += [(0.3, lambda c=cfg: apply(c)),
			(2.2, lambda n=f"lt_{vn}_{name}": unreal.SystemLibrary.execute_console_command(world(), f"HighResShot {SHOT[0]}x{SHOT[1]} filename={n}"))]
	STEPS.append((0.3, lambda: apply({})))
# 밤(순찰): 천장 등·창빛 줄기 꺼짐 확인
STEPS += [(0.3, lambda: [unreal.DormDaySubsystem.get(world()).advance_phase() for _ in range(3)]),
	(0.5, VIEWS[1][1]),
	(2.2, lambda: unreal.SystemLibrary.execute_console_command(world(), f"HighResShot {SHOT[0]}x{SHOT[1]} filename=lt_room_night"))]
STEPS.append((1.5, lambda: unreal.SystemLibrary.quit_editor()))

st = {"t": 0.0, "i": 0, "started": False, "wait": 0.0}
builtins._dorm_light = st


def tick(dt):
	if world() is None or pawn() is None:
		st["wait"] += dt
		if st["wait"] > 90:
			log("플레이가 안 시작됨")
			unreal.SystemLibrary.quit_editor()
		return
	if not st["started"]:
		st["started"] = True
		st["t"] = -3.0
		log("플레이 시작")
	st["t"] += dt
	while st["i"] < len(STEPS) and st["t"] >= STEPS[st["i"]][0]:
		st["t"] -= STEPS[st["i"]][0]
		try:
			STEPS[st["i"]][1]()
		except Exception as e:  # noqa: BLE001
			log(f"단계 {st['i']} 실패: {e}")
		st["i"] += 1


les.load_level("/Game/Maps/Dorm_Blockout")
builtins._dorm_light_handle = unreal.register_slate_post_tick_callback(tick)
les.editor_request_begin_play()
