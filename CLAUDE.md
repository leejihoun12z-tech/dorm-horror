# 기숙사 공포 미연시 (가제 미정) — Claude 작업 가이드

**Unreal Engine 5.8 (C++ 중심)** 1인칭 3D 공포 미연시예요(2026-11-28 Godot에서 바꿈, tech-plan §5-6). 던전 게임(MyGodotGame)과 **별개 프로젝트**예요.

## 현재 상태 (세션 시작 시 자동 로드)
@docs/STATUS.md

## 시작할 때
1. `git pull`로 최신을 받는다. 충돌이 나면 멈추고 사용자에게 알린다.
2. STATUS.md를 보고 이번 요청에 맞는 문서만 더 읽는다.

| 작업 | 먼저 읽을 문서 |
|---|---|
| 기획·흐름·시스템 | `docs/plan/dorm-horror-plan.md` (하루 흐름 §3) |
| 구현 방식·구조 | `docs/plan/tech-plan.md` |
| 세계·설정 | `docs/plan/setting-bible.md` (다 정하지 않는 원칙 §4) |
| 건물·층·공간 | `docs/plan/building-layout.md` |
| 학생·방 배정 | `docs/plan/cast-rooms.md` |
| 컨셉·공포 연출 | `docs/plan/dorm-horror-concept.md` |
| 아트·캐릭터 | `docs/plan/art-bible.md` |
| UI(대화창·HUD·책상 화면·메뉴) | `docs/plan/ui-plan.md` |

3. 문서와 요청이 부딪치면 작업 전에 사용자에게 확인한다. "문서 읽었어요" 같은 보고는 하지 않는다.

## 끝날 때 (의미 있는 변경이 있었을 때만)
- `docs/STATUS.md`의 "최근 완료"(10줄 이내)와 "다음 할 일"을 갱신한다.
- 결정은 해당 문서에 이유 한 줄과 함께 적는다. 구조 결정은 `docs/plan/tech-plan.md` 결정 기록에.
- 커밋하고 현재 브랜치에 `git push`까지 묻지 않고 한다.

## 사용자 작업 방식
- 한국어, 결론부터, 짧은 문장. 보고 = **처리한 내용 / 확인할 내용과 추천 / 다음 작업**.
- 상태 태그 [확정]/[작업값]/[후보]/[보류]/[폐기·대체]/[확인 필요]를 지킨다. 작업값을 확정으로 올리지 않는다. 이미 확정한 것은 다시 묻지 않는다.
- 값 정하기: 임시값 → (가능하면) 시뮬레이션 → 사용자 플레이로 고침. 사람 플레이 전에는 재미·조작감·무서움을 완료라고 하지 않는다.
- 누가 봐도 이상한 시각 결함(부유·관통·잘림)은 먼저 고치고, 사용자에게는 취향만 묻는다.
- 결제·외부 공개·되돌리기 어려운 삭제는 사용자 승인 없이 하지 않는다.
- 설정·미스터리는 다 정하지 않는다. 게임에서는 조각만 보여 준다(setting-bible §4).

## 엔진·코드 규칙 (Unreal, [작업값] tech-plan §5-6)
- Unreal Engine 5.8.x, Lumen, Windows. 설치 위치 `C:/Program Files/Epic Games/UE_5.8`.
- 게임 규칙·하루 진행·데이터·저장은 **C++**. 블루프린트는 자산 연결·연출 타이밍만 얇게. 편집기 자동화(레벨 짓기·자산 가져오기·찍기)는 Python(`Scripts/`).
- C++: Unreal 코딩 표준(클래스 접두어 `A`/`U`/`F`/`E`, PascalCase), `UPROPERTY`/`UFUNCTION`으로 편집기에 보이게.
- 입력은 Enhanced Input(Input Action + Mapping Context)으로만. 키를 코드에 직접 쓰지 않는다. 조작은 tech-plan D3 [확정].
- 내용(기숙생·이상현상·수칙·업무·대사)은 코드가 아니라 데이터 표로 넣는다: 원본 `data/*.csv` → DataTable (tech-plan §3).
- `.uasset`·`.umap`·큰 그림·소리는 Git LFS. `Binaries/`·`Intermediate/`·`Saved/`·`DerivedDataCache/`는 git 제외.
- Godot 파일(`project.godot`·`game/`·`addons/`·`tools/dev/*.gd`)은 [폐기·대체] — 회색 상자 판 시작 때 정리. 새 작업에 쓰지 않는다.

## 실행·확인
- 프로젝트: `DormHorror/` (C++ `Source/DormHorror/`, 편집기 Python `Scripts/`, 데이터 원본 `data/*.csv`).
- C++ 빌드(편집기가 닫혀 있어야 함 — 열린 편집기의 Live Coding이 막음): `"C:/Program Files/Epic Games/UE_5.8/Engine/Build/BatchFiles/Build.bat" DormHorrorEditor Win64 Development -Project=<절대경로>/DormHorror.uproject -WaitMutex`
- 회색 상자 다시 짓기(입력 자산·데이터 표·시험 복도, 여러 번 돌려도 됨): `UnrealEditor.exe DormHorror/DormHorror.uproject -ExecutePythonScript=DormHorror/Scripts/build_test_corridor.py -unattended`
- 건물 전체 회색 상자 다시 짓기(시작 맵 `Dorm_Blockout`, 평면 숫자는 `tools/dev/building_plan.py`와 같게): `UnrealEditor.exe DormHorror/DormHorror.uproject -ExecutePythonScript=DormHorror/Scripts/build_dorm_blockout.py -unattended` · 찍기·계단 걷기 확인 `-ExecCmds="py DormHorror/Scripts/dev/shoot_blockout.py"`
- 룩(화풍 S06 빛 + S31 셀 셰이딩 [확정], 손잡이 중간 Realism 0.5 [사용자 11-30]): `-ExecutePythonScript=DormHorror/Scripts/build_look.py`(PP_Toon·MPC_Dorm) → 건물 짓기 `DORM_LOOK=toon|gray`(기본 toon) · 화면+깊이 가이드 `-ExecCmds="py DormHorror/Scripts/dev/shoot_guides.py"` → `tools/look/make_ue_guides.py` · 빛 시험(같은 자리에서 빛만 바꿔 찍기) `-ExecCmds="py DormHorror/Scripts/dev/shoot_light.py"` · 천장 등 `DORM_LAMP=rect|point`·`DORM_LAMP_K` · 창빛 줄기 `DORM_SHAFTS=1|0`
- 고퀄 한 칸 시험(외부 무료 에셋, git 제외 — 받는 법 `docs/plan/hq-slice-assets.md`): Megascans 가져오기 `DORM_MQ_DIR=<glb 폴더> -ExecutePythonScript=DormHorror/Scripts/import_megascans.py` → 맵 짓기 `DORM_PH_DIR=<폴리헤이븐 폴더> -ExecutePythonScript=DormHorror/Scripts/build_hq_slice.py` → 찍기 `-ExecCmds="py DormHorror/Scripts/dev/shoot_level.py"`(`DORM_SHOT_LEVEL`·`DORM_SHOT_VIEWS`·`DORM_SHOT_TOON`·`DORM_SHOT_MPC`, 아무 레벨이나 편집기 화면에서 찍음). Git Bash에서 `/Game/...` 경로를 넘길 땐 `MSYS_NO_PATHCONV=1` · **찍기는 언리얼 창이 앞에 있어야 저장됨**(뒤에 깔리면 HighResShot이 빠짐 → 찍는 동안 PowerShell `WScript.Shell.AppActivate(<UnrealEditor pid>)`를 몇 초마다, 화면 잠금이면 `DORM_SHOT_MODE=capture` + 노출 보정 `DORM_SHOT_CAP_EV=1.5`. **capture는 그늘 쪽 면이 새까맣게 나올 때가 있음**(냉동고·세탁기 앞면, 12-02 — 편집기 화면에선 멀쩡) → 검은 면은 `DORM_SHOT_MODE=viewport`로 다시 찍어 확인한 뒤 고칠 것). Git Bash에서 `MSYS_NO_PATHCONV=1`을 쓸 땐 uproject·스크립트 경로도 `cygpath -m`으로 바꿔 넘김(아니면 편집기가 프로젝트를 못 찾고 메시지 창에서 멈춤)
- 캐릭터 카드(종이인형 빌보드, tech-plan §5-5-5 임시 세팅): 그림 → `python -I tools/dev/make_cast_cards.py <MyGodotGame-newgame/assets/art_src/dorm> assets/characters/cards`(rembg isnet-anime) → 고퀄 한 칸 짓기 때 `DORM_HQ_CARDS=1|0`(기본 1, `Scripts/paper_cards.py`, 자리·키는 `CAST` 표, 걷는 점은 `WALK`) · 움직임 = C++ `ADormPaperCard` · 플레이 확인 찍기 `-ExecCmds="py DormHorror/Scripts/dev/shoot_cards_play.py"` → `Saved/Screenshots/WindowsEditor/cardplay/`
- 고퀄 한 칸 201호 꾸미기: `DORM_HQ_DECOR=1|0`(기본 1, `Scripts/hq_decor.py`, 종이 그림 `python -I tools/look/make_room_paper.py` → `assets/textures/room_paper/`, look §15-15)
- 고퀄 한 칸 공간 늘리기: `DORM_HQ_SPACES=1|0`(기본 1, `Scripts/hq_spaces.py` — 세면·샤워·화장실 + 현관 홀, look §15-14)
- 고퀄 한 칸 반실사(look §15-12·13): `DORM_HQ_SR=0|1|2`(0 셀 그대로 · 1 빛·안개·색 · 2 = 1 + 깨끗한 바닥·때 뺀 벽, `Scripts/hq_stylized.py`). 2는 `DORM_HQ_CLEAN_DIR`(정리한 PNG)·`DORM_HQ_FLOOR_DIR`(Poly Haven laminate_floor_02 2k jpg) 필요. 정리 PNG 만들기: `DORM_TEX_OUT=<폴더> DORM_TEX_KEYS=<Megascans 폴더 이름,…>`(또는 `DORM_TEX_LEVEL=/Game/Maps/HQ_Slice DORM_TEX_LABELS=<라벨 앞글자,…>`) `-ExecutePythonScript=DormHorror/Scripts/dev/export_textures.py` → `python -I tools/look/clean_albedo.py <내보낸 폴더> <정리 폴더> --strength 2`
- 고퀄 한 칸 재질 다듬기(look §15-19): `DORM_HQ_FINISH=1|0`(기본 1, `Scripts/hq_finish.py`) · 회벽 텍스처 `python -I tools/look/make_plaster.py <Megascans Moldy_Plaster_Wall 4K 폴더> <출력>` → `DORM_HQ_PLASTER_DIR=<출력>` · 스캔 벽 모듈 회벽 색 `python -I tools/look/plaster_tone.py <clean_albedo 결과> <출력>` → 그 출력을 `DORM_HQ_CLEAN_DIR`로
- 고퀄 한 칸 덧칠 시안(중지, 기본 0 = 기존): `DORM_HQ_RENO=0|1|2`·`DORM_HQ_PAL=rose|mint|lavender|green` (`Scripts/hq_renovate.py`, look §15-9) · 천·소품 색 `DORM_HQ_SOFT=1|0`(기본 1, `Scripts/hq_soft.py`, §15-10)
- 방 뼈대 비교 맵: `-ExecutePythonScript=DormHorror/Scripts/build_room_variants.py` → `/Game/Maps/Room_Variants`(A 콘크리트·B 신축·C 우리 키트·D 카툰·E Interiors A, x 0~4000) · 카툰 키트 가져오기 `DORM_TOON_DIR=<풀어 둔 폴더> import_toon_kits.py`
- 모듈 키트(카툰/현실 모양 두 벌) 만들기: `-ExecutePythonScript=DormHorror/Scripts/build_kit.py` → 건물 짓기 때 환경 변수 `DORM_KIT_STYLE=Toon|Real|none`(기본 Toon)
- **고퀄 한 칸 짓기는 두 단계 + 넘기기 전 확인**(look §15-16): ① `-ExecutePythonScript=DormHorror/Scripts/build_hq_slice.py` ② `-ExecCmds="py DormHorror/Scripts/finish_hq_slice.py"`(스캔 모델 충돌이 몇 초 뒤에 생겨서 기다린 뒤 벽 붙이기·검사 → `Saved/audit_HQ_Slice.json`) ③ 걸린 것·새로 놓은 것을 가까이 찍어 눈으로(`DORM_AUDIT_WATCH=<라벨,…>` → json `view` → `shoot_level.py`) ④ `dev/walk_test.py` ⑤ 카드·움직임 관련이면 게임 창에서 멈춤/움직임 찍어 비교 `-game -ExecCmds="py DormHorror/Scripts/dev/motion_card_test.py"`(스샷 `Saved/Screenshots/WindowsEditor`). 짓기 스크립트 안에서 바로 선을 쏘지 말 것(다 통과함). 벽은 평면이 아님(기둥·징두리 7~16 cm) — 벽 물건은 `wall_snap.py` SPECS에 넣는다. 새 외부 모델은 따로 세워 가까이 보고 쓴다(열림·빠진 부분·앞 방향·진열형으로 쌓인 조각·**재질 반투명** — glb가 몸통까지 BLEND로 들어와 벽이 비친 적 있음, 정수기 12-01) — 조각을 뺄 땐 이름으로 짐작하지 말고 조각별로 따로 찍어 본다. 카메라 위치로 바뀌는 재질 WPO·매 틱 바뀌는 재질 파라미터 움직임·숨쉬기처럼 늘 조금씩 움직이는 것은 카드에 쓰지 말 것(TSR이 끌거나 뿌옇게 함 — 움직임은 C++ 부품 변환으로)
- 분위기(빛 세트, look §15-18): 낮·밤·리미널을 맵에 다 넣고 태그 `Mood_Day|Night|Liminal`로 C++ `ADormGameMode`가 고름. 짓기 `DORM_HQ_MOODS=1|0`(기본 1, `Scripts/hq_lighting.py`, 편집기에선 낮만 보임) · 걸어 보며 바꾸기 = 콘솔(~) `DormMood day|night|liminal|auto` · 재기 `DORM_LOOK_VARIANTS="밤:mood=night;밤손전등:mood=night,flash;리미널:mood=liminal"` · 소리 = 합성 `python -I tools/audio/make_ambience.py assets/audio` · 발소리 = 녹음(Freesound CC0, 출처 `assets/audio/SOURCES.md`)을 `python -I tools/audio/slice_steps.py --hall <368834.wav> assets/audio`로 자름(합성 `make_steps.py`는 폐기)(나무 바닥 = 태그 `Surface_Wood`, 울림 `RE_*`) · 소리 확인은 게임 중 출력 녹음(`unreal.AudioMixerLibrary.start/stop_recording_output`)을 분석 — 게임 창이 뒤로 가면 소리가 0이 되므로 `"-ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1.0"` → 짓기 때 `Scripts/hq_sound.py`가 가져와 AmbientSound(태그 Mood_*)로 놓음
- 칸 키트(배경 2단계, building-layout §25): 함수 `Scripts/kit_cells.py` + 가구 표 `data/props.csv`(칸 종류·모델·자리 식 W/D·snap·on) → 시험 맵 짓기 `-ExecutePythonScript=DormHorror/Scripts/build_kit_test.py`(환경 변수는 고퀄 한 칸과 같음, `build_hq_slice.py`를 main() 없이 읽어 함수 재사용) → `/Game/Maps/Kit_Test`(x 5000~) → 2단계 벽 꾸미기·검사 `-ExecCmds="py DormHorror/Scripts/finish_kit_test.py"`(종이 = `kit_decor.py`) · 검사 `DORM_AUDIT_LEVEL=/Game/Maps/Kit_Test`(구역 `DORM_AUDIT_AREA`) · 찍기 `look_shots.py`는 카드 없는 맵도 됨 · 걷기 시험 다른 맵·경로 `DORM_WALK_LEVEL=/Game/Maps/Kit_Test DORM_WALK_ROUTES="이름:x,y,z,yaw,초,z>230;…"` `-ExecCmds="py …/dev/walk_test.py"`
- **1·2층 맵(배경 4단계, building-layout §27)**: ① `-ExecutePythonScript=DormHorror/Scripts/build_dorm.py` ② `-ExecCmds="py DormHorror/Scripts/finish_dorm.py"` → `/Game/Maps/Dorm12` · 걸어 보기 `walk.bat Dorm12`(사감실에서 시작) · 1층 칸 = `kit_f1.py`(창구·바깥문·세탁기·매점·취사대) + `data/props.csv` office·shop·laundry·kitchen·entry 줄 · 찍기 시점 2층은 `DORM_LOOK_VIEWS="이름:x,y,yaw,pitch,440"`(다섯째 = 캐릭터 높이) · 2단계 끝에 성능 처리 `Scripts/perf_pass.py`(빛 반경 상한 · 나나이트, tech-plan 12-03) — **고정(Stationary) 빛은 `set_attenuation_radius`가 안 먹음 → `set_editor_property("attenuation_radius", …)`** · 메시 설정을 바꿔 저장할 땐 `save_loaded_asset(sm, False)`
- 바깥(배경 5단계, building-layout §28): `Scripts/outside.py`(1·2층 맵 짓기에 붙음, 끄기 `DORM_OUTSIDE=0`) · 계절 = 여름(`DORM_SEASON`, 이미 지은 맵은 `MSYS_NO_PATHCONV=1 DORM_SEASON_MAPS="/Game/Maps/…" -ExecutePythonScript=DormHorror/Scripts/dev/apply_season.py`) · 이미 지은 맵에 형광관만 덧붙이기 `DORM_TUBE_MAPS="/Game/Maps/…" -ExecutePythonScript=DormHorror/Scripts/dev/add_fluo_tubes.py` · **스크린샷 폴더는 다른 채팅 편집기와 같이 씀** — 찍기 전에 있던 파일을 옮기지 말고 새로 생긴 것만 가져갈 것(12-02 섞임)
- 2층 전체(배경 3단계, building-layout §26): ① `-ExecutePythonScript=DormHorror/Scripts/build_floor2.py`(환경 변수는 칸 키트와 같음) ② `-ExecCmds="py DormHorror/Scripts/finish_floor2.py"`(꾸미기 → 날개를 ㅁ자로 돌려 옮김 → 검사 `Saved/audit_Floor2.json`) → `/Game/Maps/Floor2` · 걸어 보기 `walk.bat Floor2` · 날개는 1단계에선 x 30000~에 한 줄로 있음(찍기·걷기는 2단계 뒤에)
- **렌더링 = SM6(DX12) + 하드웨어 레이 트레이싱 Lumen**(`Config/DefaultEngine.ini`, 12-01) — 엔진 기본 SM5에선 Lumen이 안 돌았음. 처음 실행 때 셰이더 컴파일 몇 분 · 비교 `-sm5` · 품질 단계 `DORM_HQ_QUALITY=1|0`(`Scripts/hq_quality.py`: Lumen 맞춤·모서리 깎기·접촉 그림자·벽 얼룩·후처리 Lumen 품질, 끄기 일부 `DORM_HQ_Q_SKIP=bevel,light,macro,post,detail,lumen`) + 2단계 스위치·콘센트. 게임 창에서 sg를 바꾸면 `Saved/Config/WindowsEditor/GameUserSettings.ini`에 저장돼 다음 실행에도 남음 — 시험 뒤 3으로 되돌릴 것 · 경로 추적 비교는 `pause` 뒤 `ShowFlag.PathTracing 1`
- 룩 밝기 재기(look §15-17): 게임 창 `-game -ExecCmds="t.IdleWhenNotForeground 0,py DormHorror/Scripts/dev/look_shots.py"`(`DORM_LOOK_VARIANTS="이름:bias=-0.3,room=3,toe=0.4;밤:night,flash"`) → `python -I tools/look/look_metrics.py <Saved/Screenshots/WindowsEditor> <로그> --sheet <jpg>`. 낮 목표 = 중앙값 L* 50~60 · 공간 차 8 이하 · 뭉개짐 3% 이하 · 바닥 L* 3 이상. 게임 창이 뒤로 가면 멈추므로 `t.IdleWhenNotForeground 0`
- 휴대폰(UI, ui-plan §4-4): C++ `UDormPhoneComponent`(플레이어 컨트롤러) · Tab = `IA_Phone` · 알림 `data/phone_messages.csv`·점검표 `data/patrol_checks.csv` → `build_test_corridor.py`가 표로 넣음 · 확인 `-ExecCmds="py DormHorror/Scripts/dev/shoot_phone.py"`(편집기 창을 앞에 둘 것)
- 공간 말풍선(UI, ui-plan §4-5): C++ `UDormBarkComponent`(플레이어 컨트롤러) · 짧은 말 `data/barks.csv`(쉼표 있으면 큰따옴표) → `build_test_corridor.py`가 `DT_Barks`로 · 확인 `-ExecCmds="py DormHorror/Scripts/dev/shoot_bark.py"`(편집기 창을 앞에)
- 대화 표·선택지·보고 고르기(UI, ui-plan §4-6): 긴 대화 `data/dialogue.csv`(장면·line/choice·Struck·Goto) · 짧은 말 대답 `data/bark_replies.csv`(Anchor self·cast:키·tag:태그) → `build_test_corridor.py`가 `DT_Dialogue`·`DT_BarkReplies`로 · 확인 `-ExecCmds="py DormHorror/Scripts/dev/shoot_choice.py"`(편집기 창을 앞에)
- 스스로 플레이·찍기: `-ExecCmds="py DormHorror/Scripts/dev/shoot_play.py"` → `Saved/Screenshots/WindowsEditor/` (`shot showui` = UI 포함, `HighResShot`은 UI 빠짐) + 로그 `[DormShot]`.
- 사용자 걸어 보기: `DormHorror/walk.bat` (편집기 없이 게임 창, 회색 상자) · `walk.bat HQ_Slice` = 고퀄 한 칸 + 캐릭터 카드. **게임 창이 열려 있으면 그 맵 짓기 저장이 조용히 실패함**(`Error moving file`) → 다시 짓기 전에 닫기 · 문·턱 통과 자동 시험 `-ExecCmds="py DormHorror/Scripts/dev/walk_test.py"`
- 소스 파일에 한글이 있으면 UTF-8 BOM으로 저장(MSVC).
- 편집기 Python 실행: `UnrealEditor.exe <uproject> -ExecCmds="py <스크립트> <인자>"` (편집기 열린 채). `-ExecutePythonScript`는 끝나면 편집기를 닫는다.
- 열린 편집기에 명령 보내기: 엔진의 `remote_execution.py` (프로젝트 설정 `bRemoteExecution=True`).
- 화면 한 장: 플레이 중 `HighResShot 1600x900 filename=...` → `Saved/Screenshots/WindowsEditor`.
- Python 이름 함정: Kismet 라이브러리는 접두어가 빠짐(`unreal.MaterialLibrary`), `LevelEditorPlaySettings`는 Python에 없음. 편집기 플레이는 120 fps 상한 — 실제 fps는 패키징 빌드로.
- 엔진 시험 프로젝트(참고): `Projects/dorm-engine-test/DormLookUnreal` · 기록 `docs/plan/engine-test-corridor.md`.
- 정지 화면 확인은 "관찰"이다. 조작감은 사용자가 직접 해 봐야 한다.

## 아트 자료
- 캐릭터 그림 원본은 크기가 커서(약 1.6GB) 아직 **MyGodotGame 저장소** `assets/art_src/dorm/`에 있다. 쓸 그림만 골라 `assets/`로 옮긴다.
- 권리 규칙: Fab "NoAI" 상품을 AI 입력에 넣지 않음, Hunyuan3D 안 씀, Tripo 무료판 결과물은 상업 불가(시험용만). 자세히 `docs/plan/art-bible.md` §5.
