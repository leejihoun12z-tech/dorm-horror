"""확인용: 게임 창(-game)에서 카드 앞을 옆으로 움직이며 찍어, 움직일 때 카드가 끌리는지(모션블러처럼 번짐) 잰다.
실행: UnrealEditor.exe <uproject> /Game/Maps/HQ_Slice -game -windowed -ResX=1600 -ResY=900 -ExecCmds="py <이 파일>"
결과: Saved/Screenshots/Windows/ 의 still_*.png · move_*.png + 로그 [DormMotion]
게임 창은 편집기가 없어 세계를 카드 액터에서 얻음(ObjectIterator).
"""
import builtins
import os

import unreal

st = {"t": 0.0, "step": 0}


def log(msg):
	unreal.log(f"[DormMotion] {msg}")


def ctx():
	for c in unreal.ObjectIterator(unreal.DormPaperCard):
		if c.get_world() is not None and "HQ_Slice" in c.get_world().get_name():
			return c
	return None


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
	pc = pawn.get_controller()
	t = st["t"]
	if st["step"] == 0 and not st.get("set") and os.environ.get("DORM_MOTION_STILL") == "1":
		# 비교 시험: 숨쉬기·걷기를 끈 카드(판이 매 프레임 안 움직임)
		for cc in unreal.ObjectIterator(unreal.DormPaperCard):
			cc.set_editor_property("breath_amount", 0.0)
			cc.set_editor_property("patrol_points", [])
		st["set"] = True
		log("숨쉬기·걷기 끔")
	if st["step"] == 0 and t > 8:  # 복도: 팔척 카드(470,-30) 앞 1.6 m
		pawn.set_actor_location(unreal.Vector(310, 20, 100), False, True)
		pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-2.0, yaw=-15.0))
		st["step"] = 1
	elif st["step"] == 1 and t > 11:
		unreal.SystemLibrary.execute_console_command(c, "shot")
		log("멈춤 찍음")
		st["step"] = 2
	elif st["step"] in (2, 3):
		pawn.add_movement_input(unreal.Vector(0, -1, 0), 1.0, True)  # 옆으로 걸으며
		r = pc.get_control_rotation()
		pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=r.pitch, yaw=r.yaw + 40.0 * dt))  # 카드를 보며 돎
		if st["step"] == 2 and t > 12.2:
			unreal.SystemLibrary.execute_console_command(c, "shot")
			log("움직이며 찍음")
			st["step"] = 3
		if t > 13.0:
			st["step"] = 4
	elif st["step"] == 4 and t > 14.5:  # 걷는 카드(초롱아귀): 카메라는 가만히, 카드가 움직임
		pawn.set_actor_location(unreal.Vector(700, -80, 100), False, True)
		pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-3.0, yaw=20.0))
		st["step"], st["t0"] = 5, t
	elif st["step"] == 5 and t > st["t0"] + 1.6:
		unreal.SystemLibrary.execute_console_command(c, "shot")
		log("걷는 카드 - 쉬는 중 찍음")
		st["step"] = 6
	elif st["step"] == 6 and t > st["t0"] + 4.6:
		unreal.SystemLibrary.execute_console_command(c, "shot")
		log("걷는 카드 - 걷는 중 찍음")
		st["step"] = 7
	elif st["step"] == 7 and t > st["t0"] + 6.0:
		unreal.SystemLibrary.quit_editor()


builtins._dorm_motion = unreal.register_slate_post_tick_callback(tick)
log("시작")
