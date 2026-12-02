"""1층 가전·소품 외부 모델(사용자 12-02 "추천 5개 받기" — docs/plan/model-wishlist-20261202.md, 크레딧 docs/CREDITS.md).
모델은 /Game/Ext/Models/<이름>(git 제외 — 받는 법 docs/plan/hq-slice-assets.md §7). 없으면 함수가 []를 돌려주고, 부르는 쪽이 예전 직접 만든 물건을 놓음.
조각별로 따로 세워 본 결과(Dev_Lineup, 12-02):
  sf_vending   앞 = +X · 85 × 125 × 189 cm · Object_16 = 콘크리트 받침판 · Object_22 = 위로 솟은 간판 → 둘 다 뺌(앞면 위 띠에도 같은 지명 글씨가 그림으로 있음) · 유리·병만 반투명(원래 그럼) · 음료 견본·옆 간판에 실제 상표 → 다시 칠하기 [확인 필요]
  sf_microwave 앞 = +X · 문이 52° 열린 채 들어 있음 → 문 조각(…5982…)을 경첩(문 경계의 x 최소·y 최대)으로 돌려 닫음
  sf_washer    앞 = −X · 원래 약 2.1배(높이 179) → 높이로 맞춤 · 뒤에 호스
  sf_washer·sf_microwave 재질이 glb에서 통째로 반투명(BLEND)이라 뒤가 비쳤음 → 불투명 + 양면(opaque_fix)
  sf_boxes     상자 11개가 한 장면 원점을 같이 씀 → 상자마다 따로 put
2차(12-02 사용자 "무료 모델 먼저 찾기 · 상품 묶음 포함" — 키오스크는 뺌):
  sf_topwasher  앞(다이얼) = +Y · 한 덩어리 50 × 53 × 85 → 높이 100
  sf_icefreezer 유리 미닫이 아이스크림 냉동고 · 긴 쪽 = Y · 앞 = +X 긴 면(뒤 긴 면은 검정 — 처음 매점에서 뒤가 손님 쪽이었음) · Object_37 = 앞면 7up 그림판(실제 상표) → 뺌 · Object_38·41~47 = 같이 든 사람 모형 → 뺌
                · 유리 뚜껑(Object_17)만 반투명(원래 그럼) · 앞면 "ICE Chest MrdT" 글씨는 제작자 이름(상표 아님)
  sf_purifier   스탠드 정수기 앞(꼭지) = +Y · 100배 단위 · 몸통 파란 대리석 무늬 → 은회색으로 다시 칠함(tools/look/ext_retex.py)
  상품(앞 = −Y): sf_snackbags 봉지 3(상표 없이 "snack") · sf_drinkcartons 팩 6 · sf_cupnoodle 컵 3(그림 없는 흰 컵 → 몸통을 우리 색으로)
                · sf_storegoods 14(가짜 상표 · 0.01배 = 실제 크기, 포도주병은 기숙사 매점에 안 맞아 뺌) · sf_fruitmilk 단지 우유 묶음(한 덩어리)
"""
import math
import random

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

_FIXED = set()
OPAQUE = ("/Game/Ext/Models/sf_microwave/sf_microwave/Materials/MicrowaveOven",
	"/Game/Ext/Models/sf_washer/sf_washer/Materials/washing_machine")


def log(msg):
	unreal.log(f"[DormExtProps] {msg}")


def _have(g, name):
	return eal.does_directory_exist(f"/Game/Ext/Models/{name}") and bool(g["ext"](name))


def opaque_fix(paths=None):
	"""반투명으로 들어온 통짜 재질 → 불투명 + 양면(한 번 짓는 동안 한 번). 면이 뒤집혀 까맣게 보이는 재질도 양면으로 고침"""
	for p in (paths or OPAQUE):
		if p in _FIXED or not eal.does_asset_exist(p):
			continue
		m = unreal.load_asset(p)
		o = m.get_editor_property("base_property_overrides")
		o.set_editor_property("override_blend_mode", True)
		o.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
		o.set_editor_property("override_two_sided", True)
		o.set_editor_property("two_sided", True)
		m.set_editor_property("base_property_overrides", o)
		mel.update_material_instance(m)
		eal.save_loaded_asset(m)
		_FIXED.add(p)


def _bounds(acts):
	lo, hi = [1e9] * 3, [-1e9] * 3
	for a in acts:
		o, e = a.get_actor_bounds(False)
		for i, (c, h) in enumerate(((o.x, e.x), (o.y, e.y), (o.z, e.z))):
			lo[i] = min(lo[i], c - h)
			hi[i] = max(hi[i], c + h)
	return lo, hi


def _move(acts, dx, dy, dz=0.0):
	for a in acts:
		a.set_actor_location(a.get_actor_location() + unreal.Vector(dx, dy, dz), False, False)


def _spin(acts, cx, cy, yaw):
	r_ = math.radians(yaw)
	for a in acts:
		l = a.get_actor_location()
		dx, dy = l.x - cx, l.y - cy
		a.set_actor_location(unreal.Vector(cx + dx * math.cos(r_) - dy * math.sin(r_), cy + dx * math.sin(r_) + dy * math.cos(r_), l.z), False, False)
		r = a.get_actor_rotation()
		a.set_actor_rotation(unreal.Rotator(roll=r.roll, pitch=r.pitch, yaw=r.yaw + yaw), False)


def _fit(acts, x0, x1, cy, z0):
	"""묶음을 x0..x1(앞뒤 가운데)·가운데 y = cy·바닥 = z0에 맞춤"""
	lo, hi = _bounds(acts)
	_move(acts, (x0 + x1) / 2 - (lo[0] + hi[0]) / 2, cy - (lo[1] + hi[1]) / 2, z0 - lo[2])


def microwave(g, label, back_x, my, z0, F, s=1.1):
	"""전자레인지: 뒤 = back_x, 앞 = +x, 가운데 y = my, 바닥 = z0. 문을 닫아 놓음. 모델 없으면 []"""
	if not _have(g, "sf_microwave"):
		return []
	opaque_fix()
	acts = g["put"](g["ext"]("sf_microwave"), back_x + 20, my, z0, 0, f"Lounge_{label}_MicroM", s=s, folder=F)
	door = [a for a in acts if "5982" in a.static_mesh_component.static_mesh.get_name()]
	if door:  # 문: 열린 각 = 경계 대각선(경첩 = x 최소·y 최대 모서리 → 끝 = x 최대·y 최소), 그만큼 반대로 돌려 닫음
		lo, hi = _bounds(door)
		ang = math.degrees(math.atan2(hi[0] - lo[0], hi[1] - lo[1]))
		_spin(door, lo[0], hi[1], -ang)
	body = [a for a in acts if a not in door]
	lo, hi = _bounds(body)
	_move(acts, back_x - lo[0], my - (lo[1] + hi[1]) / 2, z0 - lo[2])
	return acts


def vending(g, label, back_x, cy, F, h=182.0):
	"""음료 자판기(빨간 일본식): 뒤 = back_x, 앞 = +x, 가운데 y = cy. 콘크리트 받침판은 뺌. 모델 없으면 []"""
	if not _have(g, "sf_vending"):
		return []
	ms = [m for m in g["ext"]("sf_vending") if m.get_name() not in ("Object_16", "Object_22")]  # 16 = 콘크리트 받침판 · 22 = 위 간판("Welcome to Ueno" — 실제 지명)
	acts = g["put"](ms, back_x + 45, cy, 0, 0, f"{label}_VendingM", h=h, folder=F)
	lo, hi = _bounds(acts)
	_move(acts, back_x - lo[0], 0)
	return acts


def washer(g, lbl, back_x, cy, z0, F, h=85.0):
	"""드럼 세탁기(낡은 것): 뒤 = +x(back_x, 벽), 앞 = −x, 가운데 y = cy, 바닥 = z0, 높이 h. 모델 없으면 []
	(처음엔 앞 기준으로 두어 깊이 93 cm 모델이 벽에 18 cm 박혔음 — 검사 12-02)"""
	if not _have(g, "sf_washer"):
		return []
	opaque_fix()
	acts = g["put"](g["ext"]("sf_washer"), back_x - 50, cy, z0, 0, lbl, h=h, folder=F)
	lo, hi = _bounds(acts)
	_move(acts, back_x - hi[0], 0)
	return acts


def close_panel_door(acts, back_x):
	"""전기 함(sf_electrical_panel): 문(Object_5)이 90° 열린 채로 들어 있고 몸통(Object_7)은 깊이 9.5 cm →
	문을 경첩(몸통 앞면 모서리)에서 닫고, 몸통 뒤를 벽 면(back_x, 벽 = −x 쪽)에 붙임(처음엔 몸통이 벽 속, 문만 튀어나옴 — 사용자 12-02)"""
	door = [a for a in acts if a.static_mesh_component.static_mesh.get_name() == "Object_5"]
	body = [a for a in acts if a.static_mesh_component.static_mesh.get_name() == "Object_7"]
	if not door or not body:
		return False
	(blo, bhi), (dlo, dhi) = _bounds(body), _bounds(door)
	bc = [(blo[i] + bhi[i]) / 2 for i in range(3)]
	ax = 0 if (dhi[0] - dlo[0]) > (dhi[1] - dlo[1]) else 1  # 문 긴 축(열린 문이 튀어나온 쪽)
	ox = 1 - ax
	near = dlo[ax] if abs(dlo[ax] - bc[ax]) < abs(dhi[ax] - bc[ax]) else dhi[ax]
	out = 1.0 if near == dlo[ax] else -1.0  # 문이 몸통에서 뻗어 나간 방향
	h = [0.0, 0.0]
	h[ax], h[ox] = near, (dlo[ox] + dhi[ox]) / 2
	best = None
	for th in (90.0, -90.0):
		r = math.radians(th)
		c = [(dlo[0] + dhi[0]) / 2 - h[0], (dlo[1] + dhi[1]) / 2 - h[1]]
		nc = (h[0] + c[0] * math.cos(r) - c[1] * math.sin(r), h[1] + c[0] * math.sin(r) + c[1] * math.cos(r))
		d = (nc[0] - bc[0]) ** 2 + (nc[1] - bc[1]) ** 2
		if best is None or d < best[0]:
			best = (d, th)
	th = best[1]
	r = math.radians(th)
	for a in door:
		p = a.get_actor_location()
		dx, dy = p.x - h[0], p.y - h[1]
		a.set_actor_location(unreal.Vector(h[0] + dx * math.cos(r) - dy * math.sin(r), h[1] + dx * math.sin(r) + dy * math.cos(r), p.z), False, False)
		rr = a.get_actor_rotation()
		a.set_actor_rotation(unreal.Rotator(roll=rr.roll, pitch=rr.pitch, yaw=rr.yaw + th), False)
	push = [0.0, 0.0]
	push[ax] = out * 1.2  # 닫힌 문을 몸통 앞면 밖으로(반쯤 몸통에 묻혔음)
	_move(door, push[0], push[1])
	lo, hi = _bounds(acts)
	_move(acts, back_x - lo[0], 0)
	return True


_BOX_SIZES = {}


def parcel(g, lbl, x0, x1, y0, y1, z, hmax, F, rng):
	"""택배 상자 한 개를 x0..x1 · y0..y1 · 높이 hmax 안에 맞춰(배율 하나) 놓음. 모델 없으면 None"""
	if not _have(g, "sf_boxes"):
		return None
	ms = g["ext"]("sf_boxes")
	m = ms[rng.randrange(len(ms))]
	yaw = rng.choice((0.0, 90.0, 180.0, 270.0))
	a = g["put"]([m], (x0 + x1) / 2, (y0 + y1) / 2, z, yaw, lbl, folder=F)
	lo, hi = _bounds(a)
	k = min((x1 - x0) / max(hi[0] - lo[0], 1), (y1 - y0) / max(hi[1] - lo[1], 1), hmax / max(hi[2] - lo[2], 1), 1.3)
	for x in a:
		x.set_actor_scale3d(unreal.Vector(k, k, k))
	_fit(a, x0, x1, (y0 + y1) / 2, z)
	_spin(a, (x0 + x1) / 2, (y0 + y1) / 2, rng.uniform(-6, 6))
	return a


BOTTLES = ("bleach_bottle", "multi_cleaner_bottle", "plastic_bottle_gallon", "bleach_bottle")


def bottle(g, lbl, k, cx, cy, z, yaw, F):
	"""세제·표백제 통(Poly Haven CC0). 모델 없으면 None"""
	nm = BOTTLES[k % len(BOTTLES)]
	if not _have(g, nm):
		return None
	return g["put"](g["ext"](nm), cx, cy, z, yaw, lbl, folder=F)


def topwasher(g, lbl, cx, back_y, F, h=100.0):
	"""통돌이(위 뚜껑 + 뒤 다이얼 판): 등 = back_y(+y 벽), 앞 = −y, 가운데 x = cx. 모델 없으면 []"""
	if not _have(g, "sf_topwasher"):
		return []
	acts = g["put"](g["ext"]("sf_topwasher"), cx, back_y - 35, 0, 180, lbl, h=h, folder=F)
	lo, hi = _bounds(acts)
	_move(acts, 0, back_y - hi[1])
	return acts


FREEZER_SKIP = ("Object_37", "Object_38", "Object_41", "Object_42", "Object_43", "Object_44", "Object_45", "Object_46", "Object_47")


def icefreezer(g, label, x0, x1, y0, y1, F, h=86.0, front="-y"):
	"""유리 뚜껑 아이스크림 냉동고를 x0..x1 · y0..y1 · 높이 h에 꽉 맞춤(축마다 배율 — 원래 작은 냉동고라 길게 늘임). front = 손님 쪽("-y" 등).
	돌려주는 것: (액터들, 안쪽 통 경계 (lo, hi)) — 아이스크림 쌓을 자리. 모델 없으면 ([], None)"""
	if not _have(g, "sf_icefreezer"):
		return [], None
	ms = [m for m in g["ext"]("sf_icefreezer") if m.get_name() not in FREEZER_SKIP]
	yaw = {"+x": 0.0, "+y": 90.0, "-x": 180.0, "-y": -90.0}[front]  # 모델 앞(긴 면, 7up 그림판 쪽) = +X · 뒤 긴 면은 검정
	long_x = front in ("+y", "-y")
	# 몸통(Object_8)은 짙은 파랑 → 옅은 하늘빛 흰색으로(빨간 틀은 그대로, 12-02)
	for m in ms:
		if m.get_name() == "Object_8":
			for sm in m.static_materials:
				mi = sm.material_interface
				if isinstance(mi, unreal.MaterialInstanceConstant):
					mel.set_material_instance_vector_parameter_value(mi, "DiffuseFactor", unreal.LinearColor(0.72, 0.80, 0.88, 1.0))
					eal.save_loaded_asset(mi)
	acts = g["put"](ms, (x0 + x1) / 2, (y0 + y1) / 2, 0, yaw, f"{label}_FreezerM", folder=F)
	lo, hi = _bounds(acts)
	kx, ky, kz = (x1 - x0) / (hi[0] - lo[0]), (y1 - y0) / (hi[1] - lo[1]), h / (hi[2] - lo[2])
	sc = unreal.Vector(ky, kx, kz) if long_x else unreal.Vector(kx, ky, kz)  # 배율은 모델 축 기준(90° 돌리면 x·y가 바뀜)
	for a in acts:
		a.set_actor_scale3d(sc)
	_fit(acts, x0, x1, (y0 + y1) / 2, 0)
	# 긴 두 면에 우리 판을 0.4 cm 밖에 덧댐(흰 판 + 파란 띠 — 한국 매점 냉동고 느낌).
	# 주의(12-02): 씬 캡처 찍기(DORM_SHOT_MODE=capture)에선 이 면이 새까맣게 나오지만 편집기 화면(viewport)·게임에선 멀쩡함 — 캡처 쪽 Lumen 문제
	bod = [a for a in acts if a.static_mesh_component.static_mesh.get_name() == "Object_8"]
	if bod:
		bl, bh = _bounds(bod)
		skin = g["make_color_mat"]("M_F1_FreezerSkin", (0.80, 0.84, 0.88), 0.4)
		band = g["make_color_mat"]("M_F1_FreezerBand", (0.10, 0.35, 0.75), 0.4)
		za, zb = bl[2] + 1, bh[2] - 1
		for k, side in enumerate((0, 1)):
			if long_x:
				yy = (bl[1] - 0.4, bl[1] + 0.2) if side == 0 else (bh[1] - 0.2, bh[1] + 0.4)
				xs, ys = (bl[0] + 1, bh[0] - 1), yy
			else:
				xx = (bl[0] - 0.4, bl[0] + 0.2) if side == 0 else (bh[0] - 0.2, bh[0] + 0.4)
				xs, ys = xx, (bl[1] + 1, bh[1] - 1)
			g["box"](f"{label}_FreezerSkin{k}", xs[0], xs[1], ys[0], ys[1], za, zb, skin, F)
			o = -0.2 if side == 0 else 0.2  # 띠는 판보다 0.2 cm 더 밖
			if long_x:
				g["box"](f"{label}_FreezerBand{k}", xs[0], xs[1], ys[0] + o, ys[1] + o, za + (zb - za) * 0.55, za + (zb - za) * 0.75, band, F)
			else:
				g["box"](f"{label}_FreezerBand{k}", xs[0] + o, xs[1] + o, ys[0], ys[1], za + (zb - za) * 0.55, za + (zb - za) * 0.75, band, F)
	inner = [a for a in acts if a.static_mesh_component.static_mesh.get_name() == "Object_7"]
	return acts, (_bounds(inner) if inner else None)


# ---------------- 매대 상품 ----------------
_POOL = {}
CUP_COLS = ((0.80, 0.10, 0.08), (0.95, 0.55, 0.10), (0.92, 0.82, 0.25), (0.20, 0.30, 0.65))


def _mesh_dims(ms, s):
	lo, hi = [1e9] * 3, [-1e9] * 3
	for m in ms:
		b = m.get_bounding_box()
		for i, (a, c) in enumerate(((b.min.x, b.max.x), (b.min.y, b.max.y), (b.min.z, b.max.z))):
			lo[i] = min(lo[i], a)
			hi[i] = max(hi[i], c)
	return [(hi[i] - lo[i]) * s for i in range(3)]


def _pool(g):
	"""상품 종류별 목록: 이름 → [(메시들, 배율, 폭 x, 깊이 y, 높이 z, 컵?)] (모두 앞 = −Y)"""
	if _POOL:
		return _POOL
	def add(cat, ms, s, cup=False):
		if ms:
			w, d, hh = _mesh_dims(ms, s)
			_POOL.setdefault(cat, []).append((ms, s, w, d, hh, cup))
	if _have(g, "sf_snackbags"):
		for m in g["ext"]("sf_snackbags"):
			add("snack", [m], 26.0 / 165.0)
	if _have(g, "sf_drinkcartons"):
		for m in g["ext"]("sf_drinkcartons"):
			add("drink", [m], 11.0 / 330.0)
	if _have(g, "sf_cupnoodle"):
		cm = {m.get_name(): m for m in g["ext"]("sf_cupnoodle")}
		for body, lid in (("Object_4", "Object_6"), ("Object_8", "Object_10"), ("Object_12", "Object_14")):
			if body in cm and lid in cm:
				add("cup", [cm[body], cm[lid]], 1.3, cup=True)
	if _have(g, "sf_storegoods"):
		for m in g["ext"]("sf_storegoods"):
			if not m.get_name().startswith("Wine"):
				add("grocery", [m], 0.008)
	return _POOL


def have_goods(g):
	return bool(_pool(g))


def shelf_goods(g, label, n, along, s0, s1, front, outward, z, zmax, dmax, cats, rng, F):
	"""판 하나(긴 축 s0..s1, 앞 가장자리 짧은 축 좌표 = front, 바깥 방향 outward = ±1)에 실제 상품을 앞 가장자리에 줄지어 놓음.
	같은 상품을 2~5개씩 나란히(실제 진열 '페이스'). 높이 zmax·깊이 dmax를 넘는 것은 안 고름. 돌려줌: 다음 번호"""
	pool = [e for c in cats for e in _pool(g).get(c, []) if e[4] <= zmax and e[3] <= dmax]
	if not pool:
		return n
	yaw = (180.0 if outward > 0 else 0.0) if along == "x" else (90.0 if outward > 0 else -90.0)
	s = s0 + 1.5
	while True:
		ms, sc, w, d, hh, cup = pool[rng.randrange(len(pool))]
		col = CUP_COLS[rng.randrange(len(CUP_COLS))] if cup else None
		for _ in range(rng.randint(2, 5)):
			if s + w > s1 - 1.0:
				return n
			t = front - outward * (d / 2 + 1.5)
			x, y = (s + w / 2, t) if along == "x" else (t, s + w / 2)
			acts = g["put"](ms, x, y, z, yaw, f"{label}_Goods{n}", s=sc, folder=F)
			if cup and acts:  # 그림 없는 흰 컵 → 몸통만 우리 색(뚜껑은 흰색 그대로)
				acts[0].static_mesh_component.set_material(0, g["make_color_mat"](f"M_F1_Cup{CUP_COLS.index(col)}", col, 0.45))
			n += 1
			s += w + 0.4
		s += rng.uniform(0.5, 2.0)


def fruitmilk(g, lbl, x0, x1, cy, z, F, h=13.0):
	"""단지 우유 묶음(한 덩어리 모델)을 x0..x1에 줄지어, 앞 = +y(열린 냉장 진열장 안쪽 칸). 모델 없으면 0"""
	if not _have(g, "sf_fruitmilk"):
		return 0
	ms = g["ext"]("sf_fruitmilk")
	w = _mesh_dims(ms, 1.0)
	w = w[0] * h / w[2]
	n, x = 0, x0 + 2
	while x + w <= x1:
		g["put"](ms, x + w / 2, cy, z, 180, f"{lbl}{n}", h=h, folder=F)
		x += w + 1
		n += 1
	return n
