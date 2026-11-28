"""복도 모듈 키트: 같은 부품을 '스타일 손잡이'(두께·둥글기·부품 수·비율) 두 벌로 만든다 — 카툰(Toon) / 현실(Real). [작업값]
실행(끝나면 편집기가 닫힘):
  UnrealEditor.exe DormHorror.uproject -ExecutePythonScript="<이 파일>"
결과: /Game/Kit/Toon/SM_* · /Game/Kit/Real/SM_* (Geometry Script로 만든 스태틱 메시)
부품 좌표 약속: X = 벽에서 복도 쪽으로(앞), Y = 벽을 따라, Z = 위. 원점 = 벽 앞면·바닥(천장 부품은 천장면).
치수(문 구멍 90×210, 중정 창 160×130 등)는 두 벌이 같고 겉모양만 다름 → 레벨 배치·충돌은 그대로.
"""
import unreal

GSP = unreal.GeometryScript_Primitives
GSM = unreal.GeometryScript_MeshModeling
eal = unreal.EditorAssetLibrary
OPTS = unreal.GeometryScriptPrimitiveOptions()
WALL_T = 20.0  # 벽 두께 cm (build_dorm_blockout.T)


def log(msg):
	unreal.log(f"[DormKit] {msg}")


# ---- 스타일 손잡이 ----
STYLES = {
	"Toon": dict(  # 굵고 둥글고 부품이 적음 · 비율을 조금 과장
		bevel=3.0, bevel_sub=3, frame_w=14, frame_d=7, plate=(34, 15, 3), knob=(9, 9, 9),
		lamp=(112, 38, 12), tubes=1, tube_r=4.5, win_frame=12, mullions=1, transom=False, sill=(14, 6),
		rad=(100, 18, 56), fins=5, exit=(46, 12, 22), ext=(11, 46), hatch=(66, 8, 3), cyl_steps=10,
	),
	"Real": dict(  # 얇고 각지고 부품이 많음 · 실제 치수
		bevel=0.4, bevel_sub=0, frame_w=5, frame_d=2, plate=(20, 8, 0.8), knob=(12, 2, 2),
		lamp=(122, 22, 6), tubes=2, tube_r=1.6, win_frame=4, mullions=1, transom=True, sill=(6, 2),
		rad=(100, 10, 60), fins=12, exit=(36, 6, 14), ext=(8, 52), hatch=(60, 2, 1), cyl_steps=20,
	),
}


def box(m, x, y, z, sx, sy, sz):
	"""(x,y,z) = 아래 가운데, 크기 sx·sy·sz (cm)"""
	GSP.append_box(m, OPTS, unreal.Transform(location=unreal.Vector(x, y, z)), sx, sy, sz, 0, 0, 0,
		unreal.GeometryScriptPrimitiveOriginMode.BASE)


def cyl(m, x, y, z, r, h, steps, axis="z"):
	rot = {"z": unreal.Rotator(0, 0, 0), "y": unreal.Rotator(roll=90.0, pitch=0.0, yaw=0.0),
		"x": unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0)}[axis]
	GSP.append_cylinder(m, OPTS, unreal.Transform(location=unreal.Vector(x, y, z), rotation=rot), r, h, steps, 0, True,
		unreal.GeometryScriptPrimitiveOriginMode.CENTER if axis != "z" else unreal.GeometryScriptPrimitiveOriginMode.BASE)


def bevel(m, st):
	if st["bevel"] <= 0:
		return
	o = unreal.GeometryScriptMeshBevelOptions()
	for k, v in (("bevel_distance", st["bevel"]), ("subdivisions", st["bevel_sub"]), ("round_weight", 1.0)):
		try:
			o.set_editor_property(k, v)
		except Exception as e:  # noqa: BLE001
			log(f"베벨 옵션 {k} 없음: {e}")
	GSM.apply_mesh_polygroup_bevel(m, o)


def save(m, path):
	if eal.does_asset_exist(path):
		sm = unreal.load_asset(path)
		unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(m, sm, unreal.GeometryScriptCopyMeshToAssetOptions(),
			unreal.GeometryScriptMeshWriteLOD())
	else:
		o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
		for k, v in (("enable_collision", False), ("enable_recompute_normals", False)):
			try:
				o.set_editor_property(k, v)
			except Exception:  # noqa: BLE001
				pass
		sm, _ = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(m, path, o)
	eal.save_asset(path)
	return sm


# ---- 부품 ----
def door_frame(st):
	"""문틀(복도 쪽 덧댄 틀): 구멍 90×210 둘레"""
	m = unreal.DynamicMesh()
	w, d = st["frame_w"], st["frame_d"]
	half = 45.0
	box(m, d / 2, -half - w / 2, 0, d, w, 210 + w)  # 왼쪽
	box(m, d / 2, half + w / 2, 0, d, w, 210 + w)  # 오른쪽
	box(m, d / 2, 0, 210, d, 90 + 2 * w, w)  # 위
	bevel(m, st)
	return m


def door_leaf(st):
	"""닫힌 문짝 + 손잡이 (벽 두께 가운데쯤)"""
	m = unreal.DynamicMesh()
	t = 4.0
	box(m, -WALL_T / 2, 0, 0, t, 89, 209)
	kx, ky, kz = st["knob"]
	box(m, -WALL_T / 2 + t / 2 + kx / 2, 30, 95, kx, ky, kz)  # 손잡이(카툰 = 동그란 혹 · 현실 = 가는 레버)
	if st["fins"] > 6:  # 현실: 문짝 아래 걸레판·위 작은 창 테두리
		box(m, -WALL_T / 2 + 2.5, 0, 0, 1.0, 89, 18)
		box(m, -WALL_T / 2 + 2.5, 0, 150, 1.0, 40, 1.5)
		box(m, -WALL_T / 2 + 2.5, 0, 185, 1.0, 40, 1.5)
	bevel(m, st)
	return m


def plate(st):
	"""방 번호판(문 위)"""
	m = unreal.DynamicMesh()
	w, h, d = st["plate"]
	box(m, d / 2, 0, 0, d, w, h)
	bevel(m, st)
	return m


def lamp(st):
	"""천장 형광등(원점 = 천장면, 아래로 매달림). 긴 쪽 = Y"""
	m = unreal.DynamicMesh()
	L, W, H = st["lamp"]
	box(m, 0, 0, -H, W, L, H)
	for i in range(st["tubes"]):
		off = 0 if st["tubes"] == 1 else (i - 0.5) * W * 0.45
		cyl(m, off, 0, -H - st["tube_r"] * 0.6, st["tube_r"], L * 0.92, st["cyl_steps"], "y")
	bevel(m, st)
	return m


def window(st):
	"""중정 창틀 160×130 (벽 두께 가운데에 끼움, 바닥 90 기준이 아니라 창 아래 = 0)"""
	m = unreal.DynamicMesh()
	f = st["win_frame"]
	W, H = 160.0, 130.0
	dep = WALL_T * 0.6
	x = -WALL_T / 2
	box(m, x, -W / 2 + f / 2, 0, dep, f, H)
	box(m, x, W / 2 - f / 2, 0, dep, f, H)
	box(m, x, 0, 0, dep, W, f)
	box(m, x, 0, H - f, dep, W, f)
	for i in range(st["mullions"]):
		box(m, x, -W / 2 + W * (i + 1) / (st["mullions"] + 1), 0, dep * 0.6, f * 0.8, H)
	if st["transom"]:
		box(m, x, 0, H * 0.7, dep * 0.6, W, f * 0.8)
	sd, sh = st["sill"]
	box(m, sd / 2, 0, -sh, sd, W + 2 * f, sh)  # 복도 쪽 창턱
	bevel(m, st)
	return m


def radiator(st):
	"""라디에이터(창 아래 벽 앞). 지느러미 수가 스타일마다 다름"""
	m = unreal.DynamicMesh()
	L, D, H = st["rad"]
	n = st["fins"]
	gap = L / n
	for i in range(n):
		y = -L / 2 + gap * (i + 0.5)
		box(m, D / 2 + 4, y, 12, D, gap * 0.72, H)
	box(m, D / 2 + 4, 0, 12 + H * 0.08, D * 0.5, L, 4)  # 아래 연결관
	box(m, D / 2 + 4, 0, 12 + H * 0.86, D * 0.5, L, 4)  # 위 연결관
	for y in (-L / 2 + 6, L / 2 - 6):
		box(m, D / 2 + 4, y, 0, 3, 3, 14)  # 다리
	bevel(m, st)
	return m


def exit_sign(st):
	m = unreal.DynamicMesh()
	w, d, h = st["exit"]
	box(m, d / 2, 0, 0, d, w, h)
	bevel(m, st)
	return m


def extinguisher(st):
	m = unreal.DynamicMesh()
	r, h = st["ext"]
	cyl(m, r + 2, 0, 0, r, h, st["cyl_steps"])
	cyl(m, r + 2, 0, h, r * 0.35, 9, st["cyl_steps"])
	box(m, r + 2, r * 0.5, h + 6, 4, r * 1.6, 3)  # 손잡이
	bevel(m, st)
	return m


def hatch(st):
	"""천장 점검구 뚜껑(원점 = 천장면)"""
	m = unreal.DynamicMesh()
	s, fw, d = st["hatch"]
	box(m, 0, -s / 2 + fw / 2, -d, s, fw, d)
	box(m, 0, s / 2 - fw / 2, -d, s, fw, d)
	box(m, -s / 2 + fw / 2, 0, -d, fw, s, d)
	box(m, s / 2 - fw / 2, 0, -d, fw, s, d)
	box(m, 0, 0, -d * 0.5, s - fw, s - fw, d * 0.5)
	bevel(m, st)
	return m


PARTS = {"SM_DoorFrame": door_frame, "SM_DoorLeaf": door_leaf, "SM_Plate": plate, "SM_Lamp": lamp,
	"SM_Window": window, "SM_Radiator": radiator, "SM_Exit": exit_sign, "SM_Extinguisher": extinguisher,
	"SM_Hatch": hatch}


def main():
	for style, st in STYLES.items():
		for name, fn in PARTS.items():
			path = f"/Game/Kit/{style}/{name}"
			try:
				save(fn(st), path)
			except Exception as e:  # noqa: BLE001
				log(f"{path} 실패: {e}")
				continue
		log(f"{style}: 부품 {len(PARTS)}개")
	log("끝")


main()
