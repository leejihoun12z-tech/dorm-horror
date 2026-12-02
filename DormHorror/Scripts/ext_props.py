"""1층 가전·소품 외부 모델(사용자 12-02 "추천 5개 받기" — docs/plan/model-wishlist-20261202.md, 크레딧 docs/CREDITS.md).
모델은 /Game/Ext/Models/<이름>(git 제외 — 받는 법 docs/plan/hq-slice-assets.md §7). 없으면 함수가 []를 돌려주고, 부르는 쪽이 예전 직접 만든 물건을 놓음.
조각별로 따로 세워 본 결과(Dev_Lineup, 12-02):
  sf_vending   앞 = +X · 85 × 125 × 189 cm · Object_16 = 콘크리트 받침판 · Object_22 = 위로 솟은 간판 → 둘 다 뺌(앞면 위 띠에도 같은 지명 글씨가 그림으로 있음) · 유리·병만 반투명(원래 그럼) · 음료 견본·옆 간판에 실제 상표 → 다시 칠하기 [확인 필요]
  sf_microwave 앞 = +X · 문이 52° 열린 채 들어 있음 → 문 조각(…5982…)을 경첩(문 경계의 x 최소·y 최대)으로 돌려 닫음
  sf_washer    앞 = −X · 원래 약 2.1배(높이 179) → 높이로 맞춤 · 뒤에 호스
  sf_washer·sf_microwave 재질이 glb에서 통째로 반투명(BLEND)이라 뒤가 비쳤음 → 불투명 + 양면(opaque_fix)
  sf_boxes     상자 11개가 한 장면 원점을 같이 씀 → 상자마다 따로 put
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


def opaque_fix():
	"""반투명으로 들어온 통짜 재질 → 불투명 + 양면(한 번 짓는 동안 한 번)"""
	for p in OPAQUE:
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


def washer(g, lbl, front_x, cy, z0, F, h=85.0):
	"""드럼 세탁기(낡은 것): 앞 = −x(front_x), 가운데 y = cy, 바닥 = z0, 높이 h. 모델 없으면 []"""
	if not _have(g, "sf_washer"):
		return []
	opaque_fix()
	acts = g["put"](g["ext"]("sf_washer"), front_x + 35, cy, z0, 0, lbl, h=h, folder=F)
	lo, hi = _bounds(acts)
	_move(acts, front_x - lo[0], 0)
	return acts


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
