"""메시 재질의 바탕색 텍스처를 PNG로 내보낸다(바탕색 정리 tools/look/clean_albedo.py 입력용).
실행: UnrealEditor.exe <uproject> -ExecutePythonScript=<이 파일> -unattended
환경 변수:
  DORM_TEX_OUT    내보낼 폴더
  DORM_TEX_KEYS   Megascans 폴더 이름(쉼표) — 그 폴더 메시들의 재질
  DORM_TEX_LEVEL  + DORM_TEX_LABELS: 레벨을 열고, 라벨이 이 앞글자(쉼표)로 시작하는 액터들의 재질
바탕색으로 보는 텍스처 파라미터 이름: BaseColor·Albedo·Diffuse·Color가 들어간 것
로그 [DormTex] <텍스처 경로> -> <파일> (파라미터 이름 · 재질 · 메시)"""
import os

import unreal

eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MQ = "/Game/Ext/Megascans"
out = os.environ.get("DORM_TEX_OUT", "")
keys = [k for k in os.environ.get("DORM_TEX_KEYS", "").split(",") if k]
level = os.environ.get("DORM_TEX_LEVEL", "")
labels = tuple(k for k in os.environ.get("DORM_TEX_LABELS", "").split(",") if k)
os.makedirs(out, exist_ok=True)
done = set()
COLORISH = ("basecolor", "albedo", "diffuse", "color")


def export(mi, owner):
	if not isinstance(mi, unreal.MaterialInstance):
		unreal.log(f"[DormTex] 건너뜀(인스턴스 아님) {mi.get_name() if mi else None} ({owner})")
		return
	for t in mi.texture_parameter_values:
		pn = str(t.parameter_info.name)
		if not t.parameter_value or not any(c in pn.lower() for c in COLORISH):
			continue
		tex = t.parameter_value
		tp = tex.get_path_name().split(".")[0]
		if tp in done:
			continue
		done.add(tp)
		fn = os.path.join(out, tex.get_name() + ".png")
		task = unreal.AssetExportTask()
		task.object = tex
		task.filename = fn
		task.automated = True
		task.prompt = False
		task.replace_identical = True
		try:
			task.exporter = unreal.TextureExporterPNG()
		except Exception:  # noqa: BLE001
			pass
		ok = unreal.Exporter.run_asset_export_task(task)
		unreal.log(f"[DormTex] {tp} -> {fn} {ok} ({pn} · {mi.get_name()} · {owner})")


for key in keys:
	for p in eal.list_assets(f"{MQ}/{key}", recursive=True):
		a = eal.load_asset(p)
		if isinstance(a, unreal.StaticMesh):
			for sm in a.static_materials:
				export(sm.material_interface, a.get_name())
if level and labels:
	unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(level)
	for a in eas.get_all_level_actors():
		if isinstance(a, unreal.StaticMeshActor) and a.get_actor_label().startswith(labels):
			c = a.static_mesh_component
			for i in range(c.get_num_materials()):
				export(c.get_material(i), a.get_actor_label())
unreal.log("[DormTex] 끝")
