"""고퀄 한 칸(HQ_Slice) 공간 늘리기 (사용자 11-30 "배경쪽을 좀 더 준비하자" → "공간 늘리기").
build_hq_slice.py가 DORM_HQ_SPACES=1(기본)일 때 반실사 정리(DORM_HQ_SR) 전에 부른다 — 새 문·벽에도 같은 정리가 먹게.

  1) 세면·샤워·화장실 (복도 동쪽 끝 북쪽, 201호 옆 x 800..1200 · y 120..720) — building-layout §19-3
     문 = 복도 북쪽 벽 모듈 4번 자리(미닫이 열어 둠) · 동쪽 벽 세면대 3 + 거울 + 핸드 드라이어 · 높은 젖빛 창
     안쪽: 서쪽 반 = 화장실 칸 2(칸막이·문 하나 열림) · 동쪽 반 = 샤워 부스 2(타일 칸막이·커튼·샤워기) · 배수구
  2) 현관 홀 (복도 서쪽 끝을 터서 x -500..0 · y -250..250) — building-layout §19-2
     바깥 유리문 · 신발 벗는 턱(바깥쪽 15 cm 낮음) · 신발장(방 번호 칸) · 우편함 · 게시판 · 우산꽂이 · 벽시계 · 발판
층은 다르지만(현관 = 1층) 한 칸 시험이라 이어 붙임. 크기·색은 전부 [작업값].
모델: Sketchfab Shower Room – Assets(EvanPetrov, CC BY) 세면대·거울·드라이어·변기·휴지통 · Modern Bathroom(dylanheyes, CC BY) 샤워기
"""
import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
HQ = "/Game/Ext/HQ"
CYL = unreal.load_asset("/Engine/BasicShapes/Cylinder")

# 조각 이름 → 물건(Shower Room – Assets, 벽 x≈-55에 붙어 +x를 봄)
SINK = ("Object_16", "Object_18", "Object_20", "Object_22", "Object_24", "Object_26")
MIRROR = ("Object_4", "Object_6", "Object_8", "Object_10", "Object_12")
DRYER = ("Object_14",)
SOAP = ("Object_28", "Object_30")
BIN = ("Object_32", "Object_34")
TOILET = tuple(f"Object_{n}" for n in (36, 38, 40, 42, 44, 46, 48, 50, 52, 54, 56, 58))

# 색 [작업값] — 여자 기숙사 세면실: 연한 민트 타일 징두리 · 살구빛 칸막이
TILE_TINT = (0.86, 0.95, 0.92)
STALL = (0.86, 0.72, 0.68)
METAL = (0.55, 0.56, 0.58)
MAILBOX = (0.78, 0.80, 0.80)


def log(msg):
	unreal.log(f"[DormSpace] {msg}")


def _pick(meshes, names):
	return [m for m in meshes if m.get_name() in names]


def _tinted_surface(name, base_rel, tint, tiling=None):
	"""표면 재질(M_ExtSurface 자식)을 색만 바꿔 하나 더"""
	base = unreal.load_asset(f"/Game/Ext/{base_rel}")
	if base is None:
		return None
	p = f"{HQ}/{name}"
	mi = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name, HQ, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
	mel.set_material_instance_parent(mi, base)
	mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1.0))
	if tiling:
		mel.set_material_instance_scalar_parameter_value(mi, "Tiling", tiling)
	eal.save_loaded_asset(mi)
	return mi


def _special_mat(name, rgb, rough, emissive=0.0, opacity=None):
	"""단색 + 자체 밝기(젖빛 창) 또는 반투명(유리)"""
	p = f"{HQ}/{name}"
	if eal.does_asset_exist(p):
		return unreal.load_asset(p)
	m = at.create_asset(name, HQ, unreal.Material, unreal.MaterialFactoryNew())
	c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
	c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
	r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
	r.set_editor_property("r", rough)
	mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
	mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
	if emissive:
		e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 300)
		e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emissive, rgb[1] * emissive, rgb[2] * emissive, 1.0))
		mel.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
	if opacity is not None:
		m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
		m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE)
		o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
		o.set_editor_property("r", opacity)
		mel.connect_material_property(o, "", unreal.MaterialProperty.MP_OPACITY)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	return m


def _light(label, x, y, z, w, h, inten, col=(0.96, 0.98, 1.0)):
	rl = eas.spawn_actor_from_class(unreal.RectLight, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0))
	rl.set_actor_label(label)
	rl.set_folder_path("HQ/Light")
	c = rl.rect_light_component
	c.set_intensity(inten)
	c.set_light_color(unreal.LinearColor(*col, 1.0))
	c.set_editor_property("source_width", w)
	c.set_editor_property("source_height", h)
	c.set_editor_property("barn_door_angle", 80.0)
	c.set_attenuation_radius(700.0)
	return rl


def _by(prefix):
	return [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(prefix)]


# ---------------------------------------------------------------- 1) 세면·샤워·화장실
def washroom(g, X0=800.0, Y1=720.0, W=400.0, sfx="", make_door=True, F="HQ/Wash", layout="mixed"):
	"""세면·샤워·화장실 한 칸. 기본값 = 고퀄 한 칸 자리(x 800..1200 · y 120..720).
	칸 키트(kit_cells.wash_cell)는 X0·Y1·W·sfx(라벨 끝)를 바꿔 부름 — 안쪽 배치는 칸 가장자리 기준(앞 = Y0, 뒤 = Y1, 서 = X0, 동 = X1)이라
	칸 크기가 달라도 같은 모양: 서쪽 절반 = 화장실 칸 2 · 동쪽 절반 = 샤워 부스 2 · 동쪽 벽 세면대 3 (12-01)"""
	box, place, put, ext = g["box"], g["place"], g["put"], g["ext"]
	color, CW, CH = g["make_color_mat"], g["CW"], g["CH"]
	Y0 = CW / 2
	X1 = X0 + W
	R1 = X0 + 200.0  # 화장실 칸 | 샤워 부스 경계
	plaster = color("M_HQ_Plaster", (0.80, 0.77, 0.70), 0.9)
	paint = color("M_HQ_WetPaint", (0.90, 0.89, 0.85), 0.6)
	tile = _tinted_surface("MI_HQ_TileMint", "Surfaces/clean_white_tiles/MI_clean_white_tiles", TILE_TINT) or paint
	tile_w = _tinted_surface("MI_HQ_TileWhite", "Surfaces/clean_white_tiles/MI_clean_white_tiles", (1.0, 1.0, 1.0)) or paint
	floor = unreal.load_asset("/Game/Ext/Surfaces/terrazzo_floor/MI_terrazzo_floor") or tile_w
	stall = color("M_HQ_Stall", STALL, 0.45)
	metal = color("M_HQ_StallMetal", METAL, 0.35)
	dark = color("M_HQ_Drain", (0.08, 0.08, 0.09), 0.5)
	frosted = _special_mat("M_HQ_Frosted", (0.92, 0.95, 0.97), 0.3, emissive=1.2)

	if make_door:  # 고퀄 한 칸: 복도 북쪽 벽 모듈 4번(x 800..1000) 자리 → 미닫이 문(한 짝 열어 둠). 칸 키트는 복도 칸이 문을 만듦
		eas.destroy_actors([a for a in _by("W_wall_wooden_modular_02_4")])
		g["sliding_door"]("Door_Wash", X0, X0 + 200, folder=F)
		box("Door_Wash_Lintel", X0, X0 + 200, CW / 2 - 0.5, CW / 2 + 16, 208, CH + 20, plaster, folder=F)  # 벽 면에 맞춤 · 명패는 hq_decor

	# 바닥·천장·바깥 벽(뒤 Y1 · 동 X1)
	box(f"Wash_Floor{sfx}", X0, X1, Y0, Y1, 0, 0.6, floor, folder=F)
	box(f"Wash_Ceil{sfx}", X0, X1, Y0, Y1, CH - 2, CH, paint, folder=F)
	box(f"Wash_BackOut{sfx}", X0 - 10, X1 + 12, Y1, Y1 + 12, 0, CH + 20, plaster, folder=F)
	# 동쪽 벽: 높은 젖빛 창(앞에서 130..330, z 190..260)
	if layout == "single":  # 1인 화장실(작은 칸): 동쪽 벽은 막힘(창 자리가 칸 밖)
		box(f"Wash_EastOut_S{sfx}", X1, X1 + 12, Y0, Y1, 0, CH + 20, plaster, folder=F)
	else:
		wa, wb = Y0 + 130, Y0 + 330
		for lb, y0, y1, z0, z1 in (("S", Y0, wa, 0, CH), ("N", wb, Y1, 0, CH), ("Lo", wa, wb, 0, 190), ("Hi", wa, wb, 260, CH)):
			box(f"Wash_EastOut_{lb}{sfx}", X1, X1 + 12, y0, y1, z0, z1 + (20 if z1 == CH else 0), plaster, folder=F)
		box(f"Wash_Window{sfx}", X1 + 4, X1 + 8, wa, wb, 190, 260, frosted, folder=F)
		box(f"Wash_WindowSill{sfx}", X1 - 6, X1 + 1, wa - 2, wb + 2, 186, 190, paint, folder=F)
	# 안쪽 벽: 타일 징두리(0..150) + 칠(150..CH). 서쪽(201호 벽 뒤)·동쪽·뒤쪽
	for lb, x0, x1, y0, y1 in (("W", X0 + 18, X0 + 20, Y0 + 8, Y1), ("E", X1 - 2, X1, Y0 + 8, Y1), ("B", X0 + 18, X1, Y1 - 2, Y1)):
		box(f"Wash_Tile_{lb}{sfx}", x0, x1, y0, y1, 0, 150, tile, folder=F)
		box(f"Wash_Paint_{lb}{sfx}", x0, x1, y0, y1, 150, CH, paint, folder=F)
	box(f"Wash_TileCap_E{sfx}", X1 - 4, X1, Y0 + 8, Y1, 149, 152, tile_w, folder=F)

	sh = ext("sf_shower_room_assets")
	# layout: "mixed" = 고퀄 한 칸(화장실 칸 2 + 샤워 부스 2 + 세면대 3) · "toilets" = 화장실·세면(칸 4 + 세면대 4, building-layout §19-3)
	#         · "showers" = 샤워실(부스 4 + 탈의 의자) — 사용자 12-01 "화장실에 변기 칸이 하나밖에 없는 건 이상하지 않나"
	if layout in ("mixed", "toilets"):
		sinks = (Y0 + 90, Y0 + 180, Y0 + 270) if layout == "mixed" else (Y0 + 75, Y0 + 155, Y0 + 235, Y0 + 315)
		# 동쪽 벽 세면대 + 거울 + 비누(+x를 보는 모델 → yaw 180)
		for i, y in enumerate(sinks):
			put(_pick(sh, SINK), X1 - 19, y, 0, 180, f"Wash_Sink_{i}{sfx}", folder=F)
			put(_pick(sh, MIRROR), X1 - 15, y, 142, 180, f"Wash_Mirror_{i}{sfx}", folder=F)
		put(_pick(sh, SOAP), X1 - 3, (sinks[1] + sinks[2]) / 2, 118, 180, f"Wash_Soap{sfx}", folder=F)
		put(_pick(sh, DRYER), X1 - 11, sinks[-1] + (90 if layout == "mixed" else 60), 135, 180, f"Wash_Dryer{sfx}", folder=F)
		if layout == "mixed":
			put(_pick(sh, BIN), X1 - 22, Y0 + 40, 0, 180, f"Wash_Bin{sfx}", folder=F)
		else:  # 세면대 4개면 동쪽 벽 앞쪽이 차서(세면대와 겹침·앞벽 박힘, 검사) 서쪽 벽 앞쪽 구석으로
			put(_pick(sh, BIN), X0 + 40, Y0 + 45, 0, 0, f"Wash_Bin{sfx}", folder=F)
		bucket = ext("industrial_interiorconstruction_equipment_bucket_plastic_white")
		if bucket:  # 청소 도구 자리
			put(bucket, X0 + 35, Y1 - 200 if layout == "mixed" else Y1 - 185, 0, 20, f"Wash_Bucket{sfx}", h=34, folder=F)

	def stalls(left0, right1, n, SY):
		"""화장실 칸 n개(뒤 벽에 나란히): 칸막이·앞판·문(첫 칸만 안쪽으로 열림) + 변기(+x 모델 → yaw -90 = -y를 봄)"""
		wst = (right1 - left0) / n
		dw = min(64.0, wst - 26.0)  # 문 폭
		edges = [left0 + wst * k for k in range(n + 1)]
		for k, x in enumerate(edges[1:]):
			box(f"Stall_{'Mid' if k < n - 1 else 'Side'}{(k if k < n - 1 else '') if n > 2 else ''}{sfx}", x - 1.5, x + 1.5, SY, Y1 - 2, 15, 205, stall, folder=F)
		toilet = [m for m in ext("sf_modern_bathroom") if m.get_name().startswith("Modern_Bathroom_Toilet_0")]
		roll = [m for m in ext("sf_modern_bathroom") if m.get_name().startswith("Modern_Bathroom_ToiletRoll_0")]
		for i in range(n):
			left, right = edges[i], edges[i + 1]
			hx = left + 8  # 문 경첩
			box(f"Stall_Front_{i}a{sfx}", left + (0 if i == 0 else 1.5), hx, SY - 1.5, SY + 1.5, 15, 205, stall, folder=F)
			if i == 0:  # 열린 문: 안쪽으로 70° 돌림
				half = dw / 2
				d = eas.spawn_actor_from_object(g["CUBE"], unreal.Vector(hx + half * 0.342, SY + half * 0.94, 110), unreal.Rotator(roll=0.0, pitch=0.0, yaw=70.0))
				d.set_actor_scale3d(unreal.Vector(dw / 100.0, 0.03, 1.90))
				d.static_mesh_component.set_material(0, stall)
				d.set_actor_label(f"Stall_Door_0{sfx}")
				d.set_folder_path(F)
			else:
				box(f"Stall_Door_{i}{sfx}", hx, hx + dw, SY - 1.5, SY + 1.5, 15, 205, stall, folder=F)
			box(f"Stall_Front_{i}b{sfx}", hx + dw, right - 1.5, SY - 1.5, SY + 1.5, 15, 205, stall, folder=F)
			box(f"Stall_Leg_{i}{sfx}", hx - 3, hx, SY - 3, SY + 3, 0, 15, metal, folder=F)
			# 변기: 흰 도기(Modern Bathroom) — 처음 쓴 샤워실 세트 변기는 검은 간이 변기(사용자 11-30)
			put(toilet or _pick(sh, TOILET), (left + right) / 2, Y1 - 31, 0, -90, f"Stall_Toilet_{i}{sfx}", folder=F)
			if roll:
				put(roll, right - 12, Y1 - 75, 62, 180, f"Stall_ToiletRoll_{i}{sfx}", folder=F)
		box(f"Stall_Top{sfx}", left0, right1 + 1.5, SY - 2, SY + 2, 205, 208, metal, folder=F)

	if layout == "mixed":  # 화장실 칸 2 (서쪽 절반, 뒤에서 160) — 칸 = 서쪽 벽 타일(X0+20)부터(처음 X0+2는 201호 벽 두께 안으로 들어가 막대처럼 비침)
		stalls(X0 + 20, R1, 2, Y1 - 160.0)
	elif layout == "toilets":  # 화장실 칸 4 (뒤 벽 전체, 깊이 150)
		stalls(X0 + 20, X1 - 2, 4, Y1 - 150.0)
	elif layout == "single":  # 1인 화장실(사용자 12-03 "남자 화장실 한 칸으로 작게"): 뒤 벽 변기 + 휴지 · 동쪽 벽 세면대·거울 · 뒤 구석 휴지통
		toilet = [m for m in ext("sf_modern_bathroom") if m.get_name().startswith("Modern_Bathroom_Toilet_0")]
		roll = [m for m in ext("sf_modern_bathroom") if m.get_name().startswith("Modern_Bathroom_ToiletRoll_0")]
		put(toilet or _pick(sh, TOILET), X0 + 75, Y1 - 31, 0, -90, f"Stall_Toilet_0{sfx}", folder=F)
		if roll:
			put(roll, X0 + 32, Y1 - 80, 62, 0, f"Stall_ToiletRoll_0{sfx}", folder=F)
		put(_pick(sh, SINK), X1 - 19, Y0 + 95, 0, 180, f"Wash_Sink_0{sfx}", folder=F)
		put(_pick(sh, MIRROR), X1 - 15, Y0 + 95, 142, 180, f"Wash_Mirror_0{sfx}", folder=F)
		put(_pick(sh, BIN), X1 - 22, Y1 - 30, 0, 180, f"Wash_Bin{sfx}", folder=F)

	booths = ()
	if layout in ("mixed", "showers"):
		# 샤워 부스: 타일 칸막이 + 커튼 + 샤워기 + 배수구 (mixed = 동쪽 절반 2개 · showers = 뒤 벽 전체 4개)
		BY0 = Y1 - 140.0
		b0 = R1 if layout == "mixed" else X0 + 20
		nb = 2 if layout == "mixed" else 4
		bw = (X1 - 2 - b0) / nb
		booths = tuple(b0 + bw * (k + 0.5) for k in range(nb))
		for k in range(1, nb):
			xm = b0 + bw * k
			box(f"Shower_Wall_Mid{'' if nb == 2 else k}{sfx}", xm - 2, xm + 2, BY0, Y1 - 2, 0, 200, tile_w, folder=F)
		box(f"Shower_Wall_W{sfx}", b0 + 1.5, b0 + 5, BY0, Y1 - 2, 0, 200, tile_w, folder=F)
		box(f"Shower_Curb{sfx}", b0 + 5, X1 - 2, BY0 - 4, BY0, 0, 8, tile_w, folder=F)
		box(f"Shower_Rail{sfx}", b0 + 5, X1 - 2, BY0 - 3, BY0 - 1, 200, 202, metal, folder=F)
		try:
			import hq_soft as soft  # 주름 커튼(pleats)
		except Exception as e:  # noqa: BLE001
			soft = None
			log(f"커튼 함수 못 불러옴: {e}")
		# 커튼: 면 천 표면(연분홍) + 큰 물결 2번. 처음(단색·물결 3~5번)은 좁은 판마다 명암이 갈려 골함석처럼 보임
		curtain = _tinted_surface("MI_HQ_ShowerFabric", "Surfaces/fabric_clothes_cotton_plain_weave_white/MI_fabric_clothes_cotton_plain_weave_white", (0.98, 0.90, 0.92), 60.0) or color("M_HQ_ShowerCurtain2", (0.93, 0.89, 0.90), 0.95)
		shower = [m for m in ext("sf_modern_bathroom") if m.get_name().startswith("Modern_Bathroom_Shower_0")]
		for i, x in enumerate(booths):
			if soft:  # 첫 부스는 커튼을 반쯤 걷어 둠
				soft.pleats(f"Shower_Curtain_{i}{sfx}", (x - 44 + (30 if i == 0 else 0), BY0 - 2), (x + 44, BY0 - 2), 40, 198, curtain, n=2, depth=5.0, step=1.5)
			if shower:
				put(shower, x, Y1 - 34, 0, -90, f"Shower_Head_{i}{sfx}", h=205, folder=F)
			dr = eas.spawn_actor_from_object(CYL, unreal.Vector(x, Y1 - 80, 0.7))
			dr.set_actor_scale3d(unreal.Vector(0.12, 0.12, 0.004))
			dr.static_mesh_component.set_material(0, dark)
			dr.set_actor_label(f"Shower_Drain_{i}{sfx}")
			dr.set_folder_path(F)
		if layout == "showers":  # 탈의 의자(긴 나무 의자) + 옷 선반 — 서쪽 벽
			wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood") or stall
			box(f"Shower_Bench{sfx}", X0 + 22, X0 + 62, Y0 + 60, Y0 + 300, 42, 46, wood, folder=F)
			for k, yb in enumerate((Y0 + 70, Y0 + 290)):
				box(f"Shower_BenchLeg_{k}{sfx}", X0 + 26, X0 + 58, yb - 2, yb + 2, 0, 42, wood, folder=F)
			box(f"Shower_Shelf{sfx}", X0 + 20, X0 + 50, Y0 + 60, Y0 + 300, 150, 153, wood, folder=F)
			# 탈의 공간(샤워 부스와 떨어진 앞쪽, 실제 공용 샤워실 후기 "옷 갈아입는 공간이 나뉘어 있으면 편함" 12-01):
			# 동쪽 벽 칸 선반 3열 × 2단 + 칸마다 세면도구 바구니(바구니는 [창작])
			cx0, cx1, cy0, cy1 = X1 - 42, X1 - 2, Y0 + 70, Y0 + 310
			for k in range(4):  # 세로 칸막이
				yy = cy0 + (cy1 - cy0) * k / 3
				box(f"Shower_Cubby_V{k}{sfx}", cx0, cx1, yy - 1, yy + 1, 0, 96, wood, folder=F)
			for k, zz in enumerate((0, 46, 92)):  # 바닥판·가운데·윗판
				box(f"Shower_Cubby_H{k}{sfx}", cx0, cx1, cy0 - 1, cy1 + 1, zz, zz + 3, wood, folder=F)
			basket = ext("wicker_basket_01")
			if basket:
				for k in range(6):
					yy = cy0 + (cy1 - cy0) * ((k % 3) + 0.5) / 3
					zz = 3 if k < 3 else 49
					ba = put(basket, (cx0 + cx1) / 2, yy, zz, 90 + 7 * k, f"Shower_Basket_{k}{sfx}", h=24, folder=F)
					if ba:  # 칸(깊이 40 · 폭 80)보다 커서 벽·옆 바구니에 박혔음(검사) → 칸 안쪽에 맞게 고르게 줄임
						o, e = ba[0].get_actor_bounds(False)
						k2 = min(1.0, (cx1 - cx0 - 8) / max(1.0, 2 * e.x), ((cy1 - cy0) / 3 - 10) / max(1.0, 2 * e.y))
						for a in ba:
							a.set_actor_scale3d(a.get_actor_scale3d() * k2)
						o2, e2 = ba[0].get_actor_bounds(False)
						for a in ba:
							a.set_actor_location(a.get_actor_location() + unreal.Vector((cx0 + cx1) / 2 - o2.x, yy - o2.y, zz - (o2.z - e2.z)), False, False)
	dy = (Y0 + Y1) / 2 if layout == "single" else Y0 + 327
	box(f"Wash_Drain{sfx}", X0 + W / 2, X0 + W / 2 + 14, dy - 7, dy + 7, 0.6, 0.9, dark, folder=F)

	# 빛: 천장 형광등 2 + 젖빛 창
	fl = ext("fluorescent_ceiling_lamp")
	fl = [m for m in fl if "vgyidebaw" in m.get_path_name()] or fl[:1]
	for i, y in enumerate(((Y0 + Y1) / 2,) if layout == "single" else (Y0 + 180, Y1 - 160)):
		fx = place(fl, X0 + W / 2, y, CH - 2, 90, f"Wash_Fluo_{i}{sfx}", folder=F)
		for a in fx:
			a.static_mesh_component.set_cast_shadow(False)
		import hq_lighting
		hq_lighting.fluo_tubes(fx, f"Wash_Fluo_{i}{sfx}", F)
		_light(f"Wash_Light_{i}{sfx}", X0 + W / 2, y, CH - 20, 110, 30, 9.0)
	for i, x in enumerate(booths):
		pl = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, Y1 - 65, 230))
		pl.set_actor_label(f"Shower_Light_{i}{sfx}")
		pl.set_folder_path("HQ/Light")
		c = pl.point_light_component
		c.set_intensity(6.0)
		c.set_attenuation_radius(160.0)
		c.set_cast_shadows(False)
		c.set_light_color(unreal.LinearColor(1.0, 0.95, 0.88, 1.0))
	log(f"세면·샤워·화장실 칸{sfx}({layout}) x {X0:.0f}..{X1:.0f}")


# ---------------------------------------------------------------- 2) 현관 홀
def entrance(g):
	box, place, put, ext, color = g["box"], g["place"], g["put"], g["ext"], g["make_color_mat"]
	CW, CH = g["CW"], g["CH"]
	X0, X1, Y0, Y1 = -500.0, 0.0, -250.0, 250.0
	STEP_X = -330.0  # 신발 벗는 턱(바깥쪽 = 10 cm 낮음). 처음 15 cm는 바깥 잔디 땅(위 -12)보다 낮아 잔디가 덮음
	LOW = -10.0
	F = "HQ/Entrance"
	plaster = color("M_HQ_Plaster", (0.80, 0.77, 0.70), 0.9)
	paint = color("M_HQ_WetPaint", (0.90, 0.89, 0.85), 0.6)
	nim = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood")
	wood = nim or color("M_HQ_LightWood", (0.62, 0.48, 0.32), 0.6)
	floor_in = unreal.load_asset("/Game/Ext/Surfaces/terrazzo_floor/MI_terrazzo_floor") or paint
	floor_out = _tinted_surface("MI_HQ_EntryTile", "Surfaces/terrazzo_tiles/MI_terrazzo_tiles", (0.62, 0.62, 0.64)) or floor_in
	metal = color("M_HQ_DoorMetal", (0.18, 0.19, 0.20), 0.35)
	glass = _special_mat("M_HQ_Glass", (0.75, 0.85, 0.90), 0.05, opacity=0.18)
	mailbox = color("M_HQ_Mailbox", MAILBOX, 0.4)
	slot = color("M_HQ_Drain", (0.08, 0.08, 0.09), 0.5)
	paper = color("M_HQ_Paper", (0.93, 0.92, 0.88), 0.9)
	cork = color("M_HQ_Cork", (0.62, 0.46, 0.30), 0.9)
	mat = color("M_HQ_EntryMat", (0.22, 0.23, 0.25), 0.95)

	# 복도 서쪽 끝 창·벽 모듈 걷어냄(x≈0)
	eas.destroy_actors([a for a in _by("End_") if abs(a.get_actor_location().x) < 40])
	# 바닥: 안쪽(마루 높이) · 바깥쪽 턱 아래(타일) · 턱 앞면
	box("Entry_Floor_In", STEP_X, X1, Y0, Y1, -1, 0.3, floor_in, folder=F)
	box("Entry_Floor_Out", X0, STEP_X, Y0, Y1, LOW - 1, LOW, floor_out, folder=F)
	box("Entry_Step", STEP_X - 2, STEP_X + 3, Y0, Y1, LOW, 0.3, wood, folder=F)
	# 천장·지붕
	box("Entry_Ceil", X0, X1, Y0, Y1, CH - 2, CH, paint, folder=F)
	box("Entry_Roof", X0 - 20, -200, Y0 - 20, Y1 + 20, CH + 20, CH + 40, plaster, folder=F)
	# 벽: 남·북(징두리 나무 0..100 + 칠), 복도와 만나는 모서리(x 0, |y| 120..250)
	for lb, y0, y1 in (("N", Y1, Y1 + 12), ("S", Y0 - 12, Y0)):
		box(f"Entry_Wall_{lb}", X0 - 12, X1, y0, y1, -40, CH + 20, plaster, folder=F)
		yi = y0 if lb == "N" else y1
		box(f"Entry_Wain_{lb}", X0, X1, yi - 1 if lb == "N" else yi, yi if lb == "N" else yi + 1, LOW, 100, wood, folder=F)
	for lb, y0, y1 in (("N", CW / 2, Y1), ("S", Y0, -CW / 2)):
		box(f"Entry_Corner_{lb}", X1 - 10, X1 + 8, y0, y1, 0, CH + 20, plaster, folder=F)
	# 서쪽 = 바깥 유리문(가운데 y -90..90, 높이 220) + 위 유리 + 양옆 벽
	for lb, y0, y1 in (("N", 90, Y1), ("S", Y0, -90)):
		box(f"Entry_WestWall_{lb}", X0 - 12, X0, y0, y1, -40, CH + 20, plaster, folder=F)
	box("Entry_WestTop", X0 - 12, X0, -90, 90, 245, CH + 20, plaster, folder=F)
	for lb, y0, y1, z0, z1 in (("L", -90, -84, LOW, 245), ("R", 84, 90, LOW, 245), ("M", -2, 2, LOW, 220), ("T", -90, 90, 220, 226), ("B", -90, 90, LOW, LOW + 6), ("Top", -90, 90, 240, 245)):
		box(f"Entry_DoorFrame_{lb}", X0 - 8, X0 - 2, y0, y1, z0, z1, metal, folder=F)
	for lb, y0, y1, z0, z1 in (("L", -84, -2, LOW + 6, 220), ("R", 2, 84, LOW + 6, 220), ("T", -84, 84, 226, 240)):
		box(f"Entry_Glass_{lb}", X0 - 6, X0 - 4, y0, y1, z0, z1, glass, folder=F)
	for lb, y in (("L", -12), ("R", 12)):
		box(f"Entry_Handle_{lb}", X0 - 4, X0 - 1, y - 1, y + 1, 90, 130, metal, folder=F)  # 유리(X0-6..-4)에 붙임 — 처음엔 4 cm 떠 있었음(audit)
	box("Entry_Mat", X0 + 10, X0 + 110, -60, 60, LOW, LOW + 1, mat, folder=F)

	# 신발장(북쪽 벽, 앞 = -y): 9칸 × 4단, 칸마다 이름표 [방 번호 칸 — building-layout §19-2]
	# 신발장: 턱 위 실내 쪽(바닥 0)에 — 처음엔 턱 아래·위에 걸쳐 아래칸이 바닥에 묻힘(사용자 11-30)
	SX0, SX1, SD = -322.0, -34.0, 34.0
	SB = 0.3
	sy1 = Y1
	sy0 = sy1 - SD
	cols, rows, H = 8, 4, 172.0
	cw, rh = (SX1 - SX0) / cols, H / rows
	box("Shoe_Back", SX0, SX1, sy1 - 2, sy1, SB, H + SB, wood, folder=F)
	box("Shoe_Top", SX0 - 2, SX1 + 2, sy0 - 2, sy1, H + SB, H + SB + 3, wood, folder=F)
	for r in range(rows + 1):
		box(f"Shoe_Shelf_{r}", SX0, SX1, sy0, sy1, SB + r * rh - 1.2, SB + r * rh + 1.2, wood, folder=F)
	for c in range(cols + 1):
		box(f"Shoe_Div_{c}", SX0 + c * cw - 1.0, SX0 + c * cw + 1.0, sy0, sy1, SB, H + SB, wood, folder=F)
	for r in range(rows):
		for c in range(cols):
			x = SX0 + (c + 0.5) * cw
			tag = box(f"Shoe_Tag_{r}_{c}", x - 7, x + 7, sy0 - 0.6, sy0, SB + (r + 1) * rh - 7, SB + (r + 1) * rh - 2, paper, folder=F)
			tag.static_mesh_component.set_cast_shadow(False)  # 그림자가 칸 안쪽에 검은 네모로 떨어졌음(사용자 11-30)
	slip = ext("sf_fuzzy_slippers")
	for i, (r, c) in enumerate(((0, 1), (1, 4), (2, 6), (0, 6))):  # 실내화 몇 켤레
		if slip:
			put(slip, SX0 + (c + 0.5) * cw, sy1 - SD / 2, SB + r * rh + 1.2, 90, f"Shoe_Slippers_{i}", h=9, folder=F)
	boots = ext("rubber_boots")
	if boots:
		put(boots, STEP_X - 45, 150, LOW, 200, "Entry_WetBoots", folder=F)  # 젖은 신발 한 켤레(점검 1 · 수칙 단서 자리)

	# 우편함(남쪽 벽, 앞 = +y): 7칸 × 4단 금속 상자 + 투입구·번호표
	MX0, MZ0, mw, mh, md = -440.0, 95.0, 30.0, 26.0, 28.0
	box("Mail_Body", MX0, MX0 + 7 * mw, Y0, Y0 + md, MZ0, MZ0 + 4 * mh, mailbox, folder=F)
	for r in range(4):
		for c in range(7):
			x = MX0 + (c + 0.5) * mw
			z = MZ0 + (r + 0.5) * mh
			box(f"Mail_Slot_{r}_{c}", x - 9, x + 9, Y0 + md, Y0 + md + 0.5, z + 4, z + 6, slot, folder=F)
			box(f"Mail_Tag_{r}_{c}", x - 5, x + 5, Y0 + md, Y0 + md + 0.4, z - 7, z - 3, paper, folder=F)
	for c in range(8):
		box(f"Mail_Seam_{c}", MX0 + c * mw - 0.4, MX0 + c * mw + 0.4, Y0 + md, Y0 + md + 0.6, MZ0, MZ0 + 4 * mh, slot, folder=F)

	# 게시판(남쪽 벽, 우편함 옆): 코르크 + 나무 틀 + 공지·쪽지
	BX0, BX1, BZ0, BZ1 = -170.0, -30.0, 105.0, 200.0
	box("Board_Frame", BX0 - 3, BX1 + 3, Y0, Y0 + 3, BZ0 - 3, BZ1 + 3, wood, folder=F)
	box("Board_Cork", BX0, BX1, Y0 + 3, Y0 + 4, BZ0, BZ1, cork, folder=F)
	notes = ((-160, 175, 30, 22, paper), (-125, 182, 22, 16, color("M_HQ_NotePink", (0.93, 0.74, 0.76), 0.9)),
		(-95, 170, 26, 34, paper), (-60, 180, 20, 20, color("M_HQ_NoteYellow", (0.95, 0.88, 0.55), 0.9)),
		(-150, 130, 24, 30, paper), (-110, 135, 34, 24, color("M_HQ_NoteMint", (0.70, 0.88, 0.80), 0.9)), (-65, 128, 24, 18, paper))
	for i, (x, z, w, h, m) in enumerate(notes):
		box(f"Board_Note_{i}", x - w / 2, x + w / 2, Y0 + 4, Y0 + 4.5, z - h / 2, z + h / 2, m, folder=F)

	# 우산꽂이 · 벽시계 · 빛
	fur = "/Game/JapaneseFurniture_Modern/Assets"
	um = unreal.load_asset(f"{fur}/Props/SM_UmbrellaStand")
	if um:
		place(um, X0 + 30, -150, LOW, 0, "Entry_Umbrella", folder=F)
	clock = ext("wall_clock")
	if clock:
		place(clock, X0 + 4, 0, 265, 90, "Entry_Clock", folder=F)
	fl = ext("fluorescent_ceiling_lamp")
	fl = [m for m in fl if "vgyidebaw" in m.get_path_name()] or fl[:1]
	for i, x in enumerate((-380, -130)):
		fx = place(fl, x, 0, CH - 2, 0, f"Entry_Fluo_{i}", folder=F)
		for a in fx:
			a.static_mesh_component.set_cast_shadow(False)
		import hq_lighting
		hq_lighting.fluo_tubes(fx, f"Entry_Fluo_{i}", F)
		_light(f"Entry_Light_{i}", x, 0, CH - 20, 115, 30, 10.0)
	log("현관 홀")


def build(g):
	washroom(g)
	entrance(g)
