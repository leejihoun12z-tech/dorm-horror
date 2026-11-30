"""메시 재질의 BaseColorTexture를 PNG로 내보낸다(바탕색 정리 tools/look/clean_albedo.py 입력용).
실행: UnrealEditor.exe <uproject> -ExecutePythonScript=<이 파일> -unattended
환경 변수: DORM_TEX_OUT = 내보낼 폴더 · DORM_TEX_KEYS = Megascans 폴더 이름(쉼표)
로그 [DormTex] <텍스처 경로> -> <파일>"""
import os

import unreal

eal = unreal.EditorAssetLibrary
MQ = "/Game/Ext/Megascans"
out = os.environ.get("DORM_TEX_OUT", "")
keys = [k for k in os.environ.get("DORM_TEX_KEYS", "").split(",") if k]
os.makedirs(out, exist_ok=True)
done = set()
for key in keys:
	for p in eal.list_assets(f"{MQ}/{key}", recursive=True):
		a = eal.load_asset(p)
		if not isinstance(a, unreal.StaticMesh):
			continue
		for sm in a.static_materials:
			mi = sm.material_interface
			if not isinstance(mi, unreal.MaterialInstance):
				continue
			for t in mi.texture_parameter_values:
				if str(t.parameter_info.name) != "BaseColorTexture" or not t.parameter_value:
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
				unreal.log(f"[DormTex] {tp} -> {fn} {ok} (mesh {a.get_name()} mat {mi.get_name()})")
unreal.log("[DormTex] 끝")
